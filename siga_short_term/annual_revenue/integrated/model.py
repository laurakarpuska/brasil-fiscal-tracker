"""Integrated monthly 2026/27 above-line cash model. Preserve every vintage.
No calibration to the house primary target. No overlapping subtotal sums."""
import argparse,csv,json,sys,math,statistics
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parent
sys.path.insert(0,str(ROOT))
import forecast as f
from extract_rtn import LEAVES as REV_LEAVES, TRANS, FIELDS as REV_FIELDS, read_rtn
from expense_detail import LEAVES as EXP_LEAVES, OTHER,FLOW,DISC,MEMO,TOTALS as EXP_TOTALS,extract_detail
A=f.read_json(ROOT/'inputs/assumptions.json')
D=f.read_json(P/'inputs/expense_drivers.json')
H=f.load_hist(ROOT/'inputs/rtn_history_2026-10.csv')
XDIR=ROOT/'audits/2026-12-29-2027-expenditure'
BENCH=f.read_json(ROOT/'audits/2026-12-29-2027-validation/benchmarks.json')
def number(x):return None if x in ('',None) else float(x)
def load(p):
    with Path(p).open(encoding='utf-8') as stream:return list(csv.DictReader(stream))
def exhist():
    return {r['month']:{**r,**{k:number(r[k]) for k in EXP_LEAVES+EXP_TOTALS+MEMO}} for r in load(P/'inputs/expense_history.csv')}
E=exhist()
def write(p,rows):
    if not rows: raise ValueError(f'No rows: {p}')
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with Path(p).open('w',newline='',encoding='utf8') as out:
        w=csv.DictWriter(out,fieldnames=fields);w.writeheader();w.writerows([{k:round(v,6) if isinstance(v,float) else v for k,v in r.items()} for r in rows])
def sx(rows,k):
    vals=[r[k] for r in rows]
    return None if any(x is None for x in vals) else sum(vals)
def sumk(d,keys):return None if any(d.get(k) is None for k in keys) else sum(d[k] for k in keys)
def exact(x,y,tol=.00005):return abs(x-y)<tol
def e_totals(d):
    for k,keys in [('other_mand_total',OTHER),('flow_total',FLOW),('discretionary',DISC)]:
        if (v:=sumk(d,keys)) is not None:d[k]=v
    d['total']=sum(d[k] for k in ['rgps','personnel','other_mand_total','flow_total','discretionary','unallocated'])
    return d
def allocate(histkeys,m,amount):
    ref=E[f'2025-{m:02}']; return f.normalize({k:ref[k] for k in histkeys},amount)
def seasonal(k,m):
    # Prior same-month cash grown by observed Jan-Oct 2026 Y/Y, only for anonymous missing sub-lines.
    old=sum(E[f'2025-{i:02}'][k] for i in range(1,11));new=sum(E[f'2026-{i:02}'][k] for i in range(1,11))
    return E[f'2025-{m:02}'][k]*new/old if abs(old)>.001 else E[f'2025-{m:02}'][k]
def expense_2026():
    bridge={r['rubric']:r for r in load(XDIR/'2026_bridge.csv')}
    dec={r['rubric']:float(r['dec2026_scenario_brl_bn']) for r in load(ROOT/'inputs/december_preliminary.csv') if r['block']=='expenditure'}
    def val(k,m):return number(bridge[k]['november_preliminary' if m==11 else 'december_nowcast'])
    rows=[dict(E[f'2026-{m:02}']) for m in range(1,11)]
    known=['rgps','personnel','abono','bpc','extraordinary','fundeb','judicial_occ','ordinary_subsidies','ipi_is_compensation']
    for m in (11,12):
        d=dict(month=f'2026-{m:02}',status='PRELIMINARY_IPEA_MODEL_SPLIT' if m==11 else 'FORECAST_DECEMBER_NOWCAST')
        d.update({k:val(k,m) for k in known})
        if m==11:
            d['leg_jud']=val('leg_jud',m);d['kandir']=val('kandir',m)
            miss=['fcdf','other_mandatory'];d.update(allocate(miss,m,val('other_mand_total',m)-sum(d[k] for k in OTHER if k in d)))
            # Bolsa payment after October reajuste: prior-year same month * observed Oct new/old ratio.
            d['bolsa_familia']=E['2025-11']['bolsa_familia']*E['2026-10']['bolsa_familia']/E['2025-10']['bolsa_familia']
            keys=[k for k in FLOW if k!='bolsa_familia'];d.update(allocate(keys,m,val('flow_total',m)-d['bolsa_familia']))
        else:
            miss=['fcdf','leg_jud','kandir','other_mandatory'];d.update(allocate(miss,m,val('other_mand_total',m)-sum(d[k] for k in OTHER if k in d)))
            d['bolsa_familia']=val('bolsa_familia',m);d['flow_health']=dec['Health flow']
            keys=['flow_staff','flow_education','flow_other'];d.update(allocate(keys,m,val('flow_total',m)-d['bolsa_familia']-d['flow_health']))
        d.update(allocate(DISC,m,val('discretionary',m)))
        # Memo lines are not additive; model historical run rate when no separate release.
        d.update({k:seasonal(k,m) for k in MEMO})
        d['unallocated']=val('total',m)-sum(d[k] for k in EXP_LEAVES if k!='unallocated')
        e_totals(d)
        assert exact(d['total'],val('total',m))
        rows.append(d)
    return rows
def revenues_2027(base,a=A,ledger=None):
    rows,_=f.build_2027(H,base,a,ledger=ledger);z=f.aggregate(base);p=BENCH['policy']
    insurance=z['iof']*p['iof_insurance_rfb_jan_nov_real']/p['iof_total_rfb_jan_nov_real']
    cut=insurance*(1+a['nominal_credit_base_growth']);add=insurance*(1+a['nominal_consumption_growth'])
    iw=f.normalize({i:w if i else 0 for i,w in enumerate(f.profile(H,'iof'))},1)
    cw=f.normalize({i:max(0,r['cbs']) if i else 0 for i,r in enumerate(rows)},1)
    rw=f.profile(H,'rgps');reonera=p['sector_payroll_reonera']+p['municipal_payroll_reonera']
    for i,r in enumerate(rows):
        r.update(status='FORECAST_BOTTOM_UP_REVENUE_2027')
        r['rgps']+=reonera*rw[i];r['iof']-=cut*iw[i];r['cbs']+=add*cw[i];f.totals(r)
    return rows
def eprofile(k):
    yrs=[]
    for y in (2023,2024,2025):
        v=[E[f'{y}-{m:02}'][k] for m in range(1,13)]
        if sum(v)>0 and min(v)>=0:yrs.append([x/sum(v) for x in v])
    return [statistics.mean(a) for a in zip(*yrs)] if yrs else [1/12]*12
def expenditures_2027(base,revs26,revs27,d=D):
    z={k:sx(base,k) for k in EXP_LEAVES+MEMO}
    ng=d['gdp_2027']/d['gdp_2026']-1; inf=d['budget_ipca_12m_june']; mw=d['minimum_wage_2027']/d['minimum_wage_2026']-1
    idx=d['min_wage_weight_rgps_ordinary']*mw+(1-d['min_wage_weight_rgps_ordinary'])*d['inpc_2026_proxy']
    jac=d['judicial_calendar_ratio']
    rcl=f.aggregate(revs27)['net']/f.aggregate(revs26)['net']-1
    # Net primary receipts are only a cash proxy for constitutional RCL; no claim of exact legal floor.
    amt={};drivers=[]
    def set_(k,v,why,base26=None,policy=0):
        amt[k]=v
        drivers.append(dict(rubric=k,base_2026=z.get(k) if base26 is None else base26,amount_before_explicit_policy=v-policy,explicit_policy_or_reallocation=policy,forecast_2027=v,method=why))
    comp=d['comprev_2026_proxy'];newcomp=d['comprev_2027_cap']
    ordinary_rgps=z['rgps']-z['rgps_judicial']-comp
    ordinary_pension=ordinary_rgps*(1+idx)*(1+d['rgps_ordinary_caseload_growth'])
    rjud=z['rgps_judicial']*jac
    set_('rgps',ordinary_pension+rjud+newcomp,'Ordinary excl judicial and Comprev x weighted min wage/INPC x caseload; judicial calendar ratio; Comprev capped')
    pjud=z['personnel_judicial']*jac
    set_('personnel',(z['personnel']-z['personnel_judicial'])*(1+inf)*(1+d['personnel_real_growth_limit'])+pjud,'Regular payroll inflation x real 0.6%; separate judicial cash')
    bjud=z['bpc_judicial']*jac
    set_('bpc',(z['bpc']-z['bpc_judicial'])*(1+mw)*(1+d['bpc_ordinary_caseload_growth'])+bjud,'Minimum wage x observed assistance count proxy; judicial separately')
    set_('abono',z['abono']*(1+mw),'Min wage; flat eligible payment volume, update schedules')
    fuel=d['fuel_2026_full_year_override']
    if fuel is None:fuel=d['fuel_paid_jan_nov_2026']+d['fuel_paid_dec_to_27']+.5*d['fuel_dec_remaining_allocation']
    set_('extraordinary',max(0,d['fuel_lifetime_commitment_ifi_proxy']-fuel),'2026 fuel-specific scenario subtracted from IFI conditional lifetime expenditure; no extension or other new extraordinary credits')
    set_('fundeb',z['fundeb']*(1+ng),'23% complement unchanged; nominal GDP as tax-base proxy')
    set_('fcdf',z['fcdf']*(1+rcl),'RCL growth proxied by net primary receipts, use exact statutory value when available')
    set_('leg_jud',z['leg_jud']*(1+inf),'Nonpayroll legislative/judicial nominal inflation')
    set_('kandir',d['kandir_2027_cap'],'Statutory cap LC239')
    fundef=-d['fundef_2027_original_due_proxy'] if d['fundef_advance_2026_paid_verified'] else 0
    set_('judicial_occ',z['judicial_occ']*jac+fundef,'10/12 calendar proxy; conditional Fundef advance only if verified and not already in cash calendar',policy=fundef)
    proex=z['proex']*(1+inf)
    proex_cap=min(proex,d['proex_2027_cap'])
    set_('ordinary_subsidies',(z['ordinary_subsidies']-z['proex'])*(1+inf)+proex_cap,'Ordinary equalization indexed; Proex ceiling applied as total-action proxy, verify interest-equalization-only perimeter')
    set_('ipi_is_compensation',d['ipi_is_compensation_2027_reference'],'New statutory item; IFI reference explicitly retained pending independent calculation')
    set_('other_mandatory',(z['other_mandatory']-z['election_funding'])*(1+inf),'Residual statutory cash less 2026 election-funding nonrecurrence; inflation proxy; validate unusual one-offs individually',policy=-z['election_funding']*(1+inf))
    q4=[r for r in base if r['month']>='2026-10']
    set_('bolsa_familia',sx(q4,'bolsa_familia')*4,'Annualize post-Oct benefit increase; no second 15.04% increase')
    for k in FLOW:
        if k=='bolsa_familia':continue
        gr=rcl if k=='flow_health' else ng if k=='flow_education' else inf
        delta=d['desenrola_increment_2027'] if k=='flow_other' else 0
        set_(k,z[k]*(1+gr)+delta,'Net revenue proxy for health / GDP for education / inflation elsewhere; isolated Desenrola on other',policy=delta)
    # Savings from statutory caps may be spent elsewhere. Treat as explicit gross reallocation, not a net fiscal saving.
    headroom=max(0,comp-newcomp)+max(0,z['kandir']*(1+inf)-d['kandir_2027_cap'])+max(0,proex-proex_cap)
    disc0={k:z[k]*(1+(rcl if k=='disc_health' else ng if k=='disc_education' else inf)) for k in DISC}
    rest=[k for k in DISC if k not in ('disc_health','disc_education')]
    # Allocation across non-floor categories is a timing/classification proxy, not actual appropriation map.
    realloc=f.normalize({k:max(0,disc0[k]) for k in rest},headroom*d['reoccupy_statutory_mandatory_headroom'])
    emenda=f.normalize({k:max(0,disc0[k]) for k in rest},-d['pec_emendas_saving_2027_reference'])
    for k in DISC:
        delta=realloc.get(k,0)+emenda.get(k,0)-(d['pec_admin_saving_2027_reference'] if k=='disc_admin' else 0)
        set_(k,disc0[k]+delta,'Inflation / health revenue / education GDP; explicit cap reoccupation and PEC gross savings allocated as proxy',policy=delta)
    set_('unallocated',0,'2026 preliminary data reconciliation not an economic recurring cost')
    memo={'rgps_judicial':rjud,'personnel_judicial':pjud,'bpc_judicial':bjud,'proex':proex_cap,'election_funding':0.}
    rows=[dict(month=f'2027-{m:02}',status='FORECAST_BOTTOM_UP_EXPENSE_2027') for m in range(1,13)]
    # Schedule judicial memo and ordinary components separately; shifted court schedule provisional historical profile.
    for k in EXP_LEAVES:
        v=amt[k]
        p=[1]+[0]*11 if k=='extraordinary' else [1/12]*12 if k in ('bolsa_familia','ipi_is_compensation','kandir','unallocated') else eprofile(k)
        mk={'rgps':'rgps_judicial','personnel':'personnel_judicial','bpc':'bpc_judicial','ordinary_subsidies':'proex','other_mandatory':'election_funding'}.get(k)
        if mk:
            mp=eprofile(mk);regular=v-memo[mk]
            for i,r in enumerate(rows):r[mk]=memo[mk]*mp[i];r[k]=regular*p[i]+r[mk]
        else:
            for i,r in enumerate(rows):r[k]=v*p[i]
    for r in rows:e_totals(r)
    return rows,drivers
def expense_actual(rows):
    # Preserve the independently published aggregate if compensation is not labeled.
    out={}
    for d in rows:
        r={k:(None if v=='' else v) for k,v in d.items()}
        out[r['month']]=r
    return out
def projection(actual_r=None,actual_e=None,d=D,a=A,ledger=None):
    ar=actual_r or {};ae=actual_e or {}
    if set(ar)!=set(ae):raise ValueError('Revenue and expense actual month coverage differs')
    rb,_,_=f.build_2026(H,A);eb=expense_2026()
    rb=[ar.get(r['month'],r) for r in rb];eb=[ae.get(r['month'],r) for r in eb]
    r27=revenues_2027(rb,a,ledger);e27,drivers=expenditures_2027(eb,rb,r27,d)
    raw_r={r['month']:r for r in rb+r27};raw_e={r['month']:r for r in eb+e27}
    rev={m:ar.get(m,r) for m,r in raw_r.items()};exp={m:ae.get(m,r) for m,r in raw_e.items()}
    return rev,exp,drivers
# Distinct revenue and spending keys, units BRL bn; totals are not additive with leaves.
def dashboard_long(rev,exp):
    rows=[]
    for m,r in sorted(rev.items()):
        e=exp[m]
        for block,dd,keys,leaves,memo in [
             ('revenue',r,REV_FIELDS,REV_LEAVES+['net_reconciliation'],[]),
             ('expenditure',e,EXP_LEAVES+EXP_TOTALS+MEMO,EXP_LEAVES,MEMO)]:
            if block=='revenue':
                dd={**dd,'ir_total':sum(dd[k] for k in f.IR),'vat_basket':sum(dd[k] for k in f.VAT),'vat_iof_combined':sum(dd[k] for k in f.VAT)+dd['iof'],'irpj_csll':dd['irpj']+dd['csll'],'natural_resources_net':dd['natural_resources']-dd['natural_resources_transfer']}
                keys=keys+['ir_total','vat_basket','vat_iof_combined','irpj_csll','natural_resources_net']
            for k in keys:
                role='leaf' if k in leaves else 'memo' if k in memo else 'subtotal'
                rows.append(dict(month=m,block=block,rubric=k,role=role,value_brl_bn=dd[k],status=dd['status']))
        bal=r['net']-e['total'];g=D['gdp_'+m[:4]]
        rows.extend([dict(month=m,block='balance',rubric=k,role='total',value_brl_bn=v,status='RTN_actual' if r['status']=='RTN_actual' and e['status']=='RTN_actual' else 'PRELIMINARY' if 'PRELIMINARY' in r['status'] else 'FORECAST',) for k,v in [('primary',bal)]])
    return rows
def summary_long(monthly,d=D):
    out=[]
    groups={}
    for r in monthly:groups.setdefault((r['month'][:4],r['block'],r['rubric'],r['role']),[]).append(r)
    for (year,block,k,role),rs in groups.items():
        actual=[r for r in rs if r['status']=='RTN_actual']
        prelim=[r for r in rs if r['status'].startswith('PRELIMINARY')]
        forecast=[r for r in rs if r not in actual and r not in prelim]
        def val(x):return None if any(number(r['value_brl_bn']) is None for r in x) else sum(float(r['value_brl_bn']) for r in x)
        out.append(dict(year=year,block=block,rubric=k,role=role,official_actual=val(actual),preliminary=val(prelim),forecast=val(forecast),annual=val(rs),official_months=len(actual)))
    return out
def primary_summary(annual,d=D,reference=None):
    def a(y,b,k):return next(r['annual'] for r in annual if r['year']==y and r['block']==b and r['rubric']==k)
    out=[]
    for y in ('2026','2027'):
        n,x=a(y,'revenue','net'),a(y,'expenditure','total');g=d['gdp_'+y]
        assert exact(n-x,a(y,'balance','primary'))
        if reference is not None:
            house=reference[y]['primary_pct'];hval=house*reference[y]['gdp']/100
        elif y=='2027':
            house=d['house_primary_2027_post_PEC_pct'];hval=house*g/100
        else:house=hval=None
        out.append(dict(year=y,net_revenue=n,expenditure=x,primary=n-x,primary_pct_gdp=100*(n-x)/g,house_reference_pct=house,house_reference_brl_bn=hval,pre_PEC_reference_pct=d['house_primary_2027_pre_PEC_pct'] if y=='2027' else None,gap_vs_house_brl_bn=n-x-hval if hval is not None else None,IFI_net=2581 if y=='2026' else 2783.3,IFI_spend=2631.5 if y=='2026' else 2813,IFI_reported_primary=-50.5 if y=='2026' else -29.7))
    return out
def benchmark_comparison(annual):
    a={(r['year'],r['block'],r['rubric']):r['annual'] for r in annual}
    out=[]
    for year in ('2026','2027'):
        for k in BENCH['RPF_table19']:
            if (year,'revenue',k) not in a:continue
            i=int(year)-2026;val=a[year,'revenue',k]
            rpf=BENCH['RPF_table19'][k][i]
            ifi=BENCH['IFI_table8_and_page33'].get(k,[None,None])[i]
            out.append(dict(year=year,block='revenue',rubric=k,model=val,ifi=ifi,rpf=rpf,model_minus_ifi=val-ifi if val is not None and ifi is not None else None,model_minus_rpf=val-rpf if val is not None and rpf is not None else None))
    # IFI other-flow benchmark spans four explicit RTN flow leaves. Compare at its own published aggregation.
    for r in load(XDIR/'assumptions.csv'):
        k=r['rubric']
        if k=='other_flow':
            vs=[a['2027','expenditure',x] for x in FLOW if x!='bolsa_familia']
            v=sum(vs) if all(x is not None for x in vs) else None
        else:v=a.get(('2027','expenditure',k))
        i=number(r['ifi_dec']);p=number(r['rpf_dec'])
        out.append(dict(year='2027',block='expenditure',rubric=k,model=v,ifi=i,rpf=p,model_minus_ifi=v-i if v is not None and i is not None else None,model_minus_rpf=v-p if v is not None and p is not None else None))
    for k,i,p in [('other_mand_total',483.7,478),('flow_total',415.7,418),('total',2813,2817)]:
        v=a['2027','expenditure',k];out.append(dict(year='2027',block='expenditure',rubric=k,model=v,ifi=i,rpf=p,model_minus_ifi=v-i,model_minus_rpf=v-p))
    return out
def sensitivity(annual,d):
    a={(r['year'],r['block'],r['rubric']):r['annual'] for r in annual}
    n=a['2027','revenue','net'];x=a['2027','expenditure','total'];g=d['gdp_2027']
    cap=d['previous_year_legal_ceiling_2026']*(1+d['budget_ipca_12m_june'])*(1+d['post_pec_ceiling_real_growth'])+d['cash_expenditure_outside_cap_2027_reference']
    specs=[('bottom_up_working',x,'Independent working parameters'),('IFI_discretionary_cash',x+257.8-a['2027','expenditure','discretionary'],'Replace our discretionary estimate only; no double count of cap measures'),('IFI_BPC_cash',x+158.5-a['2027','expenditure','bpc'],'Replace only BPC'),('IFI_RGPS_cash',x+1197.2-a['2027','expenditure','rgps'],'Replace only pensions'),('full_ceiling_proxy',cap,'Approximate legal cap plus RPF excluded spending; diagnostic, not proof of cash availability'),('house_reference',n+.004*g,'Expense consistent with house call, not model input')]
    return [dict(scenario=k,net_revenue=n,expense=v,primary=n-v,primary_pct_gdp=100*(n-v)/g,expense_delta_vs_model=v-x,note=why) for k,v,why in specs]

def create(out,ar=None,ae=None,d=D,a=A,ledger=None,reference=None):
    rev,exp,drivers=projection(ar,ae,d,a,ledger);monthly=dashboard_long(rev,exp);annual=summary_long(monthly,d)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):raise ValueError('Refusing to overwrite forecast vintage')
    write(out/'monthly_plan.csv',monthly);write(out/'annual_by_rubric.csv',annual);write(out/'summary.csv',primary_summary(annual,d,reference));write(out/'expense_drivers_2027.csv',drivers)
    write(out/'monthly_overview.csv',[dict(month=k,net_revenue=rev[k]['net'],expenditure=exp[k]['total'],primary=rev[k]['net']-exp[k]['total'],revenue_status=rev[k]['status'],expense_status=exp[k]['status']) for k in sorted(rev)])
    comp=benchmark_comparison(annual)
    write(out/'benchmark_comparison.csv',comp)
    write(out/'sensitivity_2027.csv',sensitivity(annual,d))
    for r in primary_summary(annual,d,reference):print(r)
    return monthly,annual
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args();create(args.out)
