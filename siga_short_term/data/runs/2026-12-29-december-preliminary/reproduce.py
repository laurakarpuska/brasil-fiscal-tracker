from pathlib import Path
import pandas as pd, numpy as np
pd.set_option('display.max_rows',100)
pd.set_option('display.width',180)
def rev(y):
 d=pd.read_csv(f'{y}_Receitas.zip',sep=';',encoding='latin1',dtype=str,keep_default_na=False,usecols=['CATEGORIA ECONÔMICA','ORIGEM RECEITA','ESPÉCIE RECEITA','DETALHAMENTO','VALOR REALIZADO','DATA LANÇAMENTO','NOME ÓRGÃO','ANO EXERCÍCIO'])
 d['v']=pd.to_numeric(d['VALOR REALIZADO'].str.replace('.','',regex=False).str.replace(',','.',regex=False),errors='coerce')/1e9
 d['date']=pd.to_datetime(d['DATA LANÇAMENTO'],dayfirst=True,errors='coerce')
 print(y, len(d),d.date.min(),d.date.max(),d.v.isna().sum(),d.date.isna().sum())
 d=d[d.date.dt.year==y]
 d['m']=d.date.dt.month;d['day']=d.date.dt.day
 return d
def exp(y):
 cols=['Código Órgão Superior','Nome Órgão Superior','Código Unidade Orçamentária','Código Ação','Nome Ação','Código Plano Orçamentário','Plano Orçamentário','Código Grupo de Despesa','Nome Grupo de Despesa','Código Modalidade da Despesa','Valor Pago (R$)','Valor Restos a Pagar Pagos (R$)','Código Elemento de Despesa','Nome Elemento de Despesa','Código Função']
 d=pd.read_csv(f'{y}_Despesas.zip',sep=';',encoding='latin1',dtype=str,keep_default_na=False,usecols=cols)
 for c in ['Valor Pago (R$)','Valor Restos a Pagar Pagos (R$)']:
  d[c]=pd.to_numeric(d[c].str.replace('.','',regex=False).str.replace(',','.',regex=False),errors='coerce')/1e9
 d['v']=d['Valor Pago (R$)']+d['Valor Restos a Pagar Pagos (R$)']
 print(y,len(d),d.v.isna().sum())
 return d

import openpyxl
from datetime import datetime
r=list(openpyxl.load_workbook('rtn_oct.xlsx',read_only=True,data_only=True)['1.2'].values)
idx={x.strftime('%Y-%m'):i for i,x in enumerate(r[4]) if isinstance(x,datetime)}
def rt(n,m):return r[n-1][idx[m]]/1000
def group(d):
 x=d.DETALHAMENTO
 o=d['ORIGEM RECEITA']; e=d['ESPÉCIE RECEITA']
 arr=[('IRPJ',x.str.startswith('IRPJ')),('IRPF',x.str.startswith('IRPF')),('IRRF labor',x.str.startswith('IRRF-TRABALHO')),('IRRF capital',x.str.startswith('IRRF-CAPITAL')),('IRRF external',x.str.startswith('IRRF-REMESSA')),('IRRF other',x.str.startswith('IRRF-OUTROS')),('CSLL',x.str.startswith('CSLL')),('Cofins',x.str.startswith('COFINS')),('PIS',x.str.startswith(('CONTRIB.PIS/PASEP','PIS/PASEP','PIS-PASEP'))),('IPI',x.str.startswith('IPI-')),('IOF',x.str.startswith('IOF-')),('Import',x.str.startswith('IMPOSTO SOBRE A IMPORTACAO')),('Export',x.str.startswith('IMPOSTO SOBRE A EXPORTACAO')),('CIDE fuel',x.str.startswith('CIDE-COMBUSTIVEIS')),('RGPS',x.str.startswith(('CONTR.PREV.EMPREGADOR','CONT.PREVID.EMPREGADOR','CONTRIB.PREVIDENCIARIA DO SEGURADO','CONTRIB.PREVID.','CONTRIBUICAO PREVIDENCIARIA'))),('Dividends',x.str.contains('DIVIDENDOS|JUROS SOBRE O CAPITAL PROPRIO',regex=True)),('Natural resources',(e=='Exploração de recursos naturais')|x.str.startswith('COM.PETRO')),('Salary education',x.str.startswith('CONTRIB.SOCIAL DO SALARIO-EDUCACAO')),('PSS',x.str.contains('CONTRIBUICAO DO SERVIDOR CIVIL|CONTRIB.DO SERVIDOR CIVIL',regex=True))]
 d=d[d['CATEGORIA ECONÔMICA']=='Receitas Correntes'].copy()
 d['g']='unclassified'
 for name,mask in arr:d.loc[mask.loc[d.index],'g']=name
 return d
d25=group(rev(2025));d26=group(rev(2026))
mapping={'IRPJ':17,'IRPF':16,'IRRF labor':19,'IRRF capital':20,'IRRF external':21,'IRRF other':22,'CSLL':26,'Cofins':24,'PIS':25,'IPI':9,'IOF':23,'Import':8,'CIDE fuel':28,'RGPS':31,'Dividends':36,'Natural resources':47,'Salary education':49,'PSS':46}
rows=[]
for g in mapping.keys()|{'Export'}:
 a,b=d25[d25.g==g],d26[d26.g==g]
 m=mapping.get(g)
 df=lambda d,i,day=31:d[(d.m==i)&(d.day<=day)].v.sum()
 a23=df(a,12,23); af=df(a,12);b23=df(b,12,23)
 rt25=rt(m,'2025-12') if m else 0
 forecast=rt25+b23-a23
 ytd_old=a[a.m<=10].v.sum();ytd_new=b[b.m<=10].v.sum()
 rtold=sum(rt(m,f'2025-{i:02}') for i in range(1,11)) if m else 0
 rtnew=sum(rt(m,f'2026-{i:02}') for i in range(1,11)) if m else 0
 ratio=rtnew/rtold if rtold else 0
 rows.append([g,af,a23,b23,rt25,forecast,rt25*ratio,af-rt25,ytd_old-rtold,ytd_new-rtnew])
f=pd.DataFrame(rows,columns=['rubric','CGU Dec25','CGU 25 to23','CGU 26 to23','RTN Dec25','RTN anchor+delta','seasonal YTD','bridge Dec25','bridge JanOct25','bridge JanOct26']).sort_values('rubric')
print(f.round(2).to_string(index=False));f.to_csv('revenue_bridge.csv',index=False)


# Same-cutoff December 2025 backtest; selected individually matched receipts, not a full model backtest.
if Path('2024_Receitas.zip').exists():
    d24=group(rev(2024))
    previous_errors={}
    for key,m in mapping.items():
        if key=='Dividends': continue
        prev=d24[(d24.g==key)&(d24.m==12)&(d24.day<=23)].v.sum()
        curr=d25[(d25.g==key)&(d25.m==12)&(d25.day<=23)].v.sum()
        previous_errors[key]=float(rt(m,'2024-12')+curr-prev-rt(m,'2025-12'))
    print('Backtest: matched revenue error',sum(previous_errors.values()),previous_errors)

import pandas as pd, statistics as st, openpyxl
from datetime import datetime
r=list(openpyxl.load_workbook('rtn_oct.xlsx',read_only=True,data_only=True)['1.2'].values)
idx={x.strftime('%Y-%m'):i for i,x in enumerate(r[4]) if isinstance(x,datetime)}
def v(n,m):return (r[n-1][idx[m]] or 0)/1000
def ytd(n,y):return sum(v(n,f'{y}-{i:02}') for i in range(1,11))
def d25(n):return v(n,'2025-12')
def yproj(n):return d25(n)*ytd(n,2026)/ytd(n,2025)
def recent(n):return d25(n)*st.median(v(n,f'2026-{i:02}')/v(n,f'2025-{i:02}') for i in range(8,11) if v(n,f'2025-{i:02}')>0)
def blend(n):return (yproj(n)+recent(n))/2
a=pd.read_csv('revenue_bridge.csv').set_index('rubric')
f=a['RTN anchor+delta']
# No forecast of recurring dividend, use realized cash only.
div=a.loc['Dividends','CGU 26 to23']
taxnames=['IRPJ','IRPF','IRRF labor','IRRF capital','IRRF external','IRRF other','CSLL','Cofins','PIS','IPI','IOF','Import','Export','CIDE fuel']
ordinary_other=d25(29)*(ytd(29,2026)-15.81)/ytd(29,2025)
rev={
 'IRPJ+CSLL':f.IRPJ+f.CSLL,
 'IRPF+IRRF':sum(f[k] for k in ['IRPF','IRRF labor','IRRF capital','IRRF external','IRRF other']),
 'PIS/Cofins':f.PIS+f.Cofins,'IPI':f.IPI,'IOF':f.IOF,'Import duty':f.Import,'Export duty':f.Export,'Other RFB taxes (incl. CIDE)':ordinary_other+f['CIDE fuel'],
 'RGPS':f.RGPS,'Dividends+JCP':div,'Natural resources':f['Natural resources'],'Salary education + PSS':f['Salary education']+f.PSS,'Other non-RFB (incl concessions)':sum(blend(n) for n in [35,48,51])}
gross=sum(rev.values())
sharing=blend(53)
# Expenses
e=exp(202612)
def acts(codes):return e[e['Código Ação'].isin(codes)].v.sum()
fuel=e[e['Nome Ação'].str.contains('SUBVENCAO ECONOMICA',regex=False)&e['Nome Ação'].str.contains('DIESEL|COMBUSTIVEIS|ETANOL|GASOLINA|GAS LIQUEFEITO',regex=True)].groupby(['Código Ação','Nome Ação']).v.sum()
print('CGU fuel partial\n',fuel.to_string(),'TOTAL',fuel.sum())
print('CGU benefit actions:',{k:round(acts(c),2) for k,c in {'RGPS':['00SJ'],'BPC':['00IN','00H5'],'Bolsa':['8442'],'Abono+seguro':['00H4','00H3'],'FPE+FPM':['0044','0045']}.items()})
g={}
g['RGPS benefits']=blend(64)
g['Personnel']=blend(69)
g['Unemployment & bonus']=blend(72)
g['BPC']=blend(79)
g['Fundeb complement']=blend(85)
g['Judicial OCC']=blend(89)
g['Ordinary subsidies']=blend(90)
other=[73,74,75] # don't use this, they are subcomponents of unemployment.
selected=[72,79,82,85,89,90]
otherold=d25(71)-sum(d25(n) for n in selected)
othery25=ytd(71,2025)-sum(ytd(n,2025) for n in selected)
othery26=ytd(71,2026)-sum(ytd(n,2026) for n in selected)
g['Other mandatory']=otherold*othery26/othery25
g['Bolsa Familia']=max(blend(141),acts(['8442']))
g['Health flow']=blend(142)
g['Other mandatory flow']=sum(blend(n) for n in [140,143,144])
g['Discretionary']=blend(145)
g['Fuel subsidies']= (31.4+37.7)/2
g['Other extraordinary']=d25(82)
ex=sum(g.values())
print('Revenue nowcast')
for k,x in rev.items():print(f'{k:36} {x:6.2f}')
print('gross',gross,'sharing',sharing,'net',gross-sharing)
print('Expense nowcast')
for k,x in g.items():print(f'{k:36} {x:6.2f}')
print('spend',ex,'balance',gross-sharing-ex,'annual',gross-sharing-ex-47.04)
print('house Dec net rev',2636.1-ytd(62,2026)-193.3,'spend',2677.101-ytd(63,2026)-202.4)
print('Alternate fuel only scenarios')
for z in [31.4,37.7]:
 b=gross-sharing-(ex-g['Fuel subsidies']+z)
 print(z,b,b-47.04)
print('discretionary alternative',recent(145),yproj(145))
print('revenue benchmark all tax coarse season',sum(a.loc[k,'seasonal YTD'] for k in taxnames if k!='Export')+f.Export+ordinary_other)
print('nowcast raw gross D25 actual',d25(6),'net',d25(62),'expense',d25(63))
