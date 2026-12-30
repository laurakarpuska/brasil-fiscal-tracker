"""Apply the signed house policy to a fresh *uncalibrated* RTN vintage.

BRL bn, positive revisions improve the primary. Treat closed years as outturns.
Use the original tax and benefit weights and the original cycle transformation.
"""
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIGNED = ROOT / "fiscal_impulse/refresh/house_reconciliation/2026-12-29"
STORE = ROOT / "fiscal_refresh/sources/house"
sys.path.append(str(SIGNED))
import calibrate as c
from calibrate import R, E, B, check, eq, read, js, dump

POLICY_SHA = "a1098e8c4e5e566279db5bf645d83cdc5e02a261692ce4a2673918bada613185"
SCENARIO_SHA = "8d3937cca6f5fcaffa3917712f972ae9aa76bf1f415e7345e53bb8bb0a67b94b"
# Change this schema tag on an intentional change to the roll-forward logic.
SCHEMA = "v1"
TOL = 1e-6  # R$1,000, the precision of the approved tax amounts


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def policy():
    check(digest(SIGNED/'policy.json') == POLICY_SHA, "Unreviewed calibration change")
    check(digest(SIGNED/'publish/monthly_scenarios.csv') == SCENARIO_SHA, "Scenario vintage changed")
    return js(SIGNED/'policy.json')


def name(release):
    return f"{release.name}_{POLICY_SHA[:10]}_{SCHEMA}"


def precise(release, book, model):
    """Recover the published leaves at full precision. Reject stale or double-adjusted input."""
    meta = js(release/'manifest.json')
    check(digest(book) == meta['workbook_sha256'], "Integrated/RTN hash mismatch")
    a,d = [js(release/(k+'_drivers.json')) for k in ('revenue','expense')]
    ledger = read(release/'revenue_policy_2027.csv')
    stamp = json.dumps(dict(expense=d,revenue=a,ledger=ledger),sort_keys=True).encode()
    check(hashlib.sha256(stamp).hexdigest() == meta['assumption_sha256'], "Integrated drivers changed")
    for y,p in policy()['years'].items():
        for drivers in (a,d):
            eq(drivers['gdp_'+y],p['gdp'],'Reconcile a GDP revision before promotion')
    ar = {r['month']:r for r in model.read_rtn(book) if '2026-01'<=r['month']<='2027-12'}
    ae = {k:v for k,v in model.expense_actual(model.extract_detail(book)).items() if '2026-01'<=k<='2027-12'}
    revenues,expenses,_ = model.projection(ar,ae,d,a,ledger)
    raw = model.dashboard_long(revenues,expenses)
    for old,row in zip(read(release/'monthly_plan.csv'),raw,strict=True):
        check('calibration' not in old and all(old[k]==row[k] for k in ('month','block','rubric','role','status')),
              'Invalid bottom-up plan or repeated calibration')
        eq(round(row['value_brl_bn'],6),float(old['value_brl_bn']),'Archived monthly plan mismatch')
    return raw,ledger


def reconcile(raw,cutoff,ledger):
    pol = policy()
    check('2026-11'<=cutoff<='2027-12', 'RTN outside reviewed horizon')
    ref = read(SIGNED/'inputs/precise.csv')
    for r,b in zip(raw,ref,strict=True):
        check(all(r[k]==b[k] for k in ('month','block','rubric','role')) and 'calibration' not in r,
              'Schema change or repeated calibration')
        check((r['status']=='RTN_actual')==(r['month']<=cutoff), 'Mixed official and forecast coverage')
    cash,base = c.split(raw),c.split(ref)
    for m,t in cash.items():
        expected = c.totals(t[R].copy(),t[E].copy())
        for k in t:
            for field,v in t[k].items():
                eq(v,expected[k][field],m+' '+field,TOL)
    active,bridge = {},[]
    for year,p in pol['years'].items():
        months = [m for m in cash if m.startswith(year)]
        n = sum(m>cutoff for m in months)
        old = sum(base[m][B]['primary'] for m in months)
        new = sum(cash[m][B]['primary'] for m in months)
        observed,forecast = [sum(cash[m][B]['primary']-base[m][B]['primary']
                                 for m in months if (m<=cutoff)==is_actual) for is_actual in (True,False)]
        eq(old+observed+forecast,new,'Bottom-up revision bridge')
        target = p['primary_pct']*p['gdp']/100
        approved = -p['revenue']-p['rgps']-p['bpc']
        eq(old+approved,target,'Original policy no longer ties',TOL)
        revision = target-new-approved if n else 0.
        if abs(revision)<=TOL:
            revision = 0.
        # Keep the approved parameters unchanged. Only the separate RTN revision
        # passes through eligible recurring taxes, never credit, one-offs or benefits.
        if n:
            active[year] = dict(p,revenue=p['revenue']-revision)
        bridge.append(dict(year=year,remaining_months=n,prior_bottom_up=old,
            outturn_revision=observed,projection_revision=forecast,current_bottom_up=new,
            approved_tax=-p['revenue'],approved_rgps=-p['rgps'],approved_bpc=-p['bpc'],
            approved_calibration=approved,applied_to_open_months=approved if n else 0.,
            revision_primary=revision,original_forecast=target))
    plan,by,weights,_ = c.allocate(raw,dict(pol,years=active),ledger)
    for row in plan:
        if row['status']=='RTN_actual':
            check(row['calibration']==0 and row['value_brl_bn']==row['bottom_up'],'Actual changed')
        if row['role']=='leaf' and row['calibration']:
            check((row['block']==R and row['rubric'] in pol['taxes']) or
                  (row['block']==E and row['rubric'] in ('rgps','bpc')), 'Non-eligible calibration')
    for w in weights:
        check(w['month']>cutoff and w['weight']>=0 and
              w['eligible_brl_bn']+w['adjustment_brl_bn']>=-TOL,'Invalid residual or benefit/tax base')
    for b in bridge:
        year = b['year']
        lines = {(x['block'],x['rubric']):x for x in by if x['year']==year}
        total = lines[B,'primary']['annual']
        eq(total,lines[R,'net']['annual']-lines[E,'total']['annual'],'Annual cash')
        eq(total,b['current_bottom_up']+b['applied_to_open_months']+b['revision_primary'],'House bridge')
        if b['remaining_months']:
            eq(total,b['original_forecast'],'Open-year anchor',TOL)
            for block,k,v in [(R,'net',b['approved_tax']+b['revision_primary']),
                              (E,'rgps',-b['approved_rgps']),(E,'bpc',-b['approved_bpc'])]:
                eq(lines[block,k]['calibration'],v,'Envelope '+k)
        b.update(calibrated_or_actual=total,minus_forecast=total-b['original_forecast'],
                 status='OPEN' if b['remaining_months'] else 'CLOSED_RTN')
    return plan,by,weights,bridge


def scenarios(plan,cutoff):
    """Recompute house flows, balances and impulses. Keep STN and signed macro inputs fixed."""
    pol = policy()
    cash = c.split(plan)
    rows = read(SIGNED/'publish/monthly_scenarios.csv')
    monthly,annual = [],[]
    for i,src in enumerate(read(SIGNED/'publish/annual.csv')):
        scenario = src['scenario']
        ds = [dict(x,**{k:float(x[k]) for k in c.KEYS}) for x in rows if x['scenario']==scenario]
        check(len(ds)==12,'Incomplete scenario')
        own = 'Own' in scenario
        if own:
            for x in ds:
                m = x['month']
                r,e = cash[m][R],cash[m][E]
                x.update(rev=r['net'],expense=e['total'],primary=cash[m][B]['primary'],
                         reclass=e['ipi_is_compensation'],div=r['dividends'],
                         extra=e['extraordinary'],election=e['election_funding'],
                         status='RTN actual | adjustments estimated' if m<=cutoff else 'House forecast')
            if scenario.startswith('2026'):
                c.spread(ds,'divdev',sum(x['div'] for x in ds)-pol['dividend_reference'],
                         [max(0.,x['div']) for x in ds])
        macro = c.group(ds)
        for x in ds:
            c.dynamics(x,pol,macro)
        z = c.group(ds)
        z.update(scenario=scenario,month=src['month'],status=src['status'])
        if own:
            if src['month']<=cutoff:
                z['status']='RTN actual | adjustments estimated'
            eq(z['bridge'],0,'Unexplained primary residual',TOL)
            for k in ('cycle','oil','credit'):
                eq(z[k],float(src[k]),'Signed assumption '+k)
        for col,k in zip(c.IMP,c.BAL):
            z[col] = None if i==0 else c.share(annual[c.PRIOR[i]],k)-c.share(z,k)
        annual.append(z)
        monthly.extend(ds)
    return monthly,annual


def build(release,book,out,model):
    meta = js(release/'manifest.json')
    cutoff = meta['latest_rtn_month']
    raw,ledger = precise(release,book,model)
    plan,by,weights,bridge = reconcile(raw,cutoff,ledger)
    monthly,annual = scenarios(plan,cutoff)
    out.mkdir(parents=True)
    for key,rows in [('monthly_plan',plan),('annual_by_rubric',by),('revision_bridge',bridge),
                     ('monthly_scenarios',monthly),('annual',annual),('weights',weights)]:
        target = out/(key+'.csv')
        if rows:
            dump(target,rows)
        else:
            target.write_text((SIGNED/'publish/weights.csv').read_text().splitlines()[0]+'\n')
    c.tables(annual,policy(),out)
    shutil.copyfile(SIGNED/'policy.json',out/'policy.json')
    shutil.copyfile(release/'revenue_drivers.json',out/'revenue_drivers.json')
    if release.name == policy()["release"]:
        meta["source"] = "fiscal_impulse/refresh/source_snapshots/2026-12-29-rtn-nov/rtn.xlsx"
    meta.update(integrated_release=release.name,policy_sha256=POLICY_SHA,schema=SCHEMA,
                conditional_adjustments_as_of=policy()['as_of'],
                checksums={p.name:digest(p) for p in sorted(out.iterdir())})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    return bridge


def check_archive(folder):
    meta = js(folder/'manifest.json')
    check(meta['policy_sha256']==POLICY_SHA and meta['schema']==SCHEMA,'House policy mismatch')
    check(meta['checksums']=={p.name:digest(p) for p in sorted(folder.iterdir()) if p.name!='manifest.json'},
          'Archived house vintage changed')
