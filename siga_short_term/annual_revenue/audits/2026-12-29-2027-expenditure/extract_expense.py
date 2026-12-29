"""Extract official RTN 1.2 cash expenses using semantic labels; preserve unknown 2027 compensation."""
import re,unicodedata,sys,csv
from datetime import datetime
from openpyxl import load_workbook
def norm(s): return ' '.join(unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().split())
def extract(path):
    w=load_workbook(path,read_only=True,data_only=True); rows=list(w['1.2'].values);w.close()
    h=next(r for r in rows if sum(isinstance(x,datetime) for x in r)>12)
    labels=[norm(r[0]) for r in rows]
    pats={'total':r'^4\. despesa total','rgps':r'^4\.1 beneficios previdenciarios','rgps_jud_urban':r'^4\.1\.1\.1 sent\. judiciais','rgps_jud_rural':r'^4\.1\.2\.1 sent\. judiciais','personnel':r'^4\.2 pessoal e encargos','other_mand_total':r'^4\.3 outras despesas obrigatorias','abono':r'^4\.3\.\d+ abono e seguro','bpc':r'^4\.3\.\d+ beneficios de prestacao continuada','extraordinary':r'^4\.3\.\d+ creditos extraordinarios','fundeb':r'^4\.3\.\d+ fundeb','fcdf':r'^4\.3\.\d+ fundo constitucional df','leg_jud':r'^4\.3\.\d+ legislativo/judiciario','kandir':r'^4\.3\.\d+ lei kandir','judicial_occ':r'^4\.3\.\d+ sentencas judiciais e precatorios \(custeio','ordinary_subsidies':r'^4\.3\.\d+ subsidios, subvencoes','ipi_is_compensation':r'^4\.3\.\d+ (?:compensacao.*(?:ipi|imposto seletivo)|cipiis)','flow_total':r'^4\.4\.1 obrigatorias com controle','bolsa_familia':r'^4\.4\.1\.\d+ bolsa familia','discretionary':r'^4\.4\.2 despesas discricionarias'}
    mapping={}
    for k,p in pats.items():
        a=[i for i,v in enumerate(labels) if re.search(p,v)]
        if len(a)==0 and k=='ipi_is_compensation':continue
        if len(a)!=1:raise ValueError((k,a))
        mapping[k]=a[0]
    ans=[]
    for j,t in enumerate(h):
        if not isinstance(t,datetime) or t.year<2023:continue
        if not isinstance(rows[mapping['total']][j],(float,int)) or not rows[mapping['total']][j]:continue
        d={}
        for k,i in mapping.items():
            x=rows[i][j]
            if x is None or x=='-':x=0
            if not isinstance(x,(float,int)):raise ValueError((k,t,x))
            d[k]=x/1000
        d.setdefault('ipi_is_compensation',0 if t.year<2027 else '')
        if d['ipi_is_compensation']=='':
            d['other_mandatory']=''
        else:
            d['other_mandatory']=d['other_mand_total']-sum(d[k] for k in ('abono','bpc','extraordinary','fundeb','fcdf','leg_jud','kandir','judicial_occ','ordinary_subsidies','ipi_is_compensation'))
        d['other_flow']=d['flow_total']-d['bolsa_familia']
        d['rgps_judicial']=d.pop('rgps_jud_urban')+d.pop('rgps_jud_rural')
        d['reconciliation']=d['total']-sum(d[k] for k in ('rgps','personnel','other_mand_total','flow_total','discretionary'))
        if abs(d['reconciliation'])>.05:raise ValueError((t,'total reconciliation',d['reconciliation']))
        ans.append(dict(month=t.strftime('%Y-%m'),**{k:round(v,9) if v!='' else '' for k,v in d.items()}))
    return ans
if __name__=='__main__':
    rows=extract(sys.argv[1])
    with open(sys.argv[2],'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
