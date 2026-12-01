WITH l AS (
  SELECT lane, COUNT(*) AS n_orders,
    100.0*(COUNT(*)-SUM(is_late))/COUNT(*) AS on_time_rate_pct
  FROM read_csv_auto('{steps}/S01/exec/outputs/orders_clean.csv')
  WHERE n_sellers = 1 AND lane IS NOT NULL
  GROUP BY lane
  HAVING COUNT(*) >= 30
),
b AS (SELECT lane, 'best' AS "group", n_orders, on_time_rate_pct FROM l ORDER BY on_time_rate_pct DESC, n_orders DESC LIMIT 10),
w AS (SELECT lane, 'worst' AS "group", n_orders, on_time_rate_pct FROM l ORDER BY on_time_rate_pct ASC, n_orders DESC LIMIT 10)
SELECT * FROM (SELECT * FROM b UNION ALL SELECT * FROM w)
ORDER BY on_time_rate_pct DESC, n_orders DESC
