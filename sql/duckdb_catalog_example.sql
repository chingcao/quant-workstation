SELECT
  dataset,
  series_label,
  date,
  value
FROM all_series
ORDER BY date DESC
LIMIT 20;
