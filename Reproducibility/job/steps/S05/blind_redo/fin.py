import duckdb
from engine.results import path, out, record

oc = path("S01:outputs/orders_clean.csv")
base = f"(SELECT * FROM read_csv_auto('{oc}') WHERE n_sellers=1 AND seller_id IS NOT NULL)"
con = duckdb.connect()
q = lambda s: con.execute(s).fetchall()
rc = out("root_cause_orders.csv"); sr = out("sellers_ranked.csv"); lr = out("c6_pareto_lanes.csv")

nl = q(f"select count(*) from {base} where delay_days>0")[0][0]
record("n_late_single_seller", nl)
neg = q(f"select count(*) from {base} where delay_days>0 and (flag_negative_handling=1 or flag_negative_transit=1)")[0][0]
record("n_late_excluded_negative", neg)
n = q(f"select count(*) from read_csv_auto('{rc}')")[0][0]
record("n_late_root_cause", n)
for c, k in [("seller", "seller_cause_share_pct"), ("carrier", "carrier_cause_share_pct")]:
    record(k, q(f"select 100.0*count(*)/{n} from read_csv_auto('{rc}') where main_cause='{c}'")[0][0])
record("n_tie_cause", q(f"select count(*) from read_csv_auto('{rc}') where main_cause='tie'")[0][0])

ns = q(f"select count(*) from read_csv_auto('{sr}')")[0][0]
record("n_sellers_with_late", ns)
n80s = q(f"select min(seller_rank) from read_csv_auto('{sr}') where cum_late_share_pct>=80")[0][0]
record("n_sellers_pareto80", n80s)
record("share_sellers_pareto80_pct", 100.0 * n80s / ns)
nlane = q(f"select count(*) from read_csv_auto('{lr}')")[0][0]
record("n_lanes_with_late", nlane)
n80l = q(f"select min(lane_rank) from read_csv_auto('{lr}') where cum_late_share_pct>=80")[0][0]
record("n_lanes_pareto80", n80l)
record("share_lanes_pareto80_pct", 100.0 * n80l / nlane)
record("top_lane_late_share_pct", q(f"select 100.0*max(late_orders)/{nl} from read_csv_auto('{lr}')")[0][0])

lane_stats = f"""select lane, count(*) n_orders, 100.0*sum(case when delay_days<=0 then 1 else 0 end)/count(*) otr from {base} group by lane"""
con.execute(f"""copy (
 select 'seller' group_type, seller_id member, seller_rank rank, late_orders, cum_late_share_pct, n_orders, on_time_rate_pct
 from read_csv_auto('{sr}') where seller_rank<={n80s}
 union all
 select 'lane', l.lane, lane_rank, late_orders, cum_late_share_pct, s.n_orders, s.otr
 from read_csv_auto('{lr}') l join ({lane_stats}) s using(lane) where lane_rank<={n80l}
 order by 1, 3) to '{out("t5_pareto_groups.csv")}' (header)""")
