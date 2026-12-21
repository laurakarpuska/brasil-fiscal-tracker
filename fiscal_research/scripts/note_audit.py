"""Audit 2025 endpoint sensitivity and prepare grouped figures for the working note."""
import math
import numpy as np
import pandas as pd

import build as base
import conservative_adjustments as conservative

OUT=base.HERE/"results/note_audit"


def sensitivity():
    real, inputs=base.annual_inputs()
    byyear={r["year"]:r for r in inputs}
    prices, oil=conservative.inputs()
    bridge=pd.read_csv(base.HERE/"results/historical_bars/annual_components.csv").set_index("year")
    nchange=float(bridge.loc[2025,"nonrec_pp"])
    raw=float(bridge.loc[2025,"observed_pp"])
    end=max(byyear[2025]["indices"])+1
    rows=[]
    for endpoint,n in [("2025Q4",end),("2026Q3",len(real))]:
        for penalty in (400,1600,6400):
            trend=base.hp_trend(real[:n],penalty)
            for elasticity in (.8,1.,1.2):
                def components(year):
                    a=byyear[year];ix=a["indices"]
                    gap=math.log(float(np.exp(real[ix]).sum()/np.exp(trend[ix]).sum()))
                    revenue=100*a["revenue"]/a["gdp"]
                    o=100*oil[year]/a["gdp"]
                    ref=sum(prices[t] for t in range(year-5,year))/5
                    activity=revenue*(1-math.exp(-elasticity*gap))
                    joint=(revenue-o)*(1-math.exp(-elasticity*gap))+o*(1-ref/prices[year])
                    return gap*100,activity,joint
                p,c=components(2024),components(2025)
                rows.append(dict(endpoint=endpoint,penalty=penalty,revenue_elasticity=elasticity,
                    gap_2024_pct=p[0],gap_2025_pct=c[0],activity_correction_pp=c[1]-p[1],
                    activity_adjusted_impulse_pp=raw+c[1]-p[1],
                    joint_correction_pp=c[2]-p[2],
                    partial_structural_impulse_pp=raw+c[2]-p[2]+nchange))
    return rows


def figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"svg.hashsalt":"note-grouped","font.size":10})
    d=pd.read_csv(base.HERE/"results/historical_bars/annual_components.csv").dropna(subset=["expanded_total_pp"])
    d["cycle_pp"]=d.activity_pp+d.oil_pp
    for name,frame,title in [("grouped_2010_2025",d,"Brazil | Fiscal impulse and credit scenarios"),
                             ("grouped_2022_2025",d[d.year>=2022],"Brazil | Recent fiscal impulse")]:
        fig,ax=plt.subplots(figsize=(11,5.5))
        fig.subplots_adjust(left=.09,right=.98,top=.88,bottom=.25)
        x=np.arange(len(frame));pos=np.zeros(len(frame));neg=np.zeros(len(frame))
        for key,label,color in [("observed_pp","Observed budget","#527fa3"),
            ("cycle_pp","Activity and oil adjustments","#278779"),
            ("nonrec_pp","Nonrecurring items","#c59444"),
            ("credit_pp","BNDES credit scenario","#8660a1")]:
            v=frame[key].to_numpy()
            ax.bar(x,v,bottom=np.where(v>=0,pos,neg),width=.68,color=color,label=label)
            pos+=np.maximum(v,0);neg+=np.minimum(v,0)
        ax.scatter(x,frame.expanded_total_pp,color="#20252b",marker="D",s=27,label="Sum of displayed components",zorder=5)
        ax.axhline(0,color="#46515b",lw=.8)
        ax.set_xticks(x,[str(y) for y in frame.year],rotation=45 if len(frame)>8 else 0)
        ax.set(title=title,ylabel="Percentage points of actual GDP")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:.2f}"))
        ax.grid(axis="y",alpha=.2);ax.set_axisbelow(True)
        h,l=ax.get_legend_handles_labels()
        fig.legend(h,l,loc="lower center",bbox_to_anchor=(.5,.065),ncol=3,frameon=False)
        fig.text(.5,.018,"Positive = expansion. Credit is a conditional scenario. Residual subsidies are excluded.",ha="center",fontsize=9)
        fig.savefig(OUT/(name+".png"),dpi=150)
        fig.savefig(OUT/(name+".svg"),metadata={"Date":None})
        plt.close(fig)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    base.write(OUT/"sensitivity_2025.csv",sensitivity())
    figures()


if __name__=="__main__":
    main()
