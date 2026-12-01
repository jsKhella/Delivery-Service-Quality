import pandas as pd
from engine.results import path, out, record

o = pd.read_csv(path("S01:outputs/orders_clean.csv"), usecols=["order_id", "delay_days"])
r = pd.read_csv(path("S02:outputs/order_reviews.csv"))
d = o.merge(r, on="order_id", how="inner").dropna(subset=["review_score"])
names = ["on time or early", "1 to 3 days late", "more than 3 days late"]
d["band"] = pd.cut(d["delay_days"], [-10**9, 0, 3, 10**9], labels=names)
g = d.groupby("band", observed=False)["review_score"].agg(["count", "mean"]).reset_index()
g.columns = ["band", "n_orders", "mean_review_score"]
g["band"] = g["band"].astype(str)
g["mean_review_score"] = g["mean_review_score"].round(4)
g.to_csv(out("t6_review_bands.csv"), index=False)

n = g["n_orders"].tolist()
m = d.groupby("band", observed=False)["review_score"].mean().tolist()
record("n_orders_scored", len(d), unit="orders", description="Kept orders with a review score")
record("n_scored_on_time", n[0], unit="orders", description="Scored, delay<=0")
record("n_scored_late_1_3", n[1], unit="orders", description="Scored, delay 1-3")
record("n_scored_late_over_3", n[2], unit="orders", description="Scored, delay>3")
record("mean_score_on_time", m[0], unit="points", description="Mean score on time")
record("mean_score_late_1_3", m[1], unit="points", description="Mean score 1-3 late")
record("mean_score_late_over_3", m[2], unit="points", description="Mean score >3 late")
record("score_drop_1_3", m[0] - m[1], unit="points", description="Drop vs on time, 1-3 late")
record("score_drop_over_3", m[0] - m[2], unit="points", description="Drop vs on time, >3 late")
print(g)
