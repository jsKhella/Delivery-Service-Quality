WITH o AS (
  SELECT order_id, customer_id,
    CAST(order_purchase_timestamp AS TIMESTAMP) AS purchase_ts,
    CAST(order_approved_at AS TIMESTAMP) AS approved_ts,
    CAST(order_delivered_carrier_date AS TIMESTAMP) AS carrier_ts,
    CAST(order_delivered_customer_date AS TIMESTAMP) AS delivered_ts,
    CAST(order_estimated_delivery_date AS TIMESTAMP) AS estimated_ts
  FROM read_csv_auto('{raw}/olist_orders_dataset.csv', all_varchar=true)
  WHERE order_status = 'delivered'
    AND order_purchase_timestamp IS NOT NULL AND order_approved_at IS NOT NULL
    AND order_delivered_carrier_date IS NOT NULL AND order_delivered_customer_date IS NOT NULL
    AND order_estimated_delivery_date IS NOT NULL
),
k AS (
  SELECT * FROM o
  WHERE delivered_ts >= purchase_ts AND CAST(estimated_ts AS DATE) >= CAST(purchase_ts AS DATE)
),
it AS (
  SELECT i.order_id, i.seller_id, s.seller_state,
    CASE WHEN p.product_category_name IS NULL THEN 'unknown'
         ELSE coalesce(t.product_category_name_english, p.product_category_name) END AS cat
  FROM read_csv_auto('{raw}/olist_order_items_dataset.csv', all_varchar=true) i
  LEFT JOIN read_csv_auto('{raw}/olist_sellers_dataset.csv', all_varchar=true) s ON s.seller_id = i.seller_id
  LEFT JOIN read_csv_auto('{raw}/olist_products_dataset.csv', all_varchar=true) p ON p.product_id = i.product_id
  LEFT JOIN read_csv_auto('{raw}/product_category_name_translation.csv', all_varchar=true) t ON t.product_category_name = p.product_category_name
),
ag AS (
  SELECT order_id,
    count(DISTINCT seller_id) AS n_sellers, min(seller_id) AS seller_id, min(seller_state) AS seller_state,
    count(DISTINCT cat) AS n_categories, min(cat) AS category
  FROM it GROUP BY order_id
),
c AS (
  SELECT customer_id, customer_state FROM read_csv_auto('{raw}/olist_customers_dataset.csv', all_varchar=true)
),
b AS (
  SELECT k.order_id, k.purchase_ts, k.approved_ts, k.carrier_ts, k.delivered_ts,
    CAST(k.estimated_ts AS DATE) AS estimated_date,
    strftime(k.purchase_ts, '%Y-%m') AS month,
    c.customer_state,
    ag.n_sellers,
    CASE WHEN ag.n_sellers = 1 THEN ag.seller_id ELSE '' END AS seller_id,
    CASE WHEN ag.n_sellers = 1 THEN ag.seller_state ELSE '' END AS seller_state,
    CASE WHEN ag.n_sellers = 1 AND ag.seller_state IS NOT NULL THEN ag.seller_state || '-' || c.customer_state ELSE '' END AS lane,
    ag.n_categories,
    CASE WHEN ag.n_categories = 1 THEN ag.category ELSE '' END AS category,
    date_diff('day', CAST(k.estimated_ts AS DATE), CAST(k.delivered_ts AS DATE)) AS delay_days,
    epoch(k.delivered_ts - k.purchase_ts) / 86400.0 AS lead_time_days,
    epoch(k.carrier_ts - k.approved_ts) / 86400.0 AS handling_days,
    epoch(k.delivered_ts - k.carrier_ts) / 86400.0 AS transit_days
  FROM k LEFT JOIN c ON c.customer_id = k.customer_id
  LEFT JOIN ag ON ag.order_id = k.order_id
),
q AS (
  SELECT quantile_cont(lead_time_days, 0.25) AS q1, quantile_cont(lead_time_days, 0.75) AS q3 FROM b
)
SELECT b.order_id, purchase_ts, approved_ts, carrier_ts, delivered_ts, estimated_date, month, customer_state,
  n_sellers, seller_id, seller_state, lane, n_categories, category,
  delay_days, CASE WHEN delay_days > 0 THEN 1 ELSE 0 END AS is_late,
  lead_time_days, handling_days, transit_days,
  CASE WHEN handling_days < 0 THEN 1 ELSE 0 END AS flag_negative_handling,
  CASE WHEN transit_days < 0 THEN 1 ELSE 0 END AS flag_negative_transit,
  CASE WHEN lead_time_days > q.q3 + 3 * (q.q3 - q.q1) THEN 1 ELSE 0 END AS flag_outlier
FROM b CROSS JOIN q
ORDER BY b.order_id
