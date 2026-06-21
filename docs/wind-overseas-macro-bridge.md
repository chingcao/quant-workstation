# Wind Overseas Macro Bridge

This bridge extracts normalized data from:

`/Users/caoqingqing/Documents/parallels share/宏观 - 海外市场.xlsx`

## Source Structure

- each worksheet contains one thematic overseas macro panel
- row 1 contains the `Wind` marker
- row 2 contains column headers with `日期` plus Wind series names
- later rows contain time series values

## Output

The extractor writes:

`data/processed/wind_overseas_macro.parquet`

with columns:

- `source`
- `sheet_name`
- `series_name`
- `date`
- `value`

## Run

```bash
'/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.venv/bin/python' \
  '/Users/caoqingqing/Documents/公司路演材料/quant-workstation/src/data_sources/wind_overseas_macro_extract.py'
```
