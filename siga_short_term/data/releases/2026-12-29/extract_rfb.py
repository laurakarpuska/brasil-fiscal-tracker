"""Extract published RFB Tables I/I-A/II/II-A as-is from November 2026 PDF layout.
Run: pdftotext -layout rfb_nov.pdf rfb_nov.txt; python extract_rfb.py
Values R$ million, not comparable with RTN net revenue. Hierarchical rows overlap.
"""
import re,csv
from pathlib import Path
s=Path('rfb_nov.txt').read_text()
pages={}
for p in s.split('\f'):
    x=re.search(r'^\s*TABELA (I|I-A|II|II-A)\s*$',p,re.M)
    if x: pages[x.group(1)]=p
def num(t):
    if t in ('-', ''):return ''
    t=t.strip().replace('.','').replace(',','.')
    if t.startswith('('):t='-'+t[1:-1]
    return float(t)
def table(k):
    a=[]
    for line in pages[k].splitlines():
        cells=re.split(r'\s{2,}',line.strip())
        if len(cells)==6 and re.fullmatch(r'[\d.]+',cells[1]) and all(re.fullmatch(r'[\d.,()\-]+',v) for v in cells[1:]):
            label=cells[0]; level=len(line)-len(line.lstrip()); a.append((label,level,[num(i) for i in cells[1:]]))
    return a
t=[table(k) for k in ['I','I-A','II','II-A']]
assert len(t[0])==36, len(t[0])
assert all([r[0] for r in a]==[r[0] for r in t[0]] for a in t)
rows=[]
parent={}; lastmain=''
for i,(label,level,vals) in enumerate(t[0]):
    a,b,c,d=[z[i][2] for z in t]
    # Labels "ENTIDADES FINANCEIRAS" / "DEMAIS EMPRESAS" repeat; retain their parent.
    if label in ('ENTIDADES FINANCEIRAS','DEMAIS EMPRESAS'): qualified=f'{lastmain} / {label}'
    else: qualified=label;lastmain=label
    rows.append(dict(row=i+1,rubric=qualified,source_label=label,scope='RFB federal collections; hierarchical lines; do not sum all rows',
                     nov26_nominal_brl_mn=a[0],oct26_nominal_brl_mn=a[1],nov25_nominal_brl_mn=a[2],nov_nominal_yoy_pct=a[4],
                     nov26_real_brl_mn=b[0],nov25_real_brl_mn=b[2],nov_real_yoy_pct=b[4],
                     jan_nov26_nominal_brl_mn=c[0],jan_nov25_nominal_brl_mn=c[1],ytd_nominal_yoy_pct=c[2],
                     jan_nov26_real_brl_mn=d[0],jan_nov25_real_brl_mn=d[1],ytd_real_yoy_pct=d[2]))
with open('rfb_november_rubrics.csv','w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# Published separate adjustment table (Nov 2026 prices), not an RTN measure.
adjusted=[
 ('Receita administrada pela RFB',242634,224724,17910,7.97,2810797,2629982,180815,6.88),
 ('Principais fatores não recorrentes e alterações na legislação',11605,0,11605,'',41384,0,41384,''),
 ('IRPJ/CSLL atípicos',8000,0,8000,'',22000,0,22000,''),
 ('Imposto de exportação sobre óleo bruto',3605,0,3605,'',19384,0,19384,''),
 ('Resultado excluindo fatores identificados',231029,224724,6305,2.81,2769413,2629982,139431,5.30)]
with open('rfb_adjusted_receipts.csv','w',newline='') as h:
    w=csv.writer(h);w.writerow(['rubric','nov26_real_brl_mn','nov25_real_brl_mn','nov_real_delta_brl_mn','nov_real_yoy_pct','jan_nov26_real_brl_mn','jan_nov25_real_brl_mn','ytd_real_delta_brl_mn','ytd_real_yoy_pct']);w.writerows(adjusted)
print(len(rows),'rows extracted from four tables.')
