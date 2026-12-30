"""Prepare a readable historical RTN-wide presentation; no mutation of source data.
Usage: prepare_wide.py RTN.xlsx gdp_allocation.csv bcb_gdp_12m.csv
       calibrated_monthly_plan.csv frozen_monthly_plan.csv output.json
All amounts in R$ million, with source reconciliation and GDP basis explicit.
"""
import argparse,csv,json,re
from datetime import datetime
from pathlib import Path
import openpyxl

HOUSE=Path(__file__).resolve().parents[4]/'fiscal_impulse/refresh/house_reconciliation/2026-12-29'

def csvrows(p):
    with open(p,encoding='utf-8') as f:return list(csv.DictReader(f))

# Output column keys are namespaced by economic block; fiscal inputs and memo
# items retain official RTN classifications, including now-defunct CPMF.
COL=[]
def add(k,label,group,code=None,model=None,parts=None,kind='flow'):
    COL.append(dict(key=k,label=label,group=group,code=code,model=model,parts=parts,kind=kind))
def base(k,label,code,model,group='Headline'):add(k,label,group,code,model)
add('primary','Primary balance','Headline','5',('balance','primary'),['net','-expense'])
add('gdp','Nominal GDP\n12m','Headline',kind='gdp')
add('net','Net revenue','Headline','3',('revenue','net'),['gross','-transfers','net_rec'])
add('expense','Primary expenditure','Headline','4',('expenditure','total'),['pension','personnel','other_mand','flow','disc','program_legacy','expense_rec'])
add('gross','Gross revenue','Revenue totals','1',('revenue','gross'),['admin','rgps_rev','nonadmin','incentives','gross_rec'])
add('admin','RFB-administered revenue','Revenue totals','1.1',('revenue','admin'),['import','ipi','irpf','irpj','irrf_labor','irrf_capital','irrf_external','irrf_other','iof','cofins','pis','csll','cpmf','cide','other_rfb','cbs','selective','admin_rec'])
base('rgps_rev','RGPS contributions','1.3',('revenue','rgps'),'Revenue totals')
add('nonadmin','Non-administered revenue','Revenue totals','1.4',('revenue','nonadmin'),['concessions','dividends','pss','natural_resources','own_revenue','salary_education','fgts','other_nonrfb','nonadmin_rec'])
add('transfers','Revenue sharing','Revenue totals','2',('revenue','transfers'),['fpe_fpm_ipi','regional_funds','salary_education_transfer','natural_resources_transfer','cide_transfer','other_transfer','transfer_rec'])
base('pension','RGPS benefits','4.1',('expenditure','rgps'),'Expenditure totals')
base('personnel','Personnel and payroll','4.2',('expenditure','personnel'),'Expenditure totals')
add('other_mand','Other mandatory','Expenditure totals','4.3',('expenditure','other_mand_total'),['abono','bpc','extraordinary','fundeb','fcdf','leg_jud','kandir','judicial_occ','ordinary_subsidies','ipi_is_compensation','other_mandatory'])
add('flow','Mandatory flow-controlled','Expenditure totals','4.4.1',('expenditure','flow_total'),['flow_staff','bolsa_familia','flow_health','flow_education','flow_other','flow_rec'])
add('disc','Discretionary','Expenditure totals','4.4.2',('expenditure','discretionary'),['disc_health','disc_education','disc_defense','disc_transport','disc_admin','disc_science','disc_security','disc_assistance','disc_other','disc_rec'])
for k,l,c in [
 ('import','Import duty','1.1.01'),('ipi','IPI','1.1.02'),('irpf','IRPF','1.1.03.1'),('irpj','IRPJ','1.1.03.2'),
 ('irrf_labor','IRRF labor','1.1.03.3.1'),('irrf_capital','IRRF capital','1.1.03.3.2'),
 ('irrf_external','IRRF nonresidents','1.1.03.3.3'),('irrf_other','IRRF other','1.1.03.3.4'),
 ('iof','IOF','1.1.04'),('cofins','COFINS','1.1.05'),('pis','PIS/Pasep','1.1.06'),('csll','CSLL','1.1.07'),
 ('cpmf','CPMF (legacy)','1.1.08'),('cide','CIDE fuel','1.1.09'),('other_rfb','Other RFB taxes','1.1.10'),
 ('cbs','CBS',None),('selective','Selective tax',None),('incentives','Tax incentives','1.2')]:
    add(k,l,'Administered taxes',c,('revenue',k) if k!='cpmf' else None)
for k,l,c in [('concessions','Concessions','1.4.1'),('dividends','Dividends','1.4.2'),('pss','Civil-service pension contrib.','1.4.3'),('natural_resources','Natural resources','1.4.4'),('own_revenue','Own revenues','1.4.5'),('salary_education','Salário-educação','1.4.6'),('fgts','FGTS supplement','1.4.7'),('other_nonrfb','Other non-RFB receipts','1.4.8')]:
    add(k,l,'Non-administered receipts',c,('revenue',k))
for k,l,c in [('fpe_fpm_ipi','FPE/FPM/IPI-EE','2.1'),('regional_funds','Constitutional funds','2.2'),('salary_education_transfer','Salário-educação transfer','2.3'),('natural_resources_transfer','Natural resources sharing','2.4'),('cide_transfer','CIDE sharing','2.5'),('other_transfer','Other revenue sharing','2.6')]:
    add(k,l,'Transfers',c,('revenue',k))
for k,l,c in [('abono','Abono and unemployment','4.3.01'),('bpc','BPC/LOAS','4.3.05'),('extraordinary','Extraordinary credits','4.3.07'),('fundeb','FUNDEB federal complement','4.3.10'),('fcdf','FCDF operating/capital','4.3.11'),('leg_jud','Legislative/Judicial/MP/DPU','4.3.12'),('kandir','Lei Kandir','4.3.13'),('judicial_occ','Judicial orders (operating/cap.)','4.3.14'),('ordinary_subsidies','Ordinary subsidies/Proagro','4.3.15'),('ipi_is_compensation','IPI/IS compensation',None),('other_mandatory','Other mandatory residual',None)]:
    add(k,l,'Other mandatory',c,('expenditure',k))
for k,l,c in [('flow_staff','Public-servant benefits','4.4.1.1'),('bolsa_familia','Bolsa Família','4.4.1.2'),('flow_health','Mandatory health','4.4.1.3'),('flow_education','Mandatory education','4.4.1.4'),('flow_other','Other mandatory flow','4.4.1.5')]:
    add(k,l,'Mandatory flow',c,('expenditure',k))
for i,(k,l) in enumerate([('disc_health','Health'),('disc_education','Education'),('disc_defense','Defense'),('disc_transport','Transport'),('disc_admin','Administration'),('disc_science','Science & technology'),('disc_security','Public security'),('disc_assistance','Social assistance'),('disc_other','Other discretionary')],1):
    add(k,l,'Discretionary','4.4.2.'+str(i),('expenditure',k))
for k,l,model in [('admin_rec','RFB detail gap',None),('nonadmin_rec','Non-RFB detail gap',None),('gross_rec','Gross revenue gap',None),('transfer_rec','Transfers detail gap',None),('net_rec','Net revenue reconciliation',('revenue','net_reconciliation')),('flow_rec','Mandatory flow gap',None),('disc_rec','Discretionary detail gap',None),('program_legacy','Legacy programmed spending',None),('expense_rec','Expenditure reconciliation',('expenditure','unallocated'))]:
    add(k,l,'Coverage / reconciliation',model=model)
add('ir_total','Total income tax','Memo: non-additive','1.1.03',('revenue','ir_total'),['irpf','irpj','irrf_labor','irrf_capital','irrf_external','irrf_other'])
add('vat_iof','IPI/PIS/COFINS/CBS/IS + IOF','Memo: non-additive',model=('revenue','vat_iof_combined'),parts=['ipi','pis','cofins','cbs','selective','iof'])
add('corporate','IRPJ + CSLL','Memo: non-additive',model=('revenue','irpj_csll'),parts=['irpj','csll'])
add('oil_net','Natural resources net of sharing','Memo: non-additive',model=('revenue','natural_resources_net'),parts=['natural_resources','-natural_resources_transfer'])
for k,l,c,model in [('rgps_judicial','RGPS judicial (memo)',None,('expenditure','rgps_judicial')),('bpc_judicial','BPC judicial (memo)','4.3.05.1',('expenditure','bpc_judicial')),('personnel_judicial','Payroll judicial (memo)','4.2.1',('expenditure','personnel_judicial')),('proex','Proex (memo)','4.3.15.1.5',('expenditure','proex')),('election_funding','Election financing (memo)','4.3.19',('expenditure','election_funding')),('div_petrobras','Petrobras dividends (memo)','1.4.2.8',None),('div_bndes','BNDES dividends (memo)','1.4.2.3',None),('div_bb','BB dividends (memo)','1.4.2.1',None),('div_caixa','CEF dividends (memo)','1.4.2.4',None),('div_other','Other dividends (memo)',None,None)]:
    add(k,l,'Memo: non-additive',c,model,kind='memo')

def collect_model(rows):
    d={}
    for row in rows:
        m=row['month'];key=(row['block'],row['rubric'])
        if key in d.setdefault(m,{}):raise ValueError(f'Duplicate budget cell: {m} {key}')
        d[m][key]=float(row['value_brl_bn'])*1000 if row['value_brl_bn'] else None
    return d

def house_inputs(rows,cutoff):
    policy=json.loads((HOUSE/'policy.json').read_text())['years']
    scenarios=json.loads((HOUSE/'inputs/assumptions.json').read_text())['scenarios']
    out={}
    for y,p in policy.items():
        annual=[r for r in rows if r['month'].startswith(y)]
        for r in annual:
            if (r['month']<=cutoff)!=(r['status']=='RTN_actual'):
                raise ValueError(f"RTN cutoff mismatch: {r['month']}")
            if r['status']=='RTN_actual' and float(r['value_brl_bn'])!=float(r['bottom_up']):
                raise ValueError(f"House overlay changed actual cash: {r['month']}")
        primary=[r for r in annual if r['block']=='balance' and r['rubric']=='primary']
        if len(primary)!=12:raise ValueError(f'Incomplete year {y}')
        # Signed contributions to the primary balance. Only forecast months
        # may carry the approved adjustments. Closed years retain actuals.
        def effect(block,key):
            return sum(float(r['value_brl_bn'])-float(r['bottom_up']) for r in annual
                       if r['block']==block and r['rubric']==key)
        treasury=scenarios[f'{y}E Treasury']
        tax=-p['revenue'] if y+'-12'>cutoff else 0.
        revision=effect('revenue','net')-tax
        out[y]=dict(gdp=p['gdp'],anchor=p['primary_pct']/100,
                    baseline=sum(float(r['bottom_up']) for r in primary),
                    tax=tax,revision=revision if abs(revision)>1e-9 else 0.,
                    pension=-effect('expenditure','rgps'),
                    bpc=-effect('expenditure','bpc'),
                    treasury=dict(primary=treasury['primary'],net=treasury['rev'],expense=treasury['expense']))
    return out

def reconcile(row,keys,total):
    return row[total]-sum(row[k] for k in keys)

def actual_rows(rtn):
    w=openpyxl.load_workbook(rtn,read_only=True,data_only=True);s=w['1.2'];rows=list(s.values);w.close()
    hdr=next(x for x in rows if sum(isinstance(v,datetime) for v in x)>12)
    mp={}
    for x in rows:
        if isinstance(x[0],str) and re.match(r'^\d',x[0].strip()):
            code=x[0].split()[0].rstrip('.')
            if re.fullmatch(r'\d+(?:\.\d+)*',code):
                if code in mp:raise ValueError('Duplicate RTN code '+code)
                mp[code]=x
    new_tax_codes={}
    for code,x in mp.items():
        label=str(x[0]).lower()
        if re.match(r'^1\.1\.\d+\s+(?:contribuição sobre bens e serviços|cbs)(?:\s|$)',label):
            new_tax_codes['cbs']=code
        if re.match(r'^1\.1\.\d+\s+(?:imposto seletivo|is)(?:\s|$)',label):
            new_tax_codes['selective']=code
    def v(c,j):
        x=mp[c][j]
        if isinstance(x,(int,float)):return float(x)
        if x in (None,'-'):return 0.
        raise ValueError((c,j,x))
    for j,t in enumerate(hdr):
        if not isinstance(t,datetime) or t.year<1997:continue
        if not v('1',j):continue
        d={c['key']:v(c['code'],j) if c['code'] else 0. for c in COL}
        for k,code in new_tax_codes.items():d[k]=v(code,j)
        if t>=datetime(2027,2,1) and len(new_tax_codes)!=2:
            raise ValueError("2027 CBS/IS not separately identified; revise wide RTN mapping")
        # Published subtotal differences are kept as explicit source residuals,
        # not merged into later classifications. Early 4.4 totals have no split.
        d['admin_rec']=reconcile(d,['import','ipi','irpf','irpj','irrf_labor','irrf_capital','irrf_external','irrf_other','iof','cofins','pis','csll','cpmf','cide','other_rfb','cbs','selective'],'admin')
        d['nonadmin_rec']=reconcile(d,['concessions','dividends','pss','natural_resources','own_revenue','salary_education','fgts','other_nonrfb'],'nonadmin')
        d['gross_rec']=reconcile(d,['admin','rgps_rev','nonadmin','incentives'],'gross')
        d['transfer_rec']=reconcile(d,['fpe_fpm_ipi','regional_funds','salary_education_transfer','natural_resources_transfer','cide_transfer','other_transfer'],'transfers')
        d['net_rec']=d['net']-d['gross']+d['transfers']
        d['other_mandatory']=reconcile(d,['abono','bpc','extraordinary','fundeb','fcdf','leg_jud','kandir','judicial_occ','ordinary_subsidies','ipi_is_compensation'],'other_mand')
        d['flow_rec']=reconcile(d,['flow_staff','bolsa_familia','flow_health','flow_education','flow_other'],'flow')
        d['disc_rec']=reconcile(d,['disc_health','disc_education','disc_defense','disc_transport','disc_admin','disc_science','disc_security','disc_assistance','disc_other'],'disc')
        d['program_legacy']=v('4.4',j)-d['flow']-d['disc']
        d['expense_rec']=d['expense']-sum(d[k] for k in ['pension','personnel','other_mand','flow','disc','program_legacy'])
        d['rgps_judicial']=v('4.1.1.1',j)+v('4.1.2.1',j)
        d['div_other']=d['dividends']-sum(d[k] for k in ['div_petrobras','div_bndes','div_bb','div_caixa'])
        for k in ['ir_total','vat_iof','corporate','oil_net']:
            c=next(c for c in COL if c['key']==k);d[k]=sum(-d[x[1:]] if x.startswith('-') else d[x] for x in c['parts'])
        if abs(d['primary']-(d['net']-d['expense']))>0.1:raise ValueError(('primary',t,d['primary']))
        yield t.strftime('%Y-%m'),d

def forecast_row(md):
    d={}
    for c in COL:
        k=c['key']; key=tuple(c['model']) if c['model'] else None
        d[k]=md.get(key) if key else None if k.startswith('div_') else 0.
    return d

def main():
    p=argparse.ArgumentParser()
    for x in ('rtn','reference','gdp','current','frozen','out'):p.add_argument(x,type=Path)
    args=p.parse_args()
    live=csvrows(args.current);frozen=csvrows(args.frozen)
    if not live or 'bottom_up' not in live[0]:
        raise ValueError('The active plan must include the signed-off house overlay')
    observed=dict(actual_rows(args.rtn));current=collect_model(live);old=collect_model(frozen)
    old_status={r['month']:('Actual' if r['status']=='RTN_actual' else 'Provisional' if r['status'].startswith('PRELIMINARY') else 'Forecast') for r in frozen if r['block']=='balance' and r['rubric']=='primary'}
    cutoff=max(observed);gdp={x['period']:float(x['value_brl_mn']) for x in csvrows(args.gdp)}
    house=house_inputs(live,cutoff)
    prior_basis='Calibrated' if 'bottom_up' in frozen[0] else 'Legacy bottom-up (before calibration)'
    gdp_cutoff=max(gdp)
    if args.reference.suffix.lower()=='.csv':
        alloc={x['period']:float(x['value_brl_mn']) for x in csvrows(args.reference)}
    else:
        w=openpyxl.load_workbook(args.reference,read_only=True,data_only=True)
        alloc={str(r[2]):1000*float(r[4]) for r in w['Monthly projection'].values if len(r)>4 and r[1] in ('2026E Own','2027E Own')}
        w.close()
    assert len(alloc)==24 and all(v>0 for v in alloc.values())
    # Keep the approved annual nominal GDP denominator in sync with the
    # forecast vintage, retaining only the seasonality of the allocation file.
    for year,p in house.items():
        keys=[k for k in alloc if k.startswith(year)]
        factor=1000*p['gdp']/sum(alloc[k] for k in keys)
        for k in keys:alloc[k]*=factor
    for m in sorted(current):
        # RTN may be published before BCB nominal GDP. Use the existing
        # documented projection path only for missing GDP; label that cutoff.
        if m not in gdp:
            if m=='2026-12':gdp[m]=sum(v for k,v in alloc.items() if k.startswith('2026'))
            elif m.startswith('2027'):
                mo=int(m[-2:]);gdp[m]=sum(v for k,v in alloc.items() if (k.startswith('2027') and int(k[-2:])<=mo) or (k.startswith('2026') and int(k[-2:])>mo))
    out=[];prior=[]
    for m in sorted(set(observed)|set(current)):
        if m in observed:
            row=observed[m];status='Actual'
            # Validate official recent series against the same snapshot in the integrated model.
            if m in current:
                for k in ('primary','gross','net','expense'):
                    other=forecast_row(current[m])[k]
                    assert abs(row[k]-other)<0.01,(m,k,row[k],other)
        else:row=forecast_row(current[m]);status='Forecast'
        row['gdp']=gdp.get(m)
        assert row['gdp'] is not None,(m,'missing GDP')
        out.append(dict(month=m,status=status,values=row))
        if m in old:
            r=forecast_row(old[m]);r['gdp']=gdp[m]
            prior.append(dict(month=m,status=old_status.get(m,'Forecast'),values=r))
    assert len(out)==31*12,(len(out),out[0]['month'],out[-1]['month'])
    assert '2026-11'<=cutoff<='2027-12'
    if gdp_cutoff<'2026-12':assert abs(gdp['2026-12']-sum(v for k,v in alloc.items() if k.startswith('2026')))<0.1
    if gdp_cutoff<'2027-12':assert abs(gdp['2027-12']-sum(v for k,v in alloc.items() if k.startswith('2027')))<.1
    # No official source gaps are suppressed. Keep full precision.
    manifest=args.current.parent/'manifest.json'
    release=json.loads(manifest.read_text()) if manifest.exists() else {}
    data=dict(columns=COL,rows=out,prior=prior,cutoff=cutoff,gdp_cutoff=gdp_cutoff,gdp_allocation=alloc,
              house=house,prior_basis=prior_basis,prior_vintage=args.frozen.parent.name,
              asof=release.get('asof','2026-12-29'),rtn_name=args.rtn.name,
              template='Brasil_Impulso_Fiscal_12m.xlsx',source=f'RTN Table 1.2 {cutoff}; BCB SGS 4382; integrated model {release.get("asof","2026-12-29")}')
    args.out.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    print(cutoff,len(out),len(COL),len(prior))
    for y in ('2026','2027'):
        q=[r['values'] for r in out if r['month'].startswith(y)]
        print(y,{k:sum(r[k] for r in q)/1000 for k in ('net','expense','primary')})

if __name__=='__main__':main()
