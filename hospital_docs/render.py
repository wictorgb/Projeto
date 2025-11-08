"""Funções utilitárias para preparar documentos."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Dict, List, Sequence

from .models import MedicationItem, Patient, Config, enf_label


def calc_idade(data_iso: str | None) -> str:
    if not data_iso:
        return ""
    try:
        nascimento = datetime.fromisoformat(data_iso).date()
    except ValueError:
        return ""
    hoje = date.today()
    idade = hoje.year - nascimento.year
    if (hoje.month, hoje.day) < (nascimento.month, nascimento.day):
        idade -= 1
    return "" if idade < 0 else str(idade)


def format_data_br(data_iso: str | None) -> str:
    if not data_iso:
        return ""
    try:
        data = datetime.fromisoformat(data_iso)
    except ValueError:
        return ""
    return data.strftime("%d/%m/%Y")


def diff_dias_internacao(data_iso: str | None) -> str:
    if not data_iso:
        return ""
    try:
        adm = datetime.fromisoformat(data_iso).date()
    except ValueError:
        return ""
    dias = (date.today() - adm).days
    return "" if dias < 0 else f"D{dias}"


@dataclass
class PrescriptionPage:
    meta: Dict[str, str]
    header: Dict[str, str]
    rows: List[Dict[str, str]]
    footer: str
    continuation: bool = False


def seed_default_prescription(dieta: str = "DIETA: LIVRE") -> List[MedicationItem]:
    base = [
        MedicationItem(name=dieta),
        MedicationItem(name="Cabeceira elevada", dose="30º", freq="Contínuo"),
        MedicationItem(name="Sinais vitais", dose="—", via="—", freq="6/6h"),
        MedicationItem(name="Glicemia capilar", dose="—", via="—", freq="24/24h"),
        MedicationItem(name="SF 0,9%", dose="500 mL", via="EV", freq="24/24h"),
        MedicationItem(name="Higiene bucal (Protocolo NQABS)", freq="Conforme protocolo"),
        MedicationItem(name="SVD", freq="SOS"),
        MedicationItem(name="SNG", freq="SOS"),
        MedicationItem(
            name="Oxigênio suplementar",
            via="Inalatória",
            freq="SOS se SpO₂ < 93%",
        ),
        MedicationItem(name="Insulina regular", dose="0–12 UI", via="SC", freq="Conforme escala"),
        MedicationItem(
            name="Escala correção",
            dose="0–180: 0 | 181–200: 2 | 201–250: 4 | 251–300: 6 | 301–350: 8 | 351–400: 10 | >400: 12 + comunicar",
        ),
        MedicationItem(
            name="Glicose hipertônica 50%",
            dose="40 mL",
            via="EV",
            freq="SOS se HGT < 60 mg/dL",
        ),
        MedicationItem(
            name="Plasil (metoclopramida)",
            dose="10 mg + ABD p/10 mL",
            via="EV",
            freq="SOS NV",
        ),
        MedicationItem(
            name="Captopril",
            dose="25 mg (1 cp)",
            via="VO",
            freq="SOS se PA ≥ 160x100",
        ),
        MedicationItem(
            name="Tramadol",
            dose="100 mg + SF 0,9% 100 mL",
            via="EV lento",
            freq="12/12h se dor forte",
        ),
        MedicationItem(
            name="Ondansetrona",
            dose="8 mg + SF 0,9% 100 mL",
            via="EV",
            freq="SOS vômitos persistentes",
        ),
        MedicationItem(
            name="Dipirona",
            dose="1 g + ABD p/10 mL",
            via="EV",
            freq="6/6h se dor/febre (≥37,8°C)",
        ),
        MedicationItem(name="Omeprazol", dose="20 mg (1 cp)", via="VO", freq="24/24h"),
    ]
    return [item.sanitized() for item in base]


PAIR_COUNT = 6
MAX_ROWS_PER_PAGE = 18


def build_prescription_pages(
    patient: Patient,
    meds: Sequence[MedicationItem],
    config: Config,
) -> List[PrescriptionPage]:
    rows = [item.sanitized() for item in meds if item.name]
    if not rows:
        raise ValueError("Nenhum item de prescrição informado")

    pages: List[PrescriptionPage] = []
    for idx in range(0, len(rows), MAX_ROWS_PER_PAGE):
        slice_rows = rows[idx : idx + MAX_ROWS_PER_PAGE]
        numbered = [
            {
                "seq": str(i + 1 + idx),
                "name": item.name,
                "dose": item.dose,
                "via": item.via,
                "freq": item.freq,
            }
            for i, item in enumerate(slice_rows)
        ]
        meta = {
            "cnpj": config.cnpj,
            "fones": config.fones,
        }
        header = {
            "paciente": patient.nome,
            "prontuario": patient.pront or "",
            "registro": patient.reg or "",
            "leito": patient.leito or "",
            "admissao": format_data_br(patient.adm),
            "data_atual": date.today().strftime("%d/%m/%Y"),
            "enfermaria": enf_label(patient.enf),
            "dih": diff_dias_internacao(patient.adm),
        }
        footer = config.end
        pages.append(
            PrescriptionPage(
                meta=meta,
                header=header,
                rows=numbered,
                footer=footer,
                continuation=idx > 0,
            )
        )
    return pages


@dataclass
class EvolutionDocument:
    meta: Dict[str, str]
    header: Dict[str, str]
    sections: Dict[str, str]
    footer: str


def build_evolution_document(
    patient: Patient,
    config: Config,
    relato: str = "",
    hpp_farmacos: str = "",
    diagnostico: str = "",
    evolucao_diaria: str = "",
    exame: str = "",
    conduta: str = "",
) -> EvolutionDocument:
    meta = {
        "cnpj": config.cnpj,
        "fones": config.fones,
    }
    header = {
        "paciente": patient.nome,
        "prontuario": patient.pront or "",
        "registro": patient.reg or "",
        "leito": patient.leito or "",
        "admissao": format_data_br(patient.adm),
        "data_atual": date.today().strftime("%d/%m/%Y"),
        "dih": diff_dias_internacao(patient.adm),
        "sexo": patient.sexo,
        "idade": calc_idade(patient.nasc),
        "enfermaria": enf_label(patient.enf),
    }
    sections = {
        "relato": relato,
        "hpp_farmacos": hpp_farmacos,
        "diagnostico": diagnostico,
        "evolucao_diaria": evolucao_diaria,
        "exame": exame,
        "conduta": conduta,
    }
    footer = config.end
    return EvolutionDocument(meta=meta, header=header, sections=sections, footer=footer)
