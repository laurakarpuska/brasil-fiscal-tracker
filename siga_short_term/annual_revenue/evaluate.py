"""Compare official RTN cash data to the frozen pre-release monthly plan.

Positive net revenue error = upside. Transfer amounts are positive deductions,
so their primary-balance impact is sign-reversed. No retroactive fit of forecasts.
Annual updated scenario = new official actuals + unchanged frozen future months.
"""
import argparse,json
from pathlib import Path
from forecast import load_hist,aggregate,roundrow,read_json,IR,VAT,ROOT
from extract_rtn import LEAVES,TRANS,FIELDS,write

RUBRICS=LEAVES+['ir_total','vat_basket','vat_iof_combined','irpj_csll','natural_resources_net','admin','nonadmin','gross','transfers','net_reconciliation','net']
def component(d,k):
 if k=='ir_total':return sum(d[x] for x in IR)
 if k=='vat_basket':return sum(d[x] for x in VAT)
 if k=='vat_iof_combined':return sum(d[x] for x in VAT)+d['iof']
 if k=='irpj_csll':return d['irpj']+d['csll']
 if k=='natural_resources_net':return d['natural_resources']-d['natural_resources_transfer']
 return d[k]
def impact(k,d):
 if k in TRANS or k=='transfers':return -d
 return d
def evaluate(plan,actual,asof,gdp,forecast_vintage='2026-12-29'):
 # Snapshot comparison: only months in both plan and RTN; all official data
 # replacing provisional figures are classified as data substitutions.
 overlap=sorted(set(plan)&set(actual)); per=[]; yr=[]
 for m in overlap:
  p,q=plan[m],actual[m]
  isforecast=p['status'].startswith('FORECAST')
  kind='forecast_error' if isforecast else 'preliminary_to_official' if p['status'].startswith('PRELIMINARY') else 'historical_revision'
  for k in RUBRICS:
   f,t=component(p,k),component(q,k);err=t-f
   per.append(dict(release_asof=asof,month=m,rubric=k,comparison_type=kind,forecast_vintage=forecast_vintage,frozen_value=f,rtn_actual=t,actual_minus_frozen=err,
    net_impact_if_leaf_or_net=impact(k,err) if k in LEAVES or k in ['net','net_reconciliation'] else '',
    primary_impact_pp_gdp=100*impact(k,err)/gdp[int(m[:4])] if k in LEAVES or k in ['net','net_reconciliation'] else ''))
 for y in sorted({int(m[:4]) for m in plan}):
  ms=sorted(m for m in plan if m.startswith(str(y)))
  actualmonths=[m for m in ms if m in actual]
  if not actualmonths:continue
  latest=max(actualmonths)
  current=[actual[m] if m in actual else plan[m] for m in ms]; orig=[plan[m] for m in ms]
  for k in RUBRICS:
   old=sum(component(r,k) for r in orig); new=sum(component(r,k) for r in current)
   forecast_errors=sum(component(actual[m],k)-component(plan[m],k) for m in actualmonths if plan[m]['status'].startswith('FORECAST'))
   data_revisions=sum(component(actual[m],k)-component(plan[m],k) for m in actualmonths if not plan[m]['status'].startswith('FORECAST'))
   assert abs((new-old)-(forecast_errors+data_revisions))<1e-6
   forecasted_actuals=[m for m in actualmonths if plan[m]['status'].startswith('FORECAST')]
   yr.append(dict(release_asof=asof,year=y,rubric=k,forecast_vintage=forecast_vintage,latest_rtn_month=latest,forecast_months_scored=len(forecasted_actuals),
    frozen_annual=old,rtn_ytd=sum(component(actual[m],k) for m in actualmonths),unchanged_remainder=sum(component(plan[m],k) for m in ms if m not in actual),
    rolling_annual=new,actualization_delta=new-old,cumulative_forecast_error=forecast_errors,preliminary_and_historical_revision=data_revisions,
    remaining_months=sum(m not in actual for m in ms)))
 return per,yr

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--actual',required=True,type=Path);p.add_argument('--plan',type=Path,default=ROOT/'vintages/2026-12-29/monthly_plan.csv');p.add_argument('--out',required=True,type=Path);p.add_argument('--asof',required=True);args=p.parse_args()
 a=read_json(ROOT/'inputs/assumptions.json');plan=load_hist(args.plan);actual=load_hist(args.actual)
 per,yr=evaluate(plan,actual,args.asof,{2026:a['gdp_2026'],2027:a['gdp_2027']})
 if not per:raise SystemExit('No official months in forecast horizon')
 args.out.mkdir(parents=True,exist_ok=True)
 if any(args.out.iterdir()):raise SystemExit('Refusing to overwrite existing release')
 write(args.out/'monthly_errors.csv',[roundrow(r) for r in per]);write(args.out/'annual_actualization.csv',[roundrow(r) for r in yr])
