"""Reproduce frozen 2026-12-29 bottom-up revenue scenario.
Uses the vintage's explicit inputs; never silently downloads or replaces them.
Run: python forecast.py --out /tmp/revenue-replication
"""
import argparse,csv,json,statistics,math
from pathlib import Path
from extract_rtn import ADMIN,NON,TRANS,LEAVES,TOTALS,FIELDS,write
ROOT=Path(__file__).resolve().parent
I=ROOT/'inputs'
IR=['irpf','irpj','irrf_labor','irrf_capital','irrf_external','irrf_other']
VAT=['ipi','cofins','pis','cbs','selective']
def read_csv(p):
 with open(p,encoding='utf-8') as f:return list(csv.DictReader(f))
def read_json(p):
 with open(p,encoding='utf-8') as f:return json.load(f)
def load_hist(p):
 return {r['month']:{**r,**{k:float(r[k]) for k in FIELDS}} for r in read_csv(p)}
def totals(d):
 d['admin']=sum(d[k] for k in ADMIN if k!='incentives')
 d['nonadmin']=sum(d[k] for k in NON)
 d['gross']=d['admin']+d['incentives']+d['rgps']+d['nonadmin']
 d['transfers']=sum(d[k] for k in TRANS)
 d['net']=d['gross']-d['transfers']+d['net_reconciliation']
 return d
def empty(m,status):return dict(month=m,status=status,**{k:0. for k in FIELDS})
def normalize(x,amount):
 s=sum(x.values())
 if abs(s)<1e-9:
  if abs(amount)<1e-9:return {k:0. for k in x}
  raise ValueError('Cannot allocate positive total from zero historical weights')
 return {k:v*amount/s for k,v in x.items()}
def add(rows,k):return sum(r[k] for r in rows)
def aggregate(rows):
 d={k:add(rows,k) for k in FIELDS};d['ir_total']=sum(d[k] for k in IR);d['vat_basket']=sum(d[k] for k in VAT);return d
def roundrow(d):
 return {k:round(v,6) if isinstance(v,float) else v for k,v in d.items()}
def profile(history,k,years=(2023,2024,2025)):
 # Average annual normalized profiles; negative intra-year reimbursements allowed.
 usable=[]
 for y in years:
  x=[history[f'{y}-{m:02}'][k] for m in range(1,13)]
  if abs(sum(x))>1e-6:usable.append([v/sum(x) for v in x])
 return [statistics.mean(a) for a in zip(*usable)] if usable else [1/12]*12
def profile_group(history,ks):
 x=[sum(profile(history,k)[i]*sum(history[f'2025-{m:02}'][k] for m in range(1,13)) for k in ks) for i in range(12)]
 return list(normalize(dict(enumerate(x)),1).values())
def transfer_allocation(history, month, year, total):
 # RTN prior-year same month shares: no assertion of actual detail.
 p=history[f'{year-1}-{month:02}'];return normalize({k:p[k] for k in TRANS},total)
def build_2026(history,a):
 n=read_json(I/'november_bridge.json'); v=n['ipea']
 nov=empty('2026-11','PRELIMINARY_IPEA_CGU_RECONCILED_TO_RTN_NET')
 nov.update({k:v[k] for k in v if k in LEAVES})
 nov.update(normalize(n['cgu_nov_ir'],v['ir_total']))
 nov.update(transfer_allocation(history,11,2026,v['transfers']))
 totals(nov);nov['net_reconciliation']=n['reported_net']-nov['net']; totals(nov)
 decsrc={r['rubric']:r for r in read_csv(I/'december_preliminary.csv') if r['block']=='revenue' and r['row_type']=='component'}
 cgu={r['rubric']:r for r in read_csv(I/'december_cgu_bridge.csv')}
 mapping={'Import':'import','IPI':'ipi','IRPF':'irpf','IRPJ':'irpj','IRRF labor':'irrf_labor','IRRF capital':'irrf_capital','IRRF external':'irrf_external','IRRF other':'irrf_other','IOF':'iof','Cofins':'cofins','PIS':'pis','CSLL':'csll','CIDE fuel':'cide','RGPS':'rgps','Dividends':'dividends','Natural resources':'natural_resources','Salary education':'salary_education','PSS':'pss','Concessions':'concessions','Own revenue':'own_revenue','Other non-RFB':'other_nonrfb'}
 lo=empty('2026-12','FORECAST_CGU_ENDPOINT');hi=empty('2026-12','FORECAST_SEASONAL_ENDPOINT')
 for label,k in mapping.items():
  lo[k]=float(decsrc[label]['dec2026_scenario_brl_bn'])
  hi[k]=float(cgu[label]['seasonal YTD']) if label in cgu and label!='Dividends' else lo[k]
 # RTN other RFB contains export duty; avoid adding a second time.
 lo['other_rfb']=hi['other_rfb']=sum(float(decsrc[k]['dec2026_scenario_brl_bn']) for k in ['Other RFB excluding CIDE and export','Export'])
 # Prior exercise did not forecast small FGTS/incentive balances separately.
 sharing=float(next(r['dec2026_scenario_brl_bn'] for r in read_csv(I/'december_preliminary.csv') if r['rubric']=='Revenue sharing'))
 for d in [lo,hi]:d.update(transfer_allocation(history,12,2026,sharing));totals(d)
 frozen=[history[f'2026-{m:02}'] for m in range(1,11)]
 wt=a['december_cgu_weight'];mid=empty('2026-12','FORECAST_ENSEMBLE')
 mid.update({k:wt*lo[k]+(1-wt)*hi[k] for k in LEAVES});totals(mid)
 return frozen+[nov,mid],lo,hi

def build_2027(history,base,a,ledger=None):
 z=aggregate(base); ngdp=a['gdp_2027']/a['gdp_2026']-1
 wage=a['nominal_wage_growth'];profit=a['nominal_profit_growth'];cons=a['nominal_consumption_growth']
 amt={k:z[k]*(1+ngdp) for k in LEAVES}
 reasons={k:'Nominal GDP growth' for k in LEAVES}
 def set_(k,v,why):amt[k]=v;reasons[k]=why
 for k in ['irpf','irrf_labor','rgps','pss','salary_education']:set_(k,z[k]*(1+wage),'Nominal wage bill growth (working assumption)')
 # RFB gross atypicals: allocate by 2026 corporate tax shares, not asserted attribution.
 atyp=a['gross_atypical_corporate_2026_proxy']
 split=normalize({k:z[k] for k in ['irpj','csll']},atyp)
 for k in split:set_(k,(z[k]-split[k])*(1+profit),'Corporate tax less allocated 2026 atypicals, grown with profits')
 set_('import',z['import']*(1+a['nominal_import_growth']),'Nominal imports')
 set_('iof',z['iof']*(1+a['nominal_credit_base_growth']),'Nominal credit/transactions')
 # Combined reform basket. CMO split is allocation, not anchor of total.
 basket=(sum(z[k] for k in VAT)+a['fuel_tax_relief_2026'])*(1+cons)
 for k,v in normalize(a['vat_shares_reference'],basket).items():set_(k,v,'Neutral combined consumption-tax basket; CMO allocation shares')
 set_('other_rfb',(z['other_rfb']-a['oil_export_2026_proxy']-a['special_installments_2026'])*(1+ngdp),'Remove 2026 oil export duty and special installments proxy; grow remaining with nominal GDP')
 set_('other_nonrfb',(z['other_nonrfb']-a['cancelled_claims_cash_2026'])*(1+ngdp),'Remove cancelled-claims cash proxy; grow remainder')
 set_('dividends',a['dividends_2027'],'IFI Dec 2026 proxy; company payment schedule pending')
 set_('concessions',a['concessions_2027'],'CMO November 2026 proxy; concession schedule pending')
 oil=a['oil_brent_2027']/a['oil_brent_2026']*(1+a['oil_volume_growth'])*(1+a['oil_fx_growth'])
 share=a['resource_oil_sensitive_share']
 set_('natural_resources',z['natural_resources']*(share*oil+(1-share)*(1+ngdp)),'Oil-sensitive share times price x volume x FX; residual nominal GDP')
 # Sharing: explicit reclassification policy handled in ledger below (once).
 irgrowth=sum(amt[k] for k in IR)/sum(z[k] for k in IR)
 # 2026 IR grew with atypicals; reduced IRPJ base automatically affects modeled transfers.
 set_('fpe_fpm_ipi',z['fpe_fpm_ipi']*irgrowth,'Scale by projected total IR; separate IPI reclassification below')
 set_('regional_funds',z['regional_funds']*irgrowth,'Scale by projected total IR')
 for k,rev in [('salary_education_transfer','salary_education'),('natural_resources_transfer','natural_resources'),('cide_transfer','cide')]:
  set_(k,z[k]*amt[rev]/z[rev],f'2026 effective sharing ratio to {rev}')
 set_('incentives',0,'No explicit incentive accounting separate from receipts')
 set_('fgts',z['fgts'],'Flat small residual')
 rows=[empty(f'2027-{m:02}','FORECAST_2026-12-29') for m in range(1,13)]
 # Allocate recurring flows to months using average 2023-25 seasonal shares.
 vat_prof=profile_group(history,['ipi','pis','cofins'])
 for k in LEAVES:
  p=profile(history,k)
  if k in ['cofins','pis']:
   # Transitional legacy collections: mostly January, remainder Feb/Mar;
   # intentionally provisional pending first RTN cash history.
   p=[.8,.15,.05]+[0.]*9
  if k=='ipi':p=[.55]+[.45/11]*11
  if k in ['cbs','selective']:
   p=[0.]+list(normalize({i:vat_prof[i] for i in range(1,12)},1).values())
  for i,d in enumerate(rows):d[k]=amt[k]*p[i]
 # Start dates explicit. Spread equally unless separate cash calendar supplied.
 ledger=read_csv(I/'policy_2027.csv') if ledger is None else ledger;effects={k:0. for k in LEAVES}
 for p in ledger:
  k=p['target'];v=float(p['amount_brl_bn']);start,end=int(p['first_month']),int(p['last_month'])
  effects[k]+=v
  for m in range(start,end+1):rows[m-1][k]+=v/(end-start+1)
 for d in rows:totals(d)
 detail=[]
 for k in LEAVES:
  detail.append(dict(rubric=k,base_2026=z[k],before_policy_2027=amt[k],policy_2027=effects[k],forecast_2027=amt[k]+effects[k],method=reasons[k]))
 return rows,detail

def historic_backtest(h):
 # Genuine pre-Dec seasonal validation, no future December data in forecasts.
 rows=[]
 for y in [2022,2023,2024,2025]:
  actual=h[f'{y}-12'];prev=h[f'{y-1}-12']
  for k in LEAVES:
   if k in ['cbs','selective','incentives','fgts']:continue
   den=sum(h[f'{y-1}-{m:02}'][k] for m in range(1,12))
   if abs(den)<1e-8:continue
   ytd=prev[k]*sum(h[f'{y}-{m:02}'][k] for m in range(1,12))/den
   recent=[h[f'{y}-{m:02}'][k]/h[f'{y-1}-{m:02}'][k] for m in [9,10,11] if abs(h[f'{y-1}-{m:02}'][k])>.001]
   blend=prev[k]*(.5*sum(h[f'{y}-{m:02}'][k] for m in range(1,12))/den+.5*statistics.median(recent)) if recent else ytd
   rows.append(dict(year=y,rubric=k,actual=actual[k],seasonal_ytd=ytd,seasonal_recent_blend=blend,error_ytd=ytd-actual[k],error_recent_blend=blend-actual[k]))
 return rows

def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);args=p.parse_args()
 out=args.out;out.mkdir(parents=True,exist_ok=True)
 if any(out.iterdir()):raise SystemExit('Output directory must be empty; preserve frozen vintage')
 a=read_json(I/'assumptions.json');h=load_hist(I/'rtn_history_2026-10.csv')
 base,lo,hi=build_2026(h,a);nexty,detail=build_2027(h,base,a)
 rows=base+nexty
 write(out/'monthly_plan.csv',[roundrow(r) for r in rows])
 write(out/'december_scenarios.csv',[roundrow(r) for r in [lo,base[-1],hi]])
 write(out/'drivers_2027.csv',[roundrow(r) for r in detail])
 b=aggregate(base);c=aggregate(nexty);past=aggregate([h[f'2025-{m:02}'] for m in range(1,13)])
 low26=aggregate(base[:-1]+[lo]);high26=aggregate(base[:-1]+[hi])
 low27,_=build_2027(h,base[:-1]+[lo],a);high27,_=build_2027(h,base[:-1]+[hi],a)
 low27,high27=aggregate(low27),aggregate(high27)
 bench={r['rubric']:r for r in read_csv(I/'benchmarks.csv')}
 # Gross amounts; transfers positive deduction. Net reconciliation separate.
 keys=ADMIN+['ir_total','vat_basket','admin','rgps']+NON+['nonadmin','gross']+TRANS+['transfers','net_reconciliation','net']
 # non-additive subtotals clearly labeled
 annual=[]
 for k in keys:
  info=bench.get(k,{})
  r26=float(info['rardp_5b_2026']) if info else '';r27=float(info['cmo_nov_2027']) if info else ''
  annual.append(dict(rubric=k,row_type='leaf' if k in LEAVES else 'reconciliation' if k=='net_reconciliation' else 'subtotal',
    actual_2025=past[k],jan_oct_2026_rtn=aggregate(base[:10])[k],nov_2026_prelim=aggregate([base[10]])[k],
    dec_2026_cgu=aggregate([lo])[k],dec_2026_ensemble=aggregate([base[-1]])[k],dec_2026_seasonal=aggregate([hi])[k],
    fy2026_model=b[k],rardp_2026=r26,model_minus_rardp_2026=b[k]-r26 if info else '',
    fy2027_model=c[k],change_2027_vs_2026=c[k]-b[k],cmo_nov_2027=r27,model_minus_cmo_2027=c[k]-r27 if info else '',
    fy2027_from_cgu_2026=low27[k],fy2027_from_seasonal_2026=high27[k]))
 write(out/'annual_by_rubric.csv',[roundrow(r) for r in annual])
 write(out/'seasonal_backtest.csv',[roundrow(r) for r in historic_backtest(h)])
 summary=[]
 for y,values,expense,old,gdp,lc,hc in [(2026,b,a['expense_2026_preliminary'],a['net_revenue_prior_2026'],a['gdp_2026'],low26,high26),(2027,c,a['expense_2027_conditional_from_impulse'],a['net_revenue_prior_2027_impulse_conditional'],a['gdp_2027'],low27,high27)]:
  summary.append(dict(year=y,net_model=values['net'],prior_net_conditional=old,revision=values['net']-old,
    cgu_endpoint_net=lc['net'],seasonal_endpoint_net=hc['net'],dividends=values['dividends'],net_ex_dividends=values['net']-values['dividends'],
    expense_conditional=expense,implied_primary_not_house_call=values['net']-expense,implied_primary_pct_gdp=100*(values['net']-expense)/gdp))
 write(out/'summary.csv',[roundrow(r) for r in summary])
 risk_specs=[
  ('Brent US$53',{'oil_brent_2027':53}),('Brent US$73',{'oil_brent_2027':73}),
  ('2026 Brent IFI US$96.3',{'oil_brent_2026':96.3}),
  ('Wage bill 4%',{'nominal_wage_growth':.04}),('Wage bill 8%',{'nominal_wage_growth':.08}),
  ('Dividends RPF R$33bn',{'dividends_2027':33}),
  ('No gross atypical adjustment (upper sensitivity)',{'gross_atypical_corporate_2026_proxy':0}),
  ('Consumption growth 3.5%',{'nominal_consumption_growth':.035}),
  ('Consumption growth 7.5%',{'nominal_consumption_growth':.075})]
 sensitivity=[]
 for name,change in risk_specs:
  scenario,_=build_2027(h,base,{**a,**change});v=aggregate(scenario);delta=v['net']-c['net']
  sensitivity.append(dict(scenario=name,net_2027=v['net'],delta_vs_base=delta,impact_pp_gdp=100*delta/a['gdp_2027']))
 write(out/'sensitivity_2027.csv',[roundrow(r) for r in sensitivity])
 for r in rows:
  assert math.isclose(r['net'],r['gross']-r['transfers']+r['net_reconciliation'],abs_tol=1e-7)
 assert math.isclose(b['net'],sum(r['net'] for r in base),abs_tol=1e-8)
 assert math.isclose(c['net'],sum(r['net'] for r in nexty),abs_tol=1e-8)
 print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
