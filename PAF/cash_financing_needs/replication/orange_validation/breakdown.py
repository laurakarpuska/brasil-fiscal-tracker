"""Audit broad cash interest from original ND data; no unpaid accrual."""
import csv,json
from pathlib import Path
R=Path(__file__).resolve().parent
M='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
A={46907203,46907603,46907702}
def calculate(path):
    totals={(y,k):[0.,0.] for y in (2025,2026) for k in ('gnd2','adjustment')}
    with path.open(encoding='latin1') as f:
        for r in csv.DictReader(f,delimiter=';'):
            y=int(r['Exercício']); code=int(r['Natureza Despesa Detalhada Código'])
            if y not in (2025,2026) or r['Carteira'].strip().upper()!='MERCADO':continue
            k='gnd2' if int(r['Grupo Despesa Código Grupo'])==2 else 'adjustment' if code in A else None
            if k is None:continue
            vals=[float(r[m].strip().replace('.','').replace(',','.'))/1e9 if r[m].strip() else 0 for m in M]
            totals[y,k][0]+=sum(vals[:6]);totals[y,k][1]+=sum(vals)
    return totals
def main():
    t=calculate(R/'inputs/execucao-orcamentaria-e-financeira-da-dpf-por-nd--2009-2026.csv')
    with (R/'breakdown_assumptions.json').open() as f:x=json.load(f)
    out=[];shares={}
    for y in (2025,2026,2027):
        a=x[str(y)]; service=a['gfn']-a['primary']; vals={}
        for k in ('gnd2','adjustment'):
            if y==2025: v=t[y,k][1]/a['gdp']*100
            elif y==2026: v=t[y,k][0]*t[2025,k][1]/t[2025,k][0]/a['gdp']*100;shares[k]=v/service
            else:v=shares[k]*service
            vals[k]=v
        interest=sum(vals.values());out.append(dict(year=y,**vals,interest=interest,amortization=service-interest,primary=a['primary'],gfn=a['gfn']))
        assert abs(out[-1]['amortization']+interest+a['primary']-a['gfn'])<1e-9
    dest=R/'outputs/latam_breakdown_recomputed.csv';dest.parent.mkdir(exist_ok=True)
    with dest.open('w') as f:w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
