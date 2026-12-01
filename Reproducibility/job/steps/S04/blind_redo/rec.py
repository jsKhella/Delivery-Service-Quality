import pandas as pd
from engine.results import path, out, record

o = pd.read_csv(path("S01:outputs/orders_clean.csv"))
s = o[(o.n_sellers == 1) & o.lane.notna()]
t2 = pd.read_csv(out("t2_lanes.csv"))
t3 = pd.read_csv(out("t3_categories.csv"))
t4 = pd.read_csv(out("t4_sellers.csv"))
l30 = t2[t2.n_orders >= 30]
c30 = t3[t3.n_orders >= 30]
record("n_lanes", int(len(t2)))
record("n_lanes_30plus", int(len(l30)))
record("best_lane_on_time_pct", float(l30.on_time_rate_pct.max()))
record("worst_lane_on_time_pct", float(l30.on_time_rate_pct.min()))
record("n_categories", int(len(t3)))
record("best_category_on_time_pct", float(c30.on_time_rate_pct.max()))
record("worst_category_on_time_pct", float(c30.on_time_rate_pct.min()))
cnt = s[s.seller_id.notna()].groupby("seller_id").size()
record("n_sellers_with_orders", int(len(cnt)))
record("n_sellers_ranked", int(len(t4)))
record("n_sellers_below_30", int((cnt < 30).sum()))
record("best_seller_on_time_pct", float(t4.on_time_rate_pct.max()))
record("worst_seller_on_time_pct", float(t4.on_time_rate_pct.min()))
record("median_seller_on_time_pct", float(t4.on_time_rate_pct.median()))
