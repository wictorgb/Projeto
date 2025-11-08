# Projeto

Ferramentas em Python para gerenciamento de documentos hospitalares. O
código converte a lógica do aplicativo web original (HTML + JavaScript)
em um conjunto de utilitários reutilizáveis e uma interface em linha de
comando.

## Estrutura

- `hospital_docs/models.py` — dataclasses que representam pacientes,
  configurações e linhas de prescrição.
- `hospital_docs/render.py` — funções para preparar os dados que eram
  exibidos nas páginas de prescrição e evolução clínica.
- `hospital_docs/storage.py` — persistência simples em arquivo JSON,
  incluindo exportação/importação de backups.
- `hospital_docs/app.py` — CLI para cadastrar pacientes, gerar
  prescrições/evoluções e manipular backups.

## Instalação e uso rápido

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .  # opcional se quiser reutilizar como pacote
```

Cadastrar um paciente:

```bash
python -m hospital_docs.app add-patient "Maria da Silva" F adulto_f "201" \
  --nascimento 1985-03-10 --admissao 2024-05-01 --prontuario 12345
```

Listar pacientes ativos:

```bash
python -m hospital_docs.app list-patients
```

Gerar prescrição padrão (imprime JSON estruturado):

```bash
python -m hospital_docs.app prescription <ID_DO_PACIENTE>
```

Gerar documento de evolução clínica:

```bash
python -m hospital_docs.app evolution <ID_DO_PACIENTE> --relato "Internação..."
```

Exportar e importar backup:

```bash
python -m hospital_docs.app export-backup backup.json
python -m hospital_docs.app import-backup backup.json
```
