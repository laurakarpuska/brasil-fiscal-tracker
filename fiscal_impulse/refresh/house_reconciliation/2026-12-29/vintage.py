"""Compare any later integrated release without writing to either source release."""
from pathlib import Path
import sys, json, csv, argparse
from calibrate import IN,POL,read,check,js,allocate,eq,split,totals,R,E,B
from prepare import dump

def update(release,output):
    meta=js(release/'manifest.json')
    check(meta['latest_rtn_month']>='2026-11','rolling back the RTN is not allowed')
    raw=read(release/'monthly_plan.csv')
    for v in raw:
        check((v['month']<=meta['latest_rtn_month'])==(v['status']=='RTN_actual'),'mixed vintage')
    check(len(raw)==1944,'check expanded release schema')
    source=split(raw);old=split(read(IN/'monthly_plan.csv'))
    check(list(sorted(source))==list(sorted(old)),'forecast calendar mismatch')
    for m,v in source.items():
        calc=totals(v[R].copy(),v[E].copy())
        for block in v:
            for k,value in v[block].items():eq(calc[block][k],value,m+' '+k,1e-5)
    bridges=[];detail=[];profiles=[]
    ledger=read(release/'revenue_policy_2027.csv')
    for y,p in POL['years'].items():
        months=[m for m in source if m.startswith(y)]
        active=[m for m in months if m>meta['latest_rtn_month']]
        before=next(float(x['bottom-up primary']) for x in read(IN/'house_bridge.csv') if x['year']==y)
        after=sum(source[m][B]['primary'] for m in months)
        changes={k:sum(source[m][B]['primary']-old[m][B]['primary'] for m in sel) for k,sel in [('outturn_revision',[m for m in months if m not in active]),('projection_revision',active)]}
        target=p['primary_pct']*p['gdp']/100;adj=-p['rgps']-p['bpc']-p['revenue']
        revised=after+(adj if active else 0)
        bridges.append(dict(year=y,remaining_months=len(active),prior_bottom_up=before,current_bottom_up=after,**changes,approved_calibration=adj,applied_to_open_months=adj if active else 0,calibrated_or_actual=revised,original_forecast=target,required_change_or_outturn_gap=target-revised,treatment='Separate revision required before updating note' if active and abs(target-revised)>1e-5 else 'Open' if active else 'Closed. Preserve actual and show forecast error.'))
        rows=[r for r in raw if r['month'].startswith(y)]
        if active:
            plan,_,weight,_=allocate(rows,dict(POL,years={y:p}),ledger)
            # Archived CSVs round leaves and subtotals independently. Transfer the exact
            # leaf-induced deltas to the published totals, keeping rounding out of policy.
            base={m:totals(source[m][R].copy(),source[m][E].copy()) for m in active}
            for row in plan:
                m=row['month'];b=row['block'];k=row['rubric']
                if m in active and row['role'] in ('subtotal','total'):
                    row['calibration']=row['value_brl_bn']-base[m][b][k]
                    row['value_brl_bn']=row['bottom_up']+row['calibration']
            eq(sum(t['calibration'] for t in plan if t['block']==B),adj,'unrounded approved change')
            detail+=plan;profiles+=weight
        else:detail.extend(dict(r,bottom_up=r['value_brl_bn'],calibration=0) for r in rows)
    output.mkdir(parents=True,exist_ok=False)
    dump(output/'revision_bridge.csv',bridges);dump(output/'prospective_plan.csv',detail)
    if profiles:dump(output/'weights.csv',profiles)
    if meta.get('fuel_carryover_requires_update') or any(abs(x['required_change_or_outturn_gap'])>1e-5 for x in bridges if x['remaining_months']):
        raise ValueError('Revision isolated. See revision_bridge.csv and fuel carryover. The signed-off publication has not been replaced.')
    return bridges
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('release',type=Path);a.add_argument('new_output',type=Path)
    args=a.parse_args();print(update(args.release,args.new_output))
