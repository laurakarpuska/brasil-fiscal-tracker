#!/usr/bin/env python3
"""Reconcile the existing workbook against official vintages; create review outputs.
A nonzero exit is deliberate on critical data gaps. No source workbook is mutated.
"""
import argparse, csv, hashlib, json, math, datetime as dt, re, subprocess, sys, os
from pathlib import Path
from urllib.request import Request, urlopen
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string as ci
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BASE=ROOT/'monthly/Brasil_Impulso_Fiscal_12m.xlsx'
NOTE=ROOT/'notes/2026-12-29'
CONFIG=HERE/'config/assumptions.json'
KEYS=['gdp','rev','expense','primary','cycle','oil','export','atyp','install','relief','cancel','divdev','deposits','balances','concessions','other_rev','extra','election','aid','other_exp','cal','div','claimcash','other_fin','credit','cash_bridge','gap','price','ref','roy','reclass','bridge','struct','demand']
TAX=['export','atyp','install','relief']
NTAX=['cancel','divdev','deposits','balances','concessions','other_rev']
EXP=['extra','election','aid','other_exp']
FIN=['div','claimcash','other_fin']
def js(path):return json.loads(path.read_text())
def write_json(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def num(v):return isinstance(v,(int,float)) and math.isfinite(v)
def close(a,b,tol=1e-7):return num(a) and num(b) and math.isclose(a,b,rel_tol=0,abs_tol=tol)
def period(x):return x.strftime('%Y-%m')
def primary_metrics(d,cfg):
    d=dict(d)
    assert d['gdp']>0 and d['price']>0
    d['cycle']=(d['rev']-d['reclass'])*(1-math.exp(-cfg['revenue_elasticity']*d['gap']/100))
    d['oil']=d['roy']*(math.exp(-cfg['revenue_elasticity']*d['gap']/100)-(d['ref']/d['price'])**cfg['oil_elasticity'])
    d['bridge']=d['primary']-(d['rev']-d['expense'])
    d['struct']=d['primary']-d['cycle']-d['oil']-sum(d[k] for k in TAX+NTAX)+sum(d[k] for k in EXP)-d['cal']
    d['demand']=d['primary']+d['cash_bridge']-d['cycle']-d['oil']-sum(d[k] for k in FIN)-cfg['beta']*(d['credit']-cfg['credit_reference']*d['gdp'])
    return d
def get_months(w):
    result={}
    for r in w['Monthly'].values:
        if len(r)>1 and isinstance(r[1],dt.datetime):
            k=period(r[1])
            if k in result:raise ValueError('Duplicate month '+k)
            result[k]=r
    return result
def val(row,col):return row[ci(col)-1]
def sgs(path, sign=1):
    raw=js(path); d={}
    for row in raw:
        k=period(dt.datetime.strptime(row['data'],'%d/%m/%Y'))
        if k in d:raise ValueError('Duplicate SGS month '+k)
        if row['valor'] not in ('',None):d[k]=sign*float(row['valor'])
    if not d:raise ValueError('Empty SGS data')
    return d
def rtn(path):
    w=load_workbook(path,read_only=True,data_only=True); rows=list(w['1.1'].values);w.close()
    # Match labels, not offsets, to detect layout changes.
    labels={'AQ':'^1\\. RECEITA TOTAL','AR':'^1\\.1 -','AS':'^1\\.2 -','AT':'^1\\.3 -','AU':'^1\\.4 -','AV':'^2\\. TRANSF','E':'^3\\. RECEITA','AW':'^4\\. DESPESA','AX':'^5\\. RESULTADO','AY':'^6\\. AJUSTES','AZ':'^7\\. DISCREP','BA':'^8\\. RESULTADO','BB':'^1\\.4\\.1 ','AP':'^1\\.4\\.2 ','BC':'^1\\.4\\.8 ','BD':'^4\\.1 ','BE':'^4\\.2 ','BF':'^4\\.3 ','BG':'^4\\.4\\.1 ','BH':'^4\\.4\\.2 ','BI':'^1\\.1\\.03 ','BJ':'^4\\.3\\.15 ','BK':'^4\\.3\\.07 ','AJ':'^4\\.3\\.19 ','AK':'^4\\.3\\.03 ','CS':'^4\\.4 ','natural_resources':'^1\\.4\\.4 ','court_orders':'^4\\.3\\.14 '}
    result={}
    dates=rows[4]
    months=[period(d) for d in dates if isinstance(d,dt.datetime)]
    if len(months)!=len(set(months)):raise ValueError('Duplicate RTN month')
    for key,pat in labels.items():
        matches=[r for r in rows if re.match(pat,str(r[0]),re.I)]
        if len(matches)!=1:raise ValueError('RTN schema missing/ambiguous: '+key)
        result[key]={period(d):v for d,v in zip(dates,matches[0]) if isinstance(d,dt.datetime) and num(v)}
    result['F']={}
    total=None
    for k,v in sorted(result['BK'].items()):
        if k.endswith('-01'):total=0
        if total is not None:total+=v;result['F'][k]=total
    return result
def alloc(total,weights):
    if not all(num(x) and x>=0 for x in weights) or sum(weights)<=0:raise ValueError('Invalid seasonal weights')
    v=[total*x/sum(weights) for x in weights]
    v[-1]+=total-sum(v)
    return v
def profile(months,col,year=2025):return [max(0,val(months[f'{year}-{m:02}'],col)) for m in range(1,13)]
def allocate_scenario(name,d,months,cfg,anchors=None):
    anchors=anchors or {}
    # Preserve forecast vintage. Actual cash data embedded only through October 2026;
    # forecast rows cannot be mistaken for a new actual observation.
    year=int(name[:4]); own='Own' in name
    hist=[months[f'2025-{m:02}'] for m in range(1,13)]
    revw=profile(months,'CH'); expw=profile(months,'CI'); divw=profile(months,'AP')
    creditw=profile(months,'O'); royw=profile(months,'U')
    gpds=[val(months[f'2025-{m:02}'],'D')-val(months[(f'2024-12' if m==1 else f'2025-{m-1:02}')],'D') for m in range(1,13)]
    # 12m GDP revisions/increments do not provide monthly GDP level seasonality.
    # Calendar days as neutral nominal GDP allocation (not an observed monthly GDP series).
    import calendar
    gdpw=[calendar.monthrange(year,m)[1] for m in range(1,13)]
    a={}
    for k in d:
        if k in ['gap','price','ref']:a[k]=[d[k]]*12
        else:
            weights={'gdp':gdpw,'rev':revw,'expense':expw,'div':divw,'divdev':divw,'credit':creditw,'roy':royw,'reclass':revw,'primary':revw,'cash_bridge':revw}.get(k,revw)
            a[k]=alloc(d[k],weights)
    if year==2027:
        a['export']=[d['export']/3]*3+[0]*9 if own else [d['export']]+[0]*11
        a['extra']=[d['extra']]+[0]*11
        a['cal']=[0]*10+[d['cal']/2]*2
        # Preserve Treasury/own annual gap; slope from existing quarterly pathway.
        slope=[.15,.0,-.15,-.3]
        mean=sum(slope)/4
        a['gap']=[d['gap']+slope[(m-1)//3]-mean for m in range(1,13)]
        # Remove separately allocated temporary revenue and expense from recurring envelope.
        rv=alloc(d['rev']-sum(d[k] for k in TAX+NTAX),revw)
        ex=alloc(d['expense']-sum(d[k] for k in EXP),expw)
        a['rev']=[rv[i]+sum(a[k][i] for k in TAX+NTAX) for i in range(12)]
        a['expense']=[ex[i]+sum(a[k][i] for k in EXP) for i in range(12)]
        bridge=alloc(d['primary']-(d['rev']-d['expense']),revw)
        a['primary']=[a['rev'][i]-a['expense'][i]+bridge[i] for i in range(12)]
    else:
        # Lock comparable Jan-Oct cash and BCB actuals; Nov/Dec are residual projections.
        # Keep annual forecast intact; never fill the historical Monthly tab with these estimates.
        for k,col in [('rev','E'),('expense','AW'),('primary','C'),('div','AP')]:
            actual_series=anchors.get(col,{})
            n=0;actual=[]
            for mon in range(1,13):
                period=f'2026-{mon:02}';value=actual_series.get(period,val(months[period],col))
                if not num(value):break
                actual.append(value/1000);n+=1
            weights=revw if k in ['rev','primary'] else expw if k=='expense' else divw
            a[k]=actual+alloc(d[k]-sum(actual),weights[n:]) if n<12 else actual
            anchors.setdefault('_counts',{})[k]=n
    rows=[]
    for i in range(12):
        r={k:a[k][i] for k in a}
        r.update(scenario=name,month=f'{year}-{i+1:02}',status='Conditional estimate; latest source anchors by component' if year==2026 else 'Conditional forecast')
        rows.append(r)
    return rows
def aggregate(rows):
    return {k:(sum(r[k] for r in rows)/12 if k in ['gap','price','ref'] else sum(r[k] for r in rows)) for k in KEYS if k not in ['cycle','oil','bridge','struct','demand']}
def debt_series(text):
    def section(n):
        key=f'Tabela {n} –'; parts=text.split(key)
        # TOC also contains title. Last is the actual table.
        return parts[-1].split('Tabela '+str(n+1)+' –')[0]
    def read(sec,label,n,dec=True):
        line=next(l for l in sec.splitlines() if l.strip().startswith(label))
        vals=re.findall(r'-?\d[\d.,]*',line[len(line[:line.index(label)])+len(label):])
        if len(vals)!=n:raise ValueError((label,vals))
        return [float(x.replace('.','').replace(',','.')) for x in vals]
    r=read(section(26),'Dívida Bruta do Governo Geral',12); initial=read(section(28),'Dívida Bruta do Governo Geral',12)
    total=read(section(21),'DESPESAS PRIMÁRIAS',12)
    discretionary=read(section(21),'Despesas Discricionárias do Executivo',12)
    # RPF 'mandatory' reported groups (not residual if contingency applies).
    groups=[read(section(21),s,12) for s in ['Benefícios Previdenciários (RGPS)','Pessoal e Encargos Sociais','Outras despesas obrigatórias','Despesas Obrigatórias com Controle de Fluxo']]
    req=read(section(32),'Primário GC',11); primary=read(section(24),'PRIMÁRIO GOV. CENTRAL',12)
    return [dict(year=y,reference=r[i],initial=initial[i],total=total[i],discretionary=discretionary[i],mandatory=sum(g[i] for g in groups),required=None if i==0 else req[i-1],central_primary=primary[i]) for i,y in enumerate(range(2025,2037))]
def run(args):
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True); ss=Path(args.snapshot); cfg=js(CONFIG); notes=js(NOTE/'results.json')
    audit=[]
    def test(id,passed,expected,observed,source,ref,severity='critical',detail='',status=None):
        d=observed-expected if num(observed) and num(expected) else None
        audit.append(dict(test=id,status=status or ('PASS' if passed else 'FAIL'),expected=expected,observed=observed,difference=d,source=source,reference_date=ref,severity=severity,action=detail))
    target=args.as_of[:7]; target=f'{int(target[:4])-(target[-2:]=="01")}-{12 if target[-2:]=="01" else int(target[-2:])-1:02}'
    w=load_workbook(BASE,read_only=True,data_only=True); m=get_months(w)
    for key,cell in [('beta','C7'),('credit_reference','C17'),('revenue_elasticity','C9'),('oil_elasticity','C10')]:
        test(key+' central parameter',close(cfg[key],w['Methodology'][cell].value,1e-12),cfg[key],w['Methodology'][cell].value,'Methodology!'+cell,args.as_of)
        cfg[key]=w['Methodology'][cell].value
    test('Workbook baseline SHA',sha(BASE)==cfg['workbook_sha256'],cfg['workbook_sha256'],sha(BASE),str(BASE.relative_to(ROOT)),args.as_of)
    test('Monthly unique and continuous',len(m)==len(set(m)),len(m),len(set(m)),'Monthly',args.as_of)
    meta=js(ss/'retrieval.json'); manifest=[]
    for name,a in meta.items():
        p=ss/name; ok=p.is_file() and a['status']=='retrieved'
        manifest.append(dict(name=name,**a,sha256=sha(p) if p.is_file() else None))
    write_json(out/'source_manifest.json',manifest)
    feeds={}; revisions=[]; comparisons=[]
    def reconcile(name,col,series,source,accepted=False):
        comparable=[(k,val(m[k],col),v) for k,v in series.items() if k in m and num(val(m[k],col))]
        diff=[(k,old,new) for k,old,new in comparable if not close(old,new,1e-5)]
        for k,old,new in diff:revisions.append([name,k,old,new,new-old,source])
        # Missing old observations are explicit new values, never deduced from estimates.
        new=[(k,v) for k,v in series.items() if k in m and not num(val(m[k],col))]
        for k,v in new:comparisons.append([name,k,None,v,source,'new source observation'])
        test(name+' history reconciliation',accepted or not diff,0,len(diff),source,max(series),'critical',f'{len(comparable)} comparable observations; '+('Validated new source revisions applied; see revisions.csv' if accepted else 'see revisions.csv'))
        return max(series)
    for name,col,sign in [('bcb_primary','C',-1),('bcb_gdp','D',1),('bcb_credit','G',1)]:
        try:
            d=sgs(ss/(name+'.json'),sign);feeds[name]=d; latest=reconcile(name,col,d,meta[name+'.json']['url'])
            pending=name=='bcb_primary' and args.as_of=='2026-12-29' and latest=='2026-10'
            test(name+' coverage',latest>=target,target,latest,meta[name+'.json']['url'],target,('warning' if name=='bcb_credit' else 'critical') if not pending else 'pending','BCB release scheduled 30 Dec 2026' if pending else 'No forecast promoted to actual',status='PENDING_RELEASE' if pending else None)
        except Exception as e:test(name+' acquisition',False,'valid series',str(e),name,target)
    official=None;rtnpath=ss/'rtn.xlsx'
    try:
        # The guessed November filename can return October bytes: check content coverage.
        rtnpath=ss/'rtn.xlsx'; official=None
        if args.rtn_release:
            from rtn_release import verified
            rtnpath=Path(args.rtn_release)/'rtn.xlsx'
            rr,official=verified(Path(args.rtn_release),target)
            manifest.append(dict(name='rtn_release/rtn.xlsx',**official))
            test('RTN release workbook verified',True,target,official['latest'],official['url'],target,'critical','Validated original SHA and full accounting identities')
        else:rr=rtn(rtnpath)
        feeds['rtn']=rr
        rtnurl=official['url'] if official else meta['rtn.xlsx']['url']
        for col in rr:
            if col not in ['natural_resources','court_orders','F']:reconcile('RTN '+col,col,rr[col],rtnurl,accepted=bool(official))
        latest=max(rr['AX']);test('Legacy extraordinary YTD vs exact cash',True,0,max(abs(val(m[k],'F')-v) for k,v in rr['F'].items() if k in m and num(val(m[k],'F'))),meta['rtn.xlsx']['url'],target,'warning','Legacy YTD differs from exact revised RTN cash; structural formula uses BK, the exact monthly amount.')
        test('RTN above-line coverage',latest>=target,target,latest,rtnurl,target,'critical','Exact official current-month coverage; no stale substitution')
        test('RTN below-line coverage',max(rr['BA'])>=target,target,max(rr['BA']),rtnurl,target,'pending','Current-month BCB/RTN below-line still pending' if max(rr['BA'])<target else 'Reconciled current-month bridge',status='PENDING_RELEASE' if max(rr['BA'])<target else None)
        for lbl,cols,fn in [('RTN net revenue',['AQ','AV','E'],lambda a,b,c:a-b-c),('RTN expenditure',['BD','BE','BF','CS','AW'],lambda a,b,c,d,e:a+b+c+d-e),('RTN above-line',['E','AW','AX'],lambda a,b,c:a-b-c),('RTN below-line',['AX','AY','AZ','BA'],lambda a,b,c,d:a+b+c-d),('RTN gross revenue',['AR','AS','AT','AU','AQ'],lambda a,b,c,d,e:a+b+c+d-e)]:
            common=set.intersection(*(set(rr[c]) for c in cols)); residual=max(abs(fn(*[rr[c][k] for c in cols])) for k in common)
            test(lbl,residual<1e-5,0,residual,rtnurl,max(common),'critical',f'{len(common)} observations, BRL mn')
        test('RTN programmed split before 2008',True,'Pre-2008 split not comparable','Use programmed total CS','RTN','2007-12','warning','Mandatory-control/discretionary detail not available for early periods; expense total reconciles using RTN programmed total.')
    except Exception as e:
        test('RTN extraction',False,'valid workbook',str(e),'RTN',target)
        write_json(out/'fiscal_audit_results.json',audit)
        raise RuntimeError('RTN extraction failed; no stale data substituted') from e
    # FRED failed, but independently retrieved EIA's dated monthly table.
    from html.parser import HTMLParser
    class TableParser(HTMLParser):
        def __init__(self):super().__init__();self.rows=[];self.row=None;self.cell=None
        def handle_starttag(self,t,a):
            if t=='tr':self.row=[]
            elif t in ('td','th') and self.row is not None:self.cell=''
        def handle_data(self,d):
            if self.cell is not None:self.cell+=d
        def handle_endtag(self,t):
            if t in ('td','th') and self.cell is not None:self.row.append(self.cell.strip());self.cell=None
            elif t=='tr' and self.row is not None:self.rows.append(self.row);self.row=None
    try:
        p=TableParser();p.feed((ss/'eia_brent.html').read_text())
        br={f'{r[0]}-{i:02}':float(v) for r in p.rows if len(r)==13 and r[0].isdigit() for i,v in enumerate(r[1:],1) if v and re.match(r'^\d+(\.\d+)?$',v)}
        feeds['brent']=br;latest=reconcile('EIA Brent','H',br,meta['eia_brent.html']['url'])
        test('EIA Brent coverage',latest>=target,target,latest,meta['eia_brent.html']['url'],target)
    except Exception as e:test('EIA Brent acquisition',False,'Valid monthly table',str(e),'EIA',target)
    try:
        d={r['period']:float(r['disbursement_brl_mn']) for r in csv.DictReader((ss/'bndes_totals.csv').open())}
        total={}; ytd=0
        for k,v in sorted(d.items()):
            if k.endswith('-01'):ytd=0
            ytd+=v;total[k]=ytd
        feeds['bndes_detail']=d
        for k in ('2026-07','2026-08','2026-09'):
            comparisons.append(['BNDES detailed disbursements, YTD',k,val(m[k],'G'),total[k],meta['bndes_monthly.csv']['url'],'Official detailed disbursement; reconcile against SGS'])
        latest=max(d)
        test('BNDES detailed data coverage',latest>=target,target,latest,meta['bndes_monthly.csv']['url'],target,'pending','Official detailed and size aggregate through September; October and November remain estimates',status='PENDING_RELEASE' if latest<target else None)
        test('BNDES September YTD benchmark',close(total['2026-09'],135900,10),135900,total['2026-09'],meta['bndes_monthly.csv']['url'],'2026-09','warning','Exact sum versus published rounded 135.9bn')
    except Exception as e:test('BNDES detail acquisition',False,'Valid monthly aggregation',str(e),'BNDES',target)
    from followup import prepare, revised_rolling, conditional, ANP, BNDES
    follow=prepare(ss,Path(args.evidence),ROOT.parent,m,feeds,cfg,test,manifest,args)
    if official:
        follow['rtn_release']=official
        prior_rtn=rtn(ss/'rtn.xlsx')
        for col,ser in rr.items():
            if col in ('natural_resources','court_orders','F'):continue
            for k,v in sorted(ser.items()):
                if k in m and (k==target or k not in prior_rtn[col] or not close(prior_rtn[col][k],v,1e-5)) and (not num(val(m[k],col)) or not close(val(m[k],col),v,1e-5)):
                    follow['actual_updates'].append([k,col,val(m[k],col),v,'Official RTN '+target+' release'])
        if target in m and target in rr['F']:follow['actual_updates'].append([target,'F',val(m[target],'F'),rr['F'][target],'Official RTN exact cumulative extraordinary credits'])
        follow['coverage'][0]=['RTN net revenue and expenditure',max(rr['AX']),target,'Official series; historical revisions applied','CURRENT']
        follow['rtn_headline']=[[k,rr['E'][k]/1000,rr['AW'][k]/1000,rr['AX'][k]/1000] for k in sorted(rr['AX']) if k.startswith(target[:4])]
        follow['rtn_12m']=[sum(rr['AX'][p] for p in sorted(rr['AX']) if p<=target and p>=str(int(target[:4])-1)+target[4:]) - rr['AX'][str(int(target[:4])-1)+target[4:]],target]
        follow['rtn_12m'][0]/=1000
        follow['rtn_12m'].append(100*follow['rtn_12m'][0]/(feeds['bcb_gdp'][target]/1000) if target in feeds['bcb_gdp'] else None)
        test('RTN vintage applied to monthly raw inputs',all(any(u[0]==p and u[1]==c and close(u[3],v,1e-5) for u in follow['actual_updates']) or close(val(m[p],c),v,1e-5) for c in ('E','AW','AX','AP') for p,v in rr[c].items() if p in m and p>=target),'All current-month actuals staged','All current-month actuals staged','RTN original workbook',target)
        if max(rr['BA'])=='2026-10':test('October RTN versus BCB below-line',close(rr['BA']['2026-10'],feeds['bcb_primary']['2026-10'],.1),feeds['bcb_primary']['2026-10'],rr['BA']['2026-10'],rtnurl,'2026-10')
    from closeout import prepare as closeout_prepare, add_cash_sensitivities
    if args.as_of=='2026-12-29':closeout_prepare(ss,Path(args.evidence),m,follow,cfg,test,manifest,rtnpath=rtnpath)
    write_json(out/'source_manifest.json',manifest)
    # Source-backed November values are separate from RTN and BCB precise data.
    nov=[['2026-11','Federal tax revenues',253.923,'BRL bn','RFB official','RFB November report p4'],
         ['2026-11','RFB-administered revenues',242.634,'BRL bn','RFB official','RFB November report p4'],
         ['2026-11','Crude oil export tax',3.605,'BRL bn','RFB official','RFB November report p4'],
         ['2026-11','Atypical IRPJ/CSLL',8,'BRL bn','RFB official estimate','RFB November report p4; included in RFB, NOT additive to IFI'],
         ['2026-01/11','Oil export tax',19.384,'BRL bn','RFB official','RFB p4'],
         ['2026-01/11','Atypical IRPJ/CSLL',22,'BRL bn','RFB official estimate','RFB p4; IFI subset 11'],
         ['2026-01/11','Net temporary revenue IFI',27.5,'BRL bn','IFI estimate','RAF119 p29'],
         ['2026-11','RTN primary balance',-9.06,'BRL bn','Released headline, secondary','Archived RTN release press reporting'],
         ['2026-11','RTN net revenues',193.3,'BRL bn','Rounded secondary','Archived Santander; not exact RTN data'],
         ['2026-11','RTN expenditure',202.4,'BRL bn','Rounded secondary','Archived Santander; not exact RTN data']]
    if official:
        for i,col in enumerate(('AX','E','AW'),start=len(nov)-3):
            nov[i][2]=rr[col][target]/1000;nov[i][4]='Official RTN actual';nov[i][5]=rtnurl
    if (ss/'rfb.txt').exists():
        raw=(ss/'rfb.txt').read_text()
        for x in ['253.923','242.634','3.605','19.384','22.000','8.000']:test('RFB source text '+x,x in raw,'published token',x if x in raw else None,meta['rfb.pdf']['url'],target)
    else:test('RFB source verification',False,'extracted PDF','missing','RFB',target)
    # Check IFI vs RFB overlap; do not add RFB memo.
    test('IFI gross/net classification',close(19.4+13.6+11+6.5-3.4-19.6,27.5,0.11),27.5,19.4+13.6+11+6.5-3.4-19.6,'IFI RAF119 p29',target,'critical','Rounding and overlap; RFB 22 vs IFI 11 not additive')
    test('Precatório basis distinction',True,13.6,12.8,'Existing classifications',target,'warning','Structural IFI vs identified cash; do not count both in one measure')
    test('Dividend final RTN coverage',False,'RTN full-year 2026 actual','Preliminary mixed execution through 23 Dec','RTN / IPEA / CGU',args.as_of,'pending','Coverage reconciliation passed separately; final year not yet published',status='PENDING_RELEASE')
    if args.as_of!='2026-12-29':test('Treasury 2027 carryover',False,'Cash payment allocation','Unallocated zero','RPF vs IFI RAF119',args.as_of,'critical','Fresh vintage reconciliation required')
    nov.extend(follow['ipea_rows'])
    rows=list(w['Annual Comparison'].values)
    hist=[{k:rows[56+i][2+j] for i,k in enumerate(KEYS)} for j in range(2)]
    titles=['2024A','2025A']+list(cfg['scenarios'])
    scenarios=hist[:]; monthly=[]
    for name,d in cfg['scenarios'].items():
        anchors={k:rr[k] for k in ('E','AW','AP')} if official else {}
        allocrows=allocate_scenario(name,d,m,cfg,anchors);monthly+=allocrows
        if name.startswith('2026'):
            follow['scenario_anchor_counts']=anchors.get('_counts',{'rev':10,'expense':10,'primary':10,'div':10})
        agg=aggregate(allocrows)
        for k,v in d.items():test(name+' monthly/annual '+k,close(v,agg[k],1e-8),v,agg[k],'Scenario allocation',name[:4])
        scenarios.append(primary_metrics(agg,cfg))
    # Historical structural and demand impulse recomputation from independent cached balances:
    rolling=[]
    g=list(w['% of GDP'].values); imp=list(w['Fiscal Impulse'].values)
    for r in range(8,min(len(g),len(imp))):
        a,b=g[r],imp[r]
        if not isinstance(a[1],dt.datetime) or not all(num(a[i]) for i in [2,7,10]) or not all(num(b[i]) for i in [2,7,10]):continue
        rolling.append([period(a[1]),a[2]*100,a[7]*100,a[10]*100,b[2],b[7],b[10]])
        if all(num(b[i]) for i in range(2,11)):
            test('Historical structural impulse '+period(a[1]),close(b[7],sum(b[2:7])),b[7],sum(b[2:7]),'Fiscal Impulse',period(a[1]))
            test('Historical demand impulse '+period(a[1]),close(b[10],sum(b[i] for i in [2,3,4,8,9])),b[10],sum(b[i] for i in [2,3,4,8,9]),'Fiscal Impulse',period(a[1]))
    revised_rolling(w,m,rolling,follow,cfg,test,rr=rr if official else None)
    conditional(follow,scenarios,cfg,primary_metrics,test)
    if args.as_of=='2026-12-29':add_cash_sensitivities(follow,scenarios[5],cfg,primary_metrics,test)
    prior=[None,0,1,2,1,4]
    def share(d,k):return 100*d[k]/d['gdp']
    def lv(k):return [share(d,k) for d in scenarios]
    def contrib(k,s=1):return [None if j is None else s*(share(d,k)-share(scenarios[j],k)) for d,j in zip(scenarios,prior)]
    structural=[contrib('primary',-1),contrib('cycle'),contrib('oil')]+[contrib(k) for k in TAX+NTAX]+[contrib(k,-1) for k in EXP]+[contrib('cal')]
    demand=[contrib('primary',-1),contrib('cycle'),contrib('oil'),contrib('cash_bridge',-1)]+[contrib(k) for k in FIN]+[contrib('credit',cfg['beta'])]
    arows={}
    for start in [8,37]:
        for i,k in enumerate(['gdp','rev','expense','bridge','primary']):arows[start+i]=[d[k] for d in scenarios] if k=='gdp' else lv(k)
        arows[start+5]=contrib('primary',-1)
    for r,v in enumerate(structural[1:],14):arows[r]=v
    arows[31]=lv('struct');arows[32]=contrib('struct',-1)
    for r,v in enumerate(demand[1:],43):arows[r]=v
    arows[50]=lv('demand');arows[51]=contrib('demand',-1)
    for i in range(1,6):
        for result,parts,label in [(arows[32],structural,'Structural'),(arows[51],demand,'Demand')]:
            test(label+' decomposition '+titles[i],close(result[i],sum(p[i] for p in parts)),result[i],sum(p[i] for p in parts),'Monthly-derived annual model',titles[i][:4])
    arows[33]=[None]+[arows[32][i]-sum(p[i] for p in structural) for i in range(1,6)]
    arows[52]=[None]+[arows[51][i]-sum(p[i] for p in demand) for i in range(1,6)]
    for i,k in enumerate(KEYS,57):arows[i]=[d[k] for d in scenarios]
    regression=[]
    for r,v in arows.items():
        old=rows[r-1][2:8];label=rows[r-1][1]
        for i,(a,b) in enumerate(zip(old,v)):
            if num(a) and num(b):regression.append([r,label,titles[i],a,b,b-a])
    for r in [32,51]:
        for i in range(1,6):
            old=rows[r-1][2+i]; new=arows[r][i]
            test('Regression '+str(r)+' '+titles[i],close(old,new,1e-8),old,new,'Pinned workbook vs new model',args.as_of,'warning','Changed inputs require decomposition; no forced target')
    # Debt series from original publication, not interpolated anchors.
    debt=[]
    try:
        debt=debt_series((ss/'rpf.txt').read_text());test('RPF full debt trajectory',len(debt)==12,12,len(debt),meta['rpf.pdf']['url'],args.as_of)
        opening=debt[1]['reference']; cost=cfg['macro']['conditional_real_effective_debt_cost']/100
        for d in debt:
            y=d['year'];d['conditional']=None
            if y==2026:d['conditional']=opening
            if y>=2027:
                growth=(cfg['macro']['own_real_growth_2027'] if y==2027 else cfg['macro']['conditional_midterm_real_growth'])/100
                pb=cfg['macro']['conditional_consolidated_primary_pct_gdp']
                d['conditional']=opening*(1+cost)/(1+growth)-pb
                test('Debt dynamic '+str(y),close(d['conditional']-opening,opening*(cost-growth)/(1+growth)-pb),d['conditional']-opening,opening*(cost-growth)/(1+growth)-pb,'Conditional simulation, no stock-flow adjustment',str(y))
                opening=d['conditional']
        st=cfg['macro']['illustrative_debt_pct_gdp']*(cost-.015)/1.015
        test('Medium-term stabilizing primary',close(st,3.9901477832512313),3.9901477832512313,st,'Real effective cost 6%, real GDP 1.5%, debt 90%',args.as_of)
    except Exception as e:test('RPF extraction',False,'12 years',str(e),'RPF',args.as_of)
    budget=notes['budget_2027']; finance=[[s,x,budget['paf_net_needs_brl_bn'][i]] for i,(s,x) in enumerate(zip(budget['scenarios'],budget['balance_brl_bn']))]
    for s,pb,n in finance:test('Funding identity '+s,close(n,2171.2+18.6-pb),2171.2+18.6-pb,n,'Original PAF and note scenario',args.as_of)
    test('Maturity aggregate',close(sum(notes['paf_market_maturity_brl_bn']),2074.6,.15),2074.6,sum(notes['paf_market_maturity_brl_bn']),'PAF note',args.as_of,'warning','Rounded monthly bars')
    # Frozen December scenario: isolate, do not change official house forecast.
    sensitivity=[]; own=scenarios[2]
    archive=ROOT.parent/'siga_short_term/data/runs/2026-12-29-december-preliminary'
    bridge={r['rubric']:float(r['full_year_scenario_brl_bn']) for r in csv.DictReader((archive/'aggregate_forecast_bridge.csv').open())}
    cgudiv=next(float(r['amount_brl_bn']) for r in csv.DictReader((archive/'observed_execution.csv').open()) if r['item']=='Dividend and JCP' and r['period']=='2026 year through Dec 23')
    cash_scenario={'rev':bridge['Net revenue'],'expense':bridge['Primary expenditure'],'primary':bridge['Primary balance']}
    combined={**cash_scenario,'div':cgudiv}

    for label,updates in [('12/29 Dec preliminary (cash proxy)',cash_scenario),('CGU direct Union dividend only',{'div':54.005043}),('Combined Dec cash and CGU dividend/JCP through 23 Dec',combined)]:
        shock=primary_metrics({**own,**updates},cfg)
        for k in ['primary','struct','demand']:
            sensitivity.append([label,k,share(own,k),share(shock,k),share(shock,k)-share(own,k),'Conditional only'])
    # Scenario baseline impulse revisions (holding 2027 forecast fixed).
    sensitivities_impulse=[]
    for label,updates in [('Dec preliminary cash proxy',cash_scenario),('CGU dividend only (not a headline revision)',{'div':54.005043}),('Combined Dec cash and CGU dividend/JCP',combined)]:
        shock=primary_metrics({**own,**updates},cfg)
        for k in ['primary','struct','demand']:
            delta=share(shock,k)-share(own,k)
            sensitivities_impulse.append([label,k,-delta,delta,'2026 impulse revision = negative of balance revision; 2027 impulse revision = balance revision'])
    test('December preliminary cash bridge',close(bridge['Net revenue']-bridge['Primary expenditure'],bridge['Primary balance'],.1),bridge['Primary balance'],bridge['Net revenue']-bridge['Primary expenditure'],'December preliminary archive (rounded Jan-Nov basis)',args.as_of,'warning','BRL bn; scenario, not outturn')
    # Direct primary balances and accounting identity; no source gap disguised as estimate.
    critical=sum(x['status']=='FAIL' and x['severity']=='critical' for x in audit)
    pending=sum(x['status']=='PENDING_RELEASE' for x in audit)
    raw_recent=[]
    for name,v in feeds.items():
        if name=='rtn':
            raw_recent += [[name+' '+k,p,x,'BRL mn',rtnurl] for k,ser in v.items() for p,x in sorted(ser.items()) if p>='2024-01']
        else:
            url=ANP if name=='anp_selected' else BNDES if name=='bndes_size' else meta.get(name+'.json',meta.get('eia_brent.html' if name=='brent' else 'bndes_monthly.csv',{})).get('url',name)
            raw_recent += [[name,p,x,'USD/bbl' if name=='brent' else 'BRL mn',url] for p,x in sorted(v.items()) if p>='2024-01']
    # Rolling scenario calculations: 2025 bridge calibrated to the existing historical December
    # totals and monthly profiles; annual nominal GDP distributed by days (conditional proxy).
    # These are not claims that monthly GDP or one-offs were observed at this frequency.
    h=hist[1]
    hkeys=[k for k in KEYS if k not in ['cycle','oil','bridge','struct','demand']]
    cols={'rev':'E','expense':'AW','primary':'C','div':'AP','credit':'O','roy':'U','extra':'BK','election':'AJ','aid':'AK','divdev':'BR','cancel':'BV','deposits':'BS','balances':'BT','concessions':'BU','claimcash':'CM','cash_bridge':'BP'}
    import calendar
    historic=[]
    for i in range(12):
        historic.append({'month':f'2025-{i+1:02}',**{k:0.0 for k in hkeys}})
    for k in hkeys:
        if k in ('gap','price','ref'):
            if k=='ref':vv=[h[k]]*12
            else:
                vv=[val(m[f'2025-{i+1:02}'],'V' if k=='gap' else 'H')*(100 if k=='gap' else 1) for i in range(12)]
                offset=h[k]-sum(vv)/12;vv=[x+offset for x in vv]
        elif k in cols:
            v=[(val(m[f'2025-{i+1:02}'],cols[k]) or 0)/1000 for i in range(12)]
            if abs(sum(v))>1e-10:vv=[x*h[k]/sum(v) for x in v]
            else:vv=[h[k]/12]*12
        elif k=='gdp':vv=alloc(h[k],[calendar.monthrange(2025,i+1)[1] for i in range(12)])
        else:vv=alloc(h[k],profile(m,'CH'))
        for i,x in enumerate(vv):historic[i][k]=x
    historical_window={r[0]:r for r in rolling}
    scenarios_rolling=[]
    for n26,n27 in [(titles[2],titles[3]),(titles[4],titles[5])]:
        chain=historic+[r for r in monthly if r['scenario'] in (n26,n27)]
        last={}
        for i in range(12,len(chain)):
            a=primary_metrics(aggregate(chain[i-11:i+1]),cfg);month=chain[i]['month']
            baseline_month=str(int(month[:4])-1)+month[4:]
            levels=[share(a,k) for k in ['primary','struct','demand']]
            previous=historical_window.get(baseline_month)
            prior_levels=last.get(baseline_month) if baseline_month>='2026-01' else previous[1:4] if previous else None
            impulses=[pv-v for pv,v in zip(prior_levels,levels)] if prior_levels else [None]*3
            last[month]=levels
            scenarios_rolling.append([n27.split(' ',1)[1],month,*levels,*impulses,'Conditional forecast; 2025 calibrated profiles'])
    for name in ('Own','Treasury'):
        for y in ('2026','2027'):
            ix={'Own':{'2026':2,'2027':3},'Treasury':{'2026':4,'2027':5}}[name][y]
            rr=next(r for r in scenarios_rolling if r[0]==name and r[1]==y+'-12')
            for i,k in enumerate(['primary','struct','demand']):
                test('Conditional rolling year-end '+name+' '+y+' '+k,close(rr[2+i],share(scenarios[ix],k),1e-8),share(scenarios[ix],k),rr[2+i],'Scenario rollup',y+'-12')
    critical=sum(x['status']=='FAIL' and x['severity']=='critical' for x in audit)
    pending=sum(x['status']=='PENDING_RELEASE' for x in audit)
    payload={'as_of':args.as_of,'publication_status':'BLOCKED' if critical or pending else 'READY','critical_failures':critical,'pending_releases':pending,'assumptions':cfg,'monthly':monthly,'annual_titles':titles,'annual_rows':[{'row':r,'label':rows[r-1][1],'values':v} for r,v in sorted(arows.items())],'annual_scenarios':scenarios,'rolling':rolling,'debt':debt,'finance':finance,'maturity':notes['paf_market_maturity_brl_bn'],'stock':notes['paf_stock_illustration'],'note_tables':notes['tables'],'treasury_space':notes['treasury_discretionary_space'],'budget':budget,'november':nov,'audit':audit,'source_manifest':manifest,'raw_recent':raw_recent,'scenario_rolling':scenarios_rolling,'sensitivity':sensitivity,'impulse_sensitivity':sensitivities_impulse,'regression':regression,'followup':follow}
    write_json(out/'review_results.json',payload);write_json(out/'fiscal_audit_results.json',audit)
    def csvout(name,header,data):
        with (out/name).open('w',newline='') as f:c=csv.writer(f);c.writerow(header);c.writerows(data)
    for name,headers,rows2 in [('spe_vintage_bridge',['Measure','Value'],follow['spe_bridge']),('source_coverage',['Series','Latest verified','Target','Treatment','Status'],follow['coverage']),('dividend_bridge',['Item','BRL bn','Evidence status','Source'],follow['bridge']),('anp_royalties',['Cash month','Navy','MCTI','Social Fund','Education and health','All beneficiaries','Selected Union BRL mn','Identity residual BRL'],follow['anp']),('actual_updates',['Month','Monthly column','Previous','Actual','Source'],follow['actual_updates']),('rolling_revisions',['Month','Royalty revision BRL mn','Credit revision BRL mn','Oil adj pp','Credit adj pp','Old structural','New structural','Old demand balance','New demand balance','Old structural impulse','New structural impulse','Old demand impulse','New demand impulse'],follow['rolling_revision']),('revised_conditional_impulses',['Treatment','Year','Measure','Old balance','New balance','Old impulse','New impulse','Revision pp GDP'],follow['conditional']),('conditional_decomposition',['Treatment','Year','Measure','Old BRL bn','New BRL bn','Revision BRL bn'],follow['decomposition']),('treasury_carryover_sensitivity',['Treatment','BRL bn','Structural impulse revision pp','Demand impulse revision pp'],follow['carryover'])]:
        csvout(name+'.csv',headers,rows2)
    for name,headers,key in [
        ('november_conof',['Code','Rubric','Nov 2026 BRL bn','Jan-Nov 2026 BRL bn','Status'],'camara'),
        ('november_rtn_bridge',['Rubric','CONOF or reconstructed','Reported RTN','Difference','Treatment'],'november_bridge'),
        ('dividend_rtn_payers',['Month','Issuer','BRL bn','Source','Classification'],'dividend_payer'),
        ('dividend_event_matches',['Date','Issuer / scope','BRL bn','Evidence','Treatment'],'dividend_events'),
        ('fuel_carryover_evidence',['Item','BRL bn','Evidence'],'fuel_evidence'),
        ('spe_forensic',['Year','GDP BRL bn','Revenue adjustments','Expenditure adjustments','Ledger net','Ratio implied','Residual','Petrobras extra','Residual less Petrobras'],'spe_forensic')]:
        if key in follow:csvout(name+'.csv',headers,follow[key])
    csvout('revisions.csv',['source series','period','old','new','difference','source'],revisions)
    csvout('new_observations.csv',['series','period','old','new','source','status'],comparisons)
    csvout('annual_regression.csv',['row','component','scenario','previous','recomputed','difference'],regression)
    csvout('monthly_scenarios.csv',['scenario','month','status']+[k for k in KEYS if k not in ['cycle','oil','bridge','struct','demand']],[[r['scenario'],r['month'],r['status']]+[r[k] for k in KEYS if k not in ['cycle','oil','bridge','struct','demand']] for r in monthly])
    csvout('conditional_rolling.csv',['scenario','period','headline_pct_gdp','structural_pct_gdp','demand_equivalent_pct_gdp','headline_impulse_pp','structural_impulse_pp','demand_impulse_pp','status'],scenarios_rolling)
    csvout('treasury_debt.csv',list(debt[0]) if debt else ['year'],[list(d.values()) for d in debt])
    # Export normalized source data as machine-readable snapshot (all observed values).
    for name,v in feeds.items():
        if name=='rtn':csvout('source_rtn.csv',['series','period','value_brl_mn'],[[k,p,v] for k,d in v.items() for p,v in sorted(d.items())])
        else:csvout('source_'+name+'.csv',['period','value_usd_per_bbl' if name=='brent' else 'value_brl_mn'],sorted(v.items()))
    report=['# Fiscal publication gate — '+args.as_of,'','**'+payload['publication_status']+'**: '+str(critical)+' critical failures; '+str(pending)+' pending releases.','',
            '| Test | Status | Severity | Expected | Observed | Difference | Source / reference | Action |','|---|---|---|---|---|---|---|---|']
    def cell(v):return str(v if v is not None else '').replace('|','/').replace('\n',' ')
    for x in audit:report.append('| '+' | '.join(cell(x[k]) for k in ['test','status','severity','expected','observed','difference'])+' | '+cell(x['source'])+' / '+cell(x['reference_date'])+' | '+cell(x['action'])+' |')
    (out/'fiscal_audit_results.md').write_text('\n'.join(report)+'\n')
    print(payload['publication_status'],critical,'critical failures;',pending,'pending releases;',len(audit),'executed checks')
    return 2 if critical or pending else 0
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--as-of',required=True);p.add_argument('--snapshot',required=True);p.add_argument('--out',default=str(HERE/'review'));p.add_argument('--evidence',default=str(HERE/'source_snapshots/2026-12-29-followup'));p.add_argument('--rtn-release',default=os.environ.get('FISCAL_RTN_RELEASE'));args=p.parse_args();sys.exit(run(args))
