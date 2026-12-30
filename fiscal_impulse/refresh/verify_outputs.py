"""Verify saved workbook outputs and HTML against the numeric review results."""
import json,sys,math,zipfile
from pathlib import Path
from openpyxl import load_workbook
out=Path(sys.argv[1]);d=json.loads((out/'review_results.json').read_text())
a={x['row']:x['values'] for x in d['annual_rows']}
w=load_workbook(out/'Brasil_Impulso_Fiscal_12m.xlsx',data_only=True)
f=load_workbook(out/'Brasil_Impulso_Fiscal_12m.xlsx',data_only=False)
c=load_workbook(out/'Brazil_Fiscal_Outlook_Charts.xlsx',data_only=True)
cf=load_workbook(out/'Brazil_Fiscal_Outlook_Charts.xlsx',data_only=False)
checks=[]
def ck(test,ok,expected,observed):
    checks.append(dict(test=test,status='PASS' if ok else 'FAIL',expected=expected,observed=observed))
def close(x,y):return x is not None and y is not None and math.isclose(x,y,abs_tol=1e-8,rel_tol=0)
for row,rr in [(32,48),(51,49),(13,47),(12,44),(31,45),(50,46)]:
 for i in range(4):
    observed=w['Scenario rollup'].cell(rr,i+3).value
    ck(f'Excel scenario {row}/{i}',close(observed,a[row][i+2]),a[row][i+2],observed)
    old=w['Annual Comparison'].cell(row,i+5).value
    ck(f'Annual linked {row}/{i}',close(old,a[row][i+2]),a[row][i+2],old)
for i,r in enumerate(d['debt'],6):
 for j,k in [(3,'reference'),(4,'initial'),(5,'conditional')]:
    actual=c['07 Debt trajectory'].cell(i,j).value
    ck(f'Debt chart data {i}/{j}',actual is None and r[k] is None or close(actual,r[k]),r[k],actual)
for book,filename in [(w,'operational'),(c,'chart pack')]:
 errors=[f'{s.title}!{x.coordinate}: {x.value}' for s in book for row in s for x in row if x.data_type=='e']
 ck(filename+' formula errors',not errors,0,len(errors))
for n in ['Dashboard','Annual Comparison','Monthly','Methodology']:
 ck('Original sheet '+n,n in w.sheetnames,n,n if n in w.sheetnames else None)
ck('November BCB balance not filled',w['Monthly']['C367'].value is None,None,w['Monthly']['C367'].value)
for period,col,previous,value,source in d['followup']['actual_updates']:
    year,month=map(int,period.split('-'));row=9+(year-1997)*12+month-1
    actual=w['Monthly'][f'{col}{row}'].value
    ck('Actual upsert '+period+' '+col,close(actual,value),value,actual)
for r in d['rolling']:
    if not r[0].startswith('2026'):continue
    year,month=map(int,r[0].split('-'));row=9+(year-1997)*12+month-1
    for i,col in [(1,'C'),(2,'H'),(3,'K')]:
        obs=w['% of GDP'][f'{col}{row}'].value
        ck('Revised rolling level '+r[0]+col,close(100*obs,r[i]),r[i],100*obs)
    for i,col in [(4,'C'),(5,'H'),(6,'K')]:
        obs=w['Fiscal Impulse'][f'{col}{row}'].value
        ck('Revised rolling impulse '+r[0]+col,close(obs,r[i]),r[i],obs)
ck('November actual BNDES not fabricated',w['Monthly']['G367'].value is None,None,w['Monthly']['G367'].value)
ck('Debt Treasury initial native chart',len(cf['07a Treasury debt only']._charts)==1,1,len(cf['07a Treasury debt only']._charts))
chart_count=sum(len(s._charts) for s in cf)
ck('Native charts',chart_count>=12,12,chart_count)
for s in cf:
 for ch in s._charts:
    for ser in ch.series:
        link=ser.val.numRef.f if ser.val and ser.val.numRef else None
        ck('Chart native linked series '+s.title,bool(link),'cell range',link)
html=(out/'Brazil_Fiscal_Outlook_2026-12-29_review.html').read_text()
ck('HTML review gate',('PUBLICATION '+d['publication_status']) in html,d['publication_status'],d['publication_status'] if ('PUBLICATION '+d['publication_status']) in html else None)
ck('HTML Treasury debt plot','id="treasury-debt-chart"' in html,True,'id="treasury-debt-chart"' in html)
for x in d['debt']:
    ck('HTML debt value '+str(x['year']),f"{x['reference']:.1f}" in html,x['reference'],f"{x['reference']:.1f}")
if 'camara' in d['followup']:
    fu=d['followup']
    for sheet,key in [('CONOF preliminary','camara'),('November RTN bridge','november_bridge'),('RTN dividend issuers','dividend_payer'),('Dividend event matches','dividend_events'),('Fuel evidence','fuel_evidence'),('SPE forensic','spe_forensic')]:
        rows=fu[key]
        for i,r in enumerate(rows,6):
            for j,v in enumerate(r,2):
                obs=w[sheet].cell(i,j).value
                ok=close(obs,v) if isinstance(v,(int,float)) else obs==v
                ck(f'Closeout {sheet} {i}/{j}',ok,v,obs)
    for id in ['conof-bridge','dividend-events','fuel-evidence','spe-forensic']:
        ck('HTML closeout table '+id,('id="'+id+'"') in html,True,('id="'+id+'"') in html)
if (out/'excel_driver_test.json').exists():
 v=json.loads((out/'excel_driver_test.json').read_text());ck('Workbook beta change and restore',v['status']=='PASS','PASS',v['status'])
else:ck('Workbook beta change and restore',False,'PASS','not executed')
(out/'output_verification.json').write_text(json.dumps(checks,indent=2))
print('Output tests',len(checks),'failures',sum(x['status']=='FAIL' for x in checks))
if any(x['status']=='FAIL' for x in checks):
 for x in checks:
    if x['status']=='FAIL':print(x)
 sys.exit(1)
