#!/usr/bin/env python3
"""Estimate reconciled NFSP rolling-12m/GDP components and a conditional holdout.

All rates in the exposure proxies are actual monthly returns, not twelfth roots
of trailing-year inflation. Stocks are net public-sector exposures (DLSP).
Models are fixed before examining holdout scores. No future projections are
filled without macro, exposure, financing and GDP scenarios.
"""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd

PARTS = ['selic', 'ipca', 'fixed', 'remaining']
DETAIL = ['fx_domestic','fx_external','igpm','igpdi','ipca','selic','tr','tjlp_tlp','fixed','other']

def require_monthly(frame, label):
    m = pd.PeriodIndex(frame['month'], freq='M')
    if m.has_duplicates or not m.is_monotonic_increasing or (len(m)>1 and not np.all(np.diff(m.asi8)==1)):
        raise ValueError(f'{label}: months must be unique, sorted and gap-free')

def design(frame, terms):
    return np.column_stack([np.ones(len(frame)), frame[terms].to_numpy(dtype=float)])

def fit(frame, target, terms):
    x = design(frame, terms)
    y = frame[target].to_numpy(dtype=float)
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != x.shape[1]: raise ValueError(f'Rank-deficient design: {target}')
    residual = y-x@beta
    n,k = x.shape
    denominator = ((y-y.mean())**2).sum()
    adjr2 = 1-(residual@residual/(n-k))/(denominator/(n-1))
    return beta, residual, adjr2

def hac(frame, target, terms, beta, lag):
    x = design(frame, terms)
    residual = frame[target].to_numpy()-x@beta
    xe = x*residual[:,None]
    meat = xe.T@xe
    n,k = x.shape
    for j in range(1,min(lag,n-1)+1):
        cross = xe[j:].T@xe[:-j]
        meat += (1-j/(lag+1))*(cross+cross.T)
    inv = np.linalg.inv(x.T@x)
    return np.sqrt(np.maximum(0,np.diag(n/(n-k)*inv@meat@inv)))

def metrics(actual,pred):
    error=np.asarray(actual)-np.asarray(pred)
    return {'rmse_pp':float(np.sqrt(np.mean(error**2))), 'mae_pp':float(np.mean(np.abs(error))),
            'mean_error_pp':float(np.mean(error))}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=Path(__file__).parent/'data')
    parser.add_argument('--out',type=Path,default=Path(__file__).parent/'results')
    args=parser.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    flows=pd.read_csv(args.data/'components_monthly.csv').sort_values('month')
    stocks=pd.read_csv(args.data/'stocks_monthly.csv').sort_values('month')
    macro=pd.read_csv(args.data/'macro_monthly.csv').sort_values('month')
    require_monthly(flows,'flows'); require_monthly(stocks,'stocks'); require_monthly(macro,'macro')
    if abs(flows[DETAIL].sum(axis=1)-flows.total).max()>0.1: raise ValueError('Component identity failed')
    # The validated flow and stock histories share the same monthly calendar.
    cols=['month','selic','ipca','fixed']
    x=flows[['month']+DETAIL+['total']].merge(stocks[cols].rename(columns={k:'stock_'+k for k in cols if k!='month'}),on='month',validate='one_to_one')
    x=x.merge(macro,on='month',how='left',validate='one_to_one').sort_values('month').reset_index(drop=True)
    require_monthly(x,'merged')
    x['remaining']=x['total']-x[['selic','ipca','fixed']].sum(axis=1)
    gdp=x['nominal_gdp_12m_brl_mn']
    for k in PARTS+['total']:
        x['y_'+k]=100*x[k].rolling(12,min_periods=12).sum()/gdp
        x['lag12_'+k]=x['y_'+k].shift(12)
    for k in ['selic','ipca','fixed']:
        x['exposure_'+k]=100*x['stock_'+k].shift(1).rolling(12,min_periods=12).mean()/gdp
    x['x_selic']=100*(x.stock_selic.shift(1)*x.selic_monthly_pct/100).rolling(12,min_periods=12).sum()/gdp
    # One-month lag is an explicit monthly proxy for inflation accrual timing.
    # This is not a security-by-security reconstruction of NTN-B VNA conventions.
    x['x_ipca']=100*(x.stock_ipca.shift(1)*x.ipca_monthly_pct.shift(1)/100).rolling(12,min_periods=12).sum()/gdp
    # Only PAST implicit carry is used; no contemporaneous J/D regressor.
    x['fixed_inherited']=x.lag12_fixed/x.exposure_fixed.shift(12)*x.exposure_fixed
    x['selic_mean12']=x.selic_pct_pa.rolling(12,min_periods=12).mean()
    x['ipca_mean12']=x.ipca_12m_pct.rolling(12,min_periods=12).mean()
    x['fx_change12']=100*np.log(x.usdbrl/x.usdbrl.shift(12))
    x['delta_y']=x.y_total-x.lag12_total
    x['delta_selic_lag1']=x.selic_mean12.diff(12).shift(1)
    x['delta_ipca_lag1']=x.ipca_12m_pct.diff(12).shift(1)
    x['fx_change12_lag1']=x.fx_change12.shift(1)

    models={
      'components_exposure':{
        'selic':['x_selic'],
        'ipca':['exposure_ipca','x_ipca'],
        'fixed':['fixed_inherited'],
        'remaining':['lag12_remaining','fx_change12']},
      'components_rates':{
        'selic':['lag12_selic','selic_mean12'],
        'ipca':['lag12_ipca','ipca_12m_pct'],
        'fixed':['lag12_fixed'],
        'remaining':['lag12_remaining','fx_change12']}}
    aggregate={
      'aggregate_level':('y_total',['lag12_total','selic_mean12','ipca_mean12','fx_change12']),
      'aggregate_change':('delta_y',['delta_selic_lag1','delta_ipca_lag1','fx_change12_lag1'])}
    all_terms=set()
    for by_part in models.values():
        for terms in by_part.values(): all_terms.update(terms)
    for _,terms in aggregate.values(): all_terms.update(terms)
    required=list(all_terms)+['y_'+k for k in PARTS+['total']]+['delta_y','lag12_total']
    sample=x.loc[(x.month>='2004-01') & np.isfinite(x[required].to_numpy()).all(axis=1)].copy()
    require_monthly(sample,'common sample')
    if len(sample)<120: raise ValueError('Too little common history')
    train=sample.iloc[:-36]; test=sample.iloc[-36:]
    if len(train)<84: raise ValueError('Too little training history')
    holdout=test[['month','y_total','lag12_total']+['y_'+k for k in PARTS]].copy()
    fitted=sample[['month','y_total']+['y_'+k for k in PARTS]].copy()
    coefficients=[]; component_scores=[]; model_scores=[]
    for name,by_part in models.items():
        prediction=np.zeros(len(test)); full_fit=np.zeros(len(sample))
        for part,terms in by_part.items():
            target='y_'+part
            btrain,_,_=fit(train,target,terms)
            bfull,_,r2=fit(sample,target,terms)
            se11=hac(sample,target,terms,bfull,11); se23=hac(sample,target,terms,bfull,23)
            p=design(test,terms)@btrain
            f=design(sample,terms)@bfull
            prediction+=p; full_fit+=f
            holdout[name+'_'+part]=p; fitted[name+'_'+part]=f
            component_scores.append({'model':name,'component':part,'adjusted_r2':r2,**metrics(test[target],p),
              'last_actual':float(test[target].iloc[-1]),'last_predicted':float(p[-1])})
            for i,term in enumerate(['intercept']+terms):
                coefficients.append({'model':name,'component':part,'term':term,'full_sample_beta':bfull[i],
                  'train_beta':btrain[i],'se_hac11':se11[i],'se_hac23':se23[i],
                  't_hac23':bfull[i]/se23[i] if se23[i]>0 else None})
        holdout[name]=prediction; fitted[name]=full_fit
        model_scores.append({'model':name,**metrics(test.y_total,prediction),'last_predicted':float(prediction[-1])})
    for name,(target,terms) in aggregate.items():
        btrain,_,_=fit(train,target,terms); bfull,_,r2=fit(sample,target,terms)
        p=design(test,terms)@btrain; f=design(sample,terms)@bfull
        if name=='aggregate_change': p+=test.lag12_total.to_numpy(); f+=sample.lag12_total.to_numpy()
        holdout[name]=p; fitted[name]=f
        model_scores.append({'model':name,**metrics(test.y_total,p),'last_predicted':float(p[-1])})
    model_scores.append({'model':'lag12_baseline',**metrics(test.y_total,test.lag12_total),'last_predicted':float(test.lag12_total.iloc[-1])})
    score=pd.DataFrame(model_scores)
    comparison=x.dropna(subset=['interest_brl_mn'])
    official=x.dropna(subset=['y_total','interest_12m_pct_gdp_official'])
    result={
      'interpretation':'Fixed-split conditional holdout with realized macro variables and lagged realized stocks/targets; not a real-time or recursive 36-month forecast.',
      'target':'Component sums of 12-month net nominal interest / same trailing-12-month GDP; official SGS5760 checked separately for rounding.',
      'common_sample':{'n':len(sample),'start':sample.month.iloc[0],'end':sample.month.iloc[-1]},
      'train':{'n':len(train),'start':train.month.iloc[0],'end':train.month.iloc[-1]},
      'holdout':{'n':len(test),'start':test.month.iloc[0],'end':test.month.iloc[-1]},
      'validation':{
        'max_component_identity_gap_brl_mn':float(abs(flows[DETAIL].sum(axis=1)-flows.total).max()),
        'max_total_vs_sgs4616_gap_brl_mn':float(abs(comparison.total-comparison.interest_brl_mn).max()),
        'max_12m_components_sum_gap_pp':float(abs(x[['y_'+k for k in PARTS]].sum(axis=1,min_count=4)-x.y_total).max()),
        'median_abs_official_5760_rounding_gap_pp':float(abs(official.y_total-official.interest_12m_pct_gdp_official).median())},
      'scores':model_scores,
      'last_observed':{'month':test.month.iloc[-1],'total':float(test.y_total.iloc[-1]),**{k:float(test['y_'+k].iloc[-1]) for k in PARTS}},
      'limits':['IPCA exposure uses observed monthly IPCA lagged one month and estimated average real carry, not exact security accrual.',
                'Fixed-rate component uses exclusively past realized carry adjusted for current exposure; not an observed issuance-rate series.',
                'Remaining component is an explicit reduced form for IGP/TR/TJLP/TLP/currency/other including swaps, not a pure swaps account.',
                'Exposures and macro after the training cut are realized, and lag12 targets enter from the holdout after its first year.',
                'Historical data use the latest source vintage; no real-time-vintage evaluation.',
                '2027/28 forecasts require monthly macro, net exposure, financing and GDP scenarios; existing aggregate-cost assumptions are insufficient.']}
    x.to_csv(args.out/'model_dataset.csv',index=False)
    score.to_csv(args.out/'holdout_scores.csv',index=False)
    pd.DataFrame(component_scores).to_csv(args.out/'component_diagnostics.csv',index=False)
    pd.DataFrame(coefficients).to_csv(args.out/'coefficients_hac.csv',index=False)
    holdout.to_csv(args.out/'holdout_predictions.csv',index=False)
    fitted.to_csv(args.out/'fitted_history.csv',index=False)
    (args.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
    print(pd.DataFrame(component_scores).to_string(index=False))

if __name__=='__main__': main()
