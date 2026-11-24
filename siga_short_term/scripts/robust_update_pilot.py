#!/usr/bin/env python3
"""Audit robust aggregate updates; exploratory 2026 evaluation, not production."""
import csv,statistics as st,json,pathlib,argparse
def main():
 p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args()
 root=pathlib.Path(__file__).resolve().parents[1]/"data"
 rows=[]
 for r in csv.DictReader((root/"calendar_remainder/2026-11-24/weekly.csv").open()):
  rows.append(dict(month=r["month"],day=int(r["cut_day"]),baseline=float(r["baseline"])/1000,raw=float(r["forecast"])/1000,actual=float(r["actual"])/1000 if r["actual"] else None))
 def idx(m):return int(m[:4])*12+int(m[5:])
 for t in rows:
  tr=[r for r in rows if r["day"]==t["day"] and idx(r["month"])<=idx(t["month"])-2 and r["actual"] is not None]
  z=[r["raw"]-r["baseline"] for r in tr]
  scale=max(2,1.4826*st.median(abs(v-st.median(z)) for v in z)) if z else 5
  def robust(v):return v/(1+(v/(3*scale))**2)
  beta=max(0,min(1,sum(robust(v)*(r["actual"]-r["baseline"]) for v,r in zip(z,tr))/(sum(robust(v)**2 for v in z)+4*scale**2))) if len(tr)>=6 else 0
  v=t["raw"]-t["baseline"]
  t.update(scale=scale,beta=beta,forecast=t["baseline"]+beta*robust(v),anomaly=abs(v)>3*scale,train_n=len(tr))
 a.out.mkdir(parents=True,exist_ok=False)
 with (a.out/"weekly.csv").open("x") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 metrics=[]
 for d in (7,14,19,21,28):
  rr=[r for r in rows if r["day"]==d and r["month"]>="2026-01" and r["actual"] is not None]
  metrics.append(dict(day=d,n=len(rr),**{k+"_mae":st.mean(abs(r[k]-r["actual"]) for r in rr) for k in ("baseline","raw","forecast")}))
 (a.out/"metrics.json").write_text(json.dumps(metrics,indent=2))
if __name__=="__main__":main()
