"""Render editable-data chart pack from validated Excel cached calculations."""
import argparse,csv,datetime as dt
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from openpyxl import load_workbook
COLORS=['#173B60','#C18042','#008A89','#757D8C']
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
    for name,title,subtitle,sheet,cols,labels in SPECS:
        rows=list(w[sheet].values);h=rows[7];ix=[h.index(c) for c in cols]
        data=[(r[1],*[r[i]*100 if isinstance(r[i],(int,float)) else None for i in ix]) for r in rows[8:] if isinstance(r[1],dt.datetime) and r[1].year>=2014]
        data=[r for r in data if any(x is not None for x in r[1:])];assert data,name
        end=max(r[0] for r in data).strftime('%b %Y')
        with (out/(name+'.csv')).open('w',newline='') as f:
            c=csv.writer(f);c.writerow(['Month',*labels]);c.writerows([[r[0].strftime('%Y-%m'),*r[1:]] for r in data])
        fig,ax=plt.subplots(figsize=(7.3,4.0));fig.subplots_adjust(left=.12,right=.97,top=.80,bottom=.19)
        for i,l in enumerate(labels):
            v=[r[i+1] if r[i+1] is not None else float('nan') for r in data]; last=next(r[i+1] for r in reversed(data) if r[i+1] is not None)
            ax.plot([r[0] for r in data],v,label=f'{l} ({last:.1f})',color=COLORS[i],lw=2); 
        if name!='05_debt' and name!='09_revenue_expenditure_gdp':ax.axhline(0,color='#697781',lw=.8)
        ax.xaxis.set_major_locator(mdates.YearLocator(2));ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'));ax.margins(x=.015)
        ax.legend(loc='best',frameon=True,facecolor='white',framealpha=.90,fontsize=8,ncol=2 if len(labels)>2 else 1)
        header(fig,title,subtitle,end,'BCB' if sheet=='BCB GDP' else 'National Treasury (RTN)'+(' / BCB' if sheet=='RTN GDP' else ''))
        save(fig,out,name)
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
