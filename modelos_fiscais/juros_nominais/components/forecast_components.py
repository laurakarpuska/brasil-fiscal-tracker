#!/usr/bin/env python3
"""Recursive conditional NFSP component scenario; no DBGG interest identity."""
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd

PARTS=['selic','ipca','fixed','remaining']
DEFAULTS=[
 {'year':2026,'nominal_gdp_brl_bn':13667.1,'selic_end_pct_pa':13.75,'ipca_annual_pct':4.,'usdbrl_end':5.4,'primary_balance_pct_gdp':-.52},
 {'year':2027,'nominal_gdp_brl_bn':14533.4,'selic_end_pct_pa':12.75,'ipca_annual_pct':4.,'usdbrl_end':5.45,'primary_balance_pct_gdp':-.7},
 {'year':2028,'nominal_gdp_brl_bn':15457.7,'selic_end_pct_pa':11.,'ipca_annual_pct':4.,'usdbrl_end':5.48,'primary_balance_pct_gdp':-.6}]

def project(root,annual,scenario,selic_shift=0.,extra_spending_2027_brl_bn=0.):
    flows=pd.read_csv(root/'data/components_monthly.csv').set_index('month')
    stocks=pd.read_csv(root/'data/stocks_monthly.csv').set_index('month')
    macro=pd.read_csv(root/'data/macro_monthly.csv').set_index('month')
    last='2026-09'; end='2028-12'
    months=pd.period_range(flows.index.min(),end,freq='M').astype(str)
    d=pd.DataFrame(index=months)
    for k in ['selic','ipca','fixed','total']:
        d['flow_'+k]=flows[k].reindex(months)
    d['flow_remaining']=d.flow_total-d[['flow_selic','flow_ipca','flow_fixed']].sum(axis=1,min_count=3)
    for k in ['selic','ipca','fixed','fx_domestic','fx_external','total']:
        d['stock_'+k]=stocks[k].reindex(months)
    for k in macro.columns: d[k]=macro[k].reindex(months)
    for k in PARTS+['total']:
        d['y_'+k]=100*d['flow_'+k].rolling(12,min_periods=12).sum()/d.nominal_gdp_12m_brl_mn
    for k in ['selic','ipca','fixed']:
        d['exposure_'+k]=100*d['stock_'+k].shift(1).rolling(12,min_periods=12).mean()/d.nominal_gdp_12m_brl_mn
    # October is the last completed macro month as of 19 November 2026.
    # November's observed Selic accumulation (0.61%) is partial and is not used.
    cutoff='2026-10'; anchor_last='2026-10'
    def path(column,annual_column,scale=1.,log=False):
        anchors={last:float(d.loc[last,column])}
        if cutoff in macro.index and pd.notna(macro.loc[cutoff,column]):
            anchors[cutoff]=float(macro.loc[cutoff,column])
        for y,a in annual.items(): anchors[f'{y}-12']=float(a[annual_column])*scale
        ids=np.array([d.index.get_loc(m) for m in anchors]); vals=np.array(list(anchors.values()))
        order=np.argsort(ids); ids=ids[order]; vals=vals[order]
        future=np.arange(d.index.get_loc('2026-10'),len(d))
        interpolated=np.interp(future,ids,np.log(vals) if log else vals)
        d.iloc[future,d.columns.get_loc(column)]=np.exp(interpolated) if log else interpolated
    path('nominal_gdp_12m_brl_mn','nominal_gdp_brl_bn',1000.,True)
    path('usdbrl','usdbrl_end',log=True)
    path('selic_pct_pa','selic_end_pct_pa')
    for m in d.index[d.index>last]:
        y=int(m[:4]); shift=selic_shift if y>=2027 else 0.
        d.loc[m,'selic_pct_pa']+=shift
        d.loc[m,'selic_monthly_pct']=100*((1+d.loc[m,'selic_pct_pa']/100)**(1/12)-1)
        d.loc[m,'ipca_monthly_pct']=100*((1+float(annual[y]['ipca_annual_pct'])/100)**(1/12)-1)
        if m<=cutoff:
            for col in ['selic_monthly_pct','ipca_monthly_pct']:
                if m in macro.index and pd.notna(macro.loc[m,col]): d.loc[m,col]=macro.loc[m,col]
        if m=='2026-11': d.loc[m,'ipca_monthly_pct']=0.35
        if m=='2026-12': d.loc[m,'ipca_monthly_pct']=0.61
    co=pd.read_csv(root/'results/coefficients_hac.csv')
    co=co[co.model=='components_exposure']
    beta={k:dict(zip(co.loc[co.component==k,'term'],co.loc[co.component==k,'full_sample_beta'])) for k in PARTS}
    initial=stocks.loc[last]; principal=['selic','ipca','fixed']
    weights={k:float(initial[k]/initial[principal].sum()) for k in principal}
    fixed_other=float(initial.total-initial[principal+['fx_domestic','fx_external']].sum())
    forecast=[]
    annual_solver=[]
    def rebuild(year_months):
        for m in year_months:
            i=d.index.get_loc(m); y=int(m[:4]); gdp=float(d.loc[m,'nominal_gdp_12m_brl_mn'])
            interest=float(d.loc[m,['flow_'+k for k in PARTS]].sum())
            primary=float(annual[y]['primary_balance_pct_gdp'])/100*float(annual[y]['nominal_gdp_brl_bn'])*1000/12
            if y==2027: primary-=extra_spending_2027_brl_bn*1000/12
            financing=interest-primary
            fx_ratio=float(d.usdbrl.iloc[i]/d.usdbrl.iloc[i-1]); fx_valuation=0.
            for k in ['fx_domestic','fx_external']:
                prev=float(d['stock_'+k].iloc[i-1]); val=prev*(fx_ratio-1)
                d.loc[m,'stock_'+k]=prev+val; fx_valuation+=val
            for k in principal: d.loc[m,'stock_'+k]=d['stock_'+k].iloc[i-1]+weights[k]*financing
            d.loc[m,'stock_total']=d.loc[m,['stock_'+k for k in principal+['fx_domestic','fx_external']]].sum()+fixed_other
            d.loc[m,'flow_total']=interest
            d.loc[m,'primary_surplus_brl_mn']=primary
            d.loc[m,'nominal_deficit_brl_mn']=financing
            d.loc[m,'fx_valuation_dlsp_brl_mn']=fx_valuation
            for k in PARTS+['total']:
                d.loc[m,'y_'+k]=100*d['flow_'+k].iloc[i-11:i+1].sum()/gdp
            for k in principal:
                d.loc[m,'exposure_'+k]=100*d['stock_'+k].iloc[i-12:i].mean()/gdp
    def december_prediction(year):
        m=f'{year}-12';i=d.index.get_loc(m);gdp=float(d.loc[m,'nominal_gdp_12m_brl_mn'])
        current={}
        for k in principal: current['exposure_'+k]=100*d['stock_'+k].iloc[i-12:i].mean()/gdp
        current['x_selic']=100*np.sum(d.stock_selic.iloc[i-12:i].to_numpy()*d.selic_monthly_pct.iloc[i-11:i+1].to_numpy()/100)/gdp
        current['x_ipca']=100*np.sum(d.stock_ipca.iloc[i-12:i].to_numpy()*d.ipca_monthly_pct.iloc[i-12:i].to_numpy()/100)/gdp
        current['fixed_inherited']=d.y_fixed.iloc[i-12]/d.exposure_fixed.iloc[i-12]*current['exposure_fixed']
        current['lag12_remaining']=d.y_remaining.iloc[i-12]
        current['fx_change12']=100*np.log(d.usdbrl.iloc[i]/d.usdbrl.iloc[i-12])
        return {k:beta[k]['intercept']+sum(v*current[t] for t,v in beta[k].items() if t!='intercept') for k in PARTS}
    for year in [2026,2027,2028]:
        year_months=[m for m in d.index if int(m[:4])==year and m>last]
        observed={k:float(d.loc[(d.index>=f'{year}-01')&(d.index<=last),'flow_'+k].sum()) for k in PARTS}
        for m in year_months:
            for k in PARTS: d.loc[m,'flow_'+k]=float(d.loc[last,'flow_'+k])
        converged=False
        for iteration in range(1,501):
            rebuild(year_months)
            prediction=december_prediction(year)
            gdp=float(d.loc[f'{year}-12','nominal_gdp_12m_brl_mn'])
            targets={k:gdp*prediction[k]/100-observed[k] for k in PARTS}
            if not all(np.isfinite(list(targets.values()))): raise ValueError('Non-finite annual targets')
            updated={};annual_residual=0.;flow_residual=0.
            for k in PARTS:
                if k in principal:
                    w=np.array([d['stock_'+k].iloc[d.index.get_loc(m)-1] for m in year_months],dtype=float)
                    if k=='selic': w*=d.loc[year_months,'selic_monthly_pct'].to_numpy()/100
                    if np.any(w<=0) or targets[k]<=0: raise ValueError(f'Nonpositive economic bridge {year}/{k}; no artificial floor')
                    w=w/w.sum()
                else: w=np.ones(len(year_months))/len(year_months)
                updated[k]=targets[k]*w
                old=d.loc[year_months,'flow_'+k].to_numpy()
                annual_residual=max(annual_residual,abs(float(old.sum()-targets[k])))
                flow_residual=max(flow_residual,float(np.max(np.abs(old-updated[k]))))
            if annual_residual<1e-5 and flow_residual<1e-5:
                converged=True;break
            for k in PARTS:
                d.loc[year_months,'flow_'+k]=.5*d.loc[year_months,'flow_'+k].to_numpy()+.5*updated[k]
        if not converged: raise ValueError(f'Annual fixed point failed {year}: {annual_residual}')
        annual_solver.append({'year':year,'iterations':iteration,'max_annual_equation_residual_brl_mn':annual_residual,'max_monthly_bridge_residual_brl_mn':flow_residual})
        for m in year_months:
            i=d.index.get_loc(m);gdp=float(d.loc[m,'nominal_gdp_12m_brl_mn'])
            interest=float(d.flow_total.iloc[i]);primary=float(d.primary_surplus_brl_mn.iloc[i])
            financing=float(d.nominal_deficit_brl_mn.iloc[i]);fx_valuation=float(d.fx_valuation_dlsp_brl_mn.iloc[i])
            record={'scenario':scenario,'month':m,'gdp_12m_brl_bn':gdp/1000,'selic_pct_pa':float(d.selic_pct_pa.iloc[i]),
              'selic_monthly_pct':float(d.selic_monthly_pct.iloc[i]),'ipca_monthly_pct':float(d.ipca_monthly_pct.iloc[i]),
              'usdbrl':float(d.usdbrl.iloc[i]),'primary_surplus_brl_bn':primary/1000,
              'interest_monthly_brl_bn':interest/1000,'nominal_deficit_brl_bn':financing/1000,
              'fx_valuation_dlsp_brl_bn':fx_valuation/1000,'dlsp_brl_bn':float(d.stock_total.iloc[i])/1000,
              'dlsp_pct_gdp':100*float(d.stock_total.iloc[i])/gdp,
              'dlsp_identity_gap_brl_mn':float(d.stock_total.iloc[i]-d.stock_total.iloc[i-1]-financing-fx_valuation)}
            for k in PARTS+['total']:
                record['interest_'+k+'_12m_pct_gdp']=float(d['y_'+k].iloc[i])
                record['interest_'+k+'_monthly_brl_bn']=float(d['flow_'+k].iloc[i])/1000
            for k in principal: record['net_exposure_'+k+'_brl_bn']=float(d['stock_'+k].iloc[i])/1000
            forecast.append(record)
    monthly=pd.DataFrame(forecast)
    annual_out=monthly[monthly.month.str.endswith('-12')].copy()
    annual_out.insert(1,'year',annual_out.month.str[:4].astype(int))
    annual_out['interest_annual_brl_bn']=annual_out.interest_total_12m_pct_gdp*annual_out.gdp_12m_brl_bn/100
    valid={'scenario':scenario,'n_forecast_months':len(monthly),
      'max_abs_dlsp_identity_gap_brl_mn':float(monthly.dlsp_identity_gap_brl_mn.abs().max()),
      'max_abs_component_sum_gap_pp':float(abs(monthly[['interest_'+k+'_12m_pct_gdp' for k in PARTS]].sum(axis=1)-monthly.interest_total_12m_pct_gdp).max()),
      'min_selic_monthly_brl_bn':float(monthly.interest_selic_monthly_brl_bn.min()),
      'max_selic_monthly_brl_bn':float(monthly.interest_selic_monthly_brl_bn.max()),
      'min_fixed_monthly_brl_bn':float(monthly.interest_fixed_monthly_brl_bn.min()),
      'max_fixed_monthly_brl_bn':float(monthly.interest_fixed_monthly_brl_bn.max()),
      'uses_future_realized_targets':False,'uses_partial_november_selic_as_full_month':False,
      'last_historical_fiscal_month':last,'last_completed_observed_macro_month':cutoff,
      'financing_weights':weights,'other_noncurrency_net_positions_fixed_brl_bn':fixed_other/1000,'annual_fixed_point':annual_solver}
    return monthly,annual_out,valid

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).parent)
    args=parser.parse_args(); root=args.root
    out=root/'projection/results';out.mkdir(parents=True,exist_ok=True)
    assumptions={int(r['year']):dict(r) for r in DEFAULTS}
    file=root/'projection/inputs/annual_assumptions.csv'
    if file.exists():
        incoming=pd.read_csv(file)
        if 'year' in incoming:
            for r in incoming.to_dict('records'):
                y=int(r['year'])
                if y in assumptions:
                    for k in assumptions[y]:
                        if k in r and pd.notna(r[k]): assumptions[y][k]=r[k]
                    if 'primary_public_sector_ratio' in r: assumptions[y]['primary_balance_pct_gdp']=100*float(r['primary_public_sector_ratio'])
                    if 'ipca_assumption' in r: assumptions[y]['ipca_annual_pct']=100*float(r['ipca_assumption'])
    outputs=[]; years=[]; checks=[]
    for name,shift,spend in [('base',0.,0.),('selic_plus_1pp',1.,0.),('selic_minus_1pp',-1.,0.),('extra_spending_40bn_2027',0.,40.)]:
        m,a,v=project(root,assumptions,name,shift,spend); outputs.append(m);years.append(a);checks.append(v)
    pd.concat(outputs).to_csv(out/'monthly_projection.csv',index=False)
    annual=pd.concat(years);annual.to_csv(out/'annual_projection.csv',index=False)
    standardized=annual[['scenario','year']].copy()
    for k in PARTS+['total']: standardized['interest_'+k+'_pct_gdp']=annual['interest_'+k+'_12m_pct_gdp']
    standardized['primary_balance_pct_gdp']=[float(assumptions[int(y)]['primary_balance_pct_gdp'])-(40/float(assumptions[int(y)]['nominal_gdp_brl_bn'])*100 if s=='extra_spending_40bn_2027' and int(y)==2027 else 0.) for s,y in zip(annual.scenario,annual.year)]
    standardized['nominal_balance_pct_gdp']=standardized.primary_balance_pct_gdp-standardized.interest_total_pct_gdp
    standardized['dlsp_pct_gdp']=annual.dlsp_pct_gdp
    standardized['nominal_gdp_brl_bn']=annual.gdp_12m_brl_bn
    standardized['selic_end_pct_pa']=annual.selic_pct_pa
    standardized['usdbrl_end']=annual.usdbrl
    standardized['primary_2026_is_annualized_q4_bridge']=annual.year==2026
    standardized.to_csv(out/'annual.csv',index=False)
    notes={'as_of':'2026-11-19','annual_assumptions':list(assumptions.values()),
      'coefficient_source':'results/coefficients_hac.csv, components_exposure/full_sample_beta',
      'gdp_path':'Log-linear trailing-12m GDP interpolation through observed Sep/Oct2026 and annual December anchors.',
      'rates_path':'Linear annualized Selic between observed Sep/Oct and year-end anchors; effective monthly rate by twelfth root. October completed observed monthly rate retained; partial November ignored.',
      'inflation_path':'Observed October2026 retained; November 0.35% and December 0.61% Focus 13Nov2026 expectations; 2027/28 monthly inflation constant equivalent to 4% annually.',
      'fx_path':'Log-linear monthly scenario through observed Sep/Oct2026 and year-end anchors; not a forecast of monthly average versus spot timing.',
      'primary_q4_2026':'Explicit bridge assumption: keep observed Sep2026 trailing-12m primary deficit pace of 0.52% of GDP, applied to 2026 GDP one twelfth each Q4 month. Annual.csv 2026 primary/nominal balances are annualized bridge scenarios, not reconstructed full-year primary observations.',
      'primary_2027_2028':'Annual surplus percentages (negative means deficit) distributed equally over 12 months.',
      'net_exposure_rule':'Net financing allocated using Sep2026 normalized positive Selic/IPCA/fixed exposures; all remaining net positions fixed nominal except FX revaluation with constant foreign-currency notional.',
      'debt_concept':'DLSP, not DBGG. Exchange revaluation is a stock adjustment and is separate from NFSP interest including swaps.',
      'forecast_type':'Annual December regression equations preserved; annual fixed point jointly solves forecast interest and net exposures. Monthly allocation is an explicit temporal bridge, not monthly model predictions. No future realized targets.',
      'monthly_bridge':'For 2026 retain Jan-Sep actual flows, then allocate the residual annual interest over Q4. For 2027/28 allocate the full-year target. Selic weights are prior-month exposure times monthly Selic; IPCA and fixed weights are prior-month exposure; remaining flows are uniform. Intermediate rolling12 ratios are computed from these flows. Damped fixed point converges at annual-equation and monthly-bridge residuals below 1e-5 BRL million; no positivity floor.',
      'uncertainty':'Sensitivity cases, not confidence intervals. IPCA accrual and inherited fixed-rate carry remain approximate.'}
    (out/'assumptions.json').write_text(json.dumps(notes,indent=2)+'\n')
    (out/'validation.json').write_text(json.dumps(checks,indent=2)+'\n')
    print(annual[['scenario','year','interest_total_12m_pct_gdp','interest_selic_12m_pct_gdp','interest_ipca_12m_pct_gdp','interest_fixed_12m_pct_gdp','interest_remaining_12m_pct_gdp','dlsp_pct_gdp']].to_string(index=False))
    print(json.dumps(checks,indent=2))

if __name__=='__main__':main()
