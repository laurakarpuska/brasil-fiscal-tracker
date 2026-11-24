"""Mixed-frequency revenue pilot: horizon-specific bridge, U-MIDAS and Gaussian state update."""
import csv,pathlib,statistics as st, numpy as np, json, argparse
from collections import defaultdict
from evaluate_tax_pilot import classify
from calendar_remainder_pilot import shift
def main():
 p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args()
 root=pathlib.Path(__file__).resolve().parents[1]/"data"
 H={r["month"]:{k:float(v)/1000 for k,v in r.items() if k!="month"} for r in csv.DictReader((root/"source_acquisition/2026-11-24/revenue_rtn_14_rubrics.csv").open())}
 C=defaultdict(float);seen=set()
 for f in [root/"historical_revenue/2026-11-24"/str(y)/"daily.csv" for y in (2023,2024,2025)]+[root/"revenue_inventory/2026-11-24/daily.csv"]:
  for r in csv.DictReader(f.open()):
   k=classify(r)
   if k:
    m=r["date"][:7];d=int(r["date"][8:]);seen.add((m,k));C[m,k,(d-1)//7]+=int(r["signed_cents"])/1e11
 months=[m for m in sorted(H) if "2023-01"<=m<="2026-09"]
 keys=[k for k in H["2026-01"] if k.startswith("r_")]
 def base(m,k):
  recent=[x for x in sorted(H) if x<=shift(m,-2)][-3:]
  return H[shift(m,-12)][k]+st.median(H[x][k]-H[shift(x,-12)][k] for x in recent)
 def features(m,k):
  b=base(m,k);prior=[t for t in months if t<=shift(m,-2) and (t,k) in seen and base(t,k)>0]
  if b<=0 or len(prior)<6 or (m,k) not in seen:return None
  return np.array([C[m,k,w]/b-st.median(C[t,k,w]/base(t,k) for t in prior) for w in range(4)])
 F={(m,k):features(m,k) for m in months+["2026-11"] for k in keys}
 rows=[]
 for m in [t for t in months if t>="2025-01"]+["2026-11"]:
  for w in range(1,5):
   if m=="2026-11" and w>2:continue
   for k in keys:
    b=base(m,k);x=F[m,k];tr=[t for t in months if t<=shift(m,-2) and F[t,k] is not None and base(t,k)>0]
    preds=dict(bridge=b,umidas=b,state=b);active=x is not None and len(tr)>=12 and b>0
    if active:
     X=np.array([F[t,k][:w] for t in tr]);Y=np.array([(H[t][k]-base(t,k))/base(t,k) for t in tr]);z=x[:w]
     # OLS with intercept, standardized regressors, fixed ridge only for numerical stability.
     mu=X.mean(0);sd=np.maximum(X.std(0),1e-5);A=(X-mu)/sd;v=(z-mu)/sd
     def fit(A,v):
      D=np.column_stack([np.ones(len(A)),A]);coef=np.linalg.solve(D.T@D+np.diag([1e-8]+[1e-4]*A.shape[1]),D.T@Y);return coef[0]+v@coef[1:]
     preds["umidas"]=b*(1+fit(A,v))
     q=X.sum(1);s=max(q.std(),1e-5);preds["bridge"]=b*(1+fit(((q-q.mean())/s)[:,None],np.array([(z.sum()-q.mean())/s])))
     # Static monthly latent surprise with Gaussian sequential measurement model.
     # Joint covariance accounts for correlated weekly innovations; equivalent to sequential Gaussian conditioning.
     ym=Y.mean();P=max(Y.var(),1e-8);lam=((Y-ym)[:,None]*(X-mu)).mean(0)/P
     E=X-mu-(Y-ym)[:,None]*lam;R=E.T@E/len(Y)+np.diag(np.maximum(E.var(0)*.1,1e-8))
     gain=P*lam@np.linalg.inv(P*np.outer(lam,lam)+R)
     preds["state"]=b*(1+ym+gain@(z-mu))
    rows.append(dict(month=m,week=w,rubric=k,baseline=b,actual=H[m][k] if m in H else None,active=active,**preds))
 a.out.mkdir(parents=True,exist_ok=False)
 def write(name,rs):
  with (a.out/name).open("x") as f:
   wr=csv.DictWriter(f,fieldnames=list(rs[0]));wr.writeheader();wr.writerows(rs)
 write("rubrics.csv",rows);agg=[]
 for m,w in sorted({(r["month"],r["week"]) for r in rows}):
  rr=[r for r in rows if r["month"]==m and r["week"]==w]
  agg.append(dict(month=m,week=w,actual=sum(r["actual"] for r in rr) if m in H else None,active=sum(r["active"] for r in rr),**{k:sum(r[k] for r in rr) for k in ("baseline","bridge","umidas","state")}))
 write("weekly.csv",agg);metrics=[]
 for w in range(1,5):
  rr=[r for r in agg if r["week"]==w and r["actual"] is not None and r["active"]>0]
  for k in ("baseline","bridge","umidas","state"):
   e=np.array([r[k]-r["actual"] for r in rr]);s=np.array([r["actual"]-r["baseline"] for r in rr]);u=np.array([r[k]-r["baseline"] for r in rr])
   metrics.append(dict(week=w,model=k,n=len(rr),mae=float(np.abs(e).mean()),rmse=float(np.sqrt((e**2).mean())),surprise_correlation=float(np.corrcoef(s,u)[0,1]) if u.std()>0 and s.std()>0 else None,directional_accuracy=float(np.mean(np.sign(s)==np.sign(u)))))
 (a.out/"metrics.json").write_text(json.dumps(metrics,indent=2,allow_nan=False))
 import matplotlib
 matplotlib.use("Agg")
 import matplotlib.pyplot as plt
 for k in ("bridge","umidas","state"):
  for surprise in (False,True):
   fig,ax=plt.subplots(figsize=(12,4));x=[int(r["month"][:4])*12+int(r["month"][5:])+r["week"]*7/31 for r in agg];x=[v-x[0] for v in x]
   ax.plot(x,[r[k]-r["baseline"] if surprise else r[k] for r in agg],label=k)
   ids=[i for i,r in enumerate(agg) if r["week"]==4 and r["actual"] is not None]
   ax.scatter([x[i]+3/31 for i in ids],[agg[i]["actual"]-agg[i]["baseline"] if surprise else agg[i]["actual"] for i in ids],label="Actual",zorder=3)
   ax.set_xticks([x[i] for i,r in enumerate(agg) if r["week"]==1][::3],[r["month"] for r in agg if r["week"]==1][::3]);ax.set_ylabel("BRL bn");ax.set_title(k+(" — surprise" if surprise else " — revenue"));ax.legend();fig.tight_layout();fig.savefig(a.out/(k+("_surprise" if surprise else "_level")+".png"),dpi=160);plt.close(fig)
if __name__=="__main__":main()
