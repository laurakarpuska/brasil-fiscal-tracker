"""2027 spending candidate, not a house forecast. Nominal BRL bn.
Run: python audit.py [RTN workbook to score, output CSV path]
Historical RTN mapping: labels checked, published total reconciled explicitly.
"""
import csv, math, sys, json, re, unicodedata
from pathlib import Path
from datetime import datetime
from statistics import mean
P=Path(__file__).resolve().parent
def read(name):
    with (P/name).open() as f: return list(csv.DictReader(f))
def write(name, rows):
    with Path(name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def fmt(v):return round(v,6)
rows=read('assumptions.csv')
ifi={r['rubric']:float(r['ifi_dec']) for r in rows}
# Published rounding in table 11; not economic expenditure.
rounding=2813-sum(ifi.values())
assert abs(rounding)<=.3,rounding
ifi['source_rounding']=rounding
base={r['rubric']:float(r['ifi_dec'])+float(r['benchmark_adjustment']) for r in rows}
base['source_rounding']=rounding
assert abs(sum(base.values())-2805.8)<1e-7
# source of revenue candidate is previous audit, frozen separately; exact net and GDP
net=2731.828317; gdp=14533.4; target=-.004*gdp
old=2858.2; ifinet=2783.3; ifibal=ifinet-2813
def num(x):return float(x) if x.strip() else None
hist=read('rtn_history.csv')
a26={k:sum(float(r[k]) for r in hist if r['month'].startswith('2026-')) for k in hist[0] if k!='month'}
now={r['rubric']:r for r in read('2026_bridge.csv')}
bridge=[]
for r in rows:
    k=r['rubric']; b=base[k]; dec=ifi[k]; v=now.get(k,{})
    ann=num(v.get('year_2026',''))
    bridge.append(dict(rubric=k,actual_jan_oct_2026=fmt(a26[k]) if k in a26 else '',estimated_2026=ann if ann is not None else '',ploa_original=num(r['ploa_original']),ifi_jun=num(r['ifi_jun']),ifi_dec=dec,rpf_dec=num(r['rpf_dec']),candidate=fmt(b),candidate_minus_ifi=fmt(b-dec),growth_vs_tracker_2026_pct=fmt(100*(b/ann-1)) if ann else '',assessment=r['assessment'],validation_and_watch=r['validation_and_watch']))
bridge.append(dict(rubric='source_rounding',ifi_dec=fmt(rounding),candidate=fmt(rounding),candidate_minus_ifi=0))
bridge.append(dict(rubric='TOTAL',actual_jan_oct_2026=fmt(a26['total']),estimated_2026=2644.275547,ploa_original=2830.1,ifi_jun=2806.9,ifi_dec=2813,rpf_dec=2817,candidate=fmt(sum(base.values())),candidate_minus_ifi=fmt(sum(base.values())-2813),growth_vs_tracker_2026_pct=fmt(100*(sum(base.values())/2644.275547-1))))
write(P/'expense_bridge.csv',bridge)
scenarios=[]
def scenario(name,expense,note):
    bal=net-expense
    scenarios.append(dict(scenario=name,net_revenue=net,expense=fmt(expense),expense_minus_ifi=fmt(expense-2813),primary=fmt(bal),primary_pct_gdp=fmt(bal/gdp*100),deficit_gap_vs_ifi=fmt(ifibal-bal),additional_net_revenue_to_exact_minus_0_4=fmt(target-bal),note=note))
scenario('Prior aggregate proxy',old,'Not independently estimated; cash adjustment misallocated.')
scenario('IFI expenses unmodified',2813,'Comparability benchmark.')
scenario('Dec27 fuel timing update',sum(base.values()),'Same IFI 65.9 lifetime assumption; observed payments 52.1; 13.8 remaining.')
scenario('Full 58.4 allocation paid in 2026',2813-13.5,'Conditional additional 6.3 in 2026; same lifetime assumption.')
scenario('Full allocation plus Fundef advance',2813-13.5-3,'Fundef 3 proxy conditional on 2026 payment and IFI inclusion.')
scenario('Dec27 update + RPF personnel & ordinary subsidies',sum(base.values())+7.5+11.8,'Stress, before any offsetting cap-related cuts.')
scenario('No fuel 2027 + Fundef advance',2813-21-3,'Optimistic sensitivity, NOT supported as base.')
scenario('Expense consistent with exact -0.4%',net-target,'Required total, not a line-by-line spending forecast.')
write(P/'primary_scenarios.csv',scenarios)
# Indicative monthly weights: median-of-annual shares can fail for signed residuals.
# Use average of 2023-25 normalized shares for positive lines. Jan fuel, new IPI compensation even.
monthly=[]
for k,v in base.items():
    if k=='source_rounding': weights=[1/12]*12;method='rounding only'
    elif k=='extraordinary': weights=[1]+[0]*11;method='IFI January timing conditional'
    elif k=='ipi_is_compensation': weights=[1/12]*12;method='flat placeholder: new classification, revise on release'
    else:
        shares=[]
        for year in (2023,2024,2025):
            vals=[float(r[k]) for r in hist if r['month'].startswith(str(year)+'-')]
            assert len(vals)==12
            if sum(vals)>0 and min(vals)>=0: shares.append([x/sum(vals) for x in vals])
        weights=[mean(x) for x in zip(*shares)] if shares else [1/12]*12
        method='mean historical 2023-25 cash shares' if shares else 'flat placeholder (signed history)'
        if k in ('judicial_occ','rgps','bpc','personnel'): method+='; court calendar shifted under EC136, revise prospectively'
    assert abs(sum(weights)-1)<1e-9
    for month,weight in enumerate(weights,1): monthly.append(dict(month=f'2027-{month:02}',rubric=k,forecast_brl_bn=fmt(v*weight),method=method))
for month in range(1,13):
    m=f'2027-{month:02}'
    detail={r['rubric']:r['forecast_brl_bn'] for r in monthly if r['month']==m}
    monthly.append(dict(month=m,rubric='TOTAL',forecast_brl_bn=fmt(sum(detail.values())),method='sum including source rounding'))
    monthly.append(dict(month=m,rubric='other_mand_total',forecast_brl_bn=fmt(sum(v for k,v in detail.items() if k not in ('rgps','personnel','bolsa_familia','other_flow','discretionary','source_rounding'))),method='sum of 4.3 rubrics'))
    monthly.append(dict(month=m,rubric='flow_total',forecast_brl_bn=fmt(detail['bolsa_familia']+detail['other_flow']),method='sum of 4.4.1 rubrics'))
write(P/'monthly_candidate.csv',monthly)
assert abs(sum(r['forecast_brl_bn'] for r in monthly if r['rubric']=='TOTAL')-2805.8)<.001
print(json.dumps(scenarios,indent=1))
if len(sys.argv)>1:
    from extract_expense import extract
    latest=extract(sys.argv[1])
    forecasts={(r['month'],r['rubric']):r['forecast_brl_bn'] for r in monthly}
    out=[]
    for r in latest:
        month=r['month']
        if not month.startswith('2027-'):continue
        for k,v in r.items():
            key='TOTAL' if k=='total' else k
            if (month,key) not in forecasts or k=='month':continue
            f=forecasts[month,key]
            out.append(dict(month=month,rubric=k,actual_brl_bn=v,forecast_brl_bn=f,error_brl_bn='' if v=='' else fmt(float(v)-f),status='not separately identified' if v=='' else 'RTN actual'))
    if not out: raise ValueError('No 2027 actuals in workbook')
    write(sys.argv[2],out)
