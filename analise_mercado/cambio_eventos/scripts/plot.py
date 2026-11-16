import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
p=Path(__file__).resolve().parents[1]
d=pd.read_csv(p/'data/raw/fred_fx.csv',parse_dates=[0]).set_index('observation_date').apply(pd.to_numeric,errors='coerce').dropna()
events=[('2023-01-12','Receitas e despesas | jan/2023'),('2024-11-27','Gastos + proposta de IR | nov/2024'),('2025-05-22','IOF | mai/2025')]
if d.index.max()>pd.Timestamp('2026-11-11'):
 events.append(('2026-11-11','PLP 299 | nov/2026'))
fig,axs=plt.subplots(1,len(events),figsize=(4.7*len(events),6.5),sharey=True)
rows=[]
for ax,(date,title) in zip(axs,events):
 ix=d.index.searchsorted(pd.Timestamp(date));base=ix-1
 z=d.iloc[ix-5:ix+21]; x=np.arange(-5,len(z)-5)
 r=-100*np.log(z/d.iloc[base]);peer=r[['DEXMXUS','DEXSFUS']].mean(axis=1)
 ax.plot(x,r.DEXBZUS,label='Real',color='#143F6B',lw=2.6)
 ax.plot(x,peer,label='Média México/África do Sul',color='#CB8A2C',lw=2.2)
 ax.axhline(0,color='#888',lw=.7);ax.axvline(0,color='#999',ls=':',lw=1)
 ax.set_title(title,fontsize=11,loc='left',fontweight='bold');ax.set_xlabel('Observações em relação à data do anúncio')
 ax.set_xticks([-5,0,5,10,15,20]);ax.grid(axis='y',alpha=.18);ax.spines[['top','right']].set_visible(False)
 for k in [1,5,20]:
  if 5+k >= len(r): continue
  row=r.iloc[5+k]; b=peer.iloc[5+k]
  rows.append({'event':date,'horizon':k,'date':str(r.index[5+k].date()),'brl':row.DEXBZUS,'peers':b,'relative':row.DEXBZUS-b})
axs[0].set_ylabel('Variação logarítmica acumulada (%)\nPositivo = apreciação frente ao dólar')
axs[0].legend(frameon=False,fontsize=9,loc='lower left')
fig.suptitle('O câmbio ao redor de anúncios fiscais',x=.065,ha='left',fontsize=19,fontweight='bold',y=.98)
fig.text(.065,.885,'Piloto descritivo | Base: observação anterior ao anúncio = 0 | Mesma escala nos painéis',fontsize=11,color='#555')
fig.subplots_adjust(left=.065,right=.98,bottom=.34,top=.79,wspace=.14)
fig.text(.065,.035,'Fonte: Federal Reserve H.10 / FRED (DEXBZUS, DEXMXUS, DEXSFUS); cálculos próprios. Cotações ao meio-dia de Nova York.\nPares: média simples das variações de MXN e ZAR; não representa um índice amplo de emergentes. Datas sem as três cotações excluídas.\nA linha vertical marca a data do anúncio, não necessariamente a primeira cotação posterior. Notícias antecipadas e outros eventos\nafetam as janelas. O gráfico não identifica o efeito causal dos pacotes. Janelas recentes podem estar incompletas; cobertura registrada em update_status.json.',fontsize=9,color='#555',linespacing=1.5)
fig.savefig(p/'figures/cambio_pacotes_piloto.png',dpi=180,facecolor='white')
pd.DataFrame(rows).to_csv(p/'data/processed/results.csv',index=False)
print(pd.DataFrame(rows).round(2).to_string(index=False))
