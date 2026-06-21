# DuckDB Catalog

This project now exposes a persistent local DuckDB catalog at
`data/processed/quant_workspace.duckdb`.

## Rebuild

Run:

```bash
./.venv/bin/python src/analytics/duckdb_catalog.py
```

## Views

- `macro_series`: unified domestic and overseas Wind macro series
- `risk_parity_history`: normalized Risk Parity market history
- `all_series`: one thin exploration view across both domains

## Example Query

```sql
SELECT dataset, series_label, date, value
FROM all_series
ORDER BY date DESC
LIMIT 20;
```
