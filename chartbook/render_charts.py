"""Render editable-data chart pack from validated Excel cached calculations."""
import argparse,csv,datetime as dt
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from openpyxl import load_workbook
COLORS=['#173B60','#C18042','#008A89','#B8433B']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'axes.axisbelow':True,'svg.fonttype':'none','svg.hashsalt':'fiscal-chartbook'})
SPECS=[
('01_fiscal_balance','Public sector fiscal balances','12-month trailing, % of GDP','BCB GDP',['Consolidated primary','Consolidated nominal'],['Primary','Nominal']),
('02_revenue_expenditure','Central government revenue and expenditure','12-month real growth, %oya','Rolling YoY',['Net revenue','Primary expenditure'],['Net revenue','Primary expenditure']),
('03_selected_revenue','Central government: Selected revenue categories','12-month real growth, %oya','Rolling YoY',['Natural resources','Corporate income taxes','Cofins','IRRF labor'],['Natural resources','IRPJ + CSLL','Cofins','Labor income tax']),
('04_expenditure','Central government primary expenditure','12-month real growth, %oya','Rolling YoY',['Mandatory','Discretionary','Primary expenditure'],['Mandatory','Discretionary','Total']),
('05_debt','Gross and net public debt','% of GDP, end of month','BCB GDP',['Gross debt published % GDP','Net debt published % GDP'],['Gross debt','Net debt']),
('07_primary_by_level','Primary balance by government level','12-month trailing, % of GDP','BCB GDP',['Central primary (BCB)','Regional primary','SOE primary'],['Central government','Regional governments','SOEs']),
('08_dividends','Dividends and social security contributions','12-month real growth, %oya','Rolling YoY',['Dividends','RGPS contributions'],['Dividends','RGPS contributions']),
('09_revenue_expenditure_gdp','Central government revenue and expenditure','12-month trailing, % of GDP','RTN GDP',['Net revenue','Primary expenditure'],['Net revenue','Primary expenditure'])]
def header(fig,title,subtitle,end,source):
    fig.text(.12,.96,title,fontsize=13,fontweight='bold',color='#173B60',va='top')
    fig.text(.12,.885,subtitle,fontsize=9,color='#555',va='top')
    fig.text(.12,.035,f'Source: {source} | Through {end}',fontsize=8,color='#555')
def save(fig,out,name):
    fig.savefig(out/(name+'.png'),dpi=175,facecolor='white')
    fig.savefig(out/(name+'.svg'),facecolor='white',metadata={'Date':None})
    plt.close(fig)
def render(book,out):
    out.mkdir(parents=True,exist_ok=True);w=load_workbook(book,read_only=True,data_only=True)
    sr=list(w['Revenue shares'].values);sh=sr[7]
    ss={r[1]:r for r in sr[8:] if isinstance(r[1],dt.datetime) and isinstance(r[2],(float,int))}
    latest_share=ss[max(ss)]
    shares={n:latest_share[sh.index(n)] for n in ['Natural resources','Corporate income taxes','Labor income tax','Cofins share (memo)','Selected four share (memo)']}
    for name,title,subtitle,sheet,cols,labels in SPECS:
        rows=list(w['Chart data'].values);h=rows[7];ix=[h.index(f'{sheet} | {c}') for c in cols]
        if name=='04_expenditure':
            ix.append(h.index('One-off monthly | Discretionary adjusted'));labels=[*labels,'Discretionary ex identified one-offs'];subtitle='12m/12m real growth, % | Dashed: partial one-off adjustment'
        data=[(r[1],*[r[i]*100 if isinstance(r[i],(int,float)) else None for i in ix]) for r in rows[8:] if isinstance(r[1],dt.datetime) and r[1].year>=2014]
        data=[r for r in data if any(x is not None for x in r[1:])];assert data,name
        end=max(r[0] for r in data).strftime('%b %Y')
        with (out/(name+'.csv')).open('w',newline='') as f:
            c=csv.writer(f);c.writerow(['Month',*labels]);c.writerows([[r[0].strftime('%Y-%m'),*r[1:]] for r in data])
        fig,ax=plt.subplots(figsize=(7.3,4.0));fig.subplots_adjust(left=.12,right=.97,top=.80,bottom=.19)
        if name=='03_selected_revenue':
            display_shares=[shares[n] for n in ['Natural resources','Corporate income taxes','Cofins share (memo)','Labor income tax']]
            subtitle=f'12m/12m real growth, % | Legend: gross revenue shares (total {shares["Selected four share (memo)"]:.1%})'
        for i,l in enumerate(labels):
            v=[r[i+1] if r[i+1] is not None else float('nan') for r in data]; last=next(r[i+1] for r in reversed(data) if r[i+1] is not None)
            ax.plot([r[0] for r in data],v,label=f'{l} ({display_shares[i]:.1%})' if name=='03_selected_revenue' else f'{l} ({last:.1f})',color=COLORS[i],lw=2,linestyle='--' if name=='04_expenditure' and i==3 else '-') 
        if name!='05_debt' and name!='09_revenue_expenditure_gdp':ax.axhline(0,color='#697781',lw=.8)
        ax.xaxis.set_major_locator(mdates.YearLocator(2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'));ax.margins(x=.015)
        ax.legend(loc='lower left' if name=='04_expenditure' else 'best',bbox_to_anchor=(0,1.015) if name=='04_expenditure' else None,frameon=name!='04_expenditure',facecolor='white',framealpha=.90,fontsize=8,ncol=2 if len(labels)>2 else 1)
        if name=='04_expenditure':fig.subplots_adjust(top=.70)
        header(fig,title,subtitle,end,'BCB' if sheet=='BCB GDP' else 'National Treasury (RTN)'+(' / BCB' if sheet=='RTN GDP' else ''))
        save(fig,out,name)
    rows=list(w['Revenue growth contributions'].values);h=rows[7]
    labels=h[4:11];data=[r for r in rows[8:] if isinstance(r[1],dt.datetime) and r[1].year>=2014 and isinstance(r[12],(float,int))]
    assert data
    with (out/'10_revenue_growth_contributions.csv').open('w',newline='') as f:
        c=csv.writer(f);c.writerow(['Month',*labels,'Gross revenue growth']);c.writerows([[r[1].strftime('%Y-%m'),*r[4:11],r[12]] for r in data])
    fig,ax=plt.subplots(figsize=(10.5,5.5));fig.subplots_adjust(left=.10,right=.97,top=.70,bottom=.16)
    ds=[r[1] for r in data];positive=[0.]*len(data);negative=[0.]*len(data)
    colors=['#C18745','#00838A','#687B8A','#537A9D','#233B50','#B8433B','#B4A99B']
    for k,l in enumerate(labels):
        vals=[r[4+k] for r in data];bot=[positive[i] if v>=0 else negative[i] for i,v in enumerate(vals)]
        ax.bar(ds,vals,bottom=bot,width=26,color=colors[k],label=l,linewidth=0)
        positive=[x+max(0,v) for x,v in zip(positive,vals)];negative=[x+min(0,v) for x,v in zip(negative,vals)]
    ax.plot(ds,[r[12] for r in data],color='#171717',lw=2,label='Gross revenue growth');ax.axhline(0,color='#697781',lw=.7)
    ax.xaxis.set_major_locator(mdates.YearLocator(2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'));ax.margins(x=.015)
    ax.legend(loc='lower left',bbox_to_anchor=(0,1.02),ncol=4,frameon=False,fontsize=8)
    header(fig,'Central government: Contributions to gross revenue growth','12m/12m real growth, percentage points (black line: total growth, %)',ds[-1].strftime('%b %Y'),'National Treasury (RTN)')
    save(fig,out,'10_revenue_growth_contributions')
    rows=list(w['Debt factors'].values)
    r=max((r for r in rows[8:] if r[2]=='YTD' and r[3]=='DBGG'),key=lambda r:r[1])
    labels=['Accrued interest','Net issuance','Nominal GDP growth','Other / rounding','Reported change'];vals=[r[4] or 0,r[5] or 0,r[10] or 0,0,r[11]]
    vals[3]=round(vals[-1]-sum(vals[:3]),3)
    with (out/'06_debt_drivers.csv').open('w',newline='') as f:
        c=csv.writer(f);c.writerow(['Period','Factor','pp GDP']);c.writerows([[r[1],k,v] for k,v in zip(labels,vals)])
    fig,ax=plt.subplots(figsize=(7.3,4.0));fig.subplots_adjust(left=.12,right=.97,top=.80,bottom=.26)
    bars=ax.bar(range(5),vals,color=['#173B60','#173B60','#C18042','#757D8C','#008A89'],width=.63);ax.axhline(0,color='#697781',lw=.8)
    ax.set_xticks(range(5),['Accrued\ninterest','Net\nissuance','Nominal\nGDP','Other /\nrounding','Reported\nchange'],fontsize=9);ax.bar_label(bars,fmt='%+.1f',padding=4,fontsize=10);ax.margins(y=.18)
    header(fig,'Gross debt accumulation','Year-to-date contribution, pp of GDP',r[1],'BCB release: official factors; remainder calculated')
    save(fig,out,'06_debt_drivers');w.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('book',type=Path);p.add_argument('out',type=Path);a=p.parse_args();render(a.book,a.out)
