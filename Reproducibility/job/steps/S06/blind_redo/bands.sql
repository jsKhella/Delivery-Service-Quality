WITH r AS (
  SELECT order_id, review_score,
    ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_creation_date DESC, review_answer_timestamp DESC, review_id DESC) AS rn
  FROM read_csv_auto('{raw}/olist_order_reviews_dataset.csv')
),
j AS (
  SELECT o.delay_days, r.review_score
  FROM read_csv_auto('{steps}/S01/exec/outputs/orders_clean.csv') o
  JOIN r ON r.order_id = o.order_id AND r.rn = 1
),
b AS (
  SELECT CASE WHEN delay_days <= 0 THEN 'on time or early'
              WHEN delay_days <= 3 THEN '1 to 3 days late'
              ELSE 'more than 3 days late' END AS band, review_score
  FROM j
)
SELECT band, COUNT(*) AS n_orders, AVG(review_score) AS mean_review_score
FROM b GROUP BY band
ORDER BY CASE band WHEN 'on time or early' THEN 1 WHEN '1 to 3 days late' THEN 2 ELSE 3 END
