"""Independent publication gates. No Python assert is used for a release decision."""
from pathlib import Path
import csv, math, json, shutil, tempfile, hashlib, re, copy
from collections import Counter, defaultdict
from calibrate import (HERE,IN,LEG,read,js,eq,check,split,totals,share,ADM,IR,VAT,NON,SHARE,OTHER,FLOW,DISC,
                       BAL,KEYS,AVG,IMP,PRIOR,R,E,B,TEMP,SPEND,FIN,CFG,POL)
from prepare import dump
import check_debt, note
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def numbers(p):
    def parse(x):
        if x=='':return None
        try:return float(x)
        except ValueError:return x
    return [{k:v if k in ('year','month','period') else parse(v) for k,v in r.items()} for r in read(p)]
def base(p):
    pol=js(p/'policy.json')
    for k in ['beta','credit_reference','revenue_elasticity','oil_elasticity']:eq(pol[k],CFG[k],'fixed coefficient '+k)
    eq(pol['beta'],.46,'BNDES')
    check(pol==POL,'copied policy differs')
    check(set(pol['taxes'])==set(ADM)-{'cide','other_rfb'},'unauthorized revenue driver')
    for a in pol['taxes'].values():eq(a['elasticity'],1,'elasticity vs forecast.py')
    rows=numbers(p/'monthly_plan.csv');source=numbers(IN/'precise.csv')
    dated=numbers(IN/'monthly_plan.csv'); categories=numbers(p/'annual_by_rubric.csv')
    check(len(rows)==1944 and len(categories)==162,'rubric count')
    groups=defaultdict(list);locked=0
    for x,y,t in zip(rows,source,dated,strict=True):
        for k in ['month','block','rubric','role','status']:check(x[k]==y[k]==t[k],'taxonomy / cutoff')
        m=x['month'];v=x['value_brl_bn'];k=x['rubric'];b=x['block']
        eq(round(y['value_brl_bn'],6),t['value_brl_bn'],'release mismatch')
        eq(x['bottom_up'],y['value_brl_bn'],'original plan',0)
        eq(v,x['bottom_up']+x['calibration'],'calibration tie')
        if m<='2026-11':
            eq(v,y['value_brl_bn'],'observation changed '+m+k,0);locked+=1
            check(x['status']=='RTN_actual','wrong realisation status')
        else:
            check(x['status']!='RTN_actual','unpublished observation')
            if x['role'] in ('leaf','memo'):
                if b==R and k in pol['taxes']:check(-1e-10<=v<=x['bottom_up']+1e-8 or abs(x['calibration'])<1e-10,'tax sign')
                elif b==E and k in ('rgps','bpc'):check(x['calibration']>0,'benefits sign')
                else:eq(x['calibration'],0,'ineligible plug '+m+k)
        groups[m[:4],b,k].append(x)
    check(locked==891,'cash history coverage')
    for x in categories:
        g=groups[x['year'],x['block'],x['rubric']]
        check(len(g)==12,'year incomplete')
        for k,src in [('annual','value_brl_bn'),('bottom_up','bottom_up'),('calibration','calibration')]:
            eq(x[k],sum(z[src] for z in g),'annual vs monthly '+x['rubric'])
        eq(x['annual'],x['forecast']+x['official_actual'],'observed + forecast')
    plan=split(rows);ref=split(source)
    for m,d in plan.items():
        r,e=d[R],d[E]
        eq(r['net_reconciliation'],0,'net bridge',1e-7)
        eq(e['unallocated'],-.000001 if m=='2026-12' else 0,'published rounding')
        rolled=totals(r.copy(),e.copy())
        for block in d:
            for k,v in d[block].items():eq(rolled[block][k],v,m+' '+k)
        eq(d[B]['primary'],sum(x['value_brl_bn']*(-1 if x['block']==E or x['rubric'] in SHARE else 1)
           for x in rows if x['role']=='leaf' and x['month']==m),'net leaf sum '+m)
    weights=numbers(p/'weights.csv');ledger=numbers(IN/'revenue_policy_2027.csv')
    check(len(weights)==13*(len(pol['taxes'])+2),'allocation coverage')
    for a in numbers(IN/'approved_calibration.csv'):
        y=a['year'];s=pol['years'][y]
        for driver,label in [('revenue','revenue reduction'),('rgps','RGPS increase'),('bpc','BPC increase')]:
            eq(a[label],s[driver],'approved envelope')
            g=[w for w in weights if w['month'].startswith(y) and w['driver']==driver]
            eq(sum(w['weight'] for w in g),1,'weights')
            check(len(set((w['month'],w['rubric']) for w in g))==len(g),'duplicate weight')
            den=sum(w['eligible_brl_bn']*w['elasticity'] for w in g)
            for w in g:
                m=w['month'];b=w['block'];k=w['rubric'];mo=int(m[-2:])
                check(m>'2026-11','allocation in history')
                x=ref[m][b]
                excl=x[k+'_judicial'] if b==E else sum(t['amount_brl_bn']/(t['last_month']-t['first_month']+1) for t in ledger if y=='2027' and t['target']==k and t['first_month']<=mo<=t['last_month'])
                eq(w['eligible_brl_bn'],max(0.,x[k]-excl),'policy or courts counted twice')
                eq(w['elasticity'],1,'existing marginal coefficient')
                eq(w['weight'],w['eligible_brl_bn']*w['elasticity']/den,'seasonal distribution')
                eq(w['adjustment_brl_bn'],(-1 if b==R else 1)*s[driver]*w['weight'],'weight x envelope')
                eq(w['adjustment_brl_bn'],plan[m][b][k]-x[k],'calibration applied')
        for b,k,label in [(R,'net','calibrated net revenue'),(E,'total','calibrated expenditure'),(B,'primary','house primary')]:
            eq(sum(v[b][k] for m,v in plan.items() if m.startswith(y)),a[label],label,5.01e-7)
    return plan,locked

def metrics(p,plan):
    aa=numbers(p/'annual.csv');mm=numbers(p/'monthly_scenarios.csv')
    check(len(aa)==6 and len(mm)==72,'missing scenarios')
    for j,z in enumerate(aa):
        g=[x for x in mm if x['scenario']==z['scenario']]
        check([x['month'] for x in g]==[z['scenario'][:4]+f'-{i:02}' for i in range(1,13)],'12 distinct months')
        for k in KEYS:eq(z[k],sum(x[k] for x in g)/(12 if k in AVG else 1),'monthly sum '+k)
        eq(z['bridge'],[-2.440638459434126,3.007198980988825,0,0,0,-1][j],'accounting bridge')
        eq(z['cash_bridge'],-z['bridge'] if j<2 else 0,'cash basis')
        if j in (2,3):
            y=z['scenario'][:4];s=POL['years'][y]
            eq(z['gdp'],s['gdp'],'nominal GDP');eq(share(z,'primary'),s['primary_pct'],'primary forecast')
            for k in ['credit','reclass']:eq(z[k],s[k],k+' forecast')
            for k in ['cycle','oil']:
                t=next(x for x in read(IN/'conditional_decomposition.csv') if x['Year']==y and x['Treatment'].startswith('Fixed') and x['Measure']==k)
                eq(float(t['New BRL bn']),z[k],'fixed pre-calibration '+k)
            for k,v in [('div',[54.275146,45.8]),('divdev',[54.275146-POL['dividend_reference'],0]),('atyp',[11,0]),('export',[22.558599,9]),('install',[6.5,0]),('relief',[-3.4,0]),('cancel',[13.6,0]),('claimcash',[12.8,0]),('cal',[0,8.54]),('extra',[66.269958,10.65])]:
                eq(z[k],v[j-2],'single count '+k,5.1e-7)
            for x in g:
                a=plan[x['month']]
                for k,b,n in [('primary',B,'primary'),('rev',R,'net'),('expense',E,'total'),('extra',E,'extraordinary'),('div',R,'dividends'),('election',E,'election_funding'),('reclass',E,'ipi_is_compensation')]:
                    eq(x[k],a[b][n],'scenario vs plan '+k)
            if j==2:
                ytd=js(LEG/'review_results.json')['followup']['ytd']
                for n,t in ytd.items():eq(sum(q['credit'] for q in g if q['month']<=n),t/1000,'BNDES YTD')
            else:
                eq(sum(x['extra'] for x in g[1:]),0,'fuel carryover timing')
                eq(sum(x['export'] for x in g[3:]),0,'oil extension expiry')
        elif j>3:
            for k,v in CFG['scenarios'][z['scenario']].items():eq(z[k],v,'Treasury '+k)
        for x in g+[z]:
            eq(x['primary'],x['rev']-x['expense']+x['bridge'],'net - expense')
            eq(x['rev']-x['reclass']-(x['expense']-x['reclass']),x['primary']-x['bridge'],'IPI neutrality')
            u=math.exp(-z['gap']/100)
            eq(x['cycle'],x['cycle_base']*(1-u),'activity correction')
            eq(x['oil'],x['roy']*(u-z['ref']/z['price']),'royalties net of activity')
            eq(x['temporary_revenue'],sum(x[k] for k in TEMP),'temporary receipts')
            eq(x['temporary_expense'],sum(x[k] for k in SPEND),'temporary payments')
            eq(x['recurring_revenue'],x['rev']-x['temporary_revenue']-x['cycle']-x['oil']-x['reclass'],'recurring receipts')
            eq(x['recurring_expense'],x['expense']-x['temporary_expense']+x['cal']-x['reclass'],'recurring payments')
            eq(x['struct'],x['primary']-x['cycle']-x['oil']-x['temporary_revenue']+x['temporary_expense']-x['cal'],'structural balance')
            eq(x['struct'],x['recurring_revenue']-x['recurring_expense']+x['bridge'],'structural bridge')
            eq(x['demand'],x['primary']+x['cash_bridge']-x['cycle']-x['oil']-x['div']-x['claimcash']-x['other_fin']-.46*(x['credit']-POL['credit_reference']*x['gdp']),'demand balance')
        if j:
            for k,l in zip(BAL,IMP):eq(z[l],share(aa[PRIOR[j]],k)-share(z,k),'impulse sign '+l)
    rr=numbers(p/'rolling.csv')
    check(len(rr)==96,'rolling coverage')
    for s in ('Own','Treasury'):
        by={x['period']:x for x in rr if x['scenario']==s}
        check(len(by)==48,'rolling periods')
        for m,x in by.items():
            for k,l,b in zip(BAL,IMP,['headline_pct_gdp','structural_pct_gdp','demand_equivalent_pct_gdp']):
                if m>='2025-01':eq(x[l],by[str(int(m[:4])-1)+m[4:]][b]-x[b],'rolling change '+s+m+l,1e-7)
                if m.endswith('12'):
                    a=next(t for t in aa if t['scenario'].startswith(m[:4]) and (s in t['scenario'] or m<'2026'))
                    eq(x[b],share(a,k),'December level')
                    if a[l] is not None:eq(x[l],a[l],'December impulse')
        eq(by['2026-11']['headline_pct_gdp'],js(LEG/'review_results.json')['followup']['rtn_12m'][2],'12m above line')
    checks=0;errors=[]
    for name in ('Table_1_structural.csv','Table_2_demand.csv'):
        src=read(IN/name);dst=read(p/name)
        for u,v in zip(src,dst,strict=True):
            check(u['Component']==v['Component'],'row drift')
            for k in list(u)[1:]:
                if u[k]=='NaN':check(v[k]=='NaN','no invented 2024 contribution');continue
                err=abs(float(u[k])-float(v[k]));eq(err,0,'signed-off regression '+k+u['Component']);checks+=1;errors.append(err)
        for k in list(dst[0])[2:]:
            eq(sum(float(q[k]) for q in dst[5:-3]),float(dst[-2][k]),'decomposition '+k)
    for i,q,r in [(1,-.6394,-.2152),(2,-.1890,.1873),(3,.1285,-.2441),(5,-.2230,-.8283)]:
        for k,v in zip(IMP[1:],[q,r]):eq(round(aa[i][k],4),v,'brief regression '+k)
    return aa,checks,max(errors)

def validation(p,html=True):
    plan,locked=base(p);aa,c,delta=metrics(p,plan)
    debt=check_debt.verify(js(HERE/'debt.json'),round(aa[3]['primary'],6),round(aa[5]['primary'],6))
    result=dict(actual_rows=locked,budget_rows=1944,annual_categories=162,monthly_scenarios=72,rolling_rows=96,regression_cells=c,max_abs_regression_delta=delta,debt=debt)
    if html:
        text=(p/'Brazil_Fiscal_Outlook.html').read_text()
        result['html_values']=note.validate_html(text,js(p/'tables.json'))
        with tempfile.TemporaryDirectory() as td:
            other=Path(td);note.build(p,other)
            for name in ['tables.json','Brazil_Fiscal_Outlook.html']:check(sha(p/name)==sha(other/name),'changed '+name)
    return result
if __name__=='__main__':
    import sys
    print(validation(Path(sys.argv[1])))

def negative_tests(p,verify_excel=True):
    """Corrupt separate copies. Fail if any bad copy would pass the production checks."""
    rejected={}
    def reject(name,fn):
        try:fn()
        except ValueError as e:rejected[name]=str(e)[:200];return
        raise RuntimeError('Publication failed to block '+name)
    with tempfile.TemporaryDirectory() as td:
        t=Path(td)
        for f in p.iterdir():
            if f.is_file():shutil.copy2(f,t/f.name)
        for label,table,selector,key,amount in [
            ('RTN overwritten','monthly_plan',dict(month='2026-11',rubric='irpf'),'value_brl_bn',1),
            ('Dividend plug','monthly_plan',dict(month='2026-12',rubric='dividends'),'value_brl_bn',1),
            ('Double-counted corporate receipt','monthly_scenarios',dict(month='2026-05',scenario='2026E Own'),'atyp',22),
            ('Double-counted tax offset','monthly_scenarios',dict(month='2026-05',scenario='2026E Own'),'relief',-3.4),
            ('Second cyclical deduction','annual',dict(scenario='2027E Own'),'cycle',-1),
            ('Lending effect sign','annual',dict(scenario='2027E Own'),'demand_impulse_pp',.488),
            ('Incorrect GDP','annual',dict(scenario='2026E Own'),'gdp',10),
            ('Wrong primary','annual',dict(scenario='2027E Own'),'primary',2),
            ('Unexplained bridge','annual',dict(scenario='2027E Own'),'bridge',2),
            ('Tax profile','weights',dict(month='2027-01',rubric='irpf'),'weight',-.01),
            ('Changed annual leaf','annual_by_rubric',dict(year='2027',rubric='bpc'),'annual',1),
            ('Dividend deviation','annual',dict(scenario='2026E Own'),'divdev',47.273),
            ('Reused canceled claim','annual',dict(scenario='2026E Own'),'claimcash',13.6),
            ('Broken structural impulse','rolling',dict(period='2026-12',scenario='Own'),'structural_impulse_pp',.1),
            ('Wrong Treasury comparison','Table_1_structural',{'Component':'Structural fiscal impulse'},'2027E Treasury',.2)
        ]:
            f=t/(table+'.csv');rows=read(f);r=next(x for x in rows if all(x[k]==v for k,v in selector.items()))
            r[key]=float(r[key])+amount
            if label in ['Dividend plug','RTN overwritten']:r['calibration']=amount
            dump(f,rows);reject(label,lambda:validation(t,False));shutil.copy2(p/f.name,f)
        f=t/'policy.json';x=js(f);x['beta']=1.;f.write_text(json.dumps(x));reject('Wrong BNDES coefficient',lambda:validation(t,False));shutil.copy2(p/f.name,f)
        html=(p/'Brazil_Fiscal_Outlook.html').read_text();obj=js(p/'tables.json')
        for label,a,b in [('Wrong funding text','R$113bn','R$111bn'),('Wrong debt year','2031','2032'),('Chart data','data-value="162.0"','data-value="162.1"'),('Demand prose','−0.24','−0.19')]:
            check(a in html,'mutation target missing '+a);reject(label,lambda:note.validate_html(html.replace(a,b,1),obj))
        for problem in check_debt.verify_negative(js(HERE/'debt.json'),-72.667,8):rejected['Debt '+problem]='Source tie failed'
        if verify_excel:
            import books,zipfile
            for kind,file,match in [('Native chart cache',books.CHARTS,'/charts/chart'),('Tracker formula cache',books.OPS,'xl/worksheets/sheet')]:
                changed=False
                with zipfile.ZipFile(p/file) as z,zipfile.ZipFile(t/file,'w',compression=zipfile.ZIP_DEFLATED) as z2:
                    for name in z.namelist():
                        buf=z.read(name)
                        if not changed and match in name and name.endswith('.xml'):
                            if file==books.CHARTS:
                                buf,n=re.subn(rb'(<[^<>:]+:numCache>.*?<[^<>:]+:pt idx="0"><[^<>:]+:v>)[-0-9.eE+]+',rb'\g<1>999.8',buf,count=1,flags=re.S)
                            else:
                                buf,n=re.subn(rb'(<x:v>)-54\.6684[0-9]*</x:v>',rb'\g<1>-90</x:v>',buf,count=1)
                            changed=bool(n)
                        z2.writestr(name,buf)
                check(changed,'No test cell for '+kind);reject(kind,lambda:books.verify(t,t,LEG));shutil.copy2(p/file,t/file)
    return rejected
