"""S07: three recommended actions, each backed by a declared result of S03 to S06.
No new calculation: supporting values are read verbatim from the earlier steps' results.json."""
import json

import pandas as pd

from engine.results import out, path

# load declared results of S03 to S06
res = {}
for s in ["S03", "S04", "S05", "S06"]:
    with open(path(f"{s}:outputs/results.json"), encoding="utf-8") as f:
        for k, v in json.load(f).items():
            res[k] = v["value"]

# name the biggest lane in the late-order Pareto (text only, for the action wording)
t5 = pd.read_csv(path("S05:outputs/t5_pareto_groups.csv"))
top_lane = t5[t5["group_type"] == "lane"].sort_values("rank").iloc[0]["member"]

actions = [
    (1,
     "Set and enforce transit-time targets with the carrier, reviewing late shipments weekly",
     "Most late orders are late because transit is slow, not because the seller hands over late",
     "carrier_cause_share_pct"),
    (2,
     f"Focus carrier fixes on the small group of lanes behind most late orders, starting with lane {top_lane}",
     "Late orders are concentrated on a small share of seller-to-customer lanes",
     "share_lanes_pareto80_pct"),
    (3,
     "Flag orders at risk of running more than three days late and contact the customer before the promised date",
     "Orders more than three days late lose the most review score",
     "score_drop_over_3"),
]

rows = [{"rank": r, "action": a, "problem_addressed": p,
         "supporting_result_id": rid, "supporting_value": res[rid]} for r, a, p, rid in actions]
df = pd.DataFrame(rows, columns=["rank", "action", "problem_addressed",
                                 "supporting_result_id", "supporting_value"]).sort_values("rank")
df.to_csv(out("t7_actions.csv"), index=False)
print(df.to_string())
