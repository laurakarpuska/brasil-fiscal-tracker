"""Reproduce LatAm split from frozen brazil_gfn_handoff.zip. Python 3 stdlib.
2026/27 are provisional book-maturity scenarios, not contractual forecasts.
Usage: python latam_breakdown.py /path/to/brazil_gfn_handoff.zip > latam_breakdown.csv
"""
import csv, io, sys, zipfile
from collections import defaultdict

MONTHS = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
ADJ = set('469074 46907203 46907603 46907703 46917603 46907202 46907602 46907702'.split())

def calculate(path):
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith('execucao-orcamentaria-e-financeira-da-dpf-por-nd--2009-2026.csv'))
        nd = defaultdict(lambda: defaultdict(float))
        for r in csv.DictReader(io.StringIO(z.read(name).decode('latin1')), delimiter=';'):
            y = r['Exercício']
            if y not in ('2025','2026') or r['Carteira'].strip().upper() != 'MERCADO' or (r['Tipo de Dívida'],r['Modalidade da Dívida']) == ('Interna','Contratual'):
                continue
            group = r['Grupo Despesa Código Grupo'].strip()
            code = r['Natureza Despesa Detalhada Código'].strip()
            k = 'j' if group == '2' else 'a' if group == '6' and code in ADJ else 'p' if group == '6' else None
            if k is None: raise ValueError('Unclassified ND: '+code)
            for i,m in enumerate(MONTHS):
                if r[m].strip():
                    nd[y+'H'+str(1+i//6)][k] += float(r[m].strip().replace('.','').replace(',','.'))/1e9
        rmd = {r['month']:r for r in csv.DictReader(io.StringIO(z.read('orange_validation/outputs/orange_monthly.csv').decode()))}
    def service(y,n):
        return sum(float(rmd[f'{y}-{m:02d}']['adjusted_service_bn']) for m in range(1,n+1))
    h1,h2,h26 = (nd[k] for k in ('2025H1','2025H2','2026H1'))
    if '2026H2' in nd: raise ValueError('Expected frozen June 2026 ND vintage')
    s25 = service(2025,12)
    s26 = service(2026,9)+125.391550  # Sep26 RMD Q4 carrying-value calendar
    s27 = 1882.019004  # Sep26 RMD 2027 carrying-value calendar
    remaining = s26-service(2026,6)
    j25,a25 = h1['j']+h2['j'],h1['a']+h2['a']
    j26,a26 = (h26[k]+remaining*h2[k]/sum(h2.values()) for k in ('j','a'))
    rows = []
    for y,s,j,a,g,p,accrued in [(2025,s25,j25,a25,float(rmd['2025-12']['gdp_bn']),float(rmd['2025-12']['primary_12m_pct']),6.907824),(2026,s26,j26,a26,13667.1,0.4,7.846872),(2027,s27,j26*s27/s26,a26*s27/s26,14533.4,0.6,8.151022)]:
        pct = lambda x: 100*x/g
        rows.append(dict(year=y,status='observed inputs; residual split' if y==2025 else 'provisional scenario',gdp_bn=g,service_bn=s,gnd2_bn=j,indexation_bn=a,amortization_ex_indexation_pct=pct(s-j-a),gnd2_pct=pct(j),indexation_pct=pct(a),broad_interest_pct=pct(j+a),amortization_incl_indexation_pct=pct(s-j),service_pct=pct(s),primary_deficit_pct=p,gfn_pct=pct(s)+p,accrued_carrying_cost_pct=accrued))
    return rows

if __name__=='__main__':
    rows=calculate(sys.argv[1])
    assert [round(r['gfn_pct'],2) for r in rows]==[11.92,12.94,13.55]
    w=csv.DictWriter(sys.stdout,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
