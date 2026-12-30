"""Quick fiscal release charts; RTN above line and BCB below line kept separate."""
import argparse, csv, json, sys, math
from datetime import datetime
from pathlib import Path
from urllib.request import Request,urlopen
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'public_sector'))
from refresh import acquire,convert,validate,clean,CODES
NAVY='#163B61'; TEAL='#00838A'; RED='#B8433B'; GRAY='#687B8A'; GOLD='#BD8D38'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':12,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'axes.axisbelow':True,'figure.facecolor':'white','axes.facecolor':'white'})
def parse_ipca(raw):
    x=pd.Series({pd.Timestamp(datetime.strptime(i['data'],'%d/%m/%Y')):float(i['valor']) for i in raw}).sort_index()
    if x.empty or not x.index.equals(pd.date_range(x.index[0],x.index[-1],freq='MS')) or not x.map(math.isfinite).all():
        raise ValueError('Invalid or incomplete IPCA data')
    return (1+x/100).cumprod()
def ipca_raw():
    fallback=ROOT/'release_charts/latest/ipca_raw.json'
    archived=json.loads(fallback.read_text()) if fallback.exists() else None
    try:
        req=Request('https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01/01/1997',
                    headers={'User-Agent':'Fiscal tracker','Accept':'application/json'})
        with urlopen(req,timeout=40) as r:raw=json.load(r)
        current=parse_ipca(raw)
        if archived and current.index[-1]<parse_ipca(archived).index[-1]:
            raise ValueError('IPCA source behind archived data')
        return raw
    except Exception as exc:
        if archived is None:raise
        print(f'IPCA live unavailable ({exc}); using archived official observations. RTN cutoff still validated.')
        return archived
def read_rtn(p):
    w=load_workbook(p,read_only=True,data_only=True); rows=w['Source data'].values
    for _ in range(7):next(rows)
    h=next(rows); data=[]
    for r in rows:
        if isinstance(r[1],datetime) and r[2]=='Actual':
            data.append(dict(zip(h[1:],r[1:])))
    w.close()
    z=pd.DataFrame(data).set_index('Month / year').sort_index(); return z.drop(columns='Status')
def pctgrowth(x): return x.div(x.shift(12)).sub(1).mul(100)
def ytd(x):
    return x.groupby(x.index.year).cumsum()
def label_month(t): return t.strftime('%b %Y')
def lines(ax,df,colors,zero=True):
    for (c,s),co in zip(df.items(),colors):
        q=s.dropna(); lab=f'{c} ({q.iloc[-1]:.1f})' if len(q) else c
        ax.plot(s.index,s,lw=2,color=co,label=lab)
    if zero:ax.axhline(0,color=GRAY,lw=.7)
    ax.margins(x=.05); ax.legend(frameon=False,fontsize=8,loc='best');ax.xaxis.set_major_locator(mdates.YearLocator(2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
def save(fig,out,name):
    fig.savefig(out/(name+'.png'),dpi=190,bbox_inches='tight',facecolor='white')
    fig.savefig(out/(name+'.svg'),bbox_inches='tight',facecolor='white')
    plt.close(fig)
def chart_rtn(out,cpi,p,gdp):
    n=read_rtn(p); end=n.index[-1]; n['Nominal GDP 12m']=gdp.reindex(n.index)
    if end not in cpi:raise ValueError('IPCA missing for RTN cutoff')
    cols=['Net revenue','Primary expenditure','RGPS benefits','Personnel and payroll','Other mandatory','Mandatory flow-controlled','Discretionary']
    z=n[cols].astype(float).div(cpi.reindex(n.index),axis=0)*cpi.loc[end]/1000 # current month BRL bn
    z['Mandatory']=z[['RGPS benefits','Personnel and payroll','Other mandatory','Mandatory flow-controlled']].sum(axis=1,min_count=4)
    z['Reconciliation']=z['Primary expenditure']-z['Mandatory']-z['Discretionary']
    if abs(z.loc[end,'Reconciliation'])>.1:raise ValueError('Latest expenditure breakdown does not reconcile')
    r12=pctgrowth(z.rolling(12,min_periods=12).sum()); mm=pctgrowth(z); yy=pctgrowth(ytd(z))
    m=['Net revenue','Primary expenditure']; d=['Mandatory','Discretionary']
    hist=r12.loc['2016':,m+d]; hist.to_csv(out/'rtn_rolling_real_growth.csv',index_label='month',float_format='%.8f')
    yy.loc['2016':,m+d].to_csv(out/'rtn_ytd_real_growth.csv',index_label='month',float_format='%.8f')
    comp=['RGPS benefits','Personnel and payroll','Other mandatory','Mandatory flow-controlled','Discretionary','Reconciliation']
    annual=ytd(z); contribution=(annual[comp]-annual[comp].shift(12)).div(annual['Primary expenditure'].shift(12),axis=0)*100
    contribution.loc['2016':].to_csv(out/'rtn_ytd_spending_contributions.csv',index_label='month',float_format='%.8f')
    summary=pd.DataFrame({'Month YoY':mm.loc[end,m+d], 'YTD YoY':yy.loc[end,m+d], 'Rolling 12m YoY':r12.loc[end,m+d]});summary.to_csv(out/'rtn_latest.csv',float_format='%.8f')
    fig,ax=plt.subplots(2,2,figsize=(12,7.4),layout='constrained')
    fig.suptitle('Brazil: central government revenue and expenditure',fontsize=18,fontweight='bold',color=NAVY)
    lines(ax[0,0],hist[m],[TEAL,NAVY]);ax[0,0].set_title('Net revenue and primary expenditure | 12m real YoY, %',loc='left')
    lines(ax[0,1],hist[d],[NAVY,TEAL]);ax[0,1].set_title('Mandatory vs discretionary | 12m real YoY, %',loc='left')
    summary[['Month YoY','YTD YoY']].plot.bar(ax=ax[1,0],color=[TEAL,NAVY],rot=18,width=.75);ax[1,0].set_title('Latest month and YTD | real YoY, %',loc='left');ax[1,0].axhline(0,color=GRAY,lw=.8);ax[1,0].legend(frameon=False)
    for c in ax[1,0].containers:ax[1,0].bar_label(c,fmt='%.1f',fontsize=8,padding=2)
    vals=contribution.loc[end,comp];vals=vals.drop('Reconciliation') if abs(vals['Reconciliation'])<0.005 else vals;ax[1,1].barh(vals.index,vals.values,color=[TEAL if v>=0 else RED for v in vals]);ax[1,1].axvline(0,color=GRAY,lw=.8);ax[1,1].set_title('Contributions to YTD real expenditure growth | pp',loc='left');ax[1,1].invert_yaxis()
    for c in ax[1,1].containers:ax[1,1].bar_label(c,fmt='%.2f',fontsize=8,padding=3)
    fig.text(.01,-.015,f'Source: National Treasury (RTN table 1.2), BCB SGS 433 (IPCA). Actual through {label_month(end)}. Mandatory = pension, personnel, other mandatory and flow-controlled; not fiscal-rule perimeter.',fontsize=8,color=GRAY)
    save(fig,out,'RTN_revenue_spending')
    # Nominal flows / rolling nominal GDP; no real-denominator mismatch.
    f=n[['Net revenue','Primary expenditure','Primary balance']].astype(float).rolling(12,min_periods=12).sum().div(n['Nominal GDP 12m'],axis=0)*100
    # Only actual GDP periods from official BCB vintage are accepted in main().
    f.to_csv(out/'rtn_12m_gdp.csv',index_label='month',float_format='%.8f')
    # Front-page chart pack: same comparison month in each calendar year.
    real_primary=z['Net revenue']-z['Primary expenditure']
    roll=real_primary.rolling(12,min_periods=12).sum()
    ytd_balance=ytd(real_primary)
    annual=pd.DataFrame({'Primary balance (real BRL bn)':ytd_balance,
                         'Net revenue (real YoY %)':yy['Net revenue'],
                         'Primary expenditure (real YoY %)':yy['Primary expenditure']})
    annual=annual.loc[annual.index.month==end.month].copy()
    annual.index=annual.index.year
    roll.to_csv(out/'rtn_primary_12m_real.csv',header=['Primary balance (real BRL bn)'],index_label='month',float_format='%.8f')
    annual.to_csv(out/'rtn_same_month_ytd_history.csv',index_label='year',float_format='%.8f')
    fig,ax=plt.subplots(2,2,figsize=(12,7.1),layout='constrained')
    fig.suptitle(f'Brazil | Central government fiscal results — {label_month(end)}',fontsize=18,fontweight='bold',color=NAVY)
    r=roll.loc['2009':]
    ax[0,0].plot(r.index,r,color=NAVY,lw=2);ax[0,0].axhline(0,color=GRAY,lw=.8);ax[0,0].set_title('Primary balance | 12m, real BRL bn',loc='left');ax[0,0].xaxis.set_major_locator(mdates.YearLocator(3));ax[0,0].xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax[0,0].scatter([r.index[-1]],[r.iloc[-1]],color=NAVY,zorder=4);ax[0,0].annotate(f'{r.iloc[-1]:,.1f}',(r.index[-1],r.iloc[-1]),xytext=(-6,12),textcoords='offset points',ha='right',color=NAVY,fontweight='bold')
    a=annual.tail(5).iloc[:,1:]
    a.plot.bar(ax=ax[0,1],color=[TEAL,NAVY],width=.72,rot=0);ax[0,1].axhline(0,color=GRAY,lw=.8);ax[0,1].set_title(f'Revenue and expenditure | Jan–{end:%b}, real YoY %',loc='left');ax[0,1].set_xlabel('');ax[0,1].legend(handles=ax[0,1].containers[:2],labels=['Net revenue','Primary expenditure'],frameon=False,fontsize=8,loc='best');ax[0,1].margins(y=.16)
    for c in ax[0,1].containers:ax[0,1].bar_label(c,fmt='%.1f',fontsize=8,padding=2)
    a=annual.tail(15).iloc[:,0]
    ax[1,0].bar(a.index.astype(str),a,color=[TEAL if v>=0 else RED for v in a]);ax[1,0].axhline(0,color=GRAY,lw=.8);ax[1,0].set_title(f'Primary balance | Jan–{end:%b}, real BRL bn',loc='left');ax[1,0].tick_params(axis='x',rotation=45,labelsize=8);ax[1,0].margins(y=.16)
    for c in ax[1,0].containers:ax[1,0].bar_label(c,fmt='%.1f',fontsize=7,padding=2)
    lines(ax[1,1],f.loc['1998':,['Net revenue','Primary expenditure']],[TEAL,NAVY],zero=False);ax[1,1].set_title('Revenue and expenditure | 12m, % of GDP',loc='left');ax[1,1].xaxis.set_major_locator(mdates.YearLocator(4));ax[1,1].margins(x=.025)
    fig.text(.01,-.02,f'Source: National Treasury RTN table 1.2; BCB SGS 433 and 4382. Real values at {label_month(end)} prices; above-the-line balance.',fontsize=8,color=GRAY)
    save(fig,out,'RTN_release_summary')
    fig,ax=plt.subplots(1,2,figsize=(12,4),layout='constrained')
    fig.suptitle('Brazil: central government fiscal position (RTN)',fontsize=17,fontweight='bold',color=NAVY)
    lines(ax[0],f.loc['2014':,['Net revenue','Primary expenditure']],[TEAL,NAVY],zero=False);ax[0].set_title('Revenue and expenditure | 12m, % of GDP',loc='left')
    lines(ax[1],f.loc['2014':,['Primary balance']],[NAVY]);ax[1].set_title('Primary balance | 12m, % of GDP',loc='left')
    fig.text(.01,-.035,f'Source: Treasury RTN table 1.2, BCB nominal GDP (SGS 4382); actual through {label_month(end)}.',fontsize=8,color=GRAY)
    save(fig,out,'RTN_fiscal_position')
    return end
def chart_bcb(out,raw,asof):
    d=convert(raw,asof); end,_=validate(d); ix=pd.date_range('2002-01-01',pd.Timestamp(end+'-01'),freq='MS')
    z=pd.DataFrame({c:pd.Series({pd.Timestamp(m+'-01'):clean(c,x) for m,x in d[c].items()}) for c in CODES}).reindex(ix)
    a=z[[4649,4639,4642,4645,4616,4583]].rolling(12,min_periods=12).sum().div(z[4382],axis=0)*100
    a.columns=['Consolidated','Central government','Regional governments','State-owned enterprises','Nominal interest','Nominal balance']
    a['Gross debt']=z[13762]*100; a['Net debt']=z[4513]*100
    a.to_csv(out/'bcb_12m_gdp.csv',index_label='month',float_format='%.8f')
    latest=z.loc[ix[-1],[4649,4639,4642,4645,4616,4583]]/1000; latest.index=['Consolidated','Central government','Regional governments','State-owned enterprises','Nominal interest','Nominal balance']
    latest.to_csv(out/'bcb_monthly_latest.csv',header=['BRL bn'],float_format='%.8f')
    a.iloc[-1].to_csv(out/'bcb_latest_12m_gdp.csv',header=['% GDP'],float_format='%.8f')
    fig,ax=plt.subplots(2,2,figsize=(12,7.4),layout='constrained')
    fig.suptitle('Brazil: public sector fiscal balance and debt',fontsize=18,fontweight='bold',color=NAVY)
    h=a.loc['2014':]
    lines(ax[0,0],h[['Consolidated','Central government','Regional governments']],[NAVY,TEAL,GOLD]);ax[0,0].set_title('Primary balance by sector | 12m, % of GDP',loc='left')
    lines(ax[0,1],h[['Nominal balance','Nominal interest']],[RED,NAVY]);ax[0,1].set_title('Nominal balance and interest | 12m, % of GDP',loc='left')
    lines(ax[1,0],h[['Gross debt','Net debt']],[NAVY,TEAL],zero=False);ax[1,0].set_title('Public debt | % of GDP',loc='left')
    p=latest[['Central government','Regional governments','State-owned enterprises','Consolidated']]
    ax[1,1].barh(p.index,p,color=[TEAL if x>0 else RED for x in p]);ax[1,1].axvline(0,color=GRAY,lw=.7);ax[1,1].set_title(f'{label_month(ix[-1])} primary balance | BRL bn',loc='left');ax[1,1].invert_yaxis();ax[1,1].margins(x=.15)
    for c in ax[1,1].containers:ax[1,1].bar_label(c,fmt='%.1f',padding=3,fontsize=9)
    fig.text(.01,-.015,f'Source: BCB SGS. Actual through {label_month(ix[-1])}. Below-the-line, surplus positive; interest shown as positive cost.',fontsize=8,color=GRAY)
    save(fig,out,'BCB_public_sector_debt')
    return end
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',default='release_charts/latest');p.add_argument('--live-bcb',action='store_true');p.add_argument('--bcb-json');p.add_argument('--ipca-json');p.add_argument('--rtn',default=str(ROOT/'siga_short_term/annual_revenue/integrated/presentation/Brasil_Fiscal_Forecast.xlsx'));p.add_argument('--asof',default=datetime.now().date().isoformat());args=p.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    ipca_obs=json.loads(Path(args.ipca_json).read_text()) if args.ipca_json else ipca_raw()
    cpi=parse_ipca(ipca_obs)
    (out/'ipca_raw.json').write_text(json.dumps(ipca_obs,separators=(',',':'))+'\n')
    state=json.loads((ROOT/'public_sector/state.json').read_text())
    if args.live_bcb:raw=acquire(args.asof)
    elif args.bcb_json:raw=json.loads(Path(args.bcb_json).read_text())
    else:
        files=list((ROOT/'public_sector/releases').glob(state['month']+'_'+state['sha256'][:12]+'/raw_sgs.json'))
        raw=json.loads(files[0].read_text())
    cpi.to_csv(out/'ipca_index.csv',header=['IPCA index'],index_label='month',float_format='%.8f')
    b=chart_bcb(out,raw,args.asof);r=chart_rtn(out,cpi,args.rtn,pd.Series({pd.Timestamp(m+"-01"):v for m,v in convert(raw,args.asof)[4382].items()}))
    (out/'coverage.json').write_text(json.dumps({'bcb_actual_through':b,'rtn_actual_through':r.strftime('%Y-%m'),'ipca_actual_through':cpi.index[-1].strftime('%Y-%m'),'asof':args.asof},indent=2)+'\n')
    print('BCB actual',b,'RTN actual',r.strftime('%Y-%m'))
if __name__=='__main__':main()
