"""House vintage. Amounts in R$bn, ratios in percentage points, monthly flows additive."""
from pathlib import Path
import calendar, csv, json, math, sys, shutil
from collections import defaultdict
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string as ci
from prepare import dump
HERE=Path(__file__).resolve().parent
IN=HERE/'inputs'
LEG=HERE/'legacy'
def js(f):return json.loads(f.read_text())
def read(f):
    with f.open(encoding='utf-8-sig') as s:return list(csv.DictReader(s))
def check(ok,why):
    if not ok:raise ValueError(why)
def eq(x,y,why,tol=1e-8):
    check(math.isclose(x,y,rel_tol=0,abs_tol=tol),f'{why}: {x} vs {y}')
POL=js(HERE/'policy.json')
CFG=js(IN/'assumptions.json')
R='revenue';E='expenditure';B='balance'
IR='irpf irpj irrf_labor irrf_capital irrf_external irrf_other'.split()
VAT='ipi cofins pis cbs selective'.split()
ADM=IR+VAT+'import csll iof other_rfb cide'.split()
NON='concessions dividends pss natural_resources own_revenue salary_education fgts other_nonrfb'.split()
SHARE='fpe_fpm_ipi regional_funds salary_education_transfer natural_resources_transfer cide_transfer other_transfer'.split()
OTHER='abono bpc extraordinary fundeb fcdf leg_jud kandir judicial_occ ordinary_subsidies ipi_is_compensation other_mandatory'.split()
FLOW='flow_staff bolsa_familia flow_health flow_education flow_other'.split()
DISC='disc_health disc_education disc_defense disc_transport disc_admin disc_science disc_security disc_assistance disc_other'.split()
TEMP='export atyp install relief cancel divdev deposits balances concessions other_rev'.split()
SPEND='extra election aid other_exp'.split()
FIN='div claimcash other_fin'.split()
AVG=['gap','price','ref']
KEYS='gdp rev expense primary cycle oil export atyp install relief cancel divdev deposits balances concessions other_rev extra election aid other_exp cal div claimcash other_fin credit cash_bridge gap price ref roy reclass bridge struct demand cycle_base temporary_revenue temporary_expense recurring_revenue recurring_expense'.split()
IMP=['headline_impulse_pp','structural_impulse_pp','demand_impulse_pp']
BAL=['primary','struct','demand']
PRIOR=[None,0,1,2,1,4]
def totals(r,e):
    for k,ks in [('admin',ADM),('nonadmin',NON),('transfers',SHARE),('ir_total',IR),('vat_basket',VAT),('irpj_csll',['irpj','csll'])]:
        r[k]=sum(r[x] for x in ks)
    r['gross']=r['admin']+r['nonadmin']+r['incentives']+r['rgps']
    r['net']=r['gross']-r['transfers']+r['net_reconciliation']
    r['natural_resources_net']=r['natural_resources']-r['natural_resources_transfer']
    r['vat_iof_combined']=r['vat_basket']+r['iof']
    for k,ks in [('other_mand_total',OTHER),('flow_total',FLOW),('discretionary',DISC)]:
        e[k]=sum(e[x] for x in ks)
    e['total']=sum(e[k] for k in ['rgps','personnel','other_mand_total','flow_total','discretionary','unallocated'])
    return {R:r,E:e,B:{'primary':r['net']-e['total']}}
def split(plan):
    d=defaultdict(lambda:{R:{},E:{},B:{}})
    for a in plan:
        target=d[a['month']][a['block']]
        check(a['rubric'] not in target,'duplicate budget cell')
        target[a['rubric']]=float(a['value_brl_bn'])
    return d
def allocate(plan,policy,ledger):
    """A fixed envelope per driver. Weights are zero for outturns, tax policy overlays and courts."""
    original=split(plan)
    actual={r['month'] for r in plan if r['status']=='RTN_actual'}
    check(all((a['status']=='RTN_actual')==(a['month'] in actual) for a in plan),'mixed outturn and forecast')
    adj=defaultdict(float); weights=[]; revs=[]
    for year,p in policy['years'].items():
        months=[m for m in sorted(original) if m.startswith(year)]
        future=[m for m in months if m not in actual]
        check(len(months)==12,'missing month')
        if not future:raise ValueError('Closed year: archive actual, do not calibrate it')
        # Preserve February CBS/IS start, legacy VAT runoff and tax-specific seasonal timing.
        # Remove explicit policy increments before forming weights on 2027 baseline cash.
        for driver,block in [('revenue',R),('rgps',E),('bpc',E)]:
            candidates=[]
            for m in future:
                s=int(m[-2:]);d=original[m][block]
                if block==R:
                    for k,h in policy['taxes'].items():
                        ov=sum(float(a['amount_brl_bn'])/(int(a['last_month'])-int(a['first_month'])+1)
                               for a in ledger if a['target']==k and int(a['first_month'])<=s<=int(a['last_month'])) if year=='2027' else 0.
                        taxbase=max(0.,d[k]-ov)
                        candidates.append((m,k,taxbase,h['elasticity'],h['base']))
                else:
                    # Embedded payment schedule including the RGPS bonus, no BPC 13th instalment.
                    candidates.append((m,driver,d[driver]-d[driver+'_judicial'],1,'Ordinary benefit cash'))
            total=sum(b*eps for m,k,b,eps,base in candidates)
            check(total>0,'no eligible calibration base')
            for m,k,b,eps,base in candidates:
                weight=b*eps/total;delta=(-1 if block==R else 1)*p[driver]*weight
                adj[m,block,k]=delta
                weights.append(dict(month=m,driver=driver,block=block,rubric=k,base=base,eligible_brl_bn=b,elasticity=eps,weight=weight,adjustment_brl_bn=delta))
        old=sum(original[m][B]['primary'] for m in months)
        target=p['primary_pct']*p['gdp']/100
        rem=target-(old-p['revenue']-p['rgps']-p['bpc'])
        revs.append(dict(year=year,original=old,revenue=-p['revenue'],rgps=-p['rgps'],bpc=-p['bpc'],target=target,anchor_minus_calibrated=rem))
    cal={}
    for m,d in original.items():
        if m in actual:cal[m]=d;continue
        cal[m]=totals(*[{k:v+adj[m,block,k] for k,v in d[block].items()} for block in (R,E)])
    out=[]
    for r in plan:
        v=cal[r['month']][r['block']][r['rubric']];b=float(r['value_brl_bn'])
        out.append(dict(r,value_brl_bn=v,bottom_up=b,calibration=v-b))
    groups=defaultdict(list)
    for r in out: groups[r['month'][:4],r['block'],r['rubric'],r['role']].append(r)
    annual=[]
    for (year,block,k,role),g in groups.items():
        ac=[x for x in g if x['status']=='RTN_actual'];fc=[x for x in g if x not in ac]
        annual.append(dict(year=year,block=block,rubric=k,role=role,annual=sum(x['value_brl_bn'] for x in g),bottom_up=sum(x['bottom_up'] for x in g),calibration=sum(x['calibration'] for x in g),official_actual=sum(x['value_brl_bn'] for x in ac),forecast=sum(x['value_brl_bn'] for x in fc),official_months=len(ac)))
    return out,annual,weights,revs
def dynamics(z,pol,macro=None):
    h=macro or z
    u=math.exp(-pol['revenue_elasticity']*h['gap']/100)
    z['cycle']=z['cycle_base']*(1-u)
    z['oil']=z['roy']*(u-(h['ref']/h['price'])**pol['oil_elasticity'])
    z['bridge']=z['primary']-z['rev']+z['expense']
    z['temporary_revenue']=sum(z[k] for k in TEMP)
    z['temporary_expense']=sum(z[k] for k in SPEND)
    z['recurring_revenue']=z['rev']-z['reclass']-z['cycle']-z['oil']-z['temporary_revenue']
    z['recurring_expense']=z['expense']-z['reclass']-z['temporary_expense']+z['cal']
    z['struct']=z['recurring_revenue']-z['recurring_expense']+z['bridge']
    z['demand']=z['primary']+z['cash_bridge']-z['cycle']-z['oil']-sum(z[k] for k in FIN)-pol['beta']*(z['credit']-pol['credit_reference']*z['gdp'])
    return z
def share(x,k):return 100*x[k]/x['gdp']
def group(rows):
    return {k:math.fsum(r[k] for r in rows)/(len(rows) if k in AVG else 1) for k in KEYS}
def spread(rows,k,amount,weights):
    check(len(rows)==len(weights) and sum(weights)>0,'profile '+k)
    for d,w in zip(rows,weights):d[k]=amount*w/sum(weights)
def monthly(cal,pol,legacy,old):
    """Actual fiscal flows, explicit classification estimates and the independent STN comparison."""
    cash=split(cal); repl=read(IN/'monthly_scenarios.csv')
    wb=load_workbook(legacy/'Brasil_Impulso_Fiscal_12m.xlsx',data_only=True,read_only=True)
    hist={r[1].strftime('%Y-%m'):r for r in wb['Monthly'].values if hasattr(r[1],'strftime')};wb.close()
    def val(m,c):return (hist[m][ci(c)-1] or 0)/1000
    cond={a['Year']:float(a['New BRL bn']) for a in read(IN/'conditional_decomposition.csv') if a['Treatment'].startswith('Fixed') and a['Measure']=='rev'}
    ytd=old['followup']['ytd'];selected=old['followup']['selected']
    profiles={};annual=[]
    for j,name in enumerate(old['annual_titles']):
        y=name[:4];sy=int(y);own='Own' in name
        prior=old['annual_scenarios'][j];ds=[]
        if j<2:
            for no in range(1,13):
                m=f'{y}-{no:02}'
                x={k:0. for k in KEYS};x.update(month=m,status='Historical | BCB primary + RTN cash',scenario=name)
                for k,c in dict(rev='E',expense='AW',primary='C',atyp='BQ',divdev='BR',deposits='BS',balances='BT',concessions='BU',cancel='BV',extra='BK',election='AJ',aid='AK',cal='CE',div='AP',credit='O',roy='U',claimcash='CM',cash_bridge='BP').items():x[k]=val(m,c)
                x['other_exp']=sum(val(m,c) for c in ['CB','CC','CD'])-val(m,'CQ')
                x['other_fin']=val(m,'CL')+val(m,'CN')
                x['cycle_base']=x['rev']
                for k in AVG:x[k]=prior[k]
                ds.append(x)
            spread(ds,'gdp',prior['gdp'],[calendar.monthrange(sy,i)[1] for i in range(1,13)])
        else:
            for a in repl:
                if a['scenario']!=name:continue
                x={k:float(a.get(k,0)) for k in KEYS};m=a['month']
                x.update(month=m,scenario=name,status='Treasury | annual scenario, monthly profile')
                if own:
                    d=cash[m];e=d[E];r=d[R]
                    x.update(rev=r['net'],expense=e['total'],primary=d[B]['primary'],reclass=e['ipi_is_compensation'],div=r['dividends'],extra=e['extraordinary'],election=e['election_funding'],status='RTN actual | adjustments estimated' if m<=max(o['month'] for o in cal if o['status']=='RTN_actual') else 'House forecast')
                    if sy==2026:
                        x['roy']=selected[m]/1000
                        for key,c in dict(atyp='AC',install='AE',relief='AF',cancel='AD',claimcash='CM').items():x[key]=val(m,c)
                elif sy==2026:
                    # Treasury 2026 uses the same published RTN observations, with its own December forecast.
                    if m<'2026-12':
                        x['extra']=cash[m][E]['extraordinary'];x['election']=cash[m][E]['election_funding']
                    x['primary']=x['rev']-x['expense']
                ds.append(x)
            if sy==2026:
                for k in ['credit','divdev']:
                    if k=='credit':
                        prev=0
                        for x in ds[:len(ytd)]:
                            now=ytd[x['month']]/1000;x[k]=now-prev;prev=now
                        rest=ds[len(ytd):]
                        spread(rest,k,(pol['years'][y][k] if own else prior[k])-prev,[val(x['month'],'O') for x in rest])
                    else:
                        amt=sum(x['div'] for x in ds)-pol['dividend_reference'] if own else prior[k]
                        spread(ds,k,amt,[max(0,x['div']) for x in ds])
                if own:
                    # CGU export duty through November, plus the December nowcast.
                    full=js(IN/'revenue_drivers.json')['oil_export_2026_proxy']
                    dec=pol['december_export'];spread(ds[:11],'export',full-dec,[val(x['month'],'AB') for x in ds[:11]]);ds[-1]['export']=dec
                else:
                    for k in ['extra','election']: ds[-1][k]=prior[k]-sum(x[k] for x in ds[:-1])
                for x in ds[:10]:x['aid']=val(x['month'],'AK')
                ds[10]['aid']=next(float(o['Actual'])/1000 for o in read(IN/'actual_updates.csv') if o['Monthly column']=='AK' and o['Month']=='2026-11')
                ds[-1]['aid']=prior['aid']-sum(x['aid'] for x in ds[:-1])
            if own:
                # Freeze the pre-existing cycle exposure. No second output shock from calibration.
                spread(ds,'cycle_base',cond[y]-prior['reclass'],[cash[x['month']][R]['net']-x['reclass']-sum(a['calibration'] for a in cal if a['month']==x['month'] and a['block']==R and a['rubric']=='net') for x in ds])
            else:
                for x in ds:x['cycle_base']=x['rev']-x['reclass']
        macro=group(ds)
        for x in ds:dynamics(x,pol,macro)
        z=group(ds);z.update(scenario=name,month=y+'-12',status='Historical' if j<2 else 'House' if own else 'Treasury')
        if j<2:
            for k,v in prior.items():eq(z[k],v,'historical '+name+' '+k,1e-6)
        for col,k in zip(IMP,BAL):z[col]=None if j==0 else share(annual[PRIOR[j]],k)-share(z,k)
        profiles[name]=ds;annual.append(z)
    return profiles,annual

def rolling(profiles,old,pol):
    # Keep published historic 12m windows. The first new point is a conditional cash reading.
    prev={r[0]:r[1:] for r in old['rolling']}
    names=['headline_pct_gdp','structural_pct_gdp','demand_equivalent_pct_gdp']+IMP
    out=[]
    for s in ('Own','Treasury'):
        last={k:v for k,v in prev.items() if k>='2024-01'}
        chain=profiles['2025A']+profiles['2026E '+s]+profiles['2027E '+s]
        for i in range(12,len(chain)):
            m=chain[i]['month']
            if m in prev:continue
            z=group(chain[i-11:i+1])
            if m=='2026-11':
                # The final historical month of 2025 belongs on the same above-line basis.
                z['primary']=z['rev']-z['expense'];z['cash_bridge']=0.
                z['gdp']=next(float(a['value_brl_mn'])/1000 for a in read(IN/'source_bcb_gdp.csv') if a['period']==m)
                eq(z['primary'],old['followup']['rtn_12m'][0],'November RTN cash window')
            dynamics(z,pol)
            vals=[share(z,k) for k in BAL];q=last[str(int(m[:4])-1)+m[4:]]
            last[m]=vals+[a-b for a,b in zip(q,vals)]
        for m,v in sorted(last.items()):
            row=dict(scenario=s,period=m,**dict(zip(names,v)))
            row['status']='Historical tracker | includes auxiliary estimates' if m in prev else ('November RTN | BCB pending, modeled adjustments' if m=='2026-11' else 'Conditional forecast')
            out.append(row)
    return out

def tables(annual,pol,out):
    for fname,keys,sgns,measure in [('Table_1_structural.csv',['cycle','oil']+TEMP+SPEND+['cal'],{k:-1 for k in SPEND},'struct'),
                  ('Table_2_demand.csv',['cycle','oil','cash_bridge']+FIN+['credit'],{'cash_bridge':-1,'credit':pol['beta']},'demand')]:
        src=read(IN/fname); cols=list(src[0])[1:]
        rows=[dict(Component=r['Component']) for r in src]
        check(cols==[d['scenario'] for d in annual],'scenario mapping')
        for i,(c,z) in enumerate(zip(cols,annual)):
            prefix=[z['gdp']]+[share(z,k) for k in ('rev','expense','bridge','primary')]
            if i:
                base=annual[PRIOR[i]]
                diff=[z[IMP[0]]]+[(share(z,k)-share(base,k))*sgns.get(k,1) for k in keys]
                change=share(base,measure)-share(z,measure)
                values=prefix+diff+[share(z,measure),change,change-sum(diff)]
            else:values=prefix+['NaN']*(1+len(keys))+[share(z,measure),'NaN','NaN']
            for row,v in zip(rows,values,strict=True):row[c]=v
        dump(out/fname,rows)

def build(out):
    out.mkdir(exist_ok=True,parents=True)
    old=js(LEG/'review_results.json')
    plan,by,weights,rev=allocate(read(IN/'precise.csv'),POL,read(IN/'revenue_policy_2027.csv'))
    dump(out/'anchor_bridge.csv',rev)
    for a in rev:eq(a['anchor_minus_calibrated'],0,'Vintage changed. See anchor_bridge.csv. Review explicit revisions before publication.',1e-6)
    profiles,annual=monthly(plan,POL,LEG,old)
    tables(annual,POL,out)
    for name,rows in [('annual',annual),('monthly_scenarios',sum(profiles.values(),[])),('rolling',rolling(profiles,old,POL)),('monthly_plan',plan),('annual_by_rubric',by),('weights',weights)]:
        dump(out/(name+'.csv'),rows)
    shutil.copyfile(HERE/'policy.json',out/'policy.json')
    return annual
if __name__=='__main__':
    for a in build(Path(sys.argv[1])):print(a['scenario'],a['primary'],a['structural_impulse_pp'],a['demand_impulse_pp'])
