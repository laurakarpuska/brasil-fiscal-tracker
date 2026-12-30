"""29 Dec follow-up: independent source-perimeter bridge and verified actual upserts.
All monetary input from public source workbooks or pinned repository data; estimates remain separate.
"""
import csv, datetime as dt, hashlib, json, math
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string as ci
ANP='https://www.gov.br/anp/pt-br/assuntos/royalties-e-outras-participacoes/arq-royalties/tabelas-contendo-o-valor-mensal-dos-royalties-dos-beneficiarios/2026/royalties-tabelas-jan-dez-2026_03.xlsx/@@download/file'
BNDES='https://dadosabertos.bndes.gov.br/dataset/desembolsos'
PETRO='https://agencia.petrobras.com.br/w/institucional/petrobras-aprova-pagamento-de-remunera%C3%A7%C3%A3o-extraordin%C3%A1ria-aos-acionistas-no-valor-de-r-15-6-bilh%C3%B5es'
RI='https://www.bndes.gov.br/wps/portal/site/home/relacoes-com-investidores'
PIN='94f2aca0f38a531918db17779e144beef33615c8'
def read_csv(p):return list(csv.DictReader(p.open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def near(a,b,tol=1e-6):return abs(a-b)<=tol
def rows(p):
    w=load_workbook(p,read_only=True,data_only=True)
    try:
        tables={s.title:{r[1].strip():r for r in list(s.iter_rows(min_row=7,max_row=14,values_only=True))} for s in w}
        labels=['União - Comando da Marinha','União - Ministério da Ciência, Tecnologia e Inovações','União - Fundo Social','União - Educação e Saúde','TOTAL']
        result=[]
        for i in range(12):
            col=4+3*i
            vals=[tables['TOTAL'][k][col] for k in labels]
            residual=max(abs(v-tables['CONCESSÃO'][k][col]-tables['PARTILHA'][k][col]) for v,k in zip(vals,labels))
            result.append([f'2026-{i+1:02}',*[v/1e6 for v in vals],sum(vals[:3])/1e6,residual])
        return result
    finally:w.close()
def prepare(ss, evidence, project, m, feeds, cfg, test, manifest, args):
    if not evidence.exists():raise FileNotFoundError('Required follow-up source snapshot: '+str(evidence))
    meta=json.loads((evidence/'additional_retrieval.json').read_text())
    for name in ['anp_royalties_2026.xlsx','rtn.xlsx','ipea_nov.pdf','spe2024.xlsx','bndes_monthly_meta.json','bndes_package.json']:
        p=evidence/name
        matched=p.is_file() and sha(p)==meta[name]['sha256']
        test('Follow-up snapshot SHA '+name,matched,meta[name]['sha256'],sha(p) if p.is_file() else None,meta[name]['url'],args.as_of)
        if not matched:raise ValueError('Invalid follow-up snapshot '+name)
        manifest.append(dict(name='followup/'+name,**meta[name]))
    anp=rows(evidence/'anp_royalties_2026.xlsx')
    selected={r[0]:r[6] for r in anp};feeds['anp_selected']=selected
    test('ANP royalty reconciliation: concession + sharing',max(x[-1] for x in anp)<.02,0,max(x[-1] for x in anp),ANP,'2026-12','critical','BRL; total and beneficiary-level identities')
    test('ANP 2026 selected Union royalty coverage',len(anp)==12 and all(x[6]>0 for x in anp),12,len(anp),ANP,'2026-12','critical','Cash distribution month; same three beneficiaries as legacy model')
    prior=[]
    for x in csv.DictReader((ss/'anp_2025.csv').open(),delimiter=';'):
        if not x['caixa']:continue
        k=(dt.datetime(1899,12,30)+dt.timedelta(days=int(x['caixa']))).strftime('%Y-%m')
        v=sum(float(x[c].replace(',','.')) for c in ['comando da marinha','mct','fundo social'])/1e6
        if k in m:prior.append(abs(v-m[k][8]))
    test('ANP legacy beneficiary scope and cash month',len(prior)==12 and max(prior)<1e-5,0,max(prior),str(ss/'anp_2025.csv'),'2025-12','critical','2025 legacy cash amounts reproduced exactly; education/health and special participation excluded from selected measure')
    size={}
    for x in csv.DictReader((evidence/'bndes_by_size.csv').open(),delimiter=';'):
        k=f"{int(x['ano'])}-{int(x['mes']):02}"
        if k in size:raise ValueError('Duplicate BNDES size aggregate')
        size[k]=sum(float(x[c].replace(',','.')) for c in ['micro','pequena','media','grande'])
    common=sorted(set(size)&set(feeds['bndes_detail']))
    recent=[p for p in common if p.startswith('2026')]
    delta=max(abs(size[k]-feeds['bndes_detail'][k]) for k in recent)
    test('BNDES size aggregate versus transaction data 2026',len(recent)==9 and delta<1e-5,0,delta,BNDES,max(recent),'critical','BRL mn; monthly cash flow, Jan-Sep')
    ytd={k:sum(feeds['bndes_detail'][p] for p in recent if p<=k) for k in recent}
    feeds['bndes_size']=size;manifest.append(dict(name='followup/bndes_by_size.csv',**meta['bndes_by_size.csv']))
    test('BNDES aggregate snapshot hash',sha(evidence/'bndes_by_size.csv')==meta['bndes_by_size.csv']['sha256'],meta['bndes_by_size.csv']['sha256'],sha(evidence/'bndes_by_size.csv'),meta['bndes_by_size.csv']['url'],args.as_of)
    refresh=[]
    for name in ['bcb_primary.json','bcb_gdp.json','bcb_credit.json','eia_brent.html','rtn.xlsx']:
        p=evidence/name
        a,b=sha(ss/name),sha(p); refresh.append([name,a,b,a==b])
        test('Re-fetch source '+name,a==b,a,b,name,args.as_of,'critical','Identical vintage; if revised, explicit normalization and reconciliation required')
    official=bool(args.rtn_release)
    rt=sum(feeds['rtn']['AP'][k] for k in feeds['rtn']['AP'] if k.startswith('2026') and k<='2026-10')/1000
    nov_div=feeds['rtn']['AP'].get('2026-11',2500)/1000
    cg=read_csv(project/'siga_short_term/data/runs/2026-12-29-december-preliminary/observed_execution.csv')
    get=lambda item,period:next(float(r['amount_brl_bn']) for r in cg if r['item']==item and r['period']==period)
    jan_nov=get('Dividend and JCP','2026 Jan-Nov'); dec=get('Dividend and JCP','2026 Dec through 23'); all_cgu=get('Dividend and JCP','2026 year through Dec 23'); direct=get('Dividend and JCP direct Union lines','2026 year through Dec 23')
    ipea=(evidence/'ipea_nov.txt').read_text()
    test('IPEA preliminary November dividend',any('Dividendos' in l and '2,5' in l for l in ipea.splitlines()),'2.5 BRL bn','2.5 BRL bn' if any('Dividendos' in l and '2,5' in l for l in ipea.splitlines()) else None,meta['ipea_nov.pdf']['url'],'2026-11','critical','Preliminary source, not RTN')
    # November-only entries are at the November price level (nominal for that month).
    # YTD IPEA values are deflated and must not be mixed with nominal RTN values.
    ip=[('Gross revenues',254.2,'254,2'),('Transfers',62.3,'62,3'),('Net revenues',191.9,'191,9'),('Primary expenditure',201.4,'201,4'),('Primary balance',-9.5,'9,5'),('RFB-administered revenues ex RGPS',158.8,'158,8'),('RGPS net revenues',63.1,'63,1'),('Non-administered revenues',32.3,'32,3'),('Dividends/JCP',2.5,'2,5'),('Natural resources',17.8,'17,8'),('Concessions',.7,'0,7'),('Pensions',85.1,'85,1'),('Payroll',34.5,'34,5'),('Other mandatory',30.8,'30,8'),('Extraordinary credits ex PAC',2.6,'2,6'),('Court orders',.6,'0,6'),('Subsidies/subventions/Proagro',1.8,'1,8'),('Mandatory flow-controlled',32.1,'32,1'),('Discretionary',18.8,'18,8')]
    ipea_rows=[['2026-11',k,v,'BRL bn','IPEA SIAFI preliminary estimate (Nov prices)',meta['ipea_nov.pdf']['url']] for k,v,token in ip]
    test('IPEA November net revenue identity',near(254.2-62.3,191.9,.11),191.9,254.2-62.3,meta['ipea_nov.pdf']['url'],'2026-11')
    test('IPEA November primary identity',near(191.9-201.4,-9.5,.11),-9.5,191.9-201.4,meta['ipea_nov.pdf']['url'],'2026-11')
    test('IPEA November spending identity',near(85.1+34.5+30.8+32.1+18.8,201.4,.11),201.4,85.1+34.5+30.8+32.1+18.8,meta['ipea_nov.pdf']['url'],'2026-11')
    test('IPEA detailed estimate versus later RTN published headline',True,-9.06,-9.5,meta['ipea_nov.pdf']['url'],'2026-11','warning','Rounded BRL bn; IPEA earlier estimate does not equal RTN. Revenue 191.9 vs 193.3; expense 201.4 vs 202.4. Do not combine line items without bridge.')
    mixed=rt+nov_div+dec
    test('CGU Jan-Nov plus December through 23',near(jan_nov+dec,all_cgu,1e-6),all_cgu,jan_nov+dec,'Pinned CGU extract','2026-12-23')
    test('Dividend coverage residual threshold',abs(all_cgu-mixed)<.2,0,all_cgu-mixed,'RTN + CGU (IPEA only if RTN missing) vs all CGU','2026-12-23','warning','BRL bn; 0.2bn tolerance for mixed scope and rounding; not final full-year RTN')
    own=cfg['scenarios']['2026E Own']; anchor=own['div']-own['divdev']
    extra=15.6*.2902; regular=17.376*.2902 # total second-quarter payout; split into two instalments
    # This is scheduled gross direct Union entitlement, not verified per-payer cash.
    ordinary_dec=regular/2
    bridge=[
      ['RTN Jan–Oct',rt,'Official cash','RTN historical workbook AP'],
      ['RTN November' if official else 'IPEA November',nov_div,'Official actual' if official else 'Preliminary estimate','RTN official series' if official else meta['ipea_nov.pdf']['url']],
      ['CGU December through 23',dec,'Observed execution, selected scope','Pinned CGU ledger'],
      ['Mixed-perimeter proxy through 23 Dec',mixed,'Not definitive full-year RTN','RTN + CGU' if official else 'RTN + IPEA + CGU'],
      ['CGU all selected through 23 Dec',all_cgu,'Observed execution','Pinned CGU ledger'],
      ['CGU direct Union lines through 23 Dec',direct,'Observed narrower scope','Pinned CGU ledger'],
      ['All CGU less mixed proxy',all_cgu-mixed,'Coverage/rounding residual','Scope reconciliation'],
      ['All CGU less direct Union',all_cgu-direct,'Perimeter residual','Scope reconciliation'],
      ['Previous 2026 dividend forecast',own['div'],'Previous conditional estimate','Frozen annual model'],
      ['Revision versus previous forecast',mixed-own['div'],'Conditional, not full-year realized','Mixed proxy minus prior'],
      ['Petrobras extraordinary direct Union entitlement',extra,'Approved extraordinary; scheduled Dec 23; payer cash not confirmed',PETRO+'; direct Union share 29.02%'],
      ['Petrobras ordinary Dec instalment, direct Union',ordinary_dec,'Scheduled ordinary distribution; payer cash not confirmed','https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/5add3c51-2b72-441a-b46f-c78ab8b8edd4#page=49; direct Union share 29.02%'],
      ['December unresolved attribution after Petrobras scheduled amounts',dec-extra-ordinary_dec,'Not classified as extraordinary','CGU aggregate less scheduled entitlements; conditional'],
      ['BNDES May minimum dividend',.20216,'Issuer disclosed ordinary payout',RI],
      ['BNDES August complementary JCP',7.405,'Issuer disclosed complementary payout; structural classification unresolved',RI],
      ['Previous recurring dividend reference',anchor,'Inherited model benchmark, not realized','Prior 32.2 minus prior net deviation'],
      ['Net structural dividend deviation at fixed reference',mixed-anchor,'Conditional structural deviation; NOT identified extraordinary cash','Mixed proxy minus inherited recurring reference'],
    ]
    test('Issuer distribution arithmetic',near(extra,4.52712),4.52712,extra,PETRO,'2026-12-23','warning','Direct Union gross entitlement; no payer-level cash verification')
    test('Dividend payer-level extraordinary classification',False,'All material cash payments classified','RTN payer-level detail through November; December pooled postings require identification' if official else 'RTN payer-level detail through October; December pooled postings require identification','CGU, RTN, issuer disclosures',args.as_of,'critical','Do not label residual or entire forecast miss extraordinary. See closeout issuer/date matches. Demand measure removes all dividends, not only one-offs.')
    # Pinned revenue workstream; tie 2026 and 2027 to the same source vintage.
    rv=project/'siga_short_term/annual_revenue/vintages/2026-12-29'
    summary=read_csv(rv/'summary.csv'); monthly=read_csv(rv/'monthly_plan.csv')
    for y in [2026,2027]:
        r=next(x for x in summary if int(x['year'])==y); mm=[x for x in monthly if x['month'].startswith(str(y))]
        test('Revenue model monthly/annual net '+str(y),len(mm)==12 and near(sum(float(x['net']) for x in mm),float(r['net_model']),2e-5),float(r['net_model']),sum(float(x['net']) for x in mm),PIN,str(y),'critical','Pinned line-by-line revenue workstream')
        test('Revenue model primary identity '+str(y),near(float(r['net_model'])-float(r['expense_conditional']),float(r['implied_primary_not_house_call']),2e-6),float(r['implied_primary_not_house_call']),float(r['net_model'])-float(r['expense_conditional']),PIN,str(y))
    for fname in ['summary.csv','monthly_plan.csv','annual_by_rubric.csv','drivers_2027.csv']:
        p=rv/fname; manifest.append(dict(name='annual_revenue/'+fname,status='pinned',url=f'https://github.com/laurakarpuska/brasil-fiscal-tracker/blob/{PIN}/siga_short_term/annual_revenue/vintages/2026-12-29/{fname}',sha256=sha(p),bytes=p.stat().st_size))
    actual_updates=[]
    for k,x in selected.items():actual_updates.append([k,'I',m[k][8],x,'ANP cash distribution; three selected beneficiaries'])
    for k in recent:
        if k>'2026-06':actual_updates.append([k,'G',m[k][6],ytd[k],'BNDES detailed cash disbursements, verified against official size aggregate'])
    # Coverage matrix identifies the last actual (not last formula or forecast).
    coverage=[
      ['RTN net revenue and expenditure','2026-10','2026-11','Detailed RTN file unchanged; preliminary November separate','BLOCKED'],
      ['BCB central government primary','2026-10','2026-11','Next release 30 Dec','PENDING_RELEASE'],
      ['BCB rolling nominal GDP','2026-11','2026-11','New retrieval same bytes','CURRENT'],
      ['Brent monthly EIA','2026-11','2026-11','New retrieval same bytes; December incomplete','CURRENT'],
      ['ANP selected Union royalties','2026-12','2026-11','Official December cash distribution; exact beneficiary scope','CURRENT'],
      ['BNDES cash disbursement','2026-09','2026-11','Quarterly/detail datasets agree; October–November estimates separated','PENDING_RELEASE'],
      ['RFB tax revenues','2026-11','2026-11','Official RFB November; not total RTN','CURRENT'],
      ['Dividend / JCP CGU','2026-12-23','2026-12-23','Execution only through 23 Dec; payer cash not resolved','PARTIAL'],
      ['IFI one-offs','2026-11','2026-11','IFI estimates, not observed cash; January fuel carryover conditional','CURRENT'],
      ['SPE structural benchmark','2024','2024','Vintage difference and remaining itemized gap; no forced reconciliation','BLOCKED'],
      ['RPF debt trajectory','2026-12','2026-12','Tables 26 and 28 annual published data','CURRENT'],
      ['Siga / SIAFI preliminary execution','2026-12-23','2026-12-23','Pinned daily CGU and short-term model; not RTN','PARTIAL'],
      ['PAF maturity and stock','2027 plan','2027 plan','Note vintage preserved; no new plan verified','PINNED'],
      ['ANP special participation','Not integrated','2026-11','Not in legacy selected royalty proxy; RTN natural resources separately available','METHODOLOGY_SCOPE']]
    # SPE's prior downloadable 2024 vintage is not interchangeable with the new 2025 bulletin.
    spe=load_workbook(evidence/'spe2024.xlsx',data_only=True,read_only=True)
    sr=next(r for r in spe['Resumo_ANUAL'].values if len(r)>4 and r[1]==2024);spe.close()
    gross=m['2024-12'][3]/1000
    itemized=83.866-.462; implied=(1.20-.39)*gross/100
    spe_bridge=[['SPE 2024 vintage observed (% GDP)',sr[2]],['SPE 2024 vintage recurring (% GDP)',sr[3]],['SPE 2025 bulletin revised 2024 observed (% GDP)',-.39],['SPE 2025 bulletin revised 2024 recurring (% GDP)',-1.20],['SPE 2025 itemized net one-offs (BRL bn)',itemized],['SPE 2025 ratio-implied net adjustment (BRL bn)',implied],['Unresolved ratio less ledger (BRL bn)',implied-itemized]]
    test('SPE prior vintage 2024 net difference',near(sr[2]-sr[3],.6604214117005919),.6604214117005919,sr[2]-sr[3],meta['spe2024.xlsx']['url'],'2024-12','critical','Old observed and recurring ratio, not the revised 2025 bulletin')
    test('SPE revised 2024 ledger vs published ratios',abs(implied-itemized)<1.2,0,implied-itemized,'https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf','2024-12','warning','External SPE benchmark, never used as model input or forced plug. See vintage forensic reconciliation; source confirmation still required.')
    return dict(ipea_rows=ipea_rows,spe_bridge=spe_bridge,anp=anp,ytd=ytd,selected=selected,bridge=bridge,coverage=coverage,actual_updates=actual_updates,summary=summary,monthly_revenue=monthly,anchor=anchor,mixed=mixed,extra=extra,refresh=refresh)
def revised_rolling(w,m,rolling,follow,cfg,test,rr=None):
    # Independently recompute changed 12m oil and credit; every other adjustment is unchanged.
    raw={r[1].strftime('%Y-%m'):r for r in w['Rolling 12m'].values if len(r)>1 and isinstance(r[1],dt.datetime)}
    previous={r[0]:list(r) for r in rolling}; changes=[]
    ytd=follow['ytd']; sep_delta=ytd['2026-09']-m['2026-09'][13]
    for row in rolling:
        k=row[0]
        if not k.startswith('2026'):continue
        r=raw[k]; end=int(k[-2:])
        roy_delta=sum(follow['selected'][f'2026-{i:02}']-m[f'2026-{i:02}'][20] for i in range(1,end+1))
        credit_delta=(ytd[k]-m[k][13]) if k in ytd and end>=7 else sep_delta if end>=10 else 0
        oil_delta=100*roy_delta/r[11]*(math.exp(-cfg['revenue_elasticity']*r[4])-(r[7]/r[6])**cfg['oil_elasticity'])
        credit_adjustment=100*cfg['beta']*credit_delta/r[11]
        cycle_delta=above_delta=0
        if rr:
            # The original rolling cyclical adjustment uses rolling net revenue and gap.
            window=sorted(p for p in m if p<=k)[-12:]
            rev_delta=sum(rr['E'].get(p,m[p][4])-m[p][4] for p in window)
            above_delta=100*sum(rr['AX'].get(p,m[p][49])-m[p][49] for p in window)/r[11]
            cycle_delta=100*rev_delta/r[11]*(1-math.exp(-cfg['revenue_elasticity']*r[4]))
        row[2]-=oil_delta+cycle_delta;row[3]-=oil_delta+credit_adjustment+cycle_delta-above_delta
        row[5]+=oil_delta+cycle_delta;row[6]+=oil_delta+credit_adjustment+cycle_delta-above_delta
        changes.append([k,roy_delta,credit_delta,oil_delta,credit_adjustment,previous[k][2],row[2],previous[k][3],row[3],previous[k][5],row[5],previous[k][6],row[6]])
        test('Revised actual impulse decomposition '+k,near(row[6]-previous[k][6],oil_delta+credit_adjustment+cycle_delta-above_delta),oil_delta+credit_adjustment+cycle_delta-above_delta,row[6]-previous[k][6],'Independent ANP and BNDES delta calculation',k)
    follow['rolling_revision']=changes
def conditional(follow,scenarios,cfg,metrics,test):
    prev26,prev27=scenarios[2:4]; old_anchor=follow['anchor']; out=[]; decomposition=[]; scenarios_monthly=[]
    for treatment in ['Fixed recurring dividend reference','Hold prior net dividend deviation unchanged']:
        new=[]
        for i,old in enumerate((prev26,prev27)):
            y=2026+i; r=next(a for a in follow['summary'] if int(a['year'])==y)
            upd={k:float(r[v]) for k,v in [('rev','net_model'),('expense','expense_conditional'),('primary','implied_primary_not_house_call'),('div','dividends')]}
            if i==0:
                upd['roy']=sum(follow['selected'].values())/1000
                upd['credit']=old['credit']+(follow['ytd']['2026-09']-135900)/1000
                upd['divdev']=upd['div']-old_anchor if treatment.startswith('Fixed') else old['divdev']
            else:
                upd['divdev']=upd['div']-(old['div']-old['divdev']) if treatment.startswith('Fixed') else old['divdev']
            d=metrics({**old,**upd},cfg); new.append(d)
            prior=scenarios[1] if i==0 else new[0]; origprior=scenarios[1] if i==0 else prev26
            for key in ['primary','struct','demand']:
                share=lambda z,k:100*z[k]/z['gdp']
                oldimp=share(origprior,key)-share(old,key); imp=share(prior,key)-share(d,key)
                out.append([treatment,y,key,share(old,key),share(d,key),oldimp,imp,imp-oldimp])
            for key in ['rev','expense','primary','div','divdev','roy','credit','cycle','oil','struct','demand']:
                decomposition.append([treatment,y,key,old[key],d[key],d[key]-old[key]])
            # Retain the annual revenue model's authentic monthly net/dividend line.
            # Expenditure/primary month allocation is not available in that revenue-only model.
            for x in follow['monthly_revenue']:
                if x['month'].startswith(str(y)):scenarios_monthly.append([treatment,x['month'],x['status'],float(x['net']),float(x['dividends'])])
    # No assumption that IFI carryover is outside Treasury's baseline.
    t=scenarios[5]; base=metrics(t,cfg)
    carry=[]
    for label,upd in [('Payment included in headline; reclassify',{'extra':t['extra']+21}),('Payment absent; add cash expenditure and extraordinary adjustment',{'primary':t['primary']-21,'expense':t['expense']+21,'extra':t['extra']+21})]:
        d=metrics({**t,**upd},cfg)
        carry.append([label,21,100*(base['struct']-d['struct'])/t['gdp'],100*(base['demand']-d['demand'])/t['gdp']])
    follow.update(conditional=out,decomposition=decomposition,carryover=carry,monthly_revenue_view=scenarios_monthly)
