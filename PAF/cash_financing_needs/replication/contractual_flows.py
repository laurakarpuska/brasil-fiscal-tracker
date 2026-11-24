"""Normalized input CSV: instrument, maturity (ISO), quantity, vna, coupon_annual.
VNA at asof date; LTN/NTNF face 1000. Explicit coupon rate required for NTNC.
Outputs existing debt only. Constant annual rates, ACT/365 approximation.
Unsupported instruments fail unless explicitly allowed; never silently omit.
"""
import argparse,csv,calendar
from datetime import date
from pathlib import Path

def previous_halfyear(d):
    m=d.month-6;y=d.year
    if m<=0:m+=12;y-=1
    return date(y,m,min(d.day,calendar.monthrange(y,m)[1]))

def flows(row,asof,end,rates):
    k=row['instrument'];m=date.fromisoformat(row['maturity'])
    if m<=asof: raise ValueError('Matured position')
    q=float(row['quantity']);v=float(row['vna'])
    if q<0 or v<=0:raise ValueError('Invalid position')
    if k not in ('LFT','LTN','NTN-F','NTN-B','NTN-B Principal','NTN-C'):raise ValueError('Unsupported '+k)
    rate=rates.get(k,0)
    def amount(t):
        return q*v*(1+rate)**((t-asof).days/365)
    if m<=end:yield m,'principal_and_capitalized_interest',amount(m)
    if k in ('NTN-F','NTN-B','NTN-C'):
        c=float(row['coupon_annual'])
        if c<=0:raise ValueError('Missing coupon')
        t=m
        while t>asof:
            if t<=end:yield t,'coupon',amount(t)*((1+c)**.5-1)
            t=previous_halfyear(t)

def main():
    p=argparse.ArgumentParser();p.add_argument('--positions',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--asof',required=True);p.add_argument('--end',required=True);p.add_argument('--selic',type=float,required=True);p.add_argument('--ipca',type=float,required=True);p.add_argument('--igpm',type=float,required=True);a=p.parse_args()
    asof=date.fromisoformat(a.asof);end=date.fromisoformat(a.end)
    rates={'LFT':a.selic,'NTN-B':a.ipca,'NTN-B Principal':a.ipca,'NTN-C':a.igpm}
    result=[]
    with a.positions.open() as f:
        for row in csv.DictReader(f):
            for t,kind,value in flows(row,asof,end,rates):
                result.append([row['instrument'],row['maturity'],t.isoformat(),kind,value])
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['instrument','maturity','payment_date','kind','brl']);w.writerows(sorted(result,key=lambda r:r[2]))
if __name__=='__main__':main()
