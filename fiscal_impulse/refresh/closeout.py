"""29 December 2026 closeout. Separate preliminary source, RTN actuals and scenarios.
The dated evidence is pinned; never synthesize a new actual from rounded/preliminary data.
"""
import csv, datetime as dt, hashlib, json, re
from pathlib import Path
from openpyxl import load_workbook
HERE=Path(__file__).parent
DIR=HERE/'source_snapshots/2026-12-29-closeout'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def number(s):return float(s.replace('.','').replace(',','.'))
def camara_rows(raw):
    block=raw.split('Tabela A1 Resultado primário por item (R$ bilhões)',1)[1].split('Fonte: RTN e Tesouro Gerencial',1)[0]
    data=[]
    for line in block.splitlines():
        match=re.match(r'^\s*([IVX]+(?:\.\d+)*\.?)\s+(.+?)\s{2,}([\d+.,\-]+)\s+([\d+.,\-]+)\s+([\d+.,\-]+)\s{2,}',line)
        if not match:continue
        a,b,c,d,e=match.groups()
        # YTD columns start at the original fixed-width column; first two numbers there.
        y=re.findall(r'[+-]?[\d.,]+',line[120:])
        if len(y)<2:raise ValueError('Cannot parse YTD: '+line)
        data.append([a.rstrip('.'),b,number(d),number(y[1]),'CONOF preliminary, extracted 9 Dec; not RTN'])
    if len(data)!=47:raise ValueError('Incomplete CONOF extraction: '+str(len(data)))
    if len({r[0] for r in data})!=len(data):raise ValueError('Duplicate CONOF rubric')
    return data
def raw_cgu(snapshot,meta):
    """Normalize public raw source; frozen compact extracts are also versioned for offline replay."""
    import pandas as pd
    p=snapshot/'2026_Receitas.zip'
    if sha(p)!=meta[p.name]['sha256']:raise ValueError('CGU revenue changed')
    a=pd.read_csv(p,sep=';',encoding='latin1',dtype=str,keep_default_na=False)
    a=a[(a['CATEGORIA ECONÔMICA']=='Receitas Correntes')&a.DETALHAMENTO.str.contains('DIVIDENDOS|JUROS SOBRE O CAPITAL PROPRIO',regex=True)].copy()
    a['date']=pd.to_datetime(a['DATA LANÇAMENTO'],dayfirst=True,errors='raise')
    a=a[(a.date.dt.year==2026)&(a.date<=pd.Timestamp('2026-12-23'))]
    a['amount']=a['VALOR REALIZADO'].map(number)
    cols=['date','CÓDIGO ÓRGÃO','NOME ÓRGÃO','CÓDIGO UNIDADE GESTORA','NOME UNIDADE GESTORA','DETALHAMENTO','amount']
    a['date']=a.date.dt.strftime('%Y-%m-%d')
    a[cols].to_csv(snapshot/'cgu_dividend_records.csv',index=False)
    p=snapshot/'202612_Despesas.zip'
    if sha(p)!=meta[p.name]['sha256']:raise ValueError('CGU expense changed')
    a=pd.read_csv(p,sep=';',encoding='latin1',dtype=str,keep_default_na=False,usecols=['Código Ação','Nome Ação','Valor Pago (R$)','Valor Restos a Pagar Pagos (R$)'])
    a=a[a['Código Ação'].isin(['00YN','00YO','00YY'])].copy()
    for c in ['Valor Pago (R$)','Valor Restos a Pagar Pagos (R$)']:a[c]=a[c].map(number)
    a.groupby(['Código Ação','Nome Ação'],as_index=False).sum().to_csv(snapshot/'cgu_fuel_actions.csv',index=False)
def prepare(ss,evidence,m,follow,cfg,test,manifest,rtnpath=None):
    rtnpath=rtnpath or ss/'rtn.xlsx'
    official=bool(follow.get('rtn_release'))
    s=DIR; meta=json.loads((s/'retrieval.json').read_text())
    for name in ['camara_nov.pdf','camara_nov.txt','spe2024.pdf','spe2024.txt','spe2025.pdf','spe2025.txt','bndes_ri.html','rtn_meta.json','cgu_dividend_records.csv','cgu_fuel_actions.csv','bcb_fx_daily.json','petro_plan.pdf','petro_plan.txt','petro_ordinary.pdf','petro_ordinary.txt','petro_extra.html']:
        p=s/name; matched=p.is_file() and sha(p)==meta[name]['sha256']
        test('Closeout source SHA '+name,matched,meta[name]['sha256'],sha(p) if p.exists() else None,meta[name]['url'],'2026-12-29')
        if not matched:raise ValueError('Source snapshot mismatch '+name)
        manifest.append(dict(name='closeout/'+name,**meta[name]))
    for name in ['2026_Receitas.zip','202612_Despesas.zip','rtn_nov_page.html','rtn_english.html','aria_docs.html','aria_openapi.json','rtn_latest.html']:
        manifest.append(dict(name='closeout/'+name,**meta[name]))
    ct=camara_rows((s/'camara_nov.txt').read_text()); ci={r[0]:r for r in ct}
    for name,keys in [('Gross',['I','I.1','I.2','I.3']),('Net',['III','I','II']),('Primary',['V','III','IV']),('Expenditure',['IV','IV.1','IV.2','IV.3','IV.4']),('Programmed',['IV.4','IV.4.1','IV.4.2'])]:
        v=[ci[k][2] for k in keys]; expected=v[0]; observed=v[1]-v[2] if name in ('Net','Primary') else sum(v[1:])
        test('CONOF preliminary November '+name+' identity',abs(expected-observed)<=.15,expected,observed,meta['camara_nov.pdf']['url'],'2026-11','critical','Rounded BRL bn; preliminary, no RTN upsert')
    test('CONOF November and Jan-Nov dividend',ci['I.3.2'][2:4]==[2.5,24.8],[2.5,24.8],ci['I.3.2'][2:4],meta['camara_nov.pdf']['url'],'2026-11')
    # Released headline is rounded; unidentified revisions remain at aggregate level.
    bridge=[[label,ci[k][2],later,later-ci[k][2],note] for label,k,later,note in [
        ('Net revenues','III',193.3,'Unallocated revisions / rounding'),('Primary expenditure','IV',202.4,'Unallocated revisions / rounding'),('Primary balance','V',-9.06,'Released headline; secondary report')]]
    rounding=-9.06-(193.3-202.4)
    test('November headline reconciliation with rounded reported components',abs(rounding)<=.1,0,rounding,'RTN press reporting vs CONOF','2026-11','critical','Rounding only. No allocation to individual rubrics.')
    metadata=json.loads((s/'rtn_meta.json').read_text())
    resources=[r.get('url','') for r in metadata['result']['resources']]
    test('RTN detailed November alternative retrieval',official,'November detailed official RTN','Verified user-provided official original' if official else next((u for u in resources if 'seriehistoricaout26' in u),'October detail not linked'),meta['rtn_meta.json']['url'],'2026-11','warning','Official supplied series verified against target month and identities; retain CONOF only for reconciliation.' if official else 'Both November publication URLs 404 and ARIA 403. CONOF A1 provides detailed provisional coverage, not definitive actual.')
    w=load_workbook(rtnpath,read_only=True,data_only=True);r=list(w['1.2'].values); ix=[i for i,x in enumerate(r[4]) if isinstance(x,dt.datetime) and x.year==2026]
    payer=[]
    for i in ix:
        for j in range(36,45):
            payer.append([r[4][i].strftime('%Y-%m'),r[j][0].split('  ',1)[-1].strip(),r[j][i]/1000,'RTN official payer detail','Not individually classified by cash alone'])
    for i in ix:
        v=sum(r[j][i] for j in range(36,45))/1000
        test('RTN issuer subtotal '+r[4][i].strftime('%Y-%m'),abs(v-r[35][i]/1000)<1e-8,r[35][i]/1000,v,'RTN 1.2 rows 36–45',r[4][i].strftime('%Y-%m'))
    jan_oct=sum(r[154][i] for i in ix)/1000
    if official:
        from run import rtn
        rr=rtn(rtnpath)
        for b,col in zip(bridge,('E','AW','AX')):
            b[2]=rr[col]['2026-11']/1000;b[3]=b[2]-b[1];b[4]='Exact official RTN; preliminary difference'
    w.close()
    bridge.append(['Jan-Nov primary official revised series',ci['V'][3],jan_oct,jan_oct-ci['V'][3],'Full nominal YTD RTN, no splice'] if official else ['Jan-Nov primary: October vintage + released November',jan_oct-9.06,-47.04,-47.04-(jan_oct-9.06),'Reported YTD vintage/price basis must be confirmed; do not splice'])
    rec=list(csv.DictReader((s/'cgu_dividend_records.csv').open()))
    amt=lambda q:sum(float(x['amount']) for x in rec if q(x))/1e9
    direct=lambda x: x['DETALHAMENTO'].startswith(('DIVIDENDOS-UNIAO','JUROS SOBRE O CAPITAL PROPRIO'))
    day=lambda date:amt(lambda x:x['date']==date and direct(x))
    total=amt(lambda x:True);direct_total=amt(direct); dec=amt(lambda x:x['date'].startswith('2026-12'))
    test('CGU exact raw-extract coverage',abs(total-54.368427)<1e-6,54.368427,total,meta['2026_Receitas.zip']['url'],'2026-12-23')
    test('CGU direct Union coverage',abs(direct_total-54.005043)<1e-6,54.005043,direct_total,meta['2026_Receitas.zip']['url'],'2026-12-23')
    test('CGU December coverage',abs(dec-29.515245)<1e-6,29.515245,dec,meta['2026_Receitas.zip']['url'],'2026-12-23')
    # Both BNDES issuer-disclosed cash payments match official RTN down to the real and CGU dates.
    bndes_cash=day('2026-05-08')+day('2026-08-25')
    bndes_rtn=sum(x[2] for x in payer if 'BNDES' in x[1])
    test('BNDES issuer and RTN exact cash',abs(bndes_cash-bndes_rtn)<1e-10,bndes_rtn,bndes_cash,meta['bndes_ri.html']['url'],'2026-08-25')
    min_declared=6.180+.111784+.087896; adjusted=min_declared/.25; cap=adjusted*.6; declared=min_declared+6.787
    test('BNDES 2025 earnings payout within 60% cap',declared<=cap,cap,declared,meta['bndes_ri.html']['url'],'2025','critical','Declared principal by earnings vintage: cash uplifts not included; August complementary 35% category not automatically extraordinary.')
    ordinary_est=17.376*.2902/2
    for date in ['2026-11-23','2026-12-21']:
        test('Petrobras scheduled ordinary cash match '+date,abs(day(date)-ordinary_est)<.001,ordinary_est,day(date),'Petrobras 2Q26 filing and CGU','2026-12-21','critical','Matched aggregate daily amount, not separately identified payer; within announcement rounding.')
    p23=day('2026-12-23');extra=15.6*.2902; rest=p23-extra
    # Do not allocate December 23 aggregate residual to a corporation or structural one-off.
    dividend_events=[
      ['2026-05-08','BNDES',day('2026-05-08'),'RTN + issuer + CGU match','Minimum ordinary distribution, 2025 earnings'],
      ['2026-08-25','BNDES',day('2026-08-25'),'RTN + issuer + CGU match','Complementary ordinary distribution within 60% of 2025 adjusted earnings; not an extraordinary distribution merely because complementary'],
      ['2026-11-23','Petrobras',day('2026-11-23'),'Daily amount matches issuer schedule and RTN November payer total' if official else 'Daily amount matches issuer schedule','Ordinary; RTN confirms monthly issuer cash' if official else 'Ordinary; inferred payer, not direct payer field'],
      ['2026-12-21','Petrobras',day('2026-12-21'),'Daily amount matches issuer schedule','Ordinary; inferred payer, not direct payer field'],
      ['2026-12-23','Direct Union aggregate',p23,'Observed CGU daily pooled posting','Includes dividend and JCP; no payer identifier'],
      ['2026-12-23','Petrobras',extra,'Announced extraordinary; implied direct entitlement','Issuer classification; subset of pooled posting, NOT additive; structural SPE threshold is distinct'],
      ['2026-12-23','Unallocated direct Union',rest,'Conditional residual after announced Petrobras entitlement','No extraordinary classification; BNDES/Caixa/other potential payments not assumed'],
      ['2026-12-23','Annual direct Union CGU',direct_total,'Observed CGU selected scope','Total (not additive to issuer lines)']]
    follow['bridge'] += [['CGU BNDES exact identified 2026 cash',bndes_cash,'RTN and issuer reconciled; ordinary payout on 2025 earnings',meta['bndes_ri.html']['url']],['BNDES 2025 adjusted net income (implied)',adjusted,'25% minimum declared divided by 25%; declared amounts not cash',meta['bndes_ri.html']['url']],['BNDES 2025 60% ordinary cap',cap,'Declared-basis ceiling for 2025 earnings vintage',meta['bndes_ri.html']['url']],['BNDES 2025 total disclosed declared distribution',declared,'Below 60% cap; does not classify future distributions',meta['bndes_ri.html']['url']],['Dec 23 direct Union pooled booking',p23,'Observed CGU; no payer field',meta['2026_Receitas.zip']['url']],['Dec 23 residual after Petrobras extraordinary entitlement',rest,'Conditional residual; unclassified, NOT additive',meta['2026_Receitas.zip']['url']]]
    # SPE uses an annual upper-cap benchmark, not the issuer label alone.
    fx=json.loads((s/'bcb_fx_daily.json').read_text()); dates=[dt.datetime.strptime(x['data'],'%d/%m/%Y').date() for x in fx]
    test('2026 FX daily coverage and unique dates',len(dates)==len(set(dates)) and max(dates)==dt.date(2026,12,29),str(dt.date(2026,12,29)),str(max(dates)),meta['bcb_fx_daily.json']['url'],'2026-12-29')
    rate=sum(float(x['valor']) for x in fx)/len(fx)
    petro_rtn=sum(x[2] for x in payer if 'Petrobras' in x[1])
    petro_proxy=petro_rtn+(0 if official else day('2026-11-23'))+day('2026-12-21')+extra
    cap_petro=50/5*.2902*rate
    test('Petrobras plan upper ordinary range', 'US$ 45 bilhões e US$ 50' in (s/'petro_plan.txt').read_text(),50,50 if 'US$ 45 bilhões e US$ 50' in (s/'petro_plan.txt').read_text() else None,meta['petro_plan.pdf']['url'],'2026')
    test('Petrobras 2Q distribution disclosed', '17.376' in (s/'petro_ordinary.txt').read_text() and '23 de novembro de 2026 e 21 de dezembro de 2026' in (s/'petro_ordinary.txt').read_text(),17.376,17.376 if '17.376' in (s/'petro_ordinary.txt').read_text() else None,meta['petro_ordinary.pdf']['url'],'2026')
    follow['bridge'] += [
      ['Petrobras RTN Jan-Nov official issuer cash' if official else 'Petrobras RTN Jan-Oct official issuer cash',petro_rtn,'RTN exact issuer cash','RTN 1.2'],
      ['Petrobras annual proxy through Dec 23 incl announced extra',petro_proxy,'Conditional: includes inferred ordinary matches and announced extra, not certified full-year payer cash',meta['petro_ordinary.pdf']['url']],
      ['Petrobras 2026 average FX through 29 Dec (BRL/USD)',rate,'BCB daily series 1; year not complete',meta['bcb_fx_daily.json']['url']],
      ['Petrobras SPE-style recurring cap, conditional',cap_petro,'USD50bn / 5 years × 29.02% direct Union × as-of average FX',meta['petro_plan.pdf']['url']],
      ['Petrobras SPE-style excess, conditional',max(0,petro_proxy-cap_petro),'Separate from issuer-announced extraordinary; not a certified actual or substituted into house benchmark',meta['spe2024.pdf']['url']],
      ['BNDES reported December proposal',10.7,'Board-approved reported in press, final shareholder decision pending as of 14 Dec; no payer settlement confirmed','https://www.jota.info/tributos-e-empresas/mercado/bndes-tem-dificuldade-para-pagar-dividendos-esperados-pela-uniao']]
    # Treasury published RPF basis, IFI carryover and alternate cash scenario.
    rpf=(ss/'rpf.txt').read_text(); ifi=(ss/'ifi.txt').read_text()
    test('RPF published expenditure and ordinary subsidy source',bool(re.search(r'Subsídios, Subvenções e Proagro\s+25\s+27\s+36',rpf)) and 'créditos extraordinários no período.' in rpf,True,True if 'créditos extraordinários no período.' in rpf else False,'RPF Table 21 and Annex III','2027')
    test('IFI separate January fuel extraordinary credit',bool(re.search(r'Créditos Extraordinários\s+0,0\s+0,0\s+3,8\s+0,0\s+21,0',ifi)) and 'em janeiro de 2027' in ifi,21,21 if '21,0 bilhões de créditos extraordinários' in ifi else None,'IFI RAF119 Table 11','2027-01')
    fuel=list(csv.DictReader((s/'cgu_fuel_actions.csv').open())); cash=sum(float(x['Valor Pago (R$)'])+float(x['Valor Restos a Pagar Pagos (R$)']) for x in fuel)/1e9
    # Latest independently downloaded CGU vintage is older than the supplied 27 Dec report.
    test('CGU selected fuel action cash snapshot',abs(cash-12.198)<.002,12.198,cash,meta['202612_Despesas.zip']['url'],'2026-12-18','critical','Exact action scope includes current payments and RAP paid; do not add to later reported 31.4.')
    implied=20.8+24.1+21
    fuel_evidence=[['IFI Nov YTD cash',20.8,'IFI RAF119 p41'],['IFI December estimate',24.1,'IFI RAF119 p41'],['IFI January 2027 estimate',21,'IFI RAF119 pp44–45'],['IFI implied program cash across year-end',implied,'Conditional total, not authorization'],['CGU selected December actions',cash,'Older 18 Dec public vintage; paid plus RAP paid'],['Later reported 2026 cash YTD',52.1,'User-supplied Santander 29 Dec, not independently verified'],['Later reported 2026 authorization',58.4,'User-supplied Santander, not cash'],['Conditional Jan cash if 52.1 paid by year end',implied-52.1,'Same program scope assumed; no new extension'],['Conditional Jan cash if whole 58.4 paid',implied-58.4,'Same program scope assumed; no new extension'],['RPF separately identified extraordinary carryover',0,'No separately identified amount; NOT evidence of zero future payment'],['RPF ordinary subsidies',36,'RPF Table 21, BRL bn'],['IFI ordinary subsidies',24.2,'IFI Table 11, separate from extraordinary credit'],['PLOA ordinary subsidies',35.7,'IFI Table 11 original August budget']]
    # SPE forensic reconstruction: published 2024 ledger is independent external benchmark.
    oldw=load_workbook(evidence/'spe2024.xlsx',read_only=True,data_only=True)
    old={r[1]:r for r in oldw['Resumo_ANUAL'].values if len(r)>4 and isinstance(r[1],int) and 2019<=r[1]<=2024};oldw.close()
    rev={2019:112.550,2020:-17.998,2021:75.885,2022:127.524,2023:26.409,2024:66.003}
    exp={2019:60.732,2020:456.168,2021:72.217,2022:67.073,2023:68.953,2024:.570}
    petro={2019:0,2020:0,2021:10.304,2022:35.717,2023:8.689,2024:12.131}
    forensic=[]
    for y in sorted(old):
        g=m[f'{y}-12'][3]/1000;im=(old[y][2]-old[y][3])*g/100;led=rev[y]-exp[y]
        forensic.append([str(y),g,rev[y],exp[y],led,im,im-led,petro[y],im-led-petro[y]])
    prev=forensic[-1]; new=83.866-.462; g=prev[1]; im=.81*g/100; lo=.80*g/100; hi=.82*g/100; gap=im-new
    test('SPE old 2024 discrepancy fingerprint',abs(prev[6]-12.131-.228)<.001,12.131+.228,prev[6],meta['spe2024.pdf']['url'],'2024','critical','Numerical match only: Petrobras extra dividend plus PSI Caixa; not proof of SPE coding cause.')
    test('SPE old 2021 discrepancy fingerprint',abs(forensic[2][6]-10.304)<.001,10.304,forensic[2][6],meta['spe2024.pdf']['url'],'2021','critical','Numerical match to Petrobras extra dividend; other vintages differ.')
    test('SPE new 2024 Petrobras fingerprint fits rounded ratios',lo<=new+12.131<=hi,[lo,hi],new+12.131,meta['spe2025.pdf']['url'],'2024','critical','Hypothesis consistent with rounded headline, not confirmed. Model does not insert a residual.')
    follow['spe_bridge'] += [['Old itemized adjustment (BRL bn)',prev[4]],['Old ratio-implied adjustment (BRL bn)',prev[5]],['Old unexplained residual (BRL bn)',prev[6]],['Old residual minus Petrobras and PSI Caixa (BRL bn)',prev[6]-12.131-.228],['New ratio-implied lower bound (BRL bn)',lo],['New ratio-implied upper bound (BRL bn)',hi],['New itemized plus Petrobras (hypothesis only, BRL bn)',new+12.131],['Itemized ledger revision (BRL bn)',new-prev[4]],['Implied adjustment revision (BRL bn)',im-prev[5]],['Residual revision (BRL bn)',gap-prev[6]],['Recurring balance using revised itemized ledger, rounded published headline (% GDP)',-.39-new/g*100]]
    if not official:follow['coverage'][0][3]='Official detailed file October. CONOF 9 Dec preliminary A1 November mapped; no official upsert.'
    follow['coverage'][7][3]='RTN issuer detail through '+('Nov' if official else 'Oct')+', CGU through Dec 23, BNDES matched, Petrobras ordinary date/amount matches, pooled Dec 23 remains unallocated'
    follow['coverage'][9][3]='Historical discrepancy isolated numerically; source confirmation pending; no plug in model'
    follow.update(camara=ct,november_bridge=bridge,dividend_payer=payer,dividend_events=dividend_events,fuel_evidence=fuel_evidence,spe_forensic=forensic)
    return follow

def add_cash_sensitivities(follow,base,cfg,metrics,test):
    # The official RPF scenario stays exactly as published. Additional cash is conditional.
    b=metrics(base,cfg)
    follow['carryover'].insert(0,['Published RPF baseline (no separately identified carryover)',0,0,0])
    for label,cash in [('IFI total less reported Dec 27 cash, conditional',13.8),('IFI total less full reported authorization, conditional',7.5)]:
        d=metrics({**base,'primary':base['primary']-cash,'expense':base['expense']+cash,'extra':base['extra']+cash},cfg)
        follow['carryover'].append([label,cash,100*(b['struct']-d['struct'])/base['gdp'],100*(b['demand']-d['demand'])/base['gdp']])
        test('Treasury incremental carryover structural neutrality '+label,abs(b['struct']-d['struct'])<1e-9,b['struct'],d['struct'],'RPF / IFI conditional cash bridge','2027')
    test('Treasury published baseline preserved',base['extra']==0,0,base['extra'],'RPF Table 21','2027','critical','No separately identified new extraordinary credit. Alternative cash scenarios above are not published Treasury forecast. Cash can settle 2026 obligations without new demand.')
if __name__=='__main__':
    meta=json.loads((DIR/'retrieval.json').read_text()); raw_cgu(DIR,meta)
    for name,source in [('camara_nov.txt','camara_nov.pdf'),('spe2024.txt','spe2024.pdf'),('spe2025.txt','spe2025.pdf'),('cgu_dividend_records.csv','2026_Receitas.zip'),('cgu_fuel_actions.csv','202612_Despesas.zip')]:
        p=DIR/name;meta[name]=dict(url=meta[source]['url'],status='derived_verified',sha256=sha(p),bytes=p.stat().st_size,parent_sha256=meta[source]['sha256'])
    (DIR/'retrieval.json').write_text(json.dumps(meta,indent=2)+'\n')
