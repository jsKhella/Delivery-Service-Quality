WITH o AS (
  SELECT * FROM read_csv_auto('{steps}/S01/exec/outputs/orders_clean.csv')
  WHERE n_sellers = 1 AND seller_id IS NOT NULL
),
late AS (
  SELECT seller_id, count(*) AS late_orders FROM o WHERE delay_days > 0 GROUP BY seller_id
)
SELECT row_number() OVER (ORDER BY late_orders DESC, seller_id) AS seller_rank, seller_id, late_orders,
  100.0 * sum(late_orders) OVER (ORDER BY late_orders DESC, seller_id ROWS UNBOUNDED PRECEDING) / sum(late_orders) OVER () AS cum_late_share_pct,
  (SELECT count(*) FROM o WHERE o.seller_id = late.seller_id) AS n_orders,
  100.0 * (SELECT count(*) FROM o WHERE o.seller_id = late.seller_id AND delay_days <= 0) / (SELECT count(*) FROM o WHERE o.seller_id = late.seller_id) AS on_time_rate_pct
FROM late ORDER BY seller_rank
