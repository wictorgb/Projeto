"""Persistência simples para dados hospitalares."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

from .models import Config, MedicationItem, Patient


DEFAULT_PATH = Path("hospital_data.json")


class HospitalDataStore:
    """Armazena pacientes e configurações em arquivo JSON."""

    def __init__(self, path: Path | str = DEFAULT_PATH):
        self.path = Path(path)
        self._data: Dict[str, object] = {"patients": [], "kv": {}}
        if self.path.exists():
            self._data = json.loads(self.path.read_text(encoding="utf8"))
            # Normaliza estrutura antiga
            self._data.setdefault("patients", [])
            self._data.setdefault("kv", {})

    # --- Pacientes -----------------------------------------------------
    def list_patients(self, include_archived: bool = False) -> List[Patient]:
        patients = [Patient.from_dict(p) for p in self._data.get("patients", [])]
        if not include_archived:
            patients = [p for p in patients if not p.arquivado]
        return sorted(patients, key=lambda p: (p.enf, p.nome.lower()))

    def get_patient(self, patient_id: str) -> Optional[Patient]:
        for payload in self._data.get("patients", []):
            if payload.get("id") == patient_id:
                return Patient.from_dict(payload)
        return None

    def upsert_patient(self, patient: Patient) -> None:
        patients = self._data.setdefault("patients", [])
        for idx, payload in enumerate(patients):
            if payload.get("id") == patient.id:
                patients[idx] = patient.to_dict()
                break
        else:
            patients.append(patient.to_dict())
        self._write()

    def delete_patient(self, patient_id: str) -> None:
        patients = self._data.setdefault("patients", [])
        self._data["patients"] = [p for p in patients if p.get("id") != patient_id]
        self._write()

    def toggle_archive(self, patient_id: str) -> Optional[Patient]:
        patients = self._data.setdefault("patients", [])
        for payload in patients:
            if payload.get("id") == patient_id:
                payload["arquivado"] = not payload.get("arquivado", False)
                self._write()
                return Patient.from_dict(payload)
        return None

    # --- Configuração --------------------------------------------------
    def get_config(self) -> Config:
        return Config.from_dict(self._data.get("kv", {}))

    def set_config(self, config: Config) -> None:
        self._data["kv"] = config.to_dict()
        self._write()

    def reset_config(self) -> Config:
        config = Config()
        self.set_config(config)
        return config

    # --- Prescrições & Evolução ----------------------------------------
    def seed_prescription(self, dieta: str = "DIETA: LIVRE") -> List[MedicationItem]:
        from .render import seed_default_prescription

        return seed_default_prescription(dieta)

    # --- Backup --------------------------------------------------------
    def export_backup(self, target: Path | str) -> Path:
        snapshot = {
            "_meta": {
                "app": "Hospital Docs HNMI",
                "versao": "idb-v1",
            },
            "patients": self._data.get("patients", []),
            "kv": [
                {"k": key, "v": value}
                for key, value in self._data.get("kv", {}).items()
            ],
        }
        target_path = Path(target)
        target_path.write_text(
            json.dumps(snapshot, indent=2, ensure_ascii=False),
            encoding="utf8",
        )
        return target_path

    def import_backup(self, source: Path | str) -> None:
        payload = json.loads(Path(source).read_text(encoding="utf8"))
        patients = payload.get("patients")
        kv_entries = payload.get("kv")
        if not isinstance(patients, list) or not isinstance(kv_entries, list):
            raise ValueError("Estrutura de backup inválida")
        self._data["patients"] = patients
        self._data["kv"] = {entry["k"]: entry.get("v") for entry in kv_entries}
        self._write()

    # --- Util ----------------------------------------------------------
    def _write(self) -> None:
        self.path.write_text(
            json.dumps(self._data, indent=2, ensure_ascii=False),
            encoding="utf8",
        )
