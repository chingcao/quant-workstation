SELECT
  date,
  series,
  value
FROM read_parquet('/Users/caoqingqing/Documents/公司路演材料/quant-workstation/data/processed/sample_macro.parquet')
ORDER BY series, date;
