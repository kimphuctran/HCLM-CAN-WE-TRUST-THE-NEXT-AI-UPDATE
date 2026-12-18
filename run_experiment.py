"""Reproduce the exact synthetic comparison; writes transparent row-level CSV."""
import csv, json
from pathlib import Path
from hclm import Spec,simulate
ROOT=Path(__file__).parent
def run():
    data=simulate()
    fields=["mode","iteration","loss","entropy","risk","eta","status","x","y","u_x","u_y","task_slack","entropy_slack","risk_slack"]
    rows=[]
    for e in data:
        rows.append(dict(**{k:e[k] for k in fields[:7]},x=e["theta"][0],y=e["theta"][1],
                         u_x=e["u"][0],u_y=e["u"][1],
                         **{k+"_slack":e["slack"].get(k) for k in ("task","entropy","risk")}))
    target=ROOT/"results"; target.mkdir(exist_ok=True)
    with (target/"trajectory.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    summary={}
    for mode in ("task","fixed","hclm"):
        q=[e for e in data if e["mode"]==mode]
        summary[mode]={"final_loss":q[-1]["loss"],"final_entropy":q[-1]["entropy"],
                       "max_risk":max(e["risk"] for e in q),
                       "risk_violations":sum(e["risk"]>Spec().cap+1e-10 for e in q),
                       "accepted":sum(e["status"]=="accepted" for e in q),
                       "held":sum(e["status"] not in ("initial","accepted","baseline") for e in q)}
    (target/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": run()
