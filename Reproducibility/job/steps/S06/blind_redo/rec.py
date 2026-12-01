import pandas as pd
from engine.results import out, record
d = pd.read_csv(out("t6_review_bands.csv")).set_index("band")
a, b, c = d.loc["on time or early"], d.loc["1 to 3 days late"], d.loc["more than 3 days late"]
record("n_orders_scored", int(d.n_orders.sum()))
record("n_scored_on_time", int(a.n_orders))
record("n_scored_late_1_3", int(b.n_orders))
record("n_scored_late_over_3", int(c.n_orders))
record("mean_score_on_time", float(a.mean_review_score))
record("mean_score_late_1_3", float(b.mean_review_score))
record("mean_score_late_over_3", float(c.mean_review_score))
record("score_drop_1_3", float(a.mean_review_score - b.mean_review_score))
record("score_drop_over_3", float(a.mean_review_score - c.mean_review_score))
