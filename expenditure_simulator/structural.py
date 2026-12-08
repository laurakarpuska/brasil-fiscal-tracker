"""Calibrated scenario model, not an estimated forecast. Python standard library."""
import csv
from pathlib import Path
ROOT=Path(__file__).parent
# Mutually exclusive ceiling buckets; BPC and Bolsa allocation provisional.
BASE={'RGPS':1169.3,'payroll':439.1,'BPC':145.1,'Bolsa':155.8,'other_flow':94.7,'other_mandatory':291,'unresolved':9.3}
OUT={'judicial':97.7,'Fundeb':74.6,'tax_reform':33.8,'FCDF':30,'defense':5,'judiciary':3,'other':5.5}
# Scenario assumptions, not estimates: volume and real unit cost.
DRIVERS={'RGPS':(.022,.008),'payroll':(.003,.012),'BPC':(.035,.015),'Bolsa':(.005,0),'other_flow':(.015,.005),'other_mandatory':(.02,.005),'unresolved':(0,0)}
OUT_GROWTH={'judicial':.03,'Fundeb':.025,'tax_reform':.02,'FCDF':.02,'defense':0,'judiciary':.02,'other':.02}
def run(rule, revenue_growth=.035, gdp_growth=.02, real_interest=.06, trigger=lambda y:True):
    m=BASE.copy(); out=OUT.copy(); original=2576.5; counter=original
    gdp=14643.2; revenue=2848.7
    # Debt is an illustrative consolidated proxy; central-government balance alone is not consolidated.
    debt=.8829*14643.2/(1+gdp_growth)
    rows=[]
    for y in range(2027,2037):
        if y>2027:
            gdp*=1+gdp_growth; revenue*=1+revenue_growth
            m={k:v*(1+DRIVERS[k][0])*(1+DRIVERS[k][1]) for k,v in m.items()}
            out={k:v*(1+OUT_GROWTH[k]) for k,v in out.items()}
        # 70% revenue elasticity; 50% sensitivity if prior target missed is separate input below.
        g=.025 if y==2027 else min(.025,max(.006,.7*revenue_growth))
        prior=original/(1+g) if y==2027 else original
        original=prior*(1+g)
        active=trigger(y)
        reduced=min(g,.018) if active else g
        if y==2027: counter=prior
        counter=counter*(1+reduced) if active else original
        cap={'original':original,'PEC':prior*(1+reduced),'counterfactual':counter}[rule]
        mandatory=sum(m.values()); outside=sum(out.values())
        residual=cap-mandatory
        demand=272.2 # constant real benchmark, not statutory minimum
        gap=max(0,mandatory+demand-cap)
        spending=mandatory+min(demand,max(0,residual))+outside
        primary=revenue-spending
        # illustrative exclusion schedule, not legal target calculation
        exclusion=out['judicial']*max(0,1-.1*(y-2026))
        debt=debt*(1+real_interest)-primary
        rows.append(dict(year=y,rule=rule,**m,**{'outside_'+k:v for k,v in out.items()},mandatory=mandatory,outside=outside,ceiling=cap,residual=residual,adjustment_gap=gap,unconstrained=mandatory+demand+outside,spending=spending,primary_proxy=primary,target_proxy=primary+exclusion,debt_proxy_pct=100*debt/gdp))
    return rows
if __name__=='__main__':
    assert abs(sum(BASE.values())-2304.3)<1e-8
    assert abs(sum(OUT.values())-249.6)<1e-8
    rows=[x for rule in ('original','PEC','counterfactual') for x in run(rule)]
    assert len(rows)==30
    assert all(abs(x['ceiling']-x['mandatory']-x['residual'])<1e-8 for x in rows)
    with (ROOT/'structural_scenarios.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
