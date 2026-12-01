SELECT main_cause AS cause, count(*) AS n_late_orders,
  100.0 * count(*) / sum(count(*)) OVER () AS share_pct
FROM read_csv_auto('{steps}/S05/replica/outputs/root_cause_orders.csv')
GROUP BY main_cause ORDER BY n_late_orders DESC
