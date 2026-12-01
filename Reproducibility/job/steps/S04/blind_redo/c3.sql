SELECT category,
  COUNT(*) AS n_orders,
  SUM(is_late) AS n_late,
  100.0*(COUNT(*)-SUM(is_late))/COUNT(*) AS on_time_rate_pct,
  100.0*SUM(is_late)/COUNT(*) AS late_share_pct,
  AVG(lead_time_days) AS mean_lead_time_days,
  quantile_cont(lead_time_days, 0.9) AS p90_lead_time_days
FROM read_csv_auto('{steps}/S01/exec/outputs/orders_clean.csv')
WHERE n_categories = 1 AND category IS NOT NULL
GROUP BY category
HAVING COUNT(*) >= 30
ORDER BY on_time_rate_pct DESC, n_orders DESC
