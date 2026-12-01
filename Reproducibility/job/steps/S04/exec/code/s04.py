import pandas as pd
from engine.results import path, out, record

df = pd.read_csv(path("S01:outputs/orders_clean.csv"), keep_default_na=False, na_values=[""])


def kpi(g, key):
    r = g.groupby(key).agg(
        n_orders=("order_id", "count"),
        n_late=("is_late", "sum"),
        mean_lead_time_days=("lead_time_days", "mean"),
        p90_lead_time_days=("lead_time_days", lambda s: s.quantile(0.9)),
    ).reset_index()
    r["on_time_rate_pct"] = (100 * (1 - r.n_late / r.n_orders)).round(2)
    r["late_share_pct"] = (100 * r.n_late / r.n_orders).round(2)
    r["mean_lead_time_days"] = r.mean_lead_time_days.round(2)
    r["p90_lead_time_days"] = r.p90_lead_time_days.round(2)
    return r[[key, "n_orders", "n_late", "on_time_rate_pct", "late_share_pct",
              "mean_lead_time_days", "p90_lead_time_days"]]


def srt(r, key):
    return r.sort_values(["on_time_rate_pct", "n_orders", key], ascending=[False, False, True]).reset_index(drop=True)


ss = df[(df.n_sellers == 1) & df.seller_id.notna()]

lanes = srt(kpi(ss, "lane"), "lane")
lanes.to_csv(out("t2_lanes.csv"), index=False)
l30 = lanes[lanes.n_orders >= 30].reset_index(drop=True)
best = l30.head(10).assign(group="best")
worst = l30.tail(10).assign(group="worst")
c2 = pd.concat([best, worst])[["lane", "group", "n_orders", "on_time_rate_pct"]]
c2.to_csv(out("c2_lanes_best_worst.csv"), index=False)

sc = df[(df.n_categories == 1) & df.category.notna()]
cats = srt(kpi(sc, "category"), "category")
cats.to_csv(out("t3_categories.csv"), index=False)
c30 = cats[cats.n_orders >= 30]
c30.to_csv(out("c3_categories.csv"), index=False)

sel = kpi(ss, "seller_id")
st = ss.groupby("seller_id").seller_state.first().rename("seller_state").reset_index()
sel = sel.merge(st, on="seller_id")
sell30 = srt(sel[sel.n_orders >= 30], "seller_id")
sell30 = sell30[["seller_id", "seller_state", "n_orders", "n_late", "on_time_rate_pct",
                 "late_share_pct", "mean_lead_time_days", "p90_lead_time_days"]]
sell30.to_csv(out("t4_sellers.csv"), index=False)

# on-time rates for records: unrounded
def rate(g, key, mn=30):
    r = g.groupby(key).is_late.agg(["count", "mean"])
    r = r[r["count"] >= mn]
    return 100 * (1 - r["mean"])

lr, cr, sr = rate(ss, "lane"), rate(sc, "category"), rate(ss, "seller_id")
u = "count"
record("n_lanes", int(ss.lane.nunique()), unit=u, description="Distinct lanes, single-seller orders")
record("n_lanes_30plus", int(len(lr)), unit=u, description="Lanes with 30+ orders")
record("best_lane_on_time_pct", float(lr.max()), unit="%", description="Best lane on-time rate")
record("worst_lane_on_time_pct", float(lr.min()), unit="%", description="Worst lane on-time rate")
record("n_categories", int(sc.category.nunique()), unit=u, description="Distinct categories incl unknown")
record("best_category_on_time_pct", float(cr.max()), unit="%", description="Best category on-time rate")
record("worst_category_on_time_pct", float(cr.min()), unit="%", description="Worst category on-time rate")
cnt = ss.groupby("seller_id").size()
record("n_sellers_with_orders", int(len(cnt)), unit=u, description="Distinct sellers")
record("n_sellers_ranked", int((cnt >= 30).sum()), unit=u, description="Sellers with 30+ orders")
record("n_sellers_below_30", int((cnt < 30).sum()), unit=u, description="Sellers with under 30 orders")
record("best_seller_on_time_pct", float(sr.max()), unit="%", description="Best seller on-time rate")
record("worst_seller_on_time_pct", float(sr.min()), unit="%", description="Worst seller on-time rate")
record("median_seller_on_time_pct", float(sr.median()), unit="%", description="Median seller on-time rate")
