WITH base AS (
  SELECT * FROM read_csv_auto('{steps}/S01/exec/outputs/orders_clean.csv')
  WHERE n_sellers = 1 AND seller_id IS NOT NULL
),
ok AS (
  SELECT * FROM base WHERE flag_negative_handling = 0 AND flag_negative_transit = 0
),
med AS (
  SELECT lane, median(handling_days) AS mh, median(transit_days) AS mt FROM ok GROUP BY lane
)
SELECT o.order_id, o.lane, o.seller_id,
  o.handling_days - m.mh AS seller_excess_days,
  o.transit_days - m.mt AS carrier_excess_days,
  CASE WHEN o.handling_days - m.mh > o.transit_days - m.mt THEN 'seller'
       WHEN o.handling_days - m.mh < o.transit_days - m.mt THEN 'carrier'
       ELSE 'tie' END AS main_cause
FROM ok o JOIN med m USING (lane)
WHERE o.delay_days > 0
ORDER BY o.order_id
