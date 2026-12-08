import csv
from pathlib import Path
# Illustrative PLOA benchmark from working note; not audited.
CAP=2576.5
BASE=2392.6
CUT=BASE*1.0464*(.025-.018)
COMPONENTS={'RGPS':1169.3,'Payroll':439.1,'Flow-controlled mandatory':395.6,'Other mandatory':300.3}
# Other mandatory includes 9.3 reconciliation residual, not an identified spending item.
GROWTH={k:.027 for k in COMPONENTS}
def simulate(growth=GROWTH, trigger=lambda y: True):
    rows=[]
    cumulative=CAP
    for y in range(2027,2037):
        n=y-2027
        original=CAP*1.025**n
        active=trigger(y)
        annual=original-CUT*1.025**n if active else original
        cumulative=(CAP-CUT if active else CAP) if n==0 else (cumulative*1.018 if active else original)
        mandatory={k:v*(1+growth[k])**n for k,v in COMPONENTS.items()}
        m=sum(mandatory.values())
        for rule,cap in [('original',original),('annual',annual),('cumulative',cumulative)]:
            demand=m+272.2
            rows.append(dict(year=y,rule=rule,ceiling=cap,**mandatory,mandatory=m,residual=cap-m,unconstrained=demand,adjustment_gap=max(0,demand-cap)))
    return rows
if __name__=='__main__':
    rows=simulate()
    assert abs(rows[0]['residual']-272.2)<1e-8
    assert len(rows)==30
    assert all(abs(x['ceiling']-x['mandatory']-x['residual'])<1e-8 for x in rows)
    with Path(__file__).with_name('scenarios.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
