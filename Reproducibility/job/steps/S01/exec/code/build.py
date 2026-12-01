import pandas as pd
import numpy as np
from engine.results import path, out, record

o = pd.read_csv(path("raw:olist_orders_dataset.csv"))
it = pd.read_csv(path("raw:olist_order_items_dataset.csv"))
cu = pd.read_csv(path("raw:olist_customers_dataset.csv"))
se = pd.read_csv(path("raw:olist_sellers_dataset.csv"))
pr = pd.read_csv(path("raw:olist_products_dataset.csv"))
tr = pd.read_csv(path("raw:product_category_name_translation.csv"))

dq = []
def log(check, found, action, reason, n):
    dq.append((check, found, action, reason, int(n)))

n_raw = len(o)
record("n_orders_raw", n_raw, unit="orders", description="rows in raw orders file")
log("Raw orders file", "All statuses", "Counted", "Starting population", n_raw)

# status
dl = o[o.order_status == "delivered"].copy()
n_del = len(dl)
record("n_orders_delivered", n_del, unit="orders", description="orders with status delivered")
log("Orders not delivered", "Status other than delivered (cancelled, shipped, etc.)", "Removed",
    "Only delivered orders can have a delivery delay", n_raw - n_del)

# stop checks
cols = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
        "order_delivered_customer_date", "order_estimated_delivery_date"]
miss = dl[cols].isna().any(axis=1)
print("missing share", miss.mean())
print("orders w/o customer", (~o.customer_id.isin(cu.customer_id)).sum())
print("items seller unmatched share", (~it.seller_id.isin(se.seller_id)).mean())
print("delivered w/o items", (~dl.order_id.isin(it.order_id)).sum())
print("dup customer ids", cu.customer_id.duplicated().sum(), "dup sellers", se.seller_id.duplicated().sum(),
      "dup products", pr.product_id.duplicated().sum(), "dup orders", o.order_id.duplicated().sum())

n_miss = int(miss.sum())
record("n_removed_missing_dates", n_miss, unit="orders", description="delivered orders with a missing date")
for c in cols:
    log("Delivered order missing " + c, "Date is empty", "Removed (counted once per order in the total below)",
        "Duration cannot be computed", dl[c].isna().sum())
log("Delivered orders with any missing date", "At least one of five dates empty", "Removed",
    "Duration cannot be computed", n_miss)
dl = dl[~miss].copy()
for c in cols:
    dl[c] = pd.to_datetime(dl[c])
dl["est_date"] = dl.order_estimated_delivery_date.dt.normalize()

bad_deliv = dl.order_delivered_customer_date < dl.order_purchase_timestamp
bad_est = dl.est_date < dl.order_purchase_timestamp.dt.normalize()
log("Delivery before purchase", "Delivered timestamp earlier than purchase", "Removed",
    "Impossible sequence", bad_deliv.sum())
log("Estimated delivery before purchase", "Estimated date earlier than purchase date", "Removed",
    "Impossible promise date", bad_est.sum())
bad = bad_deliv | bad_est
n_bad = int(bad.sum())
record("n_removed_impossible_dates", n_bad, unit="orders", description="delivered, complete, impossible dates")
log("Impossible dates (either rule)", "Union of the two rules above", "Removed", "Impossible sequence", n_bad)
dl = dl[~bad].copy()

# customer
dl = dl.merge(cu[["customer_id", "customer_state"]], on="customer_id", how="left")

# items
ii = it[it.order_id.isin(dl.order_id)].copy()
ii = ii.merge(se[["seller_id", "seller_state"]], on="seller_id", how="left")
ii = ii.merge(pr[["product_id", "product_category_name"]], on="product_id", how="left")
ii = ii.merge(tr, on="product_category_name", how="left")
nocat = ii.product_category_name.isna()
untr = (~nocat) & ii.product_category_name_english.isna()
ii["category"] = np.where(nocat, "unknown",
                          ii.product_category_name_english.fillna(ii.product_category_name))
g = ii.groupby("order_id")
agg = pd.DataFrame({
    "n_sellers": g.seller_id.nunique(),
    "seller_id": g.seller_id.first(),
    "seller_state": g.seller_state.first(),
    "n_categories": g.category.nunique(),
    "category": g.category.first(),
}).reset_index()
dl = dl.merge(agg, on="order_id", how="left")
single_s = dl.n_sellers == 1
dl.loc[~single_s, ["seller_id", "seller_state"]] = ""
dl["seller_id"] = dl.seller_id.fillna("")
dl["seller_state"] = dl.seller_state.fillna("")
dl.loc[dl.n_categories > 1, "category"] = ""
dl["lane"] = np.where((dl.seller_state != "") & single_s, dl.seller_state + "-" + dl.customer_state, "")

day = 86400.0
dl["delay_days"] = (dl.order_delivered_customer_date.dt.normalize() - dl.est_date).dt.days
dl["is_late"] = (dl.delay_days > 0).astype(int)
dl["lead_time_days"] = (dl.order_delivered_customer_date - dl.order_purchase_timestamp).dt.total_seconds() / day
dl["handling_days"] = (dl.order_delivered_carrier_date - dl.order_approved_at).dt.total_seconds() / day
dl["transit_days"] = (dl.order_delivered_customer_date - dl.order_delivered_carrier_date).dt.total_seconds() / day
dl["month"] = dl.order_purchase_timestamp.dt.strftime("%Y-%m")
dl["flag_negative_handling"] = (dl.handling_days < 0).astype(int)
dl["flag_negative_transit"] = (dl.transit_days < 0).astype(int)
q1, q3 = dl.lead_time_days.quantile([0.25, 0.75])
thr = q3 + 3 * (q3 - q1)
dl["flag_outlier"] = (dl.lead_time_days > thr).astype(int)
print("outlier threshold", thr)

n_kept = len(dl)
record("n_orders_kept", n_kept, unit="orders", description="rows of orders_clean")
n_ms = int((dl.n_sellers > 1).sum())
n_mc = int((dl.n_categories > 1).sum())
n_unk = int(((dl.n_categories == 1) & (dl.category == "unknown")).sum())
record("n_multi_seller_orders", n_ms, unit="orders", description="kept orders with >1 seller")
record("n_multi_category_orders", n_mc, unit="orders", description="kept orders with >1 category")
record("n_unknown_category_orders", n_unk, unit="orders", description="kept single-category unknown")
record("n_negative_handling", int(dl.flag_negative_handling.sum()), unit="orders", description="handling_days<0")
record("n_negative_transit", int(dl.flag_negative_transit.sum()), unit="orders", description="transit_days<0")
record("n_outlier_orders", int(dl.flag_outlier.sum()), unit="orders", description="lead time > Q3+3IQR")

log("Negative handling time", "Carrier handover before approval", "Kept and flagged (flag_negative_handling)",
    "Likely timestamp error, small count, does not change delay", dl.flag_negative_handling.sum())
log("Negative transit time", "Delivery before carrier handover", "Kept and flagged (flag_negative_transit)",
    "Likely timestamp error, does not change delay", dl.flag_negative_transit.sum())
log("Extreme lead-time outliers", "Lead time above Q3 + 3 x IQR", "Kept and flagged (flag_outlier)",
    "Real slow deliveries, not errors", dl.flag_outlier.sum())
log("Multi-seller orders", "Items from more than one seller", "Kept, seller and lane left blank",
    "Cannot assign one seller or lane", n_ms)
log("Multi-category orders", "Items in more than one category", "Kept, category left blank",
    "Left out of category breakdown only", n_mc)
ik = ii.drop_duplicates("order_id")
log("Items with no category name", "Product has no category in products file (items)", "Labelled unknown",
    "Keep order, category unknown", nocat.sum())
log("Single-category orders with unknown category", "Category unknown", "Labelled unknown",
    "Keep order", n_unk)
log("Untranslated categories", "Category name missing from translation file (items)", "Portuguese name kept",
    "No English name available", untr.sum())
log("Untranslated category names", "Distinct Portuguese names without translation: " +
    ", ".join(sorted(ii.loc[untr, "product_category_name"].unique())), "Portuguese name kept",
    "No English name available", ii.loc[untr, "order_id"].nunique())
unm = ~ii.seller_id.isin(se.seller_id)
log("Seller ids without a match", "Item seller_id not in sellers file", "Seller state blank, lane blank",
    "Cannot derive lane", ii.loc[unm, "order_id"].nunique())
log("Delivered orders without items", "No item rows", "None found", "Would block category and seller fields",
    (~dl.order_id.isin(it.order_id)).sum())
log("Orders without customer match", "customer_id not in customers", "None found", "State needed",
    dl.customer_state.isna().sum())

cols_out = ["order_id", "purchase_ts", "approved_ts", "carrier_ts", "delivered_ts", "estimated_date", "month",
            "customer_state", "n_sellers", "seller_id", "seller_state", "lane", "n_categories", "category",
            "delay_days", "is_late", "lead_time_days", "handling_days", "transit_days",
            "flag_negative_handling", "flag_negative_transit", "flag_outlier"]
dl = dl.rename(columns={"order_purchase_timestamp": "purchase_ts", "order_approved_at": "approved_ts",
                        "order_delivered_carrier_date": "carrier_ts", "order_delivered_customer_date": "delivered_ts"})
dl["estimated_date"] = dl.est_date.dt.strftime("%Y-%m-%d")
dl = dl.sort_values("order_id")[cols_out]
dl.to_csv(out("orders_clean.csv"), index=False)
pd.DataFrame(dq, columns=["check", "found", "action", "reason", "n_orders"]).to_csv(out("dq_log_orders.csv"), index=False)
print(n_raw, n_del, n_miss, n_bad, n_kept, n_ms, n_mc, n_unk)
