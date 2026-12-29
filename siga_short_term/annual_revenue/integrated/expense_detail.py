"""RTN monthly expenditure including detailed flow/discretionary leaves and memo items."""
import sys,csv,re
from pathlib import Path
from datetime import datetime
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'audits/2026-12-29-2027-expenditure'))
from extract_expense import extract,norm
FLOW=['flow_staff','bolsa_familia','flow_health','flow_education','flow_other']
DISC=['disc_health','disc_education','disc_defense','disc_transport','disc_admin','disc_science','disc_security','disc_assistance','disc_other']
MEMO=['rgps_judicial','bpc_judicial','personnel_judicial','proex','election_funding']
OTHER=['abono','bpc','extraordinary','fundeb','fcdf','leg_jud','kandir','judicial_occ','ordinary_subsidies','ipi_is_compensation','other_mandatory']
LEAVES=['rgps','personnel']+OTHER+FLOW+DISC+['unallocated']
TOTALS=['other_mand_total','flow_total','discretionary','total']
def extract_detail(path):
    base={r['month']:r for r in extract(path)}
    w=load_workbook(path,read_only=True,data_only=True);rows=list(w['1.2'].values);w.close()
    h=next(r for r in rows if sum(isinstance(x,datetime) for x in r)>12)
    labels=[norm(r[0]) for r in rows]
    pats={'flow_staff':r'^4\.4\.1\.\d+ beneficios a servidores','flow_health':r'^4\.4\.1\.\d+ saude','flow_education':r'^4\.4\.1\.\d+ educacao','flow_other':r'^4\.4\.1\.\d+ demais',
      'disc_health':r'^4\.4\.2\.\d+ saude','disc_education':r'^4\.4\.2\.\d+ educacao','disc_defense':r'^4\.4\.2\.\d+ defesa','disc_transport':r'^4\.4\.2\.\d+ transporte','disc_admin':r'^4\.4\.2\.\d+ administracao','disc_science':r'^4\.4\.2\.\d+ ciencia e tecnologia','disc_security':r'^4\.4\.2\.\d+ seguranca publica','disc_assistance':r'^4\.4\.2\.\d+ assistencia social','disc_other':r'^4\.4\.2\.\d+ demais',
      'election_funding':r'^4\.3\.\d+ financiamento de campanha eleitoral','bpc_judicial':r'^4\.3\.\d+\.\d+ sentencas judiciais e precatorios de bpc','personnel_judicial':r'^4\.2\.1 sent\. judiciais','proex':r'^4\.3\.\d+\.\d+\.\d+ proex$'}
    mp={}
    for k,p in pats.items():
        a=[i for i,v in enumerate(labels) if re.search(p,v)]
        if len(a)!=1:raise ValueError(f'Detail mapping changed: {k}: {a}')
        mp[k]=a[0]
    for j,t in enumerate(h):
        if not isinstance(t,datetime) or t.strftime('%Y-%m') not in base:continue
        d=base[t.strftime('%Y-%m')]
        for k,i in mp.items():
            v=rows[i][j]
            if v is None or v=='-':v=0.
            if not isinstance(v,(int,float)):raise ValueError((k,t,v))
            d[k]=v/1000
        d['unallocated']=d['reconciliation']
        for subtotal,keys in [('flow_total',FLOW),('discretionary',DISC),('other_mand_total',OTHER)]:
            if all(d[k]!='' for k in keys) and abs(d[subtotal]-sum(d[k] for k in keys))>.05:
                raise ValueError((t,subtotal,'unmapped component'))
        yield dict(month=t.strftime('%Y-%m'),status='RTN_actual',**{k:d[k] for k in LEAVES+TOTALS+MEMO})
if __name__=='__main__':
    vals=list(extract_detail(sys.argv[1]))
    with open(sys.argv[2],'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(vals[0]));w.writeheader();w.writerows(vals)
