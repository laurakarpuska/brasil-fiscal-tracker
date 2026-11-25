"""Rebuild observed orange series and reconcile STN budget payments. Python 3.10+, stdlib only.
Inputs: RMD annex ZIP (September 2026 layout), ND CSV, BCB SGS 4382/5793 CSV.
All monetary values in BRL billion. Positive primary = deficit.
"""
import argparse, csv, io, re, zipfile, hashlib, json
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
MONTHS='Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez'.split()
MONTH_NAMES='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()

def num(s):
    return float(s.strip().replace('.','').replace(',','.')) if s and s.strip() else 0.0

def workbook(path):
    with zipfile.ZipFile(path) as outer:
        names=[n for n in outer.namelist() if n.endswith('.xlsx')]
        if len(names)!=1: raise ValueError('Expected exactly one xlsx in RMD ZIP')
        return zipfile.ZipFile(io.BytesIO(outer.read(names[0])))

def read_sheet(z,name,header,rows):
    strings=ET.fromstring(z.read('xl/sharedStrings.xml'))
    ss=[''.join(t.text or '' for t in si.findall('.//s:t',NS)) for si in strings]
    book=ET.fromstring(z.read('xl/workbook.xml'))
    sheet=next(s for s in book.findall('.//s:sheet',NS) if s.get('name')==name)
    rels=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    target=next(r.get('Target') for r in rels if r.get('Id')==sheet.get(REL))
    target=target.lstrip('/') if target.startswith('/') else 'xl/'+target
    cells={}
    wanted={header,*rows}
    for row in ET.fromstring(z.read(target)).findall('.//s:sheetData/s:row',NS):
        rn=int(row.get('r'))
        if rn not in wanted: continue
        for c in row.findall('s:c',NS):
            v=c.find('s:v',NS)
            if v is None or v.text is None: continue
            col=re.match('[A-Z]+',c.get('r')).group()
            cells[rn,col]=ss[int(v.text)] if c.get('t')=='s' else v.text
    dates={}
    for (r,c),v in cells.items():
        if r!=header: continue
        m=re.fullmatch(r'([A-Za-z]{2,3})/(\d\d)',v.strip())
        if m and (m[1] in MONTHS or m[1]=='Se'):
            mo=MONTHS.index('Set' if m[1]=='Se' else m[1])+1
            date=f'{2000+int(m[2]):04d}-{mo:02d}'
            if date in dates: raise ValueError('Duplicate month '+date)
            dates[date]=c
    return {d:{r:float(cells.get((r,c),0))/1000 for r in rows} for d,c in dates.items()}

def budget(path):
    out=defaultdict(lambda:defaultdict(float)); seen=set()
    with path.open(encoding='latin1',newline='') as f:
        for r in csv.DictReader(f,delimiter=';'):
            if r['Carteira'].strip().upper()!='MERCADO': continue
            y=int(r['Exercício']); t=r['Tipo de Dívida']; mo=r['Modalidade da Dívida']
            group={('Interna','Mobiliária'):'domestic_bonds',('Interna','Contratual'):'domestic_contracts',('Externa','Mobiliária'):'external_bonds',('Externa','Contratual'):'external_contracts'}.get((t,mo))
            if group is None: raise ValueError(f'Unknown market scope: {t}/{mo}')
            for j,k in enumerate(MONTH_NAMES,1):
                if r[k] and r[k].strip():
                    date=f'{y:04d}-{j:02d}'; seen.add(date)
                    out[date][group]+=num(r[k])/1e9
    return {d:{k:out[d][k] for k in ['domestic_bonds','domestic_contracts','external_bonds','external_contracts']} for d in sorted(seen)}

def sgs(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return {r['data'][6:10]+'-'+r['data'][3:5]:num(r['valor']) for r in csv.DictReader(f,delimiter=';')}

def write(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,default=Path(__file__).resolve().parent/'inputs');p.add_argument('--out',type=Path,default=Path(__file__).resolve().parent/'outputs');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    files={k:a.inputs/v for k,v in {'rmd':'Anexo RMD_Setembro_26.zip','nd':'execucao-orcamentaria-e-financeira-da-dpf-por-nd--2009-2026.csv','gdp':'bcdata.sgs.4382.csv','primary':'bcdata.sgs.5793.csv'}.items()}
    with workbook(files['rmd']) as z:
        f=read_sheet(z,'2.9',7,[32,33,34,35,36,37]); op=read_sheet(z,'1.1',5,[21,23,24,25,26,27,28,29,30,33,34,35]); typ=read_sheet(z,'1.3',5,[42,43,45])
    b=budget(files['nd']); g=sgs(files['gdp']); pd=sgs(files['primary']); result=[]; rec=[]
    for date in sorted(f):
        x=f[date]; old=-x[32]; swaps=-x[34]; cancels=-x[35]; domestic=-x[33]; ext=-x[36]-x[37]; adj=domestic+ext
        if abs(old-adj-swaps-cancels)>0.01: raise ValueError('Unexplained RMD component difference: '+date)
        row={'month':date,'rmd_gross_bn':old,'swaps_bn':swaps,'domestic_cancellations_bn':cancels,'rmd_domestic_current_bn':domestic,'rmd_external_current_bn':-x[36],'rmd_external_early_bn':-x[37],'adjusted_service_bn':adj,'domestic_purchases_bn':op[date][25],'domestic_dividend_operations_bn':op[date][28],'ntnb_redemptions_bn':typ[date][42],'ntnc_redemptions_bn':typ[date][43],'ntnf_redemptions_bn':typ[date][45]}
        result.append(row)
        if date in b:
            v=b[date]; rb=op[date][34]; rc=op[date][35]
            rec.append({'month':date,'rmd_adjusted_bn':adj,'budget_domestic_bonds_bn':v['domestic_bonds'],'rmd_domestic_bn':domestic,'domestic_bond_gap_bn':v['domestic_bonds']-domestic,'budget_domestic_contracts_bn':v['domestic_contracts'],'budget_external_bonds_bn':v['external_bonds'],'rmd_external_bonds_bn':rb,'external_bond_gap_bn':v['external_bonds']-rb,'budget_external_contracts_bn':v['external_contracts'],'rmd_external_contracts_bn':rc,'external_contract_gap_bn':v['external_contracts']-rc,'budget_total_bn':sum(v.values()),'total_gap_bn':sum(v.values())-adj})
    for i,r in enumerate(result):
        d=r['month']; r['gdp_bn']=g.get(d,0)/1000 or '';r['primary_12m_pct']=pd.get(d,'');r['old_orange_pct']='';r['adjusted_orange_pct']=''
        if i>=11 and d in g and d in pd:
            r['old_orange_pct']=100*sum(x['rmd_gross_bn'] for x in result[i-11:i+1])/(g[d]/1000)+pd[d]
            r['adjusted_orange_pct']=100*sum(x['adjusted_service_bn'] for x in result[i-11:i+1])/(g[d]/1000)+pd[d]
    write(a.out/'orange_monthly.csv',result);write(a.out/'budget_reconciliation_monthly.csv',rec)
    annual=[]
    for y in sorted({r['month'][:4] for r in rec}):
        rs=[r for r in rec if r['month'].startswith(y)]; keys=[k for k in rs[0] if k!='month'];annual.append({'year':y,'months':len(rs),**{k:sum(r[k] for r in rs) for k in keys},'max_abs_domestic_bond_gap_bn':max(abs(r['domestic_bond_gap_bn']) for r in rs)})
    write(a.out/'budget_reconciliation_annual.csv',annual)
    (a.out/'input_sha256.json').write_text(json.dumps({v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files.values()},indent=2)+'\n')
    print(f'{len(result)} RMD months; {len(rec)} budget overlap months')
    for r in annual[-2:]:print(r)
    for r in result:
        if r['month'] in ['2012-12','2021-12','2024-12','2025-12','2026-09']:print(r['month'],r['old_orange_pct'],r['adjusted_orange_pct'])
if __name__=='__main__': main()
