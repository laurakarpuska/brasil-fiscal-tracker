#!/usr/bin/env python3
"""Render the already-estimated conditional holdout, without selecting models."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
data=pd.read_csv(ROOT/'results/holdout_predictions.csv')
scores=pd.read_csv(ROOT/'results/holdout_scores.csv').set_index('model')
date=pd.to_datetime(data.month)
names=['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez']
def date_label(x,short=False): return names[x.month-1]+'/'+x.strftime('%y' if short else '%Y')
def fmt(x): return f'{x:.2f}'.replace('.',',')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,ax=plt.subplots(figsize=(12,7.2),dpi=170)
fig.patch.set_facecolor('#FAFBFC'); ax.set_facecolor('#FAFBFC')
fig.subplots_adjust(left=.08,right=.89,bottom=.29,top=.77)
fig.text(.08,.94,'A abertura por indexador melhora a estimativa de juros',fontsize=19,fontweight='bold',color='#15364B')
fig.text(.08,.89,'Juros nominais acumulados em 12 meses • % do PIB',fontsize=13,color='#526471')
fig.text(.08,.835,f'Teste condicional: {date_label(date.iloc[0])}–{date_label(date.iloc[-1])} | parâmetros estimados até {date_label(date.iloc[0]-pd.DateOffset(months=1))}',fontsize=10.5,color='#526471')
series=[('y_total','Observado','#15364B',3,'-'),
        ('components_exposure','Componentes + estoques','#008577',2.4,'-'),
        ('aggregate_change','Agregado em variações anuais','#C75B4B',1.9,'-'),
        ('lag12_total','Repetição do valor de 12 meses antes','#8B9098',1.8,(0,(4,3)))]
for key,label,color,lw,ls in series: ax.plot(date,data[key],color=color,lw=lw,ls=ls,label=label)
ax.set_xlim(date.iloc[0],date.iloc[-1]+pd.Timedelta(days=30))
lower=min(data[key].min() for key,_,_,_,_ in series)-.30
upper=max(data[key].max() for key,_,_,_,_ in series)+.35
ax.set_ylim(lower,upper)
ax.grid(axis='y',color='#D8E0E5',linewidth=.7)
for side in ['left','right','top']: ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color('#C4CFD7')
ax.tick_params(axis='both',length=0,pad=8,colors='#526471')
ticks=list(pd.date_range(date.iloc[0],date.iloc[-1],freq='6MS'))
if ticks[-1]!=date.iloc[-1]: ticks.append(date.iloc[-1])
ax.set_xticks(ticks);ax.set_xticklabels([date_label(v,True) for v in ticks])
yticks=ax.get_yticks();ax.set_yticks([v for v in yticks if lower<=v<=upper]);ax.set_yticklabels([f'{v:.1f}'.replace('.',',') for v in yticks if lower<=v<=upper])
offsets={'y_total':-7,'components_exposure':6,'aggregate_change':5,'lag12_total':-7}
for key,_,color,_,_ in series:
    value=data[key].iloc[-1]
    ax.annotate(fmt(value),(date.iloc[-1],value),xytext=(13,offsets[key]),textcoords='offset points',fontsize=12,fontweight='bold',color=color,va='center')
fig.legend(*ax.get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.075,.185),ncol=2,frameon=False,fontsize=10,handlelength=2.6,columnspacing=2)
new=scores.loc['components_exposure','rmse_pp'];baseline=scores.loc['lag12_baseline','rmse_pp']
fig.text(.08,.07,f'RMSE: componentes = {fmt(new)} pp | repetição anual = {fmt(baseline)} pp | redução de {100*(1-new/baseline):.1f}% no erro'.replace('22.6','22,6'),fontsize=10.5,color='#15364B')
fig.text(.08,.031,'Fonte: BCB; cálculos do projeto. Macro e exposições realizados. A avaliação não constitui previsão em tempo real.',fontsize=9,color='#697A85')
fig.savefig(ROOT/'results/juros_componentes_validacao.png',dpi=170,facecolor=fig.get_facecolor());plt.close(fig)
print(ROOT/'results/juros_componentes_validacao.png')
