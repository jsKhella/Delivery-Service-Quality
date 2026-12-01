import csv
from engine.results import out, record
t = {r["kpi"]: float(r["value"]) for r in csv.DictReader(open(out("t1_headline_kpis.csv")))}
m = list(csv.DictReader(open(out("c1_monthly.csv"))))
for k in ["n_late_orders","on_time_rate_pct","late_share_pct","mean_lead_time_days","p90_lead_time_days","mean_delay_late_days"]:
    record(k, t[k])
record("n_months", len(m))
big = [float(r["late_share_pct"]) for r in m if int(r["n_orders"]) >= 100]
record("best_month_late_share_pct", min(big))
record("worst_month_late_share_pct", max(big))
print(min(r["month"] for r in m), max(r["month"] for r in m))
