"""Check native formulas, chart bindings, source identities and release-specific controls."""
import argparse, zipfile, re
from openpyxl import load_workbook
p=argparse.ArgumentParser();p.add_argument('xlsx');p.add_argument('--november-fixture',action='store_true');args=p.parse_args()
w=load_workbook(args.xlsx,read_only=True,data_only=True)
assert len(w.sheetnames)==28
r=[x for x in w['Audit'].values][8:]; checked=0
for row in r:
    for i,v in enumerate(row[2:14],2):
        if isinstance(v,(int,float)):
            assert abs(v)<(.02 if i>=12 else .1),(row[1],i,v)
            checked+=1
latest={row[1]:row for row in list(w['Latest'].values)[8:] if row[1]}
assert latest['Natural resources'][4] is not None
assert latest['Mandatory'][4] is not None
dates=[r[1] for r in w['Monthly real'].values if hasattr(r[1],'year')]
if args.november_fixture:
    assert max(dates).strftime('%Y-%m')=='2026-11'
    for k,e in {'Net revenue':.06158,'Primary expenditure':.04574,'Mandatory':.03926,'Discretionary':.11662,'Natural resources':.35156,'Cofins':.01389,'IRRF labor':-.04123,'Corporate income taxes':.05515}.items():
        assert abs(latest[k][4]-e)<.0001,(k,latest[k][4],e)
# Independent raw RTN reconstruction (not using the derived Rolling tables).
def raw_rows(sheet):
    rows=list(w[sheet].values);h=rows[7]
    ix={int(v[1:4]):i for i,v in enumerate(h) if isinstance(v,str) and re.match(r'R\d{3} ',v)}
    return {r[1]:{k:r[i] for k,i in ix.items()} for r in rows[8:] if hasattr(r[1],'year')}
def calc_partition(row):
    gross=row[6];corporate=row[17]+row[26];labor=row[19];consumption=row[9]+row[24]+row[25]
    other=row[7]+row[34]+row[30]-corporate-labor-consumption-row[47]-row[36]
    return gross,[corporate,labor,consumption,row[31],row[47],row[36],other],row[24]
def rolling(rows,date):
    dates=sorted(rows);j=dates.index(date)
    if j<11:return None
    req=[6,7,9,17,19,24,25,26,30,31,34,36,47];window=[rows[d] for d in dates[j-11:j+1]]
    if any(not isinstance(r[k],(int,float)) for r in window for k in req):return None
    return calc_partition({k:sum(r[k] for r in window) for k in req})
nom=raw_rows('RTN raw nominal');real=raw_rows('RTN raw real')
shares=list(w['Revenue shares'].values)[8:];contrib=list(w['Revenue growth contributions'].values)[8:]
nshares=ncontrib=0
for r,q in zip(shares,contrib):
    d=r[1];assert d==q[1]
    if not hasattr(d,'year'):continue
    x=rolling(nom,d)
    if x and x[0]>0:
        g,a,co=x;assert max(abs(v-e) for v,e in zip(r[3:10],a))<.1
        assert abs(r[2]-g)<.1 and abs(r[11])<.1 and abs(r[19]-1)<1e-8
        assert max(abs(v-e/g) for v,e in zip(r[12:19],a))<1e-8
        assert abs(r[20]-co/g)<1e-8 and abs(r[21]-(a[0]+a[1]+a[4]+co)/g)<1e-8
        nshares+=1
    else:assert r[19] is None or r[19]==''
    dates_real=sorted(real);j=dates_real.index(d)
    cur=rolling(real,d);pr=rolling(real,dates_real[j-12]) if j>=12 else None
    if cur and pr and pr[0]>0:
        expected=[(a-b)/pr[0]*100 for a,b in zip(cur[1],pr[1])]
        assert max(abs(v-e) for v,e in zip(q[4:11],expected))<1e-7
        assert abs(q[12]-(cur[0]/pr[0]-1)*100)<1e-7 and abs(q[13])<1e-7
        ncontrib+=1
    else:assert q[12] is None or q[12]==''
assert nshares>0 and ncontrib>0
print(f'PASS: {nshares} complete nominal share windows and {ncontrib} real contribution windows independently reconstructed from RTN raw rows.')
# Independently reconstruct discretionary adjustments from the approved ledger and official raw row 145.
ledger={}
for r in list(w['One-off ledger'].values)[8:]:
    if r[5]=='Include':
        assert r[4]==145 and r[3]>0
        ledger[r[1]]=ledger.get(r[1],0)+r[3]
a=list(w['One-off monthly'].values)[8:]
corrected={};reported={}
for r in a:
    d=r[1]
    if d not in real or not isinstance(real[d][145],(int,float)):continue
    raw=real[d][145];n=nom[d][145];deduct=ledger.get(d,0)
    expected=deduct*raw/n if deduct else 0
    assert abs(r[6]-expected)<1e-6 and abs(r[7]-(raw-expected))<1e-6,(d,r[6],expected)
    corrected[d]=raw-expected;reported[d]=raw
for r in a:
    d=r[1]
    if d not in corrected:continue
    ds=sorted(corrected);j=ds.index(d)
    if j>=23 and all(ds[k].year*12+ds[k].month==ds[j].year*12+ds[j].month-(j-k) for k in range(j-23,j+1)):
        cur=sum(corrected[x] for x in ds[j-11:j+1]);prev=sum(corrected[x] for x in ds[j-23:j-11])
        if prev>0:assert abs(r[11]-(cur/prev-1))<1e-9,(d,r[11])
print(f'PASS: {len(corrected)} expenditure months reconstructed; {len(ledger)} adjusted months.')
w.close()
with zipfile.ZipFile(args.xlsx) as z:
    assert z.testzip() is None
    charts=[n for n in z.namelist() if re.fullmatch(r'xl/charts/chart\d+\.xml',n)]
    assert len(charts)==10
    assert all(b'Chart data' in z.read(n) for n in charts)
    assert b'Revenue shares' in z.read('xl/charts/chart3.xml')
    combo=[n for n in charts if b'<c:barChart>' in z.read(n) and b'<c:lineChart>' in z.read(n)]
    assert len(combo)==1 and b'<c:barChart>' in z.read(combo[0]) and b'<c:lineChart>' in z.read(combo[0])
    for n in z.namelist():
        if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',n):assert b't="e"' not in z.read(n),n
print(f'PASS: {checked} numeric audit cells within tolerance; 10 native chart objects; no stored Excel errors.')
