"""Ferramentas para gerenciamento de documentos hospitalares.

Este pacote converte a lógica do aplicativo web original em utilitários
Python reutilizáveis. Consulte :mod:`hospital_docs.app` para a interface
em linha de comando.
"""

from .models import Patient, MedicationItem
from .storage import HospitalDataStore
from .render import (
    calc_idade,
    format_data_br,
    diff_dias_internacao,
    enf_label,
    seed_default_prescription,
    build_prescription_pages,
    build_evolution_document,
)

__all__ = [
    "Patient",
    "MedicationItem",
    "HospitalDataStore",
    "calc_idade",
    "format_data_br",
    "diff_dias_internacao",
    "enf_label",
    "seed_default_prescription",
    "build_prescription_pages",
    "build_evolution_document",
]
