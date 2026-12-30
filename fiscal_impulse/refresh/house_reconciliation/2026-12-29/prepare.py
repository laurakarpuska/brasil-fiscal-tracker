"""Recover high-precision cash flows using the existing integrated vintage and original RTN."""
import csv,sys,json,hashlib
from pathlib import Path
def dump(p,a):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=a[0],lineterminator='\n');w.writeheader();w.writerows(a)
def prepare(root,output):
    integrated=root/'siga_short_term/annual_revenue/integrated'
    sys.path.insert(0,str(integrated))
    import model as m
    p=json.loads(Path(__file__).with_name('policy.json').read_text())
    rel=integrated/'releases'/p['release']
    meta=json.loads((rel/'manifest.json').read_text())
    book=root/'fiscal_impulse/refresh/source_snapshots/2026-12-29-rtn-nov/rtn.xlsx'
    if hashlib.sha256(book.read_bytes()).hexdigest()!=meta['workbook_sha256']:raise ValueError("RTN sha256")
    ar={r['month']:r for r in m.read_rtn(book) if '2026-01'<=r['month']<='2027-12'}
    ae={k:v for k,v in m.expense_actual(m.extract_detail(book)).items() if '2026-01'<=k<='2027-12'}
    a,d=[json.loads((rel/(k+'_drivers.json')).read_text()) for k in ('revenue','expense')]
    ledger=m.load(rel/'revenue_policy_2027.csv')
    fp=hashlib.sha256(json.dumps({'expense':d,'revenue':a,'ledger':ledger},sort_keys=True).encode()).hexdigest()
    if fp!=meta['assumption_sha256']: raise ValueError('Drivers changed')
    r,e,_=m.projection(ar,ae,d,a,ledger)
    plan=m.dashboard_long(r,e)
    for name,rs,field in [('monthly_plan',plan,'value_brl_bn'),('annual_by_rubric',m.summary_long(plan,d),'annual')]:
        old=m.load(rel/(name+'.csv'))
        for x,y in zip(old,rs,strict=True):
            if any(x[k]!=y[k] for k in list(x)[:4]) or round(y[field],6)!=float(x[field]) or x.get('status')!=y.get('status'):raise ValueError((name,x,y))
        print(name,len(old),'reproduced to all published digits')
    output.mkdir(exist_ok=True,parents=True); dump(output/'precise.csv',plan)
    print('Observed',max(ar),len(ar),len(ae),'months, official RTN',meta['workbook_sha256'])
if __name__=='__main__':prepare(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
