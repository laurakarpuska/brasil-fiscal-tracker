"""Annual changes in comparable balances. Positive contributions strengthen the balance."""
from pathlib import Path
from audit import numbers
from calibrate import eq,share,IMP,PRIOR
from prepare import dump
def make(p):
    aa=numbers(p/'annual.csv');out=[]
    for i,a in enumerate(aa):
        if not i:continue
        b=aa[PRIOR[i]]
        def ch(k):return share(a,k)-share(b,k)
        rev=ch('rev')-ch('reclass')
        exp=ch('expense')-ch('reclass')
        parts=[('Net revenue ex IPI compensation',rev),('Expenditure ex IPI compensation',-exp),('Statistical / rounding',ch('bridge'))]
        structural=parts+[('Economic cycle',-ch('cycle')),('Oil price',-ch('oil')),('Temporary receipts',-ch('temporary_revenue')),('Temporary expenditure',ch('temporary_expense')),('Court payment calendar',-ch('cal'))]
        demand=parts+[('Cash reconciliation',ch('cash_bridge')),('Economic cycle',-ch('cycle')),('Oil price',-ch('oil')),('Dividends',-ch('div')),('Canceled claims',-ch('claimcash')),('Other financial flows',-ch('other_fin')),('Additional BNDES lending',-.46*ch('credit'))]
        for q,(measure,items) in enumerate([('Headline',parts),('Structural',structural),('Demand',demand)]):
            eq(sum(x for k,x in items),-a[IMP[q]],'bridge '+measure)
            for k,x in items+[('Total',-a[IMP[q]])]:
                out.append(dict(start=b['scenario'],end=a['scenario'],measure=measure,driver=k,change_in_balance_pp=x,impulse_pp=-x))
        eq(ch('recurring_revenue')-ch('recurring_expense')+ch('bridge'),-a[IMP[1]],'structural change')
    dump(p/'changes.csv',out)
    base={x['year']:x for x in numbers(p/'anchor_bridge.csv')};rows=[]
    for i in [1,2,3]:
        a=aa[i];b=aa[PRIOR[i]]
        def marginal(k,z):
            return -100*base.get(z['scenario'][:4],{}).get(k,0)/z['gdp']
        parts={k:marginal(k,a)-marginal(k,b) for k in ('revenue','rgps','bpc')}
        cal=sum(parts.values())
        rows.append(dict(year=a['scenario'][:4],bottom_up_structural_impulse=a[IMP[1]]-cal,**parts,total_calibration_pp=cal,final_structural_impulse=a[IMP[1]],bottom_up_demand_impulse=a[IMP[2]]-cal,final_demand_impulse=a[IMP[2]],recurring_revenue_change=share(a,'recurring_revenue')-share(b,'recurring_revenue'),recurring_spending_change=share(a,'recurring_expense')-share(b,'recurring_expense'),accounting_change=share(a,'bridge')-share(b,'bridge')))
    dump(p/'calibration_effects.csv',rows)
if __name__=='__main__':
    import sys
    make(Path(sys.argv[1]))
