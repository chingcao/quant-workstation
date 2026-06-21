# Phase One Verification

## Verified

- project-local virtual environment `.venv` is created and populated
- core research stack imports successfully
- local Jupyter kernel `Python (quant-workstation)` is available through the project runtime prefix
- JupyterLab can start successfully outside the sandbox on port `8888`
- raw sample macro data converts to Parquet successfully
- DuckDB reads processed Parquet successfully
- `outputs/sample_macro_plot.png` is generated successfully
- `flows/sample_macro_flow.py` runs successfully when localhost bypasses proxy settings
- bridge sample CSV ingests into processed Parquet successfully
- the shared workbook `Risk_Parity.xlsm` extracts into `data/processed/parallels_risk_parity_history.parquet`
- pytest passes for both the macro pipeline and the bridge ingestion path
- Ruff checks pass for the tracked project files
- Black check passes for the tracked Python files

## Deferred

- Homebrew installation is deferred because administrator privileges are unavailable on this machine
- host-level `wget`, `duckdb` CLI, and `psql` are not installed
- PostgreSQL service setup is deferred until a system-level installation path is available
- real Parallels shared-folder export wiring is not yet connected; the current bridge uses a local schema sample
