"""Deterministic accounting, forecast reproduction, synthetic actualization and error signs."""
import tempfile,math
from pathlib import Path
import model as m
from monitor import compare,revisions
def pick(rows,**kw):return next(r for r in rows if all(r[k]==v for k,v in kw.items()))
def close(a,b):return abs(float(a)-float(b))<.0001
r,e,drivers=m.projection()
for mo in r:
    assert close(r[mo]['net'],r[mo]['gross']-r[mo]['transfers']+r[mo]['net_reconciliation'])
    assert close(e[mo]['total'],sum(e[mo][k] for k in m.EXP_LEAVES))
base=m.dashboard_long(r,e);an=m.summary_long(base)
assert len(set(x['month'] for x in base))==24
s=m.primary_summary(an)
assert close(s[0]['primary'],-39.8101871)
assert close(s[1]['net_revenue'],2731.82831728)
assert close(s[1]['primary'], -49.27064817)
assert close(pick(base,month='2026-11',block='expenditure',rubric='unallocated')['value_brl_bn'],1.1)
assert close(pick(drivers,rubric='extraordinary')['forecast_2027'],10.65)
assert close(pick(base,month='2027-01',block='expenditure',rubric='election_funding')['value_brl_bn'],0)
assert close(pick(base,month='2027-02',block='expenditure',rubric='extraordinary')['value_brl_bn'],0)
# Synthetic new data only in memory, do not commit fake actuals.
ar={k:dict(v) for k,v in r.items() if k<='2026-12'}
ae={k:dict(v) for k,v in e.items() if k<='2026-12'}
for k in ar: ar[k]['status']=ae[k]['status']='RTN_actual'
ar['2026-12']['irpj']+=3;ar['2026-12']['fpe_fpm_ipi']+=1;m.f.totals(ar['2026-12'])
ae['2026-12']['rgps']+=2;m.e_totals(ae['2026-12'])
nr,ne,_=m.projection(ar,ae);current=m.dashboard_long(nr,ne)
c=compare(base,current,base,'test')
v=pick(c,month='2026-12',block='revenue',rubric='fpe_fpm_ipi');assert close(v['primary_effect_if_leaf_or_headline'],-1)
v=pick(c,month='2026-12',block='expenditure',rubric='rgps');assert close(v['primary_effect_if_leaf_or_headline'],-2)
assert close(pick(c,month='2026-12',block='balance',rubric='primary')['actual_minus_prior'],0)
b=revisions(base,current)
assert abs(pick(b,year='2027',block='revenue',rubric='net')['future_month_rebase_or_assumption_change'])>.01
assert close(pick(b,year='2026',block='balance',rubric='primary')['total_revision'],0)
with tempfile.TemporaryDirectory() as t:
    p=Path(t)/'replication';m.create(p)
    # Universal newline normalization preserves all values, order, and labels.
    for original in (m.P/'vintages/2026-12-29').glob('*.csv'):
        assert (p/original.name).read_text(encoding="utf-8")==original.read_text(encoding="utf-8"),original
print('PASS explicit revenue/expenditure identity, original frozen 24 months, actual vs forecast error signs, 2026-to-2027 rebase, deterministic archived output')
