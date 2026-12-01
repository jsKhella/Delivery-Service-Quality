WITH late AS (
  SELECT lane, count(*) AS late_orders
  FROM read_csv_auto('{steps}/S01/exec/outputs/orders_clean.csv')
  WHERE n_sellers = 1 AND seller_id IS NOT NULL AND delay_days > 0 GROUP BY lane
)
SELECT row_number() OVER (ORDER BY late_orders DESC, lane) AS lane_rank, lane, late_orders,
  100.0 * sum(late_orders) OVER (ORDER BY late_orders DESC, lane ROWS UNBOUNDED PRECEDING) / sum(late_orders) OVER () AS cum_late_share_pct,
  80 AS cutoff_pct
FROM late ORDER BY lane_rank
