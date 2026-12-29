#!/usr/bin/env python3
# Annual fiscal impulse bridge, frozen vintage: 29 Dec 2026.
# Run: python fiscal_impulse_2027.py
# All fiscal flows are in R$ billion, gaps in percent, impulse in GDP percentage points.
# Positive impulse = expansion. No new multipliers.
# Sources:
# RPF Dec 2026, tables 18, 19, 23: https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56653_1777987/RPF-dez26.pdf
# IFI RAF 119, Dec 2026: https://www12.senado.leg.br/ifi/pdf/raf119_dez2026.pdf
# RARDP 5th bimester, 2026: https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56297_1778523/Relatorio_5__bimestre_2026_final.pdf
# PLOA calendar: https://legis.senado.gov.br/sdleg-getter/documento/download/f98c7c03-dc54-4ba9-a6e3-69d3c4fb0c00?disposition=inline
# Oil export tax extension: https://www.in.gov.br/en/web/dou/-/resolucao-gecex-n-1.012-de-23-de-dezembro-de-2026-752630450
# Historical formula, royalties, credit assumption and beta: latest Brasil_Impulso_Fiscal_12m(1).xlsx.
# Own headline forecasts and GDP/Brent assumptions: previous fiscal note, not altered.
# Own 2026 revenue proxy from previous note; 2027 revenue implied by congressional
# spending 2835.6 + 22.6 cash adjustment and unchanged primary balance.
# Own dividends and extraordinary outlays: IFI proxies, not independently modeled JPM forecasts.
# 2026 IFI Jan-Nov tax items held fixed except oil export tax + estimated December R$3bn.
# Own 2027 oil tax includes 6bn extension plus 3bn delayed receipts, assumed inside headline.
# Treasury 2027 oil tax retains RPF expiration assumption, using IFI residual proxy.
# RPF does not separately allocate carry-over extraordinaria; assume zero provision in this
# conditional bridge, not proof of absent cash outlays. Own uses IFI 21bn January cash.
# IFI dividend shortfall -19.6 in 2026; common normal-value proxy 32.2+19.6=51.8;
# apply same proxy to Treasury's 55.4bn. 2027: no identified extraordinary dividend.
# Unknown transactions (other deposits, capitalizations, new atypical flows) not separately allocated.
# Cash basis bridge assumed zero in both forecasts; preserve published primary roundings.
# Treasury 2027 output gap: same 2026 starting gap, same potential output, actual growth differential.
# Remove IPI compensation (34bn) symmetrically from 2027 revenue and expense for comparability.
# Calendar correction: 42.7bn*2/10, only ordinary precatorios, structural only.
# BNDES: exactly the latest workbook's forecast 226.06469bn in 2026 and 2027.
from math import exp, log, isclose
from pathlib import Path
import csv

hist=[70.86,100.93,82.49,80.52,69.14]
gap27=sum(.1+(-.6-.1)*i/6 for i in range(1,5))/4
base=dict(gap=.35,export=22.4,atyp=11.,install=6.5,relief=-3.4,cancel=13.6,claimcash=12.8,election=4.9615,aid=.2663,credit=226.06469,cal=0,divdev=-19.6,rounding=0.)
future=dict(gap=gap27,export=9.,atyp=0,install=0,relief=0,cancel=0,claimcash=0,election=0,aid=0,credit=226.06469,cal=8.54,divdev=0,rounding=0.)
own26=dict(base,gdp=13667.1,primary=-41.001,rev=2636.1,expense=2677.101,price=89,ref=sum(hist)/5,div=32.2,extra=55.2)
own27=dict(future,gdp=14533.4,primary=-72.667,rev=2785.533,expense=2858.2,price=63,ref=(sum(hist[1:])+89)/5,div=45.8,extra=21)
stn26=dict(base,gdp=13628,primary=-77,rev=2605,expense=2682,price=92.3,ref=sum(hist)/5,div=55.3986,divdev=55.3986-51.8,extra=76.4068)
stn27=dict(future,gdp=14650,primary=8,rev=2826,expense=2817,price=95.23,ref=(sum(hist[1:])+92.3)/5,div=33,extra=0,export=3,gap=gap27+100*log(1.018/1.006),rounding=-1)
for d in [own26,own27,stn26,stn27]:
 d['roy']=7.30147953569*d['price']/69.14
 d['reclass']=34 if d in [own27,stn27] else 0
 d['temp_tax']=sum(d[k] for k in ['export','atyp','install','relief'])
 d['temp_nontax']=d['cancel']+d['divdev']
 d['temp_rev']=d['temp_tax']+d['temp_nontax']
 d['temp_exp']=d['extra']+d['election']+d['aid']
 d['temp_net']=d['temp_rev']-d['temp_exp']
 d['financial']=d['div']+d['claimcash']
 d['cycle']=(d['rev']-d['reclass'])*(1-exp(-d['gap']/100))
 d['oil']=d['roy']*(exp(-d['gap']/100)-d['ref']/d['price'])
 d['bndes_eq']=.46*d['credit']
 d['struct']=d['primary']-d['cycle']-d['oil']-d['temp_net']-d['cal']
 d['cash_bridge']=0.0
 d['demand']=d['primary']+d['cash_bridge']-d['cycle']-d['oil']-d['financial']-d['bndes_eq']+0.46*0.009675012691627302*d['gdp']
def share(d,k):return 100*d[k]/d['gdp']
def delta(a,b,k):return share(b,k)-share(a,k)
for k in ['gdp','primary','rev','expense','reclass','price','ref','gap','roy','export','atyp','install','relief','cancel','divdev','temp_rev','extra','election','aid','temp_exp','temp_net','cal','div','claimcash','financial','credit','cycle','oil','bndes_eq','struct','demand']:
 print(f'{k:14s}',*[f'{d[k]:9.3f}' for d in [own26,own27,stn26,stn27]])
print('shares and impulse')
for a,b in [(own26,own27),(stn26,stn27)]:
 assert isclose(-delta(a,b,'struct'),-delta(a,b,'primary')+delta(a,b,'cycle')+delta(a,b,'oil')+delta(a,b,'temp_net')+delta(a,b,'cal'),abs_tol=1e-10)
 assert isclose(-delta(a,b,'demand'),-delta(a,b,'primary')-delta(a,b,'cash_bridge')+delta(a,b,'cycle')+delta(a,b,'oil')+delta(a,b,'financial')+delta(a,b,'bndes_eq'),abs_tol=1e-10)
 for d in (a,b): assert isclose(d['rev']-d['expense']+d['rounding'],d['primary'],abs_tol=1e-8)
for k,sgn in [('primary',-1),('cycle',1),('oil',1),('temp_tax',1),('temp_nontax',1),('temp_exp',-1),('temp_net',1),('cal',1),('div',1),('claimcash',1),('financial',1),('credit',1),('bndes_eq',1),('struct',-1),('demand',-1)]:
 print(f'{k:14s}',*[f'{share(d,k):+7.3f}' for d in [own26,own27,stn26,stn27]],*[f'{sgn*delta(a,b,k):+8.3f}' for a,b in [(own26,own27),(stn26,stn27)]])

# Produce machine-readable line-by-line comparison.
rows = [
 ('Headline impulse','primary',-1), ('Economic cycle','cycle',1), ('Oil cycle','oil',1),
 ('Temporary oil export tax','export',1), ('Atypical corporate tax','atyp',1),
 ('Special installments','install',1), ('Fuel tax relief','relief',1),
 ('Cancelled claims: structural','cancel',1), ('Dividend deviation','divdev',1),
 ('Extraordinary expenditure','extra',-1), ('Election expenditure','election',-1),
 ('State aid','aid',-1), ('Calendar normalization','cal',1),
 ('Structural impulse','struct',-1), ('Cash-basis bridge','cash_bridge',-1),
 ('All dividends','div',1), ('Cancelled claims: actual cash','claimcash',1),
 ('BNDES weighted contribution','bndes_eq',1), ('Demand impulse','demand',-1),
]
path=Path(__file__).with_name('fiscal_impulse_2027.csv')
with path.open('w',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['component','own_2026_brl_bn','own_2027_brl_bn','treasury_2026_brl_bn','treasury_2027_brl_bn','own_2027_impulse_pp','treasury_2027_impulse_pp'])
 for name,k,sgn in rows:
  writer.writerow([name,*[round(d[k],6) for d in (own26,own27,stn26,stn27)],round(sgn*delta(own26,own27,k),6),round(sgn*delta(stn26,stn27,k),6)])
