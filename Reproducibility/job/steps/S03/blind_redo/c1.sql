SELECT month,
  COUNT(*) AS n_orders,
  100.0*COUNT(CASE WHEN delay_days<=0 THEN 1 END)/COUNT(*) AS on_time_rate_pct,
  100.0*COUNT(CASE WHEN delay_days>0 THEN 1 END)/COUNT(*) AS late_share_pct,
  AVG(lead_time_days) AS mean_lead_time_days,
  quantile_cont(lead_time_days, 0.9) AS p90_lead_time_days
FROM read_csv_auto('{steps}/S01/exec/outputs/orders_clean.csv')
GROUP BY month ORDER BY month
