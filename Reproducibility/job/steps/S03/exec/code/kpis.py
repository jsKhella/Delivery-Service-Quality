import pandas as pd
from engine.results import path, out, record

df = pd.read_csv(path("S01:outputs/orders_clean.csv"))
n = len(df)
late = df["delay_days"] > 0
n_late = int(late.sum())
ontime_pct = float((~late).mean() * 100)
late_pct = float(late.mean() * 100)
if abs(ontime_pct + late_pct - 100) > 1e-9:
    raise SystemExit("on-time + late != 100")
if df["month"].min() < "2016-09" or df["month"].max() > "2018-10":
    raise SystemExit("months outside range")

mean_lt = float(df["lead_time_days"].mean())
p90 = float(df["lead_time_days"].quantile(0.9))
mdl = float(df.loc[late, "delay_days"].mean())

g = df.groupby("month")
m = pd.DataFrame({
    "n_orders": g.size(),
    "on_time_rate_pct": g["delay_days"].apply(lambda s: (s <= 0).mean() * 100),
    "late_share_pct": g["delay_days"].apply(lambda s: (s > 0).mean() * 100),
    "mean_lead_time_days": g["lead_time_days"].mean(),
    "p90_lead_time_days": g["lead_time_days"].quantile(0.9),
}).reset_index().sort_values("month")
m = m.round({"on_time_rate_pct": 4, "late_share_pct": 4, "mean_lead_time_days": 4, "p90_lead_time_days": 4})
m.to_csv(out("c1_monthly.csv"), index=False)

big = m[m["n_orders"] >= 100]
k = pd.DataFrame([
    ("orders_kept", n, "orders"),
    ("late_orders", n_late, "orders"),
    ("on_time_rate", round(ontime_pct, 4), "%"),
    ("late_share", round(late_pct, 4), "%"),
    ("mean_lead_time", round(mean_lt, 4), "days"),
    ("p90_lead_time", round(p90, 4), "days"),
    ("mean_delay_of_late_orders", round(mdl, 4), "days"),
], columns=["kpi", "value", "unit"])
k.to_csv(out("t1_headline_kpis.csv"), index=False)

record("n_late_orders", n_late, unit="orders", description="Kept orders with delay_days > 0")
record("on_time_rate_pct", ontime_pct, unit="%", description="Share with delay_days <= 0")
record("late_share_pct", late_pct, unit="%", description="Share with delay_days > 0")
record("mean_lead_time_days", mean_lt, unit="days", description="Mean lead time")
record("p90_lead_time_days", p90, unit="days", description="P90 lead time, linear interpolation")
record("mean_delay_late_days", mdl, unit="days", description="Mean delay of late orders")
record("n_months", int(m["month"].nunique()), unit="months", description="Distinct purchase months")
record("best_month_late_share_pct", float(big["late_share_pct"].min()), unit="%", description="Lowest monthly late share, months with >=100 orders")
record("worst_month_late_share_pct", float(big["late_share_pct"].max()), unit="%", description="Highest monthly late share, months with >=100 orders")
