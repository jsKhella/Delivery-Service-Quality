import pandas as pd
from engine.results import path, out, record

d = pd.read_csv(path("S01:outputs/orders_clean.csv"))
d = d[(d.n_sellers == 1) & d.seller_id.notna()].copy()
d["neg"] = (d.flag_negative_handling == 1) | (d.flag_negative_transit == 1)
ok = d[~d.neg]
med = ok.groupby("lane").agg(mh=("handling_days", "median"), mt=("transit_days", "median"))
late = d[d.delay_days > 0].copy()
record("n_late_single_seller", len(late), unit="orders", description="late single-seller orders")
lt = late[~late.neg].join(med, on="lane")
record("n_late_excluded_negative", int(late.neg.sum()), unit="orders", description="late orders with negative duration")
lt["seller_excess_days"] = lt.handling_days - lt.mh
lt["carrier_excess_days"] = lt.transit_days - lt.mt
lt["main_cause"] = "tie"
lt.loc[lt.seller_excess_days > lt.carrier_excess_days, "main_cause"] = "seller"
lt.loc[lt.seller_excess_days < lt.carrier_excess_days, "main_cause"] = "carrier"
rc = lt[["order_id", "lane", "seller_id", "seller_excess_days", "carrier_excess_days", "main_cause"]].sort_values("order_id")
rc.to_csv(out("root_cause_orders.csv"), index=False)
n = len(rc)
record("n_late_root_cause", n, unit="orders", description="late orders with a main cause")
vc = rc.main_cause.value_counts()
cs = pd.DataFrame({"cause": ["seller", "carrier", "tie"]})
cs["n_late_orders"] = cs.cause.map(vc).fillna(0).astype(int)
cs["share_pct"] = cs.n_late_orders / n * 100
cs.to_csv(out("c4_cause_share.csv"), index=False)
record("seller_cause_share_pct", float(cs.share_pct[0]), unit="%", description="seller main cause share")
record("carrier_cause_share_pct", float(cs.share_pct[1]), unit="%", description="carrier main cause share")
record("n_tie_cause", int(cs.n_late_orders[2]), unit="orders", description="ties")

def pareto(key, name):
    g = late.groupby(key).size().reset_index(name="late_orders")
    g = g.sort_values(["late_orders", key], ascending=[False, True]).reset_index(drop=True)
    g["rank"] = g.index + 1
    g["cum_late_share_pct"] = g.late_orders.cumsum() / g.late_orders.sum() * 100
    k = int((g.cum_late_share_pct < 80 - 1e-9).sum() + 1)
    return g, k

gs, ks = pareto("seller_id", "seller")
gl, kl = pareto("lane", "lane")
record("n_sellers_with_late", len(gs), unit="sellers", description="sellers with late")
record("n_sellers_pareto80", ks, unit="sellers", description="sellers in 80% group")
record("share_sellers_pareto80_pct", ks / len(gs) * 100, unit="%", description="share of sellers in 80% group")
record("n_lanes_with_late", len(gl), unit="lanes", description="lanes with late")
record("n_lanes_pareto80", kl, unit="lanes", description="lanes in 80% group")
record("share_lanes_pareto80_pct", kl / len(gl) * 100, unit="%", description="share of lanes in 80% group")
record("top_lane_late_share_pct", gl.late_orders.iloc[0] / len(late) * 100, unit="%", description="top lane late share")

blk = gs[(gs["rank"] % 10 == 0) | (gs["rank"] == len(gs))][["rank", "cum_late_share_pct"]].rename(columns={"rank": "seller_rank"})
blk["cutoff_pct"] = 80
blk.to_csv(out("c5_pareto_sellers.csv"), index=False)
c6 = gl.rename(columns={"rank": "lane_rank"})[["lane_rank", "lane", "late_orders", "cum_late_share_pct"]]
c6["cutoff_pct"] = 80
c6.to_csv(out("c6_pareto_lanes.csv"), index=False)

def stats(key):
    return d.groupby(key).agg(n_orders=("order_id", "size"), on_time_rate_pct=("is_late", lambda s: (1 - s.mean()) * 100))

rows = []
for typ, g, k, key in [("seller", gs, ks, "seller_id"), ("lane", gl, kl, "lane")]:
    t = g.head(k).join(stats(key), on=key).rename(columns={key: "member"})
    t.insert(0, "group_type", typ)
    rows.append(t[["group_type", "member", "rank", "late_orders", "cum_late_share_pct", "n_orders", "on_time_rate_pct"]])
pd.concat(rows).to_csv(out("t5_pareto_groups.csv"), index=False)
