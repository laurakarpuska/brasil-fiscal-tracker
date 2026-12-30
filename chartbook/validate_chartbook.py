"""Check native formulas, chart bindings, source identities and release-specific controls."""
import argparse, zipfile, re
from openpyxl import load_workbook
p=argparse.ArgumentParser();p.add_argument('xlsx');p.add_argument('--november-fixture',action='store_true');a=p.parse_args()
w=load_workbook(a.xlsx,read_only=True,data_only=True)
assert len(w.sheetnames)==22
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
if a.november_fixture:
    assert max(dates).strftime('%Y-%m')=='2026-11'
    for k,e in {'Net revenue':.06158,'Primary expenditure':.04574,'Mandatory':.03926,'Discretionary':.11662,'Natural resources':.35156,'Cofins':.01389,'IRRF labor':-.04123,'Corporate income taxes':.05515}.items():
        assert abs(latest[k][4]-e)<.0001,(k,latest[k][4],e)
w.close()
with zipfile.ZipFile(a.xlsx) as z:
    assert z.testzip() is None
    charts=[n for n in z.namelist() if re.fullmatch(r'xl/charts/chart\d+\.xml',n)]
    assert len(charts)==9
    assert b'Rolling YoY' in z.read('xl/charts/chart3.xml')
    for n in z.namelist():
        if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',n):assert b't="e"' not in z.read(n),n
print(f'PASS: {checked} numeric audit cells within tolerance; 9 native chart objects; no stored Excel errors.')
