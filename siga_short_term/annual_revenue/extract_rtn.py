"""Normalize RTN table 1.2 into cash revenue leaves (nominal BRL bn).
Usage: python extract_rtn.py workbook.xlsx output.csv
Fail on missing required labels instead of assuming row positions; optional new
taxes are zero only when the reported total reconciles to known leaves.
"""
import csv, re, sys, unicodedata
from datetime import datetime
from openpyxl import load_workbook

ADMIN=['import','ipi','irpf','irpj','irrf_labor','irrf_capital','irrf_external','irrf_other','iof','cofins','pis','csll','cide','other_rfb','cbs','selective','incentives']
NON=['concessions','dividends','pss','natural_resources','own_revenue','salary_education','fgts','other_nonrfb']
TRANS=['fpe_fpm_ipi','regional_funds','salary_education_transfer','natural_resources_transfer','cide_transfer','other_transfer']
LEAVES=ADMIN+['rgps']+NON+TRANS
TOTALS=['admin','nonadmin','gross','transfers','net','net_reconciliation']
FIELDS=LEAVES+TOTALS

def norm(s):
    return ' '.join(unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().split())
def read_rtn(path):
    w=load_workbook(path,read_only=True,data_only=True); s=w['1.2']; rows=list(s.values); w.close()
    header=next(r for r in rows if sum(isinstance(x,datetime) for x in r)>12)
    labels=[norm(r[0]) for r in rows]
    patterns={
      'gross':r'^1\. receita total','admin':r'^1\.1\s*-\s*receita administrada',
      'import':r'^1\.1\.\d+\s+imposto sobre a importacao','ipi':r'^1\.1\.\d+\s+ipi$',
      'irpf':r'i\.r\.\s*-\s*pessoa fisica$','irpj':r'i\.r\.\s*-\s*pessoa juridica$',
      'irrf_labor':r'irrf\s*-\s*rendimentos do trabalho$','irrf_capital':r'irrf\s*-\s*rendimentos do capital$',
      'irrf_external':r'irrf\s*-\s*rendimentos de residentes no exterior$','irrf_other':r'irrf\s*-\s*outros rendimentos$',
      'iof':r'^1\.1\.\d+\s+iof$','cofins':r'^1\.1\.\d+\s+cofins$','pis':r'^1\.1\.\d+\s+pis/pasep$',
      'csll':r'^1\.1\.\d+\s+csll$','cide':r'^1\.1\.\d+\s+cide\s*-\s*combustiveis$',
      'other_rfb':r'^1\.1\.\d+\s+outras receitas administradas','cbs':r'^1\.1\.\d+\s+(?:cbs|contribuicao sobre bens e servicos)(?:\s|$)',
      'selective':r'^1\.1\.\d+\s+(?:imposto seletivo|is)(?:\s|$)',
      'incentives':r'^1\.2\s*-\s*incentivos fiscais','rgps':r'^1\.3\s*-\s*arrecadacao liquida',
      'nonadmin':r'^1\.4\s*-\s*receitas nao administradas','concessions':r'^1\.4\.\d+\s+concessoes',
      'dividends':r'^1\.4\.\d+\s+dividendos e participacoes','pss':r'^1\.4\.\d+\s+contr\. plano de seguridade',
      'natural_resources':r'^1\.4\.\d+\s+receitas de exploracao','own_revenue':r'^1\.4\.\d+\s+receitas proprias',
      'salary_education':r'^1\.4\.\d+\s+contribuicao do salario','fgts':r'^1\.4\.\d+\s+complemento para o fgts',
      'other_nonrfb':r'^1\.4\.\d+\s+demais receitas nao administradas',
      'transfers':r'^2\. transf\. por reparticao','fpe_fpm_ipi':r'^2\.\d+\s+fpm\s*/\s*fpe',
      'regional_funds':r'^2\.\d+\s+fundos constitucionais','salary_education_transfer':r'^2\.\d+\s+transferencia de contribuicao do salario',
      'natural_resources_transfer':r'^2\.\d+\s+transferencias de exploracao','cide_transfer':r'^2\.\d+\s+transferencia da cide',
      'other_transfer':r'^2\.\d+\s+demais transferencias','net':r'^3\. receita liquida'}
    map_={}
    for key,pattern in patterns.items():
        hits=[i for i,v in enumerate(labels) if re.search(pattern,v)]
        if not hits and key in ['cbs','selective']: continue
        if len(hits)!=1: raise ValueError(f'RTN row missing or ambiguous: {key}: {hits}')
        map_[key]=hits[0]
    out=[]
    for col,t in enumerate(header):
      if not isinstance(t,datetime) or t.year<2020: continue
      def value(k):
        if k not in map_: return 0.
        x=rows[map_[k]][col]
        if isinstance(x,(int,float)): return x/1000
        if x is None or x=='-': return 0.
        raise ValueError(f'Unexpected numeric entry {k}, {t}: {x}')
      d={k:value(k) for k in map_}; d.update({k:0. for k in ['cbs','selective'] if k not in d})
      # skip future blank columns
      if not d['gross']: continue
      # From February 2027 the forecast explicitly separates the new taxes.
      # If RTN still embeds them in other receipts, never score fabricated zeros.
      if t >= datetime(2027,2,1) and any(k not in map_ for k in ('cbs','selective')):
        raise ValueError('2027 RTN does not separately identify CBS/IS: revise mapping before scoring individual taxes.')
      # incentives are separate, admin subtotal excludes them in RTN
      for name,gap in [('admin',d['admin']-sum(d[k] for k in ADMIN if k!='incentives')),
                       ('nonadmin',d['nonadmin']-sum(d[k] for k in NON)),
                       ('gross',d['gross']-d['admin']-d['rgps']-d['nonadmin']-d['incentives']),
                       ('transfers',d['transfers']-sum(d[k] for k in TRANS))]:
        if abs(gap)>.02: raise ValueError(f'Unmapped {name} {t:%Y-%m}: {gap:.4f} BRL bn; update mapping, do not silently classify.')
      d['net_reconciliation']=d['net']-d['gross']+d['transfers']
      out.append(dict(month=t.strftime('%Y-%m'),status='RTN_actual',**{k:round(d[k],9) for k in FIELDS}))
    return out
def write(path, rows):
    with open(path,'w',newline='',encoding='utf-8') as f:
      w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
if __name__=='__main__': write(sys.argv[2],read_rtn(sys.argv[1]))
