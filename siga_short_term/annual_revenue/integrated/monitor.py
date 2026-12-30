"""On each RTN workbook vintage, archive unified actuals, errors and rolling forecasts.
No annual target plugging; no retroactive edit. Same workbook hash is idempotent.
"""
import argparse,hashlib,json,tempfile,sys
from datetime import datetime,timezone
from pathlib import Path
import model as m
from update_release import fetch,CATALOG
def key(r):return (r['month'],r['block'],r['rubric'])
def annualkey(r):return (r['year'],r['block'],r['rubric'])
def diff(a,b):
    a,b=m.number(a),m.number(b)
    return None if a is None or b is None else a-b
def impact(block,k,delta):
    if delta is None:return None
    if block=='revenue':return -delta if k in m.TRANS else delta
    if block=='expenditure':return -delta
    return delta
def compare(previous,current,frozen,asof,prior_vintage='2026-12-29'):
    """Score actual against last available pre-release plan; freeze original comparison too."""
    old={key(r):r for r in previous};orig={key(r):r for r in frozen}
    out=[]
    for r in current:
        if r['status']!='RTN_actual':continue
        p=old[key(r)];f=orig[key(r)]
        a=m.number(r['value_brl_bn']);pv=m.number(p['value_brl_bn'])
        kind='historical_revision' if p['status']=='RTN_actual' else 'preliminary_to_official' if p['status'].startswith('PRELIMINARY') else 'forecast_error'
        delta=diff(a,pv);origdelta=diff(a,f['value_brl_bn'])
        # Memo/subtotals overlap; only leaves, plus headline total/balance, have signed impact.
        signed=impact(r['block'],r['rubric'],delta) if r['role']=='leaf' or r['rubric'] in ('net','total','primary') else None
        out.append(dict(asof=asof,previous_vintage=prior_vintage,month=r['month'],block=r['block'],rubric=r['rubric'],role=r['role'],comparison_type=kind if delta is not None else 'not_separately_identified',prior_month_value=pv,official_actual=a,actual_minus_prior=delta,primary_effect_if_leaf_or_headline=signed,primary_effect_pp_gdp=signed*100/m.D['gdp_'+r['month'][:4]] if signed is not None else None,frozen_initial_value=f['value_brl_bn'],actual_minus_initial=origdelta))
    return out
def revisions(previous,current):
    old={key(r):r for r in previous};groups={}
    for r in current:groups.setdefault((r['month'][:4],r['block'],r['rubric'],r['role']),[]).append(r)
    result=[]
    for (y,b,k,role),rs in groups.items():
        prior=[old[key(r)] for r in rs]
        actualized=[r if r['status']=='RTN_actual' else p for r,p in zip(rs,prior)]
        def val(rows):
            x=[m.number(r['value_brl_bn']) for r in rows]
            return None if any(v is None for v in x) else sum(x)
        a,before,mech=val(rs),val(prior),val(actualized)
        delta=diff(a,before);data=diff(mech,before);rebase=diff(a,mech)
        if all(v is not None for v in (delta,data,rebase)):assert abs(delta-data-rebase)<1e-5
        result.append(dict(year=y,block=b,rubric=k,role=role,prior_annual=before,prior_annual_replaced_with_new_actuals=mech,rolling_annual=a,total_revision=delta,actuals_and_data_revision=data,future_month_rebase_or_assumption_change=rebase))
    return result
def run(raw,source,asof,modified=None,release_root=None,driver_override=None):
    root=Path(release_root or m.P/'releases'); root.mkdir(parents=True,exist_ok=True)
    sha=hashlib.sha256(raw).hexdigest()
    approved=json.loads((m.P/'inputs/approved_overrides.json').read_text())
    d={**m.D,**approved.get('expense',{}),**(driver_override or {})}
    a={**m.A,**approved.get('revenue',{})}
    # Explicitly synchronize macro denominator between the working revenue and expenditure modules.
    d.update({k:a[k] for k in ('gdp_2026','gdp_2027')})
    ledger=m.load(m.P/'inputs/reviewed_revenue_policy_2027.csv')
    # Archive assumptions separately if explicitly updated with same official workbook.
    fingerprint=hashlib.sha256(json.dumps({'expense':d,'revenue':a,'ledger':ledger},sort_keys=True).encode()).hexdigest()
    for meta in root.glob('*/manifest.json'):
        data=json.loads(meta.read_text())
        if data['workbook_sha256']==sha and data['assumption_sha256']==fingerprint:
            print('Already archived',meta.parent.name);return None
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'rtn.xlsx';p.write_bytes(raw)
        ar={r['month']:r for r in m.read_rtn(p) if '2026-01'<=r['month']<='2027-12'}
        assert all(r['status']=='RTN_actual' for r in ar.values())
        ae={k:v for k,v in m.expense_actual(m.extract_detail(p)).items() if '2026-01'<=k<='2027-12'}
    if set(ar)!=set(ae) or not ar:raise ValueError('Mismatched official month coverage')
    last=max(ar)
    if last<='2026-10' and not driver_override and not approved.get('expense') and not approved.get('revenue') and ledger==m.load(m.ROOT/'inputs/policy_2027.csv'): print('Detailed RTN remains October:',last);return None
    frozen=m.load(m.P/'vintages/2026-12-29/monthly_plan.csv')
    metas=[(json.loads(p.read_text()),p.parent) for p in root.glob('*/manifest.json')]
    if metas:
        prevmeta,prevdir=max(metas,key=lambda q:q[0]['archived_utc'])
        # An older workbook must not roll back actual coverage.
        if last<prevmeta['latest_rtn_month']:raise ValueError('Official workbook is older than latest archived release; refusing rollback')
        previous=m.load(prevdir/'monthly_plan.csv');prior=prevdir.name
    else:previous=frozen;prior='2026-12-29'
    dest=root/f'{last}_{asof}_{sha[:12]}_{fingerprint[:8]}'
    if dest.exists():raise ValueError('Release already exists')
    with tempfile.TemporaryDirectory(dir=root) as t:
        p=Path(t)/'release';p.mkdir()
        # Keep original frozen vintages reproducible. New bottom-up summaries
        # compare to the approved call without feeding it into the projection.
        reference=json.loads((m.P.parents[2]/'fiscal_impulse/refresh/house_reconciliation/2026-12-29/policy.json').read_text())['years']
        current,annual=m.create(p,ar,ae,d,a,ledger,reference=reference)
        m.write(p/'monthly_errors.csv',compare(previous,current,frozen,asof,prior))
        m.write(p/'annual_revision_bridge.csv',revisions(previous,current))
        m.write(p/'rtn_revenue_actuals.csv',list(ar.values()))
        m.write(p/'rtn_expense_actuals.csv',list(ae.values()))
        (p/'expense_drivers.json').write_text(json.dumps(d,indent=2)+'\n')
        (p/'revenue_drivers.json').write_text(json.dumps(a,indent=2)+'\n')
        m.write(p/'revenue_policy_2027.csv',ledger)
        (p/'manifest.json').write_text(json.dumps(dict(asof=asof,archived_utc=datetime.now(timezone.utc).isoformat(),latest_rtn_month=last,workbook_sha256=sha,assumption_sha256=fingerprint,source=source,source_modified=modified,previous_vintage=prior,fuel_carryover_requires_update=last>='2026-12' and d['fuel_2026_full_year_override'] is None,official_house_forecast_unchanged=True),indent=2)+'\n')
        p.rename(dest)
    print('Archived unified release',dest);return dest
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--xlsx',type=Path);p.add_argument('--asof',default=datetime.now(timezone.utc).date().isoformat());p.add_argument('--expense-overrides',type=Path,help='JSON of explicitly reviewed expense assumptions, e.g. verified full-year fuel payments; commit persistent changes to approved_overrides.json');args=p.parse_args()
    overrides=json.loads(args.expense_overrides.read_text()) if args.expense_overrides else None
    if args.xlsx:run(args.xlsx.read_bytes(),str(args.xlsx),args.asof,driver_override=overrides)
    else:
        cat=json.loads(fetch(CATALOG))['result']
        res=next(x for x in cat['resources'] if 'Série Histórica - Mensal' in x['name'])
        run(fetch(res['url']),res['url'],args.asof,res.get('last_modified'),driver_override=overrides)
