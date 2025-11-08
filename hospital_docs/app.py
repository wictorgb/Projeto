"""Interface em linha de comando para o utilitário hospitalar."""
from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path
from typing import List

from .models import MedicationItem, Patient
from .render import (
    build_evolution_document,
    build_prescription_pages,
    seed_default_prescription,
)
from .storage import HospitalDataStore


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Gerenciamento hospitalar em Python")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add-patient", help="Cadastrar um novo paciente")
    p_add.add_argument("nome")
    p_add.add_argument("sexo", choices=["M", "F"], help="Sexo biológico")
    p_add.add_argument("enfermaria")
    p_add.add_argument("leito")
    p_add.add_argument("-n", "--nascimento")
    p_add.add_argument("-a", "--admissao")
    p_add.add_argument("-p", "--prontuario")
    p_add.add_argument("-r", "--registro")

    p_list = sub.add_parser("list-patients", help="Listar pacientes")
    p_list.add_argument("--all", action="store_true", help="Incluir arquivados")

    p_archive = sub.add_parser("toggle-archive", help="Alternar status de arquivo")
    p_archive.add_argument("id")

    p_delete = sub.add_parser("delete-patient", help="Excluir paciente")
    p_delete.add_argument("id")

    sub.add_parser("show-config", help="Exibir configurações")

    p_cfg = sub.add_parser("set-config", help="Atualizar configurações")
    p_cfg.add_argument("--cnpj")
    p_cfg.add_argument("--fones")
    p_cfg.add_argument("--end")

    sub.add_parser("reset-config", help="Restaurar configurações padrão")

    p_presc = sub.add_parser("prescription", help="Gerar prescrição em JSON")
    p_presc.add_argument("id", help="ID do paciente")
    p_presc.add_argument("--dieta", default="DIETA: LIVRE")
    p_presc.add_argument(
        "--meds-json",
        help="Arquivo JSON com linhas da prescrição (name, dose, via, freq)",
    )

    p_evo = sub.add_parser("evolution", help="Gerar evolução clínica em JSON")
    p_evo.add_argument("id")
    p_evo.add_argument("--relato", default="")
    p_evo.add_argument("--hpp", default="")
    p_evo.add_argument("--diag", default="")
    p_evo.add_argument("--diaria", default="")
    p_evo.add_argument("--exame", default="")
    p_evo.add_argument("--conduta", default="")

    p_export = sub.add_parser("export-backup", help="Exportar backup para arquivo")
    p_export.add_argument("destino")

    p_import = sub.add_parser("import-backup", help="Importar backup de arquivo")
    p_import.add_argument("arquivo")

    return parser.parse_args(argv)


def _load_meds(path: Path | None, dieta: str) -> List[MedicationItem]:
    if not path:
        return seed_default_prescription(dieta)
    payload = json.loads(Path(path).read_text(encoding="utf8"))
    if not isinstance(payload, list):
        raise ValueError("O arquivo de medicamentos deve ser uma lista")
    meds = MedicationItem.many_from_dicts(payload)
    if not meds:
        raise ValueError("Nenhuma linha de prescrição válida no arquivo informado")
    return meds


def main(argv: List[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    store = HospitalDataStore()

    if args.command == "add-patient":
        patient = Patient(
            id=uuid.uuid4().hex,
            nome=args.nome,
            sexo=args.sexo,
            nasc=args.nascimento,
            adm=args.admissao,
            enf=args.enfermaria,
            leito=args.leito,
            pront=args.prontuario,
            reg=args.registro,
        )
        store.upsert_patient(patient)
        print(f"Paciente cadastrado com ID {patient.id}")
        return 0

    if args.command == "list-patients":
        from .render import diff_dias_internacao, enf_label

        for patient in store.list_patients(include_archived=args.all):
            print(
                f"{patient.id} | {patient.nome} | {enf_label(patient.enf)} | "
                f"Leito {patient.leito or ''} | DIH {diff_dias_internacao(patient.adm)}"
            )
        return 0

    if args.command == "toggle-archive":
        patient = store.toggle_archive(args.id)
        if not patient:
            print("Paciente não encontrado", file=sys.stderr)
            return 1
        status = "arquivado" if patient.arquivado else "ativo"
        print(f"Paciente {patient.nome} agora está {status}")
        return 0

    if args.command == "delete-patient":
        store.delete_patient(args.id)
        print("Paciente removido")
        return 0

    if args.command == "show-config":
        cfg = store.get_config()
        print(json.dumps(cfg.to_dict(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "set-config":
        cfg = store.get_config()
        if args.cnpj:
            cfg.cnpj = args.cnpj
        if args.fones:
            cfg.fones = args.fones
        if args.end:
            cfg.end = args.end
        store.set_config(cfg)
        print("Configurações atualizadas")
        return 0

    if args.command == "reset-config":
        cfg = store.reset_config()
        print(json.dumps(cfg.to_dict(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "prescription":
        patient = store.get_patient(args.id)
        if not patient:
            print("Paciente não encontrado", file=sys.stderr)
            return 1
        try:
            meds = _load_meds(Path(args.meds_json) if args.meds_json else None, args.dieta)
        except ValueError as exc:  # captura validação
            print(str(exc), file=sys.stderr)
            return 1
        pages = build_prescription_pages(patient, meds, store.get_config())
        print(json.dumps([page.__dict__ for page in pages], ensure_ascii=False, indent=2))
        return 0

    if args.command == "evolution":
        patient = store.get_patient(args.id)
        if not patient:
            print("Paciente não encontrado", file=sys.stderr)
            return 1
        doc = build_evolution_document(
            patient,
            store.get_config(),
            relato=args.relato,
            hpp_farmacos=args.hpp,
            diagnostico=args.diag,
            evolucao_diaria=args.diaria,
            exame=args.exame,
            conduta=args.conduta,
        )
        print(json.dumps(doc.__dict__, ensure_ascii=False, indent=2))
        return 0

    if args.command == "export-backup":
        path = store.export_backup(args.destino)
        print(f"Backup salvo em {path}")
        return 0

    if args.command == "import-backup":
        store.import_backup(args.arquivo)
        print("Backup restaurado")
        return 0

    raise RuntimeError("Comando não tratado")


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
