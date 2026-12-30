"""Read-only audit of the chartbook against the structural/impulse workbook.

The two models use the same RTN actuals; adjustments are intentionally not
merged until an analyst has reconciled historical aggregate benchmarks.
"""
import argparse, csv, datetime as dt, hashlib, json
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string as ci

ROOT = Path(__file__).resolve().parents[1]
RTN_FIELDS = [
    ('E','Net revenue R$ mn','Net revenue'), ('AQ','Gross revenue','Gross revenue'),
    ('AV','Revenue sharing','Revenue sharing'), ('AW','Total expenditure','Primary expenditure'),
    ('AX','RTN above-line primary','Primary balance'), ('AP','RTN dividends','Dividends'),
    ('BB','RTN concessions','Concessions'), ('BD','Pensions','Pension benefits'),
    ('BE','Payroll','Payroll'), ('BF','Other mandatory','Other mandatory'),
    ('BG','Mandatory flow control','Mandatory flow-controlled'), ('BH','Discretionary','Discretionary'),
    ('BK','Extraordinary credits','Extraordinary credits'), ('AJ','Election funding','Election financing'),
]
BCB_FIELDS = [('C','Primary balance R$ mn','Central primary (BCB)'), ('D','GDP, 12m R$ mn','Nominal GDP 12m')]
TOLERANCE = 0.1 # BRL million

def norm(s):
    return ' '.join(str(s).split())

def rows(book, name, cutoff):
    sheet=book[name]; it=sheet.iter_rows(min_row=8,values_only=True)
    header=next(it); result={}
    for r in it:
        d=r[1]
        if isinstance(d,dt.datetime) and d.strftime('%Y-%m')<=cutoff:
            k=d.strftime('%Y-%m')
            if k in result: raise ValueError(f'Duplicate {name} period: {k}')
            result[k]=r
    return header,result

def check(a, b, at, bt, mapping, cutoff):
    out=[]
    for sc, sh, ch in mapping:
        i=ci(sc)-1
        if norm(a[i])!=sh or ch not in b: raise ValueError(f'Schema changed: {sc} {a[i]} / {ch}')
        j=b.index(ch); observations=[]; missing=[]
        for d in sorted(set(at)|set(bt)):
            x=at[d][i] if d in at else None; y=bt[d][j] if d in bt else None
            if isinstance(x,(int,float)) and isinstance(y,(int,float)):
                observations.append((d,x-y))
            elif isinstance(x,(int,float)) or isinstance(y,(int,float)): missing.append(d)
        diff=[{'month':d,'difference_brl_mn':v} for d,v in observations if abs(v)>TOLERANCE]
        out.append(dict(series=ch,compared=len(observations),first=observations[0][0] if observations else None,
                        last=observations[-1][0] if observations else None,
                        max_abs_difference_brl_mn=max((abs(v) for _,v in observations),default=None),
                        mismatches=diff,one_sided_missing=missing))
    return out

def audit(structural,chartbook,ledger,cutoff,bcb_cutoff):
    a=load_workbook(structural,read_only=True,data_only=True);b=load_workbook(chartbook,read_only=True,data_only=True)
    try:
        ah, ar=rows(a,'Monthly',cutoff);bh,br=rows(b,'Monthly nominal',cutoff)
        rtn=check(ah,bh,ar,br,RTN_FIELDS,cutoff)
        # BCB snapshots update independently. Differences are reported, not forcibly reconciled.
        ac,arc=rows(a,'Monthly',bcb_cutoff);bc,brc=rows(b,'BCB monthly',bcb_cutoff)
        bcb=check(ac,bc,arc,brc,BCB_FIELDS,bcb_cutoff)
        def value(r,c):return r[ci(c)-1] if r else None
        events=[]
        with open(ledger,encoding='utf-8-sig',newline='') as f:
            for e in csv.DictReader(f):
                d=e['Month'];r=ar.get(d)
                if d>cutoff:continue
                if e['Decision']=='Include':
                    state='Historical structural coverage missing' if not value(r,'AO') else 'Reconcile with existing structural aggregate before migration'
                else: state='No new structural adjustment approved; source review required'
                events.append({'month':d,'event':e['Event'],'nominal_brl_mn':float(e['Nominal BRL mn']) if e['Nominal BRL mn'] else None,
                    'chartbook_decision':e['Decision'],'source':e['Source'],'structural_coverage':value(r,'AO'),
                    'legacy_net_temporary_brl_mn':value(r,'T'),'structural_soe_capitalization_brl_mn':value(r,'CD'),
                    'structural_temporary_cash_expense_brl_mn':value(r,'CF'),'structural_non_demand_brl_mn':value(r,'AL'),
                    'migration_status':state})
        status='PASS' if all(v['compared'] and v['last']==cutoff and not v['mismatches'] and not v['one_sided_missing'] for v in rtn) else 'FAIL'
        return {'rtn_cutoff':cutoff,'bcb_cutoff':bcb_cutoff,'rtn_status':status,
                'rtn_numeric_pairs':sum(v['compared'] for v in rtn),'tolerance_brl_mn':TOLERANCE,
                'rtn_checks':rtn,'bcb_diagnostic':bcb,'event_overlap_review':events,
                'classification_migration':'PENDING_ANALYST_REVIEW','approved_forecast_changes':False,
                'structural_workbook_sha256':hashlib.sha256(Path(structural).read_bytes()).hexdigest(),
                'chartbook_workbook_sha256':hashlib.sha256(Path(chartbook).read_bytes()).hexdigest()}
    finally:a.close();b.close()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--structural',type=Path,default=ROOT/'fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx')
    p.add_argument('--chartbook',type=Path,default=ROOT/'chartbook/latest/Brazil_Fiscal_Chartbook.xlsx')
    p.add_argument('--ledger',type=Path,default=ROOT/'chartbook/expenditure_oneoffs.csv')
    p.add_argument('--state',type=Path,default=ROOT/'chartbook/latest/state.json')
    p.add_argument('--output',type=Path)
    p.add_argument('--rtn-state',type=Path,help='Upstream RTN release state; verify matching checksum and cutoff')
    a=p.parse_args();s=json.loads(a.state.read_text())
    if a.rtn_state:
        upstream=json.loads(a.rtn_state.read_text())
        if upstream.get('validation')!='PASS' or upstream.get('workbook_sha256')!=s.get('rtn_sha256') or upstream.get('rtn_month')!=s.get('rtn_period'):
            raise ValueError('Chartbook and upstream RTN source vintage differ')
    r=audit(a.structural,a.chartbook,a.ledger,s['rtn_period'],s['bcb_period'])
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f"RTN {r['rtn_status']}: {r['rtn_numeric_pairs']} matched numeric pairs; {len(r['event_overlap_review'])} event rows to reconcile")
    if r['rtn_status']!='PASS': raise SystemExit(1)
if __name__=='__main__':main()
