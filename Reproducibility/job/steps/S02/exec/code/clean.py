import pandas as pd
from engine.results import path, out, record

orders = pd.read_csv(path("S01:outputs/orders_clean.csv"), usecols=["order_id"])
log = pd.read_csv(path("S01:outputs/dq_log_orders.csv"))
rv = pd.read_csv(path("raw:olist_order_reviews_dataset.csv"))
rv["review_creation_date"] = pd.to_datetime(rv["review_creation_date"])
rv["review_answer_timestamp"] = pd.to_datetime(rv["review_answer_timestamp"])
rv["review_score"] = pd.to_numeric(rv["review_score"])

n_raw = len(rv)
n_dist = rv["order_id"].nunique()
n_dup = n_raw - n_dist
orders_multi = int((rv.groupby("order_id").size() > 1).sum())

shared = rv.groupby("review_id")["order_id"].nunique()
shared = shared[shared > 1]
n_shared_ids = int(len(shared))
n_shared_orders = int(rv[rv["review_id"].isin(shared.index)]["order_id"].nunique())

kept = (rv.sort_values(["order_id", "review_creation_date", "review_answer_timestamp", "review_id"])
        .groupby("order_id").tail(1))
res = orders.merge(kept[["order_id", "review_score"]], on="order_id", how="left")
res = res.sort_values("order_id")
n_with = int(res["review_score"].notna().sum())
n_without = int(res["review_score"].isna().sum())
res["review_score"] = res["review_score"].astype("Int64")
res.to_csv(out("order_reviews.csv"), index=False)

geo = pd.read_csv(path("raw:olist_geolocation_dataset.csv"))
inside = geo["geolocation_lat"].between(-34, 5.5) & geo["geolocation_lng"].between(-74, -34)
n_out = int((~inside).sum())
g = (geo[inside].groupby("geolocation_zip_code_prefix")[["geolocation_lat", "geolocation_lng"]]
     .mean().reset_index().sort_values("geolocation_zip_code_prefix"))
g.to_csv(out("geo_zip_clean.csv"), index=False)

record("n_review_rows_raw", n_raw, unit="rows", description="Rows in raw reviews file")
record("n_reviews_dropped_duplicate", n_dup, unit="rows", description="Review rows dropped keeping latest per order")
record("n_kept_orders_with_review", n_with, unit="orders", description="Kept orders with review score")
record("n_kept_orders_without_review", n_without, unit="orders", description="Kept orders without review")
record("n_geo_points_outside_brazil", n_out, unit="rows", description="Geolocation rows outside Brazil box")
record("n_geo_zip_prefixes", int(len(g)), unit="prefixes", description="Distinct zip prefixes after cleaning")

new = pd.DataFrame([
    ["Duplicate reviews (several reviews per order)",
     f"{n_dup} extra review rows across orders with more than one review",
     "Kept only the most recent review per order (creation date, then answer time, then review_id)",
     "One review score per order for the review analysis", orders_multi],
    ["Review_id shared by several orders",
     f"{n_shared_ids} review_ids appear on more than one order",
     "Kept as is, reviews are matched by order_id so each order keeps its own review",
     "Shared ids do not affect one score per order", n_shared_orders],
    ["Kept orders without any review", "No review row for the order",
     "Kept in the data with a blank review score", "Order still counts for delivery KPIs", n_without],
    ["Geolocation points outside Brazil",
     "Latitude outside -34 to 5.5 or longitude outside -74 to -34",
     "Dropped before averaging per zip code prefix",
     "Points outside the country are errors", n_out],
], columns=log.columns)
pd.concat([log, new], ignore_index=True).to_csv(out("dq_log_full.csv"), index=False)
