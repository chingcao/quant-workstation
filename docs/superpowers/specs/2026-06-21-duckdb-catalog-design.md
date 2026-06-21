# DuckDB Catalog Design

## Goal

Build a persistent DuckDB database at `data/processed/quant_workspace.duckdb` so the
domestic macro workbook export, overseas macro workbook export, and Parallels Risk
Parity workbook export can be queried from one local analytics catalog.

## Scope

This first version keeps the surface area small:

- Ingest three existing parquet outputs into one DuckDB database file
- Create `macro_series` as a unified view for the two Wind macro datasets
- Create `risk_parity_history` as a view over the normalized Parallels dataset
- Create `all_series` as a thin union view for quick cross-source exploration

It does not add scheduling, incremental refresh, or strategy logic yet.

## Data Model

`macro_series` exposes:

- `region`
- `source`
- `sheet_name`
- `series_name`
- `date`
- `value`

`risk_parity_history` exposes:

- `asset_bucket`
- `source`
- `symbol`
- `display_name`
- `date`
- `value`

`all_series` exposes:

- `dataset`
- `source`
- `series_key`
- `series_label`
- `date`
- `value`

## Build Flow

One Python entrypoint will:

1. Validate the three parquet inputs exist
2. Create or replace raw DuckDB tables from those parquet files
3. Create or replace the three analytics views
4. Run a small smoke query and print the database path

## Verification

- Pytest should verify the database file is created
- Pytest should verify the expected views exist
- Pytest should verify `macro_series` contains both `domestic` and `overseas`
- Pytest should verify `risk_parity_history` exposes known symbols
