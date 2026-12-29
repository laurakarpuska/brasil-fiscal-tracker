"""Machine-readable output for the exploratory 29-Dec-2026 vintage.
Run in the same directory as reproduce.py and the frozen CGU/RTN inputs.
The import runs the original model; it does not change its assumptions.
"""
import csv, math
from pathlib import Path
import reproduce as m
out=Path('.')
def save(name, entries):
    with (out/name).open('w',newline='',encoding='utf-8') as h:
        w=csv.DictWriter(h,fieldnames=list(entries[0]))
        w.writeheader(); w.writerows(entries)
def n(x):
    return '' if x is None else round(float(x),6)
rows=[]
def line(block, label, old, obs, src, scenario, method, house=None, kind='component', note=''):
    rows.append(dict(block=block,row_type=kind,rubric=label,dec2025_rtn_brl_bn=n(old),
                     dec2026_observed_partial_brl_bn=n(obs),observed_source_and_cutoff=src,
                     dec2026_scenario_brl_bn=n(scenario),
                     nominal_yoy_delta_brl_bn=n(scenario-old) if old is not None and scenario is not None else '',
                     house_implied_dec2026_brl_bn=n(house),
                     scenario_minus_house_brl_bn=n(scenario-house) if house is not None else '',
                     method=method,notes=note))
anchor='RTN Dec25 + (CGU Dec26 minus Dec25 through 23 Dec)'
revsrc='CGU receipts booked through 2026-12-23; current revenue excluding intra-budget'
season='RTN Dec25 times midpoint of Jan-Oct aggregate nominal yoy ratio and Aug-Oct median monthly yoy ratio'
for key in ['IRPJ','IRPF','IRRF labor','IRRF capital','IRRF external','IRRF other','CSLL','Cofins','PIS','IPI','IOF','Import','Export','CIDE fuel','RGPS','Dividends','Natural resources','Salary education','PSS']:
    o=m.a.loc[key]
    if key in ['Export','Dividends']:
        value=o['CGU 26 to23'] if key=='Dividends' else o['RTN anchor+delta']
        method='Observed net signed CGU booking; no further receipts assumed' if key=='Dividends' else 'RTN 2025 anchor + CGU difference; historical export baseline approximately zero'
    else:
        value=o['RTN anchor+delta']; method=anchor
    old=o['RTN Dec25']
    line('revenue',key,old,o['CGU 26 to23'],revsrc,value,method,note='No separate Dec25 RTN export duty row; approximately zero; embedded in other RFB.' if key=='Export' else ('All dividend and JCP bookings; no separate Petrobras addition.' if key=='Dividends' else 'Partial bookings are not certified RTN cash; refunds may be negative.'))
line('revenue','Other RFB excluding CIDE and export',m.d25(29),None,'',m.ordinary_other,'Dec25 RTN ordinary residual grown by Jan-Oct nominal ratio excluding 2026 export duty')
for label,num in [('Concessions',35),('Own revenue',48),('Other non-RFB',51)]:
    line('revenue',label,m.d25(num),None,'',m.blend(num),season)
assert math.isclose(sum(x['dec2026_scenario_brl_bn'] for x in rows),m.gross,abs_tol=1e-5)
line('revenue','Gross revenue',m.d25(6),None,'',m.gross,'Sum of modeled revenue components',kind='subtotal')
line('transfer','Revenue sharing',m.d25(53),None,'',m.sharing,season,kind='component',note='Deduct once. Raw CGU FPE/FPM subset in observed_execution.csv; no full RTN perimeter.')
net=m.gross-m.sharing
house_net=2636.1-m.ytd(62,2026)-193.3
house_exp=2677.101-m.ytd(63,2026)-202.4
line('balance','Net revenue',m.d25(62),None,'',net,'Gross less sharing',house_net,'subtotal','House is annual split less Jan-Oct RTN and rounded Nov release; not original independent monthly forecast.')
exmapping={'RGPS benefits':64,'Personnel':69,'Unemployment & bonus':72,'BPC':79,'Fundeb complement':85,
 'Judicial OCC':89,'Ordinary subsidies':90,'Bolsa Familia':141,'Health flow':142,'Discretionary':145}
obsmap={'RGPS benefits':m.acts(['00SJ']),'BPC':m.acts(['00IN','00H5']),
 'Unemployment & bonus':m.acts(['00H4','00H3']),'Bolsa Familia':m.acts(['8442']),'Personnel':m.e[m.e['Código Grupo de Despesa']=='1'].v.sum()}
for key,value in m.g.items():
    old=m.d25(exmapping[key]) if key in exmapping else None
    obs=obsmap.get(key)
    method=season
    source='CGU expense snapshot last modified 2026-12-18; paid plus RAP paid; selected action/perimeter proxy' if obs is not None else ''
    note='Raw CGU action/GND may differ from RTN classification.' if obs is not None else ''
    if key=='Other mandatory':
        old=m.otherold;method='RTN Dec25 residual grown by Jan-Oct residual nominal yoy'
    if key=='Other mandatory flow':
        old=sum(m.d25(i) for i in [140,143,144]); method='Sum of separately seasonal-projected RTN subcomponents 140,143,144'
    if key=='Bolsa Familia':
        method='Max of seasonal proxy and raw CGU action 8442 cash'
    if key=='Fuel subsidies':
        obs=31.4; source='Santander tracking supplied by user: payments through 2026-12-27'; method='Midpoint of reported Dec paid 31.4 and 37.7 if remaining 6.3 is paid'
        note='Substitute for stale CGU fuel cash, not added to it.'
    if key=='Other extraordinary':
        old=m.d25(82);method='Dec25 RTN total extraordinary proxy, separate from 2026 fuel'
        note='2025 total extraordinary shown only on this row; fuel/other split not comparable.'
    line('expenditure',key,old,obs,source,value,method,note=note)
assert math.isclose(sum(x['dec2026_scenario_brl_bn'] for x in rows if x['block']=='expenditure'),m.ex,abs_tol=1e-5)
bal=net-m.ex
line('expenditure','Total primary expenditure',m.d25(63),None,'',m.ex,'Sum of modeled expenditure components',house_exp,'subtotal')
line('balance','Primary balance',m.d25(155),None,'',bal,'Net revenue less expenditure',house_net-house_exp,'total')
save('december_rubrics.csv',rows)
save('aggregate_forecast_bridge.csv',[
 dict(rubric=k,jan_nov_actual_brl_bn=n(j),house_full_year_brl_bn=n(h),dec_implied_house_brl_bn=n(d),dec_scenario_brl_bn=n(s),delta_scenario_less_house_brl_bn=n(s-d),impact_on_primary_brl_bn=n((s-d)*sign),full_year_scenario_brl_bn=n(j+s))
 for k,j,h,d,s,sign in [
 ('Net revenue',m.ytd(62,2026)+193.3,2636.1,house_net,net,1),('Primary expenditure',m.ytd(63,2026)+202.4,2677.101,house_exp,m.ex,-1),
 ('Primary balance',-47.04,-41.001,6.039,bal,1)]])
save('observed_execution.csv',[
 dict(item=k,period=p,amount_brl_bn=n(v),source=s,scope_or_note=t)
 for k,p,v,s,t in [
 ('Dividend and JCP','2026 Jan-Nov',24.85318203932,'CGU 2026 receipts','All selected dividend/JCP records, signed current revenue, excluding intra-budget'),
 ('Dividend and JCP','2026 Dec through 23',m.rev['Dividends+JCP'],'CGU 2026 receipts','Observed; not an announced dividend or residual'),
 ('Dividend and JCP','2026 year through Dec 23',54.36842744315,'CGU 2026 receipts','Historical 2025 CGU 50.087 vs RTN 49.797; check reversals'),
 ('Dividend and JCP direct Union lines','2026 year through Dec 23',54.00504277489,'CGU 2026 receipts','Direct Union-only line selection'),
 ('Oil export duty','2026 Jan-Nov',19.41295032693,'CGU 2026 receipts','Export tax category, including minor non-oil receipts'),
 ('Oil export duty','2026 Dec through 23',m.rev['Export duty'],'CGU 2026 receipts','Export tax category'),
 ('Oil export duty','2026 year through Dec 23',22.55859855804,'CGU 2026 receipts','Export tax category'),
 ('Pension action 00SJ','Dec snapshot modified 18',obsmap['RGPS benefits'],'CGU 202612 expense','Paid plus paid RAP'),
 ('GND1 personnel','Dec snapshot modified 18',obsmap['Personnel'],'CGU 202612 expense','Paid plus paid RAP, not full RTN scope'),
 ('BPC 00IN + 00H5','Dec snapshot modified 18',obsmap['BPC'],'CGU 202612 expense','Paid plus paid RAP'),
 ('Bolsa Familia 8442','Dec snapshot modified 18',obsmap['Bolsa Familia'],'CGU 202612 expense','Paid plus paid RAP'),
 ('Unemployment/bonus 00H4/00H3','Dec snapshot modified 18',obsmap['Unemployment & bonus'],'CGU 202612 expense','Selected actions only'),
 ('FPE/FPM 0044/0045','Dec snapshot modified 18',m.acts(['0044','0045']),'CGU 202612 expense','Subset of revenue sharing only'),
 ('GND1+3+4','Dec snapshot modified 18',m.e[m.e['Código Grupo de Despesa'].isin(['1','3','4'])].v.sum(),'CGU 202612 expense','Includes sharing and intra-budget, not RTN primary'),
 ('Selected fuel actions','Dec snapshot modified 18',m.fuel.sum(),'CGU 202612 expense','00YN/00YO/00YY; superseded in scenario by newer tracking'),
 ('Fuel subsidy','2026 Dec through 27',31.4,'Santander as supplied by user','Dec paid increment; not independent Siga verification'),
 ('Fuel subsidy','2026 YTD through Dec 27',52.1,'Santander as supplied by user','Paid'),
 ('Fuel subsidy','2026 allocation as of Dec 27',58.4,'Santander as supplied by user','Authorized, not paid'),
 ('Extraordinary credit','2026 Jan-Nov',31.1,'Santander as supplied by user','Paid'),
 ('Extraordinary credit minimal reported total','2026 year through Dec 27',62.5,'Santander as supplied by user','Jan-Nov credits plus December fuel only; excludes any other Dec extraordinary spending')
 ]])
save('annual_rubric_check.csv',[
 dict(item=k,annual_conditional_proxy_brl_bn=n(a),observed_through_cutoff_brl_bn=n(b),difference_brl_bn=n(b-a) if s!='different_definition_RFB_JanNov' else '',status=s,scope_note=t)
 for k,a,b,s,t in [
 ('Dividends/JCP',32.2,54.36842744315,'observed_partial_CGU','IFIs proxy in annual model; total dividend/JCP bookings; not mechanical forecast revision'),
 ('Export duty',22.4,22.55859855804,'observed_partial_CGU','Includes all CGU export duty receipts; mostly oil; compare to oil tax proxy'),
 ('Extraordinary expenditure',55.2,62.5,'reported_minimum','Jan-Nov + Dec fuel; 27 Dec Santander data; annual IFI proxy'),
 ('Other atypical taxes',11.0,22.0,'different_definition_RFB_JanNov','RFB gross corporate atypicals, real Nov prices; prior IFI net tax classification differs; no mechanical substitution')
 ]])
seasonalt=(m.a.loc[[k for k in m.mapping if k!='Dividends'],'seasonal YTD']-m.a.loc[[k for k in m.mapping if k!='Dividends'],'RTN anchor+delta']).sum()
assert math.isclose(seasonalt,31.453787804792125,abs_tol=1e-7)
sc=[]
def scenario(name,d,desc):
    sc.append(dict(scenario=name,dec_primary_brl_bn=n(d),full_year_primary_brl_bn=n(d-47.04),delta_to_house_annual_brl_bn=n(d-47.04+41.001),assumption=desc))
scenario('CGU-informed base',bal,'Selected revenue same-cutoff bridge; fuel midpoint; ordinary spend seasonal midpoint')
scenario('No additional fuel payments',bal+3.15,'Dec fuel stays 31.4; other items unchanged')
scenario('Remaining fuel appropriation paid',bal-3.15,'Dec fuel rises to 37.7; other items unchanged')
scenario('Discretionary recent median',bal+m.g['Discretionary']-m.recent(145),'Use Aug-Oct median yoy ratio in place of midpoint')
scenario('Discretionary Jan-Oct ratio',bal+m.g['Discretionary']-m.yproj(145),'Use Jan-Oct aggregate yoy ratio')
scenario('Alternative ordinary revenue seasonal',bal+seasonalt,'Replace selected matched ordinary receipt rows with RTN Dec25 scaled by Jan-Oct yoy ratio; dividend/export unchanged')
save('sensitivity.csv',sc)
save('validation.csv',[
 dict(check='revenue_component_sum',value_brl_bn=n(sum(x['dec2026_scenario_brl_bn'] for x in rows if x['block']=='revenue' and x['row_type']=='component')-m.gross),status='pass (rounding <1e-5)'),
 dict(check='expense_component_sum',value_brl_bn=n(sum(x['dec2026_scenario_brl_bn'] for x in rows if x['block']=='expenditure' and x['row_type']=='component')-m.ex),status='pass (rounding <1e-5)'),
 dict(check='Dec25 pseudo-backtest: selected ordinary receipt lines CGU bridge error',value_brl_bn=n(sum(m.previous_errors.values())),status='low confidence; not full-model backtest'),
 dict(check='Jan-Nov reported primary less rounded revenue-minus-expenditure',value_brl_bn=n(-47.04-((m.ytd(62,2026)+193.3)-(m.ytd(63,2026)+202.4))),status='rounding/vintage bridge; use reported primary for annual scenario')
])
print('Published tables: ',len(rows),'rubric rows; arithmetic validated.')
