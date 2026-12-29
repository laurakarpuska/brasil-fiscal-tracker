import math,tempfile,subprocess,sys
from pathlib import Path
from forecast import ROOT,load_hist,aggregate,empty,totals
from extract_rtn import FIELDS,LEAVES
from evaluate import evaluate

p=load_hist(ROOT/'vintages/2026-12-29/monthly_plan.csv')
assert len(p)==24
for m,d in p.items():
 assert math.isclose(d['net'],d['gross']-d['transfers']+d['net_reconciliation'],abs_tol=3e-6),m
 assert math.isclose(sum(d[k] for k in LEAVES if k not in ['fpe_fpm_ipi','regional_funds','salary_education_transfer','natural_resources_transfer','cide_transfer','other_transfer']),d['gross'],abs_tol=1e-5),m
# Synthetic tests only: no fabricated actuals written to release data.
actual={m:dict(d) for m,d in p.items() if m<='2026-11'}
d=dict(p['2026-12']);d['dividends']+=2;d['fpe_fpm_ipi']+=1;totals(d);actual['2026-12']=d
d=dict(p['2027-01']);d['irpj']-=3;totals(d);actual['2027-01']=d
per,yr=evaluate(p,actual,'TEST',{2026:13667.1,2027:14533.4})
def get(lst,**where):return next(r for r in lst if all(r[k]==v for k,v in where.items()))
assert math.isclose(get(per,month='2026-12',rubric='net')['actual_minus_frozen'],1,abs_tol=1e-5)
assert math.isclose(get(per,month='2026-12',rubric='fpe_fpm_ipi')['net_impact_if_leaf_or_net'],-1,abs_tol=1e-5)
assert get(per,month='2026-11',rubric='net')['comparison_type']=='preliminary_to_official'
assert math.isclose(get(yr,year=2027,rubric='net')['cumulative_forecast_error'],-3,abs_tol=1e-5)
assert get(yr,year=2027,rubric='net')['remaining_months']==11
with tempfile.TemporaryDirectory() as t:
 out=Path(t)/'reproduced'
 subprocess.run([sys.executable,str(ROOT/'forecast.py'),'--out',str(out)],check=True,stdout=subprocess.DEVNULL)
 # Compare exact CSV text after universal newline normalization only.
 for f in (ROOT/'vintages/2026-12-29').glob('*.csv'):
  assert f.read_text(encoding="utf-8")==(out/f.name).read_text(encoding="utf-8"),f.name
print('PASS: accounting, frozen reproduction, forecast error signs, official/proxy separation, annual actualization.')
