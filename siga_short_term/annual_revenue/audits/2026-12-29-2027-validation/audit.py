"""Reproduce benchmark bridge and a correction-only candidate, not a house call.
Run from any directory: python path/to/audit.py
Original frozen vintage is never overwritten. Outputs written next to this script.
"""
import csv, json, sys, math
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[1]
sys.path.insert(0,str(ROOT))
import forecast as f
B=json.loads((P/'benchmarks.json').read_text())
A=f.read_json(ROOT/'inputs'/'assumptions.json')
H=f.load_hist(ROOT/'inputs'/'rtn_history_2026-10.csv')
base,*_=f.build_2026(H,A)
z=f.aggregate(base)
old_rows,_=f.build_2027(H,base,A); old=f.aggregate(old_rows)
rpf=B['RPF_table19']; ifi=B['IFI_table8_and_page33']; pol=B['policy']
def write(name,rows):
    f.write(P/name,[f.roundrow(r) for r in rows])
def candidate(a=A, reonera=12.6):
    rows,_=f.build_2027(H,base,a)
    # RFB differential insurance share applied to RTN annual base (close perimeter, not exact).
    # Move same 2026 base from IOF to CBS; disparate growth assumptions only affect total by small amount.
    insurance=z['iof']*pol['iof_insurance_rfb_jan_nov_real']/pol['iof_total_rfb_jan_nov_real']
    iof_cut=insurance*(1+a['nominal_credit_base_growth'])
    cbs_add=insurance*(1+a['nominal_consumption_growth'])
    io_weights=f.profile(H,'iof'); rg_weights=f.profile(H,'rgps')
    # CBS cash starts February; preserve original monthly allocation for incremental receipts.
    cbs_weights=f.normalize({i:max(0,rows[i]['cbs']) if i else 0 for i in range(12)},1)
    # January retains legacy December 2026 IOF-insurance cash; equal annual total assumption:
    # shift from Feb-Dec only, leave January unchanged. This is a timing proxy, not a tax calendar.
    io_weights=f.normalize({i:io_weights[i] if i else 0 for i in range(12)},1)
    for i,d in enumerate(rows):
        # Incremental reoneração spread by historical payroll receipts (cash timing provisional).
        d['status'] = 'FORECAST_2026-12-29_CORRECTION_CANDIDATE'
        d['rgps'] += reonera*rg_weights[i]
        d['iof'] -= iof_cut*io_weights[i]
        d['cbs'] += cbs_add*cbs_weights[i]
        f.totals(d)
    return rows,insurance,iof_cut,cbs_add
rows,ins,cut,add=candidate(); new=f.aggregate(rows)
write('monthly_candidate.csv',rows)
def delta(x,y): return x-y if y is not None else ''
bridge=[]
for k in list(dict.fromkeys([*rpf,'net_reconciliation'])):
    v26=z.get(k,0); v27=old.get(k,0); c=new.get(k,0)
    g26,g27=rpf.get(k,(None,None)); i26,i27=ifi.get(k,(None,None))
    bridge.append(dict(rubric=k,row_type='leaf' if k in f.LEAVES else 'subtotal_or_reconciliation',
      tracker_2026=v26,rpf_2026=g26,ifi_2026=i26,tracker_2027=v27,rpf_2027=g27,ifi_2027=i27,
      tracker_minus_rpf=delta(v27,g27),tracker_minus_ifi=delta(v27,i27),corrected_candidate_2027=c,
      correction=c-v27,candidate_minus_rpf=delta(c,g27),candidate_minus_ifi=delta(c,i27)))
write('full_rubric_bridge.csv',bridge)
# Source-reported subtotals preserve rounding; explicit reconciliation rather than fabricated lines.
blocks=['admin','rgps','nonadmin','additional_revenue','transfers']
bridge2=[]
for b,v in [('RPF',rpf),('IFI',ifi)]:
    for stage,t in [('frozen',old),('correction_candidate',new)]:
        s=0
        for k in blocks:
            if k not in v: continue
            val=(t.get(k,0)-v[k][1])*(-1 if k=='transfers' else 1);s+=val
            bridge2.append(dict(benchmark=b,stage=stage,component=k,contribution_to_net_gap=val))
        d=t['net']-v['net'][1]
        bridge2.append(dict(benchmark=b,stage=stage,component='published_rounding',contribution_to_net_gap=d-s))
        bridge2.append(dict(benchmark=b,stage=stage,component='NET_GAP',contribution_to_net_gap=d))
write('net_gap_bridge.csv',bridge2)
# Oil sensitivity: allocate RTN total by observed CGU component mix; do not treat CGU as RTN.
mix={}
for r in csv.DictReader((P/'cgu_oil_jan_nov_2026.csv').open()):
    k=r['component'];mix[k]=mix.get(k,0)+float(r['v'])
scaled={k:v*z['natural_resources']/sum(mix.values()) for k,v in mix.items()}
ngdp=A['gdp_2027']/A['gdp_2026']-1
def oil(brent26,brent27,fx,volume,transfer26,pe_elasticity=1):
    p=brent27/brent26
    growth={'royalties':p*(1+volume)*(1+fx),
       'special_participation':p**pe_elasticity*(1+volume)*(1+fx),
       'ppsa_partilha':p*(396/305)*(1+fx),
       'ppsa_aip':p*(1+volume)*(1+fx),'other':1+ngdp}
    rev={k:scaled[k]*growth[k] for k in scaled}
    sharing_base=['royalties','special_participation','other']
    # PPSA both series excluded from sharing proxy; validate legal and cash scope before promotion.
    transfer=transfer26*sum(rev[k] for k in sharing_base)/sum(scaled[k] for k in sharing_base)
    return rev,transfer
oil_s=[]
for label,b26,b27,fx,vol,t,pe in [
    ('house price; IFI 2026 base; no FX growth',96.3,63,0,.08,z['natural_resources_transfer'],1),
    ('house price; IFI 2026 base; FX +4.77%',96.3,63,.0477,.08,z['natural_resources_transfer'],1),
    ('same with Treasury 2026 transfer anchor',96.3,63,.0477,.08,92,1),
    ('same with more price sensitive special participation',96.3,63,.0477,.08,92,1.5),
    ('IFI 2027 price, otherwise same',96.3,87.7,.0477,.08,92,1),
    ('RPF prices and FX, otherwise same',92.3,95.23,5.34/5.19-1,.08,92,1)
]:
    rev,t27=oil(b26,b27,fx,vol,t,pe)
    g=sum(rev.values());net=g-t27;delta_=net-(old['natural_resources']-old['natural_resources_transfer'])
    oil_s.append(dict(scenario=label,brent26=b26,brent27=b27,fx_growth=fx,ordinary_volume_growth=vol,ppsa_volume_growth=396/305-1,
       transfer26=t,pe_price_elasticity=pe,**rev,gross=g,transfer27=t27,net=net,delta_vs_frozen_oil_net=delta_))
write('oil_sensitivities.csv',oil_s)
write('oil_2026_base_split.csv',[dict(component=k,cgu_jan_nov=mix[k],scaled_rtn_2026=scaled[k],share=mix[k]/sum(mix.values())) for k in sorted(mix)])
# Isolate parametric sensitivities around correction candidate; avoid summing overlapping cases.
s=[]
def add_s(label,net):
    s.append(dict(scenario=label,net_revenue=net,delta_vs_candidate=net-new['net'],gap_rpf=net-2826,gap_ifi=net-2783.3,
      implied_primary_at_conditional_expense=net-A['expense_2027_conditional_from_impulse']))
add_s('correction-only candidate',new['net'])
for label,updates,rf in [
    ('wage growth 7.5%',{'nominal_wage_growth':.075},12.6),
    ('wage growth 8%',{'nominal_wage_growth':.08},12.6),
    ('reonera alternative 10.3bn',{},10.3),
    ('consumption growth 7.5%',{'nominal_consumption_growth':.075},12.6),
    ('corporate atypicals sensitivity 11bn gross (not IFI equivalent)',{'gross_atypical_corporate_2026_proxy':11},12.6),
    ('dividends RPF 33bn',{'dividends_2027':33},12.6),
    ('Brent IFI 87.7, existing oil formula',{'oil_brent_2027':87.7,'oil_brent_2026':96.3},12.6),
    ('Brent RPF 95.23, existing oil formula',{'oil_brent_2027':95.23,'oil_brent_2026':92.3,'oil_fx_growth':5.34/5.19-1},12.6),
]:
    rr,*_=candidate({**A,**updates},rf);add_s(label,f.aggregate(rr)['net'])
add_s('add hypothetical full Sepia sale (budget only)',new['net']+22.4)
# Scenario only; benchmark CMO/RPF and IFI reference bases differ.
add_s('match RPF combined VAT+IOF receipts (not recommended)',new['net']+(754+92)-(new['vat_basket']+new['iof']))
write('sensitivities.csv',s)
for r in rows:
    assert math.isclose(r['net'],r['gross']-r['transfers'],abs_tol=1e-7)
assert math.isclose(new['net']-old['net'],12.6-cut+add,abs_tol=1e-6)
assert math.isclose(old['net'],2719.057523,abs_tol=1e-5)
print(json.dumps({'old_net':old['net'],'candidate_net':new['net'],'insurance_base':ins,'iof_reclassification':-cut,'cbs_reclassification':add,
'rgps_candidate':new['rgps'],'vat_candidate':new['vat_basket'],'iof_candidate':new['iof'],'oil_sensitivity':oil_s[1],'primary_conditional':new['net']-2858.2},indent=2))
