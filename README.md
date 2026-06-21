# Quant Workstation

This workspace contains the local research, data, workflow, and bridge components for the quant and macro workstation.

## Structure

- `data/`: raw, interim, processed, and imported datasets
- `notebooks/`: exploratory notebooks
- `src/`: reusable Python modules
- `flows/`: Prefect workflows
- `sql/`: query definitions
- `outputs/`: charts, tables, and generated artifacts
- `logs/`: local logs

## Host Prerequisites

The macOS host must provide:

- Homebrew
- git
- jq
- wget
- duckdb
- PostgreSQL

## Current Runtime Strategy

This machine does not currently permit administrator-level installation for Homebrew.
For now, the project uses:

- a project-local virtual environment at `.venv`
- the bundled Codex Python 3.12 runtime as the bootstrap interpreter
- project-local runtime directories under `.runtime/` for Jupyter, IPython, Matplotlib, and Prefect
