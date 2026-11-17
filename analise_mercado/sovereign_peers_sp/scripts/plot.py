"""Generate a reproducible debt/interest scatter. No fitted line or peer median.
Usage: python scripts/plot.py
"""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator
from build import build, ROOT

PALETTE = {'AA':'#71589C', 'A':'#347AA4', 'BBB':'#368F87', 'BB':'#BA7C36', 'B':'#B65D64'}
OFFSETS = {'Brazil':(13,11), 'South Africa':(-12,12), 'India':(13,-26),
           'Mexico':(12,6), 'Honduras':(12,9), 'Italy':(-12,10),
           'Angola':(-12,10), 'Kuwait':(12,10), 'Poland':(12,-24)}

def plot():
    rows = build()
    plt.rcParams.update({'font.family':'DejaVu Sans', 'svg.fonttype':'none',
                         'font.size':11, 'axes.labelsize':12, 'svg.hashsalt':'sp-pilot-2027'})
    fig, ax = plt.subplots(figsize=(13.8,8.3))
    fig.subplots_adjust(left=.09, right=.96, bottom=.25, top=.76)
    fig.text(.09,.936,'Debt stocks and interest costs', fontsize=23, weight='bold', color='#1B2C3F')
    fig.text(.09,.888,'2027 forecasts | S&P public reports | Exploratory sample of 9 sovereigns',
             fontsize=12, color='#5C6A77')
    ax.set_axisbelow(True)
    ax.grid(axis='y', color='#E3E8EC', linewidth=.8)
    ax.spines[['top','right']].set_visible(False)
    ax.spines[['left','bottom']].set_color('#BEC8CF')
    ax.tick_params(length=0, pad=8, colors='#50606D')
    ax.set_xlim(0,150); ax.set_ylim(0,7)
    ax.xaxis.set_major_locator(MultipleLocator(25)); ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.set_xlabel('Gross general government debt (% of GDP)', labelpad=13)
    ax.set_ylabel('General government interest payments (% of GDP)', labelpad=14)
    for row in rows:
        country = row['country']; color = PALETTE[row['rating_family']]
        old = row['stale_2025_source']=='true'
        x,y = float(row['gross_debt_gdp_pct']), float(row['interest_gdp_pct'])
        ax.scatter(x,y,s=135 if country=='Brazil' else 92, marker='o',
                   facecolor='white' if old else color, edgecolor=color,
                   linewidth=2.3 if old else .8,zorder=4)
        if country=='Brazil':
            ax.scatter(x,y,s=245,facecolor='none',edgecolor='#263746',linewidth=.8,zorder=3)
        dx,dy=OFFSETS[country]
        ax.annotate(f"{country}  {row['lt_fc_rating']}"+('*' if old else ''),(x,y),
                    xytext=(dx,dy),textcoords='offset points',
                    ha='right' if dx<0 else 'left',va='bottom',fontsize=10.5,
                    fontweight='bold' if country=='Brazil' else 'normal',color='#233746')
    legend=[Line2D([],[],marker='o',linestyle='',markersize=7,color=c,label=g)
            for g,c in PALETTE.items()]
    fig.legend(handles=legend,loc='upper left',bbox_to_anchor=(.085,.852),
               frameon=False,ncol=5,columnspacing=2,handletextpad=.6,
               title='S&P long-term foreign-currency rating family (at each report date)',
               title_fontsize=10)
    fig.text(.09,.158,'PILOT — mixed forecast vintages; not a current, common-vintage peer benchmark.',
             fontsize=10.5,weight='bold',color='#985C2F')
    fig.text(.09,.119,'* Hollow markers: Brazil, June 2025 report; South Africa, November 2025 report. Other reports: May–November 2026.',
             fontsize=9.2,color='#586874')
    fig.text(.09,.083,'Interest/GDP = (interest/revenue × revenue/GDP) ÷ 100, using three fiscal ratios from the same S&P table.',
             fontsize=9.2,color='#586874')
    fig.text(.09,.047,'Selected public-source sample, not the full rated universe. Fiscal-year labels and country-specific adjustments are as reported by S&P.',
             fontsize=8.8,color='#586874')
    dest=ROOT/'figures'; dest.mkdir(exist_ok=True)
    for ext in ('png','svg'):
        fig.savefig(dest/f'debt_interest_gdp_2027_pilot.{ext}',dpi=180,facecolor='white',
                    metadata={'Date':None} if ext=='svg' else None)
    return fig

if __name__=='__main__':
    plot()
    plt.show()
