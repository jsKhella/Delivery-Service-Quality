WITH s AS (SELECT * FROM read_csv_auto('{steps}/S05/replica/outputs/sellers_ranked.csv')),
n AS (SELECT max(seller_rank) AS m FROM s)
SELECT seller_rank, cum_late_share_pct, 80 AS cutoff_pct
FROM s, n WHERE seller_rank % 10 = 0 OR seller_rank = n.m
ORDER BY seller_rank
