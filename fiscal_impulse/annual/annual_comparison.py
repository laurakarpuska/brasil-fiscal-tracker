#!/usr/bin/env python3
"""Fiscal impulse annual bridge. Usage: python annual_comparison.py [workbook.xlsx].
Requires openpyxl. Reads historical December values and writes a reproducible CSV.
Frozen forecast inputs as of 29 December 2026; positive impulse = easing."""
from pathlib import Path
import sys, csv, json, math
from openpyxl import load_workbook
HERE=Path(__file__).resolve().parent
workbook=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'monthly/Brasil_Impulso_Fiscal_12m.xlsx'
w=load_workbook(workbook,read_only=True,data_only=True)
R=w['Rolling 12m']; P=w['% of GDP']
hist=[]
refs={}
keys=['gdp','rev','expense','primary','cycle','oil','export','atyp','install','relief','cancel','divdev','deposits','balances','concessions','other_rev','extra','election','aid','other_exp','cal','div','claimcash','other_fin','credit','cash_bridge','gap','price','ref','roy','reclass']
for row in [344,356]:
    a={c.column_letter:c.value for c in next(R.iter_rows(min_row=row,max_row=row))}
    p={c.column_letter:c.value for c in next(P.iter_rows(min_row=row,max_row=row))}
    assert a['B'].year==({344:2024,356:2025}[row]) and a['B'].month==12
    fields={'gdp':'L','rev':'D','expense':'T','primary':'C','atyp':'AG','cancel':'AL','divdev':'AH','deposits':'AI','balances':'AJ','concessions':'AK','other_rev':'AM','extra':'AO','election':'AQ','aid':'AP','cal':'AU','div':'AZ','claimcash':'BB','credit':'I','cash_bridge':'Y','roy':'F'}
    d={k:a[c]/1000 for k,c in fields.items()}
    rf={k:f"='Rolling 12m'!{c}{row}/1000" for k,c in fields.items()}
    for k,cs in [('other_exp',['AR','AS','AT','BD']),('other_fin',['BA','BC'])]:
        d[k]=sum(a[c] for c in cs)/1000
        rf[k]="=("+ "+".join(f"'Rolling 12m'!{c}{row}" for c in cs)+")/1000"
    for k,c in [('cycle','D'),('oil','E')]:
        d[k]=p[c]*d['gdp']; rf[k]=f"='% of GDP'!{c}{row}*'Rolling 12m'!L{row}/1000"
    for k,c in [('gap','E'),('price','G'),('ref','H')]:
        d[k]=a[c]*(100 if k=='gap' else 1); rf[k]=f"='Rolling 12m'!{c}{row}"+('*100' if k=='gap' else '')
    for k in ['export','install','relief','reclass']: d[k]=0
    # Match the audited SPE net adjustment; explicit residual assigned to historical other spending.
    d['other_exp']=sum(d[k] for k in ['atyp','cancel','divdev','deposits','balances','concessions','other_rev','cal'])-sum(d[k] for k in ['extra','election','aid'])-a['J']/1000
    rf['other_exp']='=('+ '+'.join(f"'Rolling 12m'!{c}{row}" for c in ['AG','AL','AH','AI','AJ','AK','AM','AU'])+'-'+ '-'.join(f"'Rolling 12m'!{c}{row}" for c in ['AO','AQ','AP','J'])+')/1000'
    hist.append(d); refs[str(row)]=rf
# Audit: Petrobras extraordinary distribution scheduled Dec 23: direct Union stake only.
petro=3740470811*1.21035949/1e9
prices=[70.86,100.93,82.49,80.52,69.14]
gap27=sum(.1+(-.6-.1)*i/6 for i in range(1,5))/4
base=dict(gap=.35,export=22.4,atyp=11.,install=6.5,relief=-3.4,cancel=13.6,claimcash=12.8,election=4.9615,aid=.2663,credit=226.06469,cal=0,divdev=-19.6+petro)
future=dict(gap=gap27,export=9.,atyp=0,install=0,relief=0,cancel=0,claimcash=0,election=0,aid=0,credit=226.06469,cal=8.54,divdev=0)
own26=dict(base,gdp=13667.1,primary=-41.001,rev=2636.1,expense=2677.101,price=89,ref=sum(prices)/5,div=32.2,extra=55.2)
own27=dict(future,gdp=14533.4,primary=-72.667,rev=2785.533,expense=2858.2,price=63,ref=(sum(prices[1:])+89)/5,div=45.8,extra=21)
stn26=dict(base,gdp=13628,primary=-77,rev=2605,expense=2682,price=92.3,ref=sum(prices)/5,div=55.3986,divdev=petro,extra=76.4068)
stn27=dict(future,gdp=14650,primary=8,rev=2826,expense=2817,price=95.23,ref=(sum(prices[1:])+92.3)/5,div=33,extra=0,export=3,gap=gap27+100*math.log(1.018/1.006))
for d in [own26,own27,stn26,stn27]:
    for k in ['deposits','balances','concessions','other_rev','other_exp','other_fin','cash_bridge']: d[k]=0.
    d['reclass']=34 if d is own27 or d is stn27 else 0.
    d['roy']=7.30147953569*d['price']/69.14
    d['cycle']=(d['rev']-d['reclass'])*(1-math.exp(-d['gap']/100))
    d['oil']=d['roy']*(math.exp(-d['gap']/100)-d['ref']/d['price'])
scenarios=hist+[own26,own27,stn26,stn27]
prior=[None,0,1,2,1,4]
titles=['2024 actual','2025 actual','2026E own','2027E own','2026E Treasury','2027E Treasury']
tax=['export','atyp','install','relief']
ntax=['cancel','divdev','deposits','balances','concessions','other_rev']
expense=['extra','election','aid','other_exp']
financial=['div','claimcash','other_fin']
BETA=.46; NORMAL=.009675012691627302
for d in scenarios:
    d['bridge']=d['primary']-(d['rev']-d['expense'])
    d['struct']=d['primary']-d['cycle']-d['oil']-sum(d[k] for k in tax+ntax)+sum(d[k] for k in expense)-d['cal']
    d['demand']=d['primary']+d['cash_bridge']-d['cycle']-d['oil']-sum(d[k] for k in financial)-BETA*(d['credit']-NORMAL*d['gdp'])
def share(d,k): return 100*d[k]/d['gdp']
def level(k):return [share(d,k) for d in scenarios]
def contribution(k,sign):return [None if j is None else sign*(share(d,k)-share(scenarios[j],k)) for d,j in zip(scenarios,prior)]
def pos(i):return None if prior[i] is None else prior[i]
for i,row in enumerate([344,356]):
    p=list(next(P.iter_rows(min_row=row,max_row=row,values_only=True)))
    print('historical struct',share(scenarios[i],'struct'),100*p[7]); assert abs(share(scenarios[i],'struct')-100*p[7])<1e-9
    print('historical demand',share(scenarios[i],'demand'),100*p[10]); assert abs(share(scenarios[i],'demand')-100*p[10])<1e-9
labels={'gdp':'Nominal GDP (R$bn)','rev':'Primary net revenue (after transfers)','expense':'Primary expenditure','bridge':'Accounting / rounding bridge','primary':'Primary balance (before target exclusions)','cycle':'Economic cycle','oil':'Oil price cycle','export':'Temporary oil export tax','atyp':'Other atypical taxes (historical: net tax items)','install':'Special installments','relief':'Temporary fuel tax relief','cancel':'Cancelled claims: structural classification','divdev':'Dividend deviation from recurring level','deposits':'Judicial deposits','balances':'Unclaimed balances','concessions':'Concessions','other_rev':'Other identified temporary revenue','extra':'Extraordinary expenditure','election':'Election expenditure','aid':'State financial aid','other_exp':'Other temporary spending (PSI, SOEs, rounding)','cal':'Precatórios calendar normalization','div':'All dividends','claimcash':'Cancelled claims: actual cash receipts','other_fin':'Other financial receipts net of capitalizations','credit':'BNDES disbursements','cash_bridge':'Cash-basis reconciliation','gap':'Output gap (%)','price':'Brent (USD/bbl)','ref':'Reference Brent (USD/bbl)','roy':'Oil-related revenue calibration (R$bn)','reclass':'IPI compensation reclassification (R$bn)','struct':'Structural primary balance','demand':'Demand-equivalent primary balance'}
rows=[]
def add(row,label,kind,key=None,sign=1,vals=None):
    if vals is None: vals=level(key) if kind=='level' else contribution(key,sign) if kind=='change' else [d[key] for d in scenarios]
    rows.append(dict(row=row,label=label,kind=kind,key=key,sign=sign,values=vals))
for start in [8,37]:
    for i,k in enumerate(['gdp','rev','expense','bridge','primary']):
        add(start+i,labels[k], 'raw' if k=='gdp' else 'level',k)
    add(start+5,'Headline fiscal impulse','change','primary',-1)
for row,k,s in [(14,'cycle',1),(15,'oil',1)]+[(16+i,k,1) for i,k in enumerate(tax+ntax)]+[(26+i,k,-1) for i,k in enumerate(expense)]+[(30,'cal',1)]:
    add(row,labels[k],'change',k,s)
add(31,labels['struct'],'level','struct')
add(32,'Structural fiscal impulse','change','struct',-1)
for row,k,s in [(43,'cycle',1),(44,'oil',1),(45,'cash_bridge',-1),(46,'div',1),(47,'claimcash',1),(48,'other_fin',1),(49,'credit',BETA)]:
    add(row,labels[k] if k!='credit' else 'BNDES (0.46 × change in disbursements/GDP)','change',k,s)
add(50,labels['demand'],'level','demand')
add(51,'Demand impulse','change','demand',-1)
add(33,'Reconciliation check (zero)','check',vals=[None if j is None else contribution('struct',-1)[i]-sum(r['values'][i] for r in rows if 13<=r['row']<=30) for i,j in enumerate(prior)])
add(52,'Reconciliation check (zero)','check',vals=[None if j is None else contribution('demand',-1)[i]-sum(r['values'][i] for r in rows if 42<=r['row']<=49) for i,j in enumerate(prior)])
for r in rows:
    if r['kind']=='check': assert all(v is None or abs(v)<1e-10 for v in r['values'])
inputrows={k:57+i for i,k in enumerate(keys+['bridge','struct','demand'])}
for k,row in inputrows.items():add(row,labels[k],'raw',k)
rows.sort(key=lambda r:r['row'])
for r in rows:
    if r['row'] in [9,10,12,13,31,32,50,51]: print(r['label'], ['' if v is None else round(v,4) for v in r['values']])
with (HERE/'annual_comparison.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['row','component','unit']+titles)
    for r in rows: writer.writerow([r['row'],r['label'],'pp GDP' if r['kind'] in ['change','check'] else '% GDP' if r['kind']=='level' else 'input / R$bn unless specified',*['' if v is None else round(v,9) for v in r['values']]])
json.dump(dict(rows=rows,refs=refs,inputs=inputrows,titles=titles,prior=prior,labels=labels,tax=tax,ntax=ntax,expense=expense,financial=financial,beta=BETA,normal=NORMAL,petro=petro),open(HERE/'model.json','w'),indent=2)
