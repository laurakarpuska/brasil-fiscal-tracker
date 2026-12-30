"""Structural workbook crosswalk; no blanket subtraction from discretionary expenditure.
Export only expense reference fields, never forecasts or raw structural model."""
import argparse,csv,hashlib,datetime as dt
from pathlib import Path
from openpyxl import load_workbook
FIELDS={'AJ':'Election funding','AK':'State aid','BK':'Extraordinary credits','BH':'Discretionary RTN','BY':'Extraordinary cash','BZ':'State aid cash','CA':'Election cash','CB':'PSI cash','CC':'PSI accrual','CD':'SOE capitalization','CE':'Precatório calendar','CF':'Temporary cash expense','CP':'Coverage'}
def export(source,out,through):
    w=load_workbook(source,read_only=True,data_only=True);s=w['Monthly'];h=list(s.iter_rows(min_row=8,max_row=8,values_only=True))[0]
    from openpyxl.utils.cell import column_index_from_string as ci
    assert h[ci('BH')-1]=='Discretionary' and 'SOE capitalization' in h[ci('CD')-1]
    digest=hashlib.sha256(Path(source).read_bytes()).hexdigest()
    with open(out,'w',newline='',encoding='utf-8') as f:
        c=csv.writer(f);c.writerow(['Month',*FIELDS.values(),'Source SHA256'])
        for r in s.iter_rows(min_row=9,values_only=True):
            if isinstance(r[1],dt.datetime) and r[1]<=through:c.writerow([r[1].strftime('%Y-%m'),*[r[ci(k)-1] for k in FIELDS],digest])
    w.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--through',required=True,help='Last observed RTN period YYYY-MM (never forecast)');a=p.parse_args();export(a.source,a.out,dt.datetime.strptime(a.through,'%Y-%m'))
