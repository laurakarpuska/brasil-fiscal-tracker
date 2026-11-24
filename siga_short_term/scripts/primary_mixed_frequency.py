"""Primary balance nowcast with weekly revenue indicators and monthly expense prior.
No claim of weekly expense observations."""
import csv,pathlib,argparse,statistics as st,json,calendar,datetime as dt
def shift(m,n):
 y,k=map(int,m.split("-"));i=y*12+k-1+n;return f"{i//12:04d}-{i%12+1:02d}"
def main():
 p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args()
 root=pathlib.Path(__file__).resolve().parents[1]/"data"
 H={r["month"]:{k:float(v)/1000 for k,v in r.items() if k!="month"} for r in csv.DictReader((root/"rtn/2026-09/rtn_monthly.csv").open())}
 source=root/"mixed_frequency/2026-11-24/weekly.csv"
 rows=[]
 for r in csv.DictReader(source.open()):
  m=r["month"];w=int(r["week"]);prior=[t for t in sorted(H) if t<=shift(m,-2)][-3:]
  def base(k):return H[shift(m,-12)][k]+st.median(H[t][k]-H[shift(t,-12)][k] for t in prior)
  g=base("primary_expenditure_brl_mn");t=base("revenue_sharing_brl_mn")
  row=dict(month=m,week=w,expense_prior=g,sharing_prior=t,actual=H[m]["primary_balance_above_line_brl_mn"] if m in H else None,active=int(r["active"]))
  for k in ("baseline","bridge","umidas","state"):row[k]=float(r[k])-g-t
  rows.append(row)
 a.out.mkdir(parents=True,exist_ok=False)
 with (a.out/"weekly.csv").open("x") as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
 metrics=[]
 for w in range(1,5):
  rr=[r for r in rows if r["week"]==w and r["actual"] is not None and r["active"]>0]
  for k in ("baseline","bridge","umidas","state"):
   e=[r[k]-r["actual"] for r in rr]
   metrics.append(dict(week=w,model=k,n=len(e),mae=st.mean(map(abs,e)) if e else None,rmse=st.mean(x*x for x in e)**.5 if e else None))
 (a.out/"metrics.json").write_text(json.dumps(metrics,indent=2))
 import matplotlib
 matplotlib.use("Agg")
 import matplotlib.pyplot as plt
 def date(r):return dt.date.fromisoformat(r["month"]+"-"+str(r["week"]*7).zfill(2))
 for k in ("bridge","umidas","state"):
  for surprise in (False,True):
   fig,ax=plt.subplots(figsize=(12,4))
   ax.plot([date(r) for r in rows],[r[k]-(r["baseline"] if surprise else 0) for r in rows],label=k)
   rr=[r for r in rows if r["week"]==4 and r["actual"] is not None]
   ax.scatter([dt.date(int(r["month"][:4]),int(r["month"][5:]),calendar.monthrange(int(r["month"][:4]),int(r["month"][5:]))[1]) for r in rr],[r["actual"]-(r["baseline"] if surprise else 0) for r in rr],label="RTN actual",zorder=3)
   ax.axhline(0,lw=.6);ax.set_ylabel("BRL bn");ax.set_title("Central government primary "+("surprise" if surprise else "balance")+" — "+k);ax.legend();fig.tight_layout();fig.savefig(a.out/(k+("_surprise" if surprise else "_level")+".png"),dpi=160);plt.close(fig)
if __name__=="__main__":main()
