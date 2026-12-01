import duckdb, csv
from engine.results import path, out, record

con = duckdb.connect()
R = lambda f: "read_csv_auto('%s', all_varchar=true)" % str(path("raw:" + f)).replace("\\", "/")
oc = "read_csv_auto('%s')" % str(out("orders_clean.csv")).replace("\\", "/")
orders = R("olist_orders_dataset.csv")
q = lambda s: con.execute(s).fetchone()[0]

n_raw = q(f"select count(*) from {orders}")
n_del = q(f"select count(*) from {orders} where order_status='delivered'")
n_miss = q(f"""select count(*) from {orders} where order_status='delivered' and (order_purchase_timestamp is null or order_approved_at is null
  or order_delivered_carrier_date is null or order_delivered_customer_date is null or order_estimated_delivery_date is null)""")
comp = f"""from {orders} where order_status='delivered' and order_purchase_timestamp is not null and order_approved_at is not null
  and order_delivered_carrier_date is not null and order_delivered_customer_date is not null and order_estimated_delivery_date is not null"""
n_dbp = q(f"select count(*) {comp} and cast(order_delivered_customer_date as timestamp) < cast(order_purchase_timestamp as timestamp)")
n_ebp = q(f"select count(*) {comp} and cast(order_estimated_delivery_date as date) < cast(order_purchase_timestamp as date)")
n_imp = q(f"""select count(*) {comp} and (cast(order_delivered_customer_date as timestamp) < cast(order_purchase_timestamp as timestamp)
  or cast(order_estimated_delivery_date as date) < cast(order_purchase_timestamp as date))""")
n_kept = q(f"select count(*) from {oc}")
n_ms = q(f"select count(*) from {oc} where n_sellers>1")
n_mc = q(f"select count(*) from {oc} where n_categories>1")
n_unk = q(f"select count(*) from {oc} where n_categories=1 and category='unknown'")
n_nh = q(f"select count(*) from {oc} where handling_days<0")
n_nt = q(f"select count(*) from {oc} where transit_days<0")
n_out = q(f"select count(*) from {oc} where flag_outlier=1")

items = R("olist_order_items_dataset.csv")
sellers = R("olist_sellers_dataset.csv")
prods = R("olist_products_dataset.csv")
trans = R("product_category_name_translation.csv")
n_nocust = q(f"select count(*) from {orders} o left join {R('olist_customers_dataset.csv')} c using(customer_id) where c.customer_id is null")
n_noitems = q(f"select count(*) from {orders} o where order_status='delivered' and not exists (select 1 from {items} i where i.order_id=o.order_id)")
n_nosel = q(f"select count(distinct order_id) from {items} i where seller_id not in (select seller_id from {sellers})")
n_nosel_items = q(f"select count(*) from {items} i where seller_id not in (select seller_id from {sellers})")
n_nocat = q(f"""select count(*) from {oc} k where n_categories=1 and category='unknown'""")
n_untr = q(f"""select count(distinct i.order_id) from {items} i join {prods} p using(product_id)
  left join {trans} t on t.product_category_name=p.product_category_name
  where p.product_category_name is not null and t.product_category_name is null
  and i.order_id in (select order_id from {oc})""")
n_dup = q(f"select count(*) - count(distinct order_id) from {oc}")

rows = [
 ("raw orders", f"{n_raw} orders", "start", "all statuses", n_raw),
 ("status not delivered", f"{n_raw-n_del} orders", "removed", "only delivered orders analysed", n_raw-n_del),
 ("missing date fields (delivered)", f"{n_miss} orders", "removed", "cannot compute durations", n_miss),
 ("delivery before purchase", f"{n_dbp} orders", "removed", "impossible timestamp order", n_dbp),
 ("estimated delivery before purchase", f"{n_ebp} orders", "removed", "impossible estimate", n_ebp),
 ("impossible dates (either rule, union)", f"{n_imp} orders", "removed", "union of the two impossible-date rules", n_imp),
 ("kept orders", f"{n_kept} orders", "kept", "delivered, complete, plausible dates", n_kept),
 ("negative handling time", f"{n_nh} orders", "kept and flagged", "carrier timestamp before approval, likely data entry", n_nh),
 ("negative transit time", f"{n_nt} orders", "kept and flagged", "delivered before carrier timestamp", n_nt),
 ("extreme lead-time outliers", f"{n_out} orders above Q3+3*IQR", "kept and flagged", "real but extreme, flagged not removed", n_out),
 ("multi-seller orders", f"{n_ms} orders", "kept, seller/lane left blank", "excluded from seller and lane analysis only", n_ms),
 ("multi-category orders", f"{n_mc} orders", "kept, category left blank", "excluded from category breakdown only", n_mc),
 ("missing product category (single-category orders)", f"{n_unk} orders", "labelled unknown", "product has no category name", n_unk),
 ("untranslated category (all kept orders with one)", f"{n_untr} orders", "Portuguese name used", "no entry in translation file", n_untr),
 ("seller ids without match in sellers file", f"{n_nosel_items} items in {n_nosel} orders", "none needed", "all seller ids matched" if n_nosel==0 else "left blank state", n_nosel),
 ("orders without customer match", f"{n_nocust} orders", "none needed", "all matched" if n_nocust==0 else "check", n_nocust),
 ("delivered orders without items", f"{n_noitems} orders", "none needed", "all have items" if n_noitems==0 else "check", n_noitems),
 ("duplicate order_id in clean table", f"{n_dup} rows", "none needed", "one row per order", n_dup),
]
with open(out("dq_log_orders.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["check","found","action","reason","n_orders"]); w.writerows(rows)

for k, v in dict(n_orders_raw=n_raw, n_orders_delivered=n_del, n_removed_missing_dates=n_miss,
    n_removed_impossible_dates=n_imp, n_orders_kept=n_kept, n_multi_seller_orders=n_ms,
    n_multi_category_orders=n_mc, n_unknown_category_orders=n_unk, n_negative_handling=n_nh,
    n_negative_transit=n_nt, n_outlier_orders=n_out).items():
    record(k, v)
print(rows, n_del, n_miss, n_nocust, n_noitems, n_nosel_items)
