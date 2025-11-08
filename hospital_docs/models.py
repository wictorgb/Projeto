"""Modelos de dados utilizados pelo utilitário hospitalar."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, Iterable, List, Optional


def _sanitize_str(value: Optional[str]) -> str:
    return (value or "").strip()


@dataclass
class Patient:
    """Representa um paciente internado."""

    id: str
    nome: str
    sexo: str = "M"
    nasc: Optional[str] = None
    adm: Optional[str] = None
    enf: str = "adulto_m"
    leito: Optional[str] = None
    pront: Optional[str] = None
    reg: Optional[str] = None
    arquivado: bool = False

    def update(self, **changes: str) -> "Patient":
        for key, value in changes.items():
            if hasattr(self, key):
                setattr(self, key, value)
        return self

    @classmethod
    def from_dict(cls, payload: Dict[str, str]) -> "Patient":
        return cls(**payload)

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class MedicationItem:
    """Representa uma linha da prescrição."""

    name: str
    dose: str = ""
    via: str = ""
    freq: str = ""

    def sanitized(self) -> "MedicationItem":
        return MedicationItem(
            name=_sanitize_str(self.name),
            dose=_sanitize_str(self.dose),
            via=_sanitize_str(self.via),
            freq=_sanitize_str(self.freq),
        )

    @classmethod
    def many_from_dicts(cls, rows: Iterable[Dict[str, str]]) -> List["MedicationItem"]:
        return [cls(**row).sanitized() for row in rows if row.get("name")]


@dataclass
class Config:
    """Configurações institucionais."""

    cnpj: str = "18.929.463/0001-06"
    fones: str = "(33) 3534-1210 / 3534-1089"
    end: str = "Rua Amazonas, nº 79, Centro, Padre Paraíso - MG, CEP 39818-000"

    @classmethod
    def from_dict(cls, payload: Optional[Dict[str, str]]) -> "Config":
        payload = payload or {}
        return cls(**payload)

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


ENF_LABELS = {
    "adulto_m": "Adulto M",
    "adulto_f": "Adulto F",
    "pediatria": "Pediatria",
    "psiquiatrico": "Psiquiátrico",
    "pos_cirurgico": "Pós-cirúrgico",
    "puerpera": "Puérpera",
}


def enf_label(value: str) -> str:
    return ENF_LABELS.get(value, "")
