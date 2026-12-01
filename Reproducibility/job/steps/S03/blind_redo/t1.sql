WITH o AS (SELECT * FROM read_csv_auto('{steps}/S01/exec/outputs/orders_clean.csv'))
SELECT 'n_orders' AS kpi, CAST(COUNT(*) AS DOUBLE) AS value, 'orders' AS unit FROM o
UNION ALL SELECT 'n_late_orders', COUNT(CASE WHEN delay_days>0 THEN 1 END), 'orders' FROM o
UNION ALL SELECT 'on_time_rate_pct', 100.0*COUNT(CASE WHEN delay_days<=0 THEN 1 END)/COUNT(*), '%' FROM o
UNION ALL SELECT 'late_share_pct', 100.0*COUNT(CASE WHEN delay_days>0 THEN 1 END)/COUNT(*), '%' FROM o
UNION ALL SELECT 'mean_lead_time_days', AVG(lead_time_days), 'days' FROM o
UNION ALL SELECT 'p90_lead_time_days', quantile_cont(lead_time_days,0.9), 'days' FROM o
UNION ALL SELECT 'mean_delay_late_days', AVG(CASE WHEN delay_days>0 THEN delay_days END), 'days' FROM o
