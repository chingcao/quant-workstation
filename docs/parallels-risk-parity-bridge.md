# Parallels Risk Parity Bridge

This bridge extracts normalized market history from the shared workbook:

`/Users/caoqingqing/Documents/parallels share/全天候自动化代码1119/自动化代码/Risk_Parity.xlsm`

## Source Structure

- sheet `参数`: code and display-name mapping
- sheet `历史数据`: time series data by asset column

## Output

The extractor writes:

`data/processed/parallels_risk_parity_history.parquet`

with columns:

- `source`
- `symbol`
- `display_name`
- `date`
- `value`

## Run

```bash
'/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.venv/bin/python' \
  '/Users/caoqingqing/Documents/公司路演材料/quant-workstation/src/data_sources/parallels_risk_parity_extract.py'
```
