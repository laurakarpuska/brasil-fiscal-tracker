"""Structural workbook crosswalk; no blanket subtraction from discretionary expenditure.
Export observed-period approved input and calculation snapshots, never forecast months."""
import argparse,csv,hashlib,datetime as dt
from pathlib import Path
from openpyxl import load_workbook
FIELDS={'AJ':'Election funding','AK':'State aid','BK':'Extraordinary credits','BH':'Discretionary RTN','BY':'Extraordinary cash','BZ':'State aid cash','CA':'Election cash','CB':'PSI cash','CC':'PSI accrual','CD':'SOE capitalization','CE':'Precatório calendar','CF':'Temporary cash expense','CP':'Coverage',
'AB':'Oil export tax','AC':'IRPJ CSLL IFI scope','AD':'Cancelled claims IFI scope',
'AE':'Special installments','AF':'Fuel tax relief','AG':'Dividend deviation legacy',
'AH':'IFI rounding','AI':'RFB extra outside IFI','AO':'One-off coverage',
'R':'Legacy temporary revenue','S':'Legacy other net one-offs','T':'Legacy net temporary aggregate',
'BQ':'Temporary tax','BR':'Dividend deviation structural','BS':'Judicial deposits estimated',
'BT':'Unclaimed balances estimated','BU':'Temporary concessions','BV':'Cancelled claims structural',
'BW':'Temporary revenue rounding','BX':'Temporary revenue used','CG':'Net temporary revised',
'CH':'Recurring net revenue proxy','CI':'Recurring cash expense proxy','CJ':'Recurring cash primary proxy',
'CK':'All RTN dividends','CL':'Deposits and balances financial','CM':'Cancelled claims RTN cash',
'CN':'Capitalization financial outflow','CO':'Net financial receipts used','CQ':'SPE expense rounding',
'CR':'Other net manual','O':'BNDES flow','W':'Calendar used','V':'Output gap used'}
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
