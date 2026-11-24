#!/usr/bin/env python3
"""Calendar-phase remaining revenue benchmark, revised data, expanding evaluation."""
import csv,json,pathlib,statistics as st,datetime as dt,calendar,argparse
from collections import defaultdict
from evaluate_tax_pilot import classify
def shift(m,n):
 y,k=map(int,m.split("-"));i=y*12+k-1+n;return f"{i//12:04d}-{i%12+1:02d}"
def main():
 p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args()
 root=pathlib.Path(__file__).resolve().parents[1]/"data"
 H={r["month"]:{k:float(v) for k,v in r.items() if k!="month"} for r in csv.DictReader((root/"source_acquisition/2026-11-24/revenue_rtn_14_rubrics.csv").open())}
 files=[root/"historical_revenue/2026-11-24"/str(y)/"daily.csv" for y in (2023,2024,2025)]+[root/"revenue_inventory/2026-11-24/daily.csv"]
 C=defaultdict(float);seen=set()
 for f in files:
  for r in csv.DictReader(f.open()):
   k=classify(r)
   if not k:continue
   d=dt.date.fromisoformat(r["date"]);m=d.isoformat()[:7];seen.add((m,k));C[m,k,d.day]+=int(r["signed_cents"])/1e8
 def base(m,k):
  recent=[x for x in sorted(H) if x<=shift(m,-2)][-3:]
  return H[shift(m,-12)][k]+st.median(H[x][k]-H[shift(x,-12)][k] for x in recent)
 def cum(m,k,d):return sum(C[m,k,i] for i in range(1,d+1))
 def phase(m,d):
  y,mo=map(int,m.split("-"));last=calendar.monthrange(y,mo)[1]
  # Weekday-only proxies for common 20th/25th due dates; holidays not modeled.
  def due(n):
   while dt.date(y,mo,n).weekday()>=5:n-=1
   return n
  return (d>=due(20),d>=due(25),sum(dt.date(y,mo,i).weekday()<5 for i in range(d+1,last+1)))
 def match(m,d,t):
  y,mo=map(int,t.split("-"));last=calendar.monthrange(y,mo)[1];a,b,n=phase(m,d)
  choices=[i for i in range(1,last+1) if phase(t,i)[:2]==(a,b)]
  return min(choices,key=lambda i:(abs(phase(t,i)[2]-n),abs(i-d))) if choices else None
 keys=[k for k in H["2026-01"] if k.startswith("r_")]
 months=[m for m in sorted(H) if "2023-01"<=m<="2026-09"]
 rows=[]
 for m in [x for x in months if x>="2025-01"]+["2026-11"]:
  for d in (7,14,19,21,28):
   if m=="2026-11" and d>19:continue
   for k in keys:
    b=base(m,k);x=cum(m,k,d);rem=[];rat=[]
    for t in months:
     if t>shift(m,-2) or (t,k) not in seen or base(t,k)<=0:continue
     q=match(m,d,t)
     if q is None:continue
     # RTN less CGU partial includes the historical accounting bridge.
     rem.append((H[t][k]-cum(t,k,q))/base(t,k))
     rat.append(cum(t,k,q)/base(t,k))
    active=(m,k) in seen and b>0 and len(rem)>=12
    pred=x+b*st.median(rem) if active else b
    rows.append(dict(month=m,cut_day=d,rubric=k,baseline=b,forecast=pred,actual=H[m][k] if m in H else None,partial=x if active else None,training_n=len(rem),active=active))
 a.out.mkdir(parents=True,exist_ok=False)
 def write(name,rs):
  with (a.out/name).open("x") as f:
   w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
 write("rubrics.csv",rows)
 agg=[]
 for m,d in sorted({(r["month"],r["cut_day"]) for r in rows}):
  rr=[r for r in rows if r["month"]==m and r["cut_day"]==d]
  agg.append(dict(month=m,cut_day=d,baseline=sum(r["baseline"] for r in rr),forecast=sum(r["forecast"] for r in rr),actual=sum(r["actual"] for r in rr) if m in H else None,active_rubrics=sum(r["active"] for r in rr)))
 write("weekly.csv",agg)
 metrics=[]
 for d in (7,14,19,21,28):
  rr=[r for r in agg if r["cut_day"]==d and r["actual"] is not None]
  metrics.append(dict(cut_day=d,n=len(rr),mae=st.mean(abs(r["forecast"]-r["actual"]) for r in rr),benchmark_mae=st.mean(abs(r["baseline"]-r["actual"]) for r in rr)))
 (a.out/"metrics.json").write_text(json.dumps(metrics,indent=2))
if __name__=="__main__":main()
