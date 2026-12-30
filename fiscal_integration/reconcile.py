"""Read-only audit of the chartbook against the structural/impulse workbook.

The two models use the same RTN actuals; adjustments are intentionally not
merged until an analyst has reconciled historical aggregate benchmarks.
"""
import argparse, csv, datetime as dt, hashlib, json
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string as ci
from fiscal_event_registry import load as load_events, fingerprint, REGISTRY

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
        for e in load_events(ledger):
            d=e['period'];r=ar.get(d)
            if d>cutoff:continue
            events.append({'event_id':e['event_id'],'month':d,'event':e['event'],
                'horizon':e['horizon'],'amount':float(e['amount']) if e['amount'] else None,'unit':e['unit'],
                'chartbook_decision':e['chartbook_treatment'],'source':e['source'],
                'structural_treatment':e['structural_treatment'],'demand_treatment':e['demand_treatment'],
                'benchmark_overlap':e['benchmark_overlap'],'structural_coverage':value(r,'AO'),
                'legacy_net_temporary_brl_mn':value(r,'T'),'structural_soe_capitalization_brl_mn':value(r,'CD'),
                'structural_temporary_cash_expense_brl_mn':value(r,'CF'),'structural_non_demand_brl_mn':value(r,'AL')})
        def window(months,col):
            vals=[value(ar.get(m),col) for m in months]
            return {'months':len(vals),'numeric_months':sum(isinstance(v,(int,float)) for v in vals),
                    'total_brl_mn':sum(vals) if vals and all(isinstance(v,(int,float)) for v in vals) else None}
        by_id={e['event_id']:e for e in events}
        q3=['2022-07','2022-08','2022-09']
        periods={y:[f'{y}-{m:02d}' for m in range(1,13) if f'{y}-{m:02d}'<=cutoff] for y in (2024,2025,2026)}
        bridge={'campo_de_marte':{'verified_event_brl_mn':by_id.get('campo_de_marte_2022',{}).get('amount'),'existing_q3_net_temporary':window(q3,'T'),
            'existing_august_net_temporary_brl_mn':value(ar.get('2022-08'),'T'),'incremental_adjustment_brl_mn':None,
            'status':'Review overlap within net SPE benchmark; not additive'},
            'itemized_vs_legacy':{str(y):{'legacy_net':window(periods[y],'T'),'revised_net':window(periods[y],'CG'),
                'temporary_cash_expense':window(periods[y],'CF'),'capitalization':window(periods[y],'CD')} for y in (2024,2025) if periods[y]},
            '2026_corporate_tax_scope':{'IFI_atypical':window([m for m in periods[2026] if m<='2026-11'],'AC'),'RFB_outside_IFI':window([m for m in periods[2026] if m<='2026-11'],'AI'),
                'RTN_reported_YTD_brl_mn':(by_id['corporate_atypical_2026_ytd11']['amount']*1000 if 'corporate_atypical_2026_ytd11' in by_id else None),'status':'Memo outside IFI scope; no increment approved'},
            '2026_net_temporary':window(periods[2026],'CG')}
        status='PASS' if all(v['compared'] and v['last']==cutoff and not v['mismatches'] and not v['one_sided_missing'] for v in rtn) else 'FAIL'
        return {'rtn_cutoff':cutoff,'bcb_cutoff':bcb_cutoff,'rtn_status':status,
                'rtn_numeric_pairs':sum(v['compared'] for v in rtn),'tolerance_brl_mn':TOLERANCE,
                'rtn_checks':rtn,'bcb_diagnostic':bcb,'event_overlap_review':events,
                'classification_migration':'EVIDENCE_REGISTRY_ACTIVE; STRUCTURAL_RECLASSIFICATION_PENDING','event_registry_sha256':fingerprint(ledger),'benchmark_reconciliation':bridge,'approved_forecast_changes':False,
                'structural_workbook_sha256':hashlib.sha256(Path(structural).read_bytes()).hexdigest(),
                'chartbook_workbook_sha256':hashlib.sha256(Path(chartbook).read_bytes()).hexdigest()}
    finally:a.close();b.close()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--structural',type=Path,default=ROOT/'fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx')
    p.add_argument('--chartbook',type=Path,default=ROOT/'chartbook/latest/Brazil_Fiscal_Chartbook.xlsx')
    p.add_argument('--ledger',type=Path,default=REGISTRY)
    p.add_argument('--state',type=Path,default=ROOT/'chartbook/latest/state.json')
    p.add_argument('--output',type=Path)
    p.add_argument('--rtn-state',type=Path,help='Upstream RTN release state; verify matching checksum and cutoff')
    a=p.parse_args();s=json.loads(a.state.read_text())
    if a.rtn_state:
        upstream=json.loads(a.rtn_state.read_text())
        if upstream.get('validation')!='PASS' or upstream.get('workbook_sha256')!=s.get('rtn_sha256') or upstream.get('rtn_month')!=s.get('rtn_period'):
            raise ValueError('Chartbook and upstream RTN source vintage differ')
    if s.get('event_registry_sha256') and s['event_registry_sha256']!=fingerprint(a.ledger):raise ValueError('Chartbook event registry vintage mismatch')
    r=audit(a.structural,a.chartbook,a.ledger,s['rtn_period'],s['bcb_period'])
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f"RTN {r['rtn_status']}: {r['rtn_numeric_pairs']} matched numeric pairs; {len(r['event_overlap_review'])} event rows to reconcile")
    if r['rtn_status']!='PASS': raise SystemExit(1)
if __name__=='__main__':main()
