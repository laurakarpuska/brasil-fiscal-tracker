"""Render the reader's 29 December 2026 note from the reconciled monthly model.

The dated template contains wording, dates, layout and exhibit positions only.
The HTML and editable chart workbook share all nine exhibits through tables.json.
Only Python standard library modules required.
"""
from pathlib import Path
from html import escape
import csv
import json
import math
import re
import sys

HERE = Path(__file__).resolve().parent
# Prior comparisons reported in the original review. None enters the forecast.
COMPARATORS = {
    'ifi_fuel': 21, 'fuel_total': 65.9,  # refresh/review/fuel_carryover_evidence.csv, IFI RAF119 pp.41,44–45
    'rfb': 22,  # refresh/source_snapshots/2026-12-29/rfb.txt, p.4, gross before netting
    'previous_div': 32.2,  # refresh/config/assumptions.json, pre-November 2026E Own
}
HEAD = ['Item', '2024A', '2025A', '2026E Own', '2027E Own', '2026E STN', '2027E STN']
BASE = ['Nominal GDP (R$bn)', 'Net primary revenues (% of GDP)', 'Primary expenditure (% of GDP)',
        'Accounting and rounding (% of GDP)¹', 'Headline primary balance (% of GDP)',
        'Headline fiscal impulse', 'Economic cycle', 'Oil price cycle']
STRUCT = BASE + [
    'Temporary oil export tax', 'Other atypical taxes', 'Special tax installments',
    'Temporary fuel tax relief', 'Canceled precatórios', 'Dividend deviation from recurring reference',
    'Judicial deposits', 'Unclaimed balances', 'Concessions', 'Other temporary revenue',
    'Extraordinary expenditure', 'Election expenditure', 'Financial aid to states', 'Other temporary spending',
    'Precatórios calendar normalization', 'Structural primary balance (% of GDP)', 'Structural fiscal impulse']
DEMAND = BASE + ['Cash-basis reconciliation', 'All dividends', 'Canceled precatórios, cash basis',
                 'Other net financial flows', 'BNDES credit contribution',
                 'Demand-equivalent balance (% of GDP)', 'Fiscal impulse to domestic demand']
BRIDGE = ['Social security contributions', 'Corporate income taxes (IRPJ and CSLL), gross',
          'Personal income tax and withholding taxes', 'Consumption taxes and financial transactions tax (IOF)',
          'Net revenues from natural resources', 'Other net revenues and transfers, including the IPI adjustment',
          'Economic cycle, oil prices and temporary revenues', 'Adjusted net revenues',
          'Pension benefits', 'Federal payroll', 'Means-tested benefits (BPC)',
          'Federal education fund transfers (Fundeb)', 'Bolsa Família',
          'Health and education, selected mandatory and discretionary programs',
          'Other expenditure, including temporary items and the IPI adjustment',
          'Removal of temporary expenditure and payment calendar adjustment',
          'Adjusted expenditure', 'Change in the structural primary balance']


def check(ok, message):
    if not ok:
        raise ValueError('Note validation: ' + message)


def same(a, b, message, tol=1e-6):
    check(abs(a-b) < tol, f'{message} ({a} vs {b})')


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def annual_table(path, labels):
    raw = read(path)
    nums = [[None if str(v).lower() in ('nan', '', 'none', 'na', '—') else float(v)
             for v in list(r.values())[1:]] for r in raw]
    if len(nums) == len(labels) + 1:
        check(all(abs(n or 0) < 1e-7 for n in nums.pop()), path.name + ' totals')
    check(len(nums) == len(labels) and all(len(r) == 6 for r in nums), path.name + ' shape')
    check(list(raw[0].keys())[1:] == [x.replace('STN','Treasury') for x in HEAD[1:]],
          'annual scenario columns')
    for i, prev in enumerate((None, 0, 1, 2, 1, 4)):
        same(nums[1][i]-nums[2][i]+nums[3][i], nums[4][i], 'primary')
        if prev is not None:
            same(nums[-2][prev]-nums[-2][i], nums[-1][i], 'impulse from balances')
            same(sum(row[i] for row in nums[5:-2]), nums[-1][i], 'impulse from components')
    return nums


def exhibit(identifier, title, unit, source, columns, rows, totals=(), **extra):
    check(all(len(r) == len(columns) for r in rows), identifier + ' dimensions')
    return dict(id=identifier, title=title, unit=unit, source=source, columns=columns,
                rows=rows, totals=list(totals), **extra)


def fiscal_data(folder):
    a = annual_table(folder/'Table_1_structural.csv', STRUCT)
    b = annual_table(folder/'Table_2_demand.csv', DEMAND)
    check(a[:8] == b[:8], 'Tables 1 and 2 disagree on common entries')
    annual = read(folder/'annual.csv')
    def year(i):
        matched = [x for x in annual if x['scenario'] == HEAD[1+i].replace('STN','Treasury')]
        check(len(matched) == 1, 'annual vintage for ' + HEAD[1+i])
        r = matched[0]
        same(float(r['gdp']),a[0][i], 'annual GDP')
        for k, v in [('rev', a[1][i]), ('expense', a[2][i]), ('primary', a[4][i]),
                     ('struct', a[-2][i]), ('demand', b[-2][i])]:
            same(100*float(r[k])/a[0][i], v, HEAD[1+i] + ' ' + k)
        return {k:float(v) for k,v in r.items() if v and k not in {'month','status','scenario'}}
    p, q, x, y, s, t = map(year, range(6))
    by_key = {(r['block'], r['rubric'], int(r['year'])):r for r in read(folder/'annual_by_rubric.csv')}
    def get(f, k, yr, col='annual'):
        return float(by_key[f, k, yr][col])
    def change(f, *keys):
        return sum(100*(get(f,k,2027)/y['gdp']-get(f,k,2026)/x['gdp']) for k in keys)
    def exp(*ks):
        return -change('expenditure', *ks)
    def rev(*ks):
        return change('revenue', *ks)
    r = [rev('rgps'), rev('irpj_csll'), rev('ir_total')-rev('irpj'),
         rev('vat_iof_combined'), rev('natural_resources_net')]
    e = [exp('rgps'), exp('personnel'), exp('bpc'), exp('fundeb'), exp('bolsa_familia'),
         exp('flow_health','flow_education','disc_health','disc_education')]
    ipi = get('expenditure','ipi_is_compensation',2027)
    same(ipi, y['reclass'], 'IPI reclassification')
    comp_r = rev('net')-100*ipi/y['gdp']
    comp_e = exp('total')+100*ipi/y['gdp']
    same(comp_r+comp_e, -a[5][3], 'comparable headline change')
    # The "other" lines aggregate all remaining published categories. Each line is shown
    # before adjustments. Then remove cycle, oil and temporary receipts on the revenue
    # side, and temporary outlays and payment-calendar effects on the spending side.
    r += [comp_r-sum(r), -sum(v[3] for v in a[6:18])]
    e += [comp_e-sum(e), -sum(v[3] for v in a[18:-2])]
    deterioration = -(sum(r)+sum(e))
    same(deterioration, a[-1][3], 'structural bridge')
    for key,val in [('recurring_revenue', sum(r)), ('recurring_expense', -sum(e))]:
        same(val, 100*(y[key]/y['gdp'] - x[key]/x['gdp']), 'recurring contribution ' + key)
    def increments(yr, d):
        def gap(f,k):
            return get(f,k,yr)-get(f,k,yr,'bottom_up')
        tax,rgps,bpc = -gap('revenue','net'),gap('expenditure','rgps'),gap('expenditure','bpc')
        base = get('expenditure','total',yr,'bottom_up')-get('revenue','net',yr,'bottom_up')
        same(base+tax+rgps+bpc, -d['primary'], 'calibration ' + str(yr), 5e-6)
        return base,tax,rgps,bpc,100*(tax+rgps+bpc)/d['gdp']
    base26,tax26,rgps26,bpc26,inc26 = increments(2026,x)
    base27,tax27,rgps27,bpc27,inc27 = increments(2027,y)
    start = b[-2][2]-b[-2][4]
    end = b[-2][5]-b[-2][3]
    same(start+end, b[-1][3]-b[-1][5], 'demand gap')
    def temp(d):
        keys = 'export atyp install relief cancel divdev deposits balances concessions other_rev'
        return 100*sum(d[k] for k in keys.split())/d['gdp']
    def credit(d):
        return 100*d['credit']/d['gdp']
    beta = json.loads((folder/"policy.json").read_text())["beta"]
    same(beta*(credit(x)-credit(q)), b[12][2], "BNDES 2026 contribution")
    same(beta, .46, 'BNDES additionality', 1e-5)
    same(beta*(credit(y)-credit(x)), b[12][3], 'BNDES impulse', 1e-5)
    stn_reclass = 100*t['reclass']/t['gdp']
    v = dict(COMPARATORS,
             def24=-a[4][0], def25=-a[4][1], def26=-a[4][2], def27=-a[4][3],
             sdef24=-a[-2][0], sdef25=-a[-2][1], temp24=temp(p), temp25=temp(q),
             rec25=a[1][1]-a[1][0]-temp(q)+temp(p),
             spend25=a[2][1]-a[2][0]+sum(row[1] for row in a[18:22]),
             cal25=-a[22][1], drag25=-b[-1][1], tight26=-a[-1][2],
             dem26=b[-1][2], dem27=b[-1][3], credit26=b[12][2], credit27=b[12][3],
             credit_share=100*b[12][2]/(b[-1][2]-a[-1][2]), cycle_oil27=-b[6][3]-b[7][3],
             headline27=b[5][3], drag27=-b[-1][3], ease27=deterioration,
             spend27=-sum(e), rev27=-sum(r), benefits27=-e[0]-e[2]-e[4],
             base26=base26,base27=base27,tax26=tax26,tax27=tax27,rgps26=rgps26,
             rgps27=rgps27,bpc26=bpc26,bpc27=bpc27,inc27=inc27-inc26,
             base27change=deterioration-inc27+inc26,ipi=ipi,stn_ipi=t['reclass'],
             stn_tight=-a[-1][5],stn_drag=-b[-1][5],stn_def=-a[4][4],diff=start+end,
             start=start,end=end,stn_reclass=stn_reclass,
             stn_e=a[2][4]-a[2][5]+stn_reclass,stn_r=a[1][4]-a[1][5]+stn_reclass,
             comp_r=-comp_r,comp_e=comp_e,atyp=x['atyp'],beta=beta,credit_bn=x['credit'],
             fuel26=COMPARATORS['fuel_total']-y['extra'],fuel27=y['extra'],
             div26=x['div'],div27=y['div'],divdev=x['divdev'],divbench=x['div']-x['divdev'],
             cancel=x['cancel'],claimcash=x['claimcash'],cal=y['cal'])
    # Stop on a change of economic interpretation. This text is dated, not a perpetual forecast.
    check(all(v[k] > 0 for k in ('rev27','spend27','ease27','inc27','base27change',
          'dem26','drag27','stn_drag','stn_tight','drag25','tight26','start','end','benefits27')),
          'review the narrative for changed signs')
    check(.42 < (v['credit26']-v['credit27'])/(v['dem26']-v['dem27']) < .5,
          'review BNDES share of swing')
    check(round(x['credit']) == round(y['credit']), 'review BNDES lending assumption')
    method = exhibit('method','How the structural balance and the fiscal impulse differ',
        'Treatment by measure','Fiscal tracker methodology',
        ['Adjustment','Structural primary balance','Fiscal impulse to domestic demand'],
        [['Economic cycle','Adjusted','Adjusted'],['Oil price cycle','Adjusted','Adjusted'],
         ['Temporary taxes','Removed','Retained'],['Temporary expenditure','Removed','Retained'],
         ['Payment calendar','Normalized','Cash payment date'],
         ['Dividends','Extraordinary component removed','All dividends removed'],
         ['Other identified financial transactions','Removed if non-recurring','Removed'],
         ['BNDES credit','Excluded',f'{100*beta:.0f}% of the change in disbursements relative to GDP']])
    bridge = exhibit('bridge','What drives the change in the structural primary balance?',
        '2027 versus 2026, pp of GDP. Positive values improve the balance.',
        'November RTN, calibrated forecast and our calculations. IPI compensation deducted from both sides.',
        ['Contribution to the change in the structural primary balance','pp of GDP'],
        [[k,n] for k,n in zip(BRIDGE, r+[sum(r)]+e+[sum(e),-deterioration], strict=True)],(7,16,17))
    def summary(key, name, labels, data, scope, source):
        return exhibit(key,name,scope+'. Levels in % of GDP unless noted. Contributions in pp of GDP. Positive impulses indicate easing.',
            source,HEAD,[[k]+row for k,row in zip(labels,data,strict=True)],(4,5,len(data)-2,len(data)-1))
    t1 = summary('t1','Table 1. From the primary balance to the structural fiscal impulse',STRUCT,a,
                 'Central government','Treasury, BCB, SPE, IFI, Receita Federal and our estimates.')
    t2 = summary('t2','Table 2. Measuring the fiscal impulse to domestic demand',DEMAND,b,
                 'Central government and BNDES','As in Table 1, BNDES and Barboza and Vasconcelos (2019). ¹ As in Table 1.')
    return [method,bridge,t1,t2],v,y,t


def figures(folder, debt):
    monthly = []
    for r in read(folder/'rolling.csv'):
        if 'treasury' in r['scenario'].lower() or 'stn' in r['scenario'].lower():
            continue
        if '2024-01' <= r['period'] <= '2026-12':
            monthly.append([r['period']]+[float(r[n+'_impulse_pp']) for n in ('headline','structural','demand')])
    monthly.sort()
    check([r[0] for r in monthly] == [f'{y}-{m:02}' for y in (2024,2025,2026) for m in range(1,13)], 'rolling dates')
    years = debt['debt']
    return [
        exhibit('fig1','Figure 1. Underlying fiscal adjustment versus demand impulse',
                'Rolling 12-month impulses in pp of GDP. Positive values indicate easing.',
                'Monthly fiscal tracker. Dashed lines show November Treasury cash flows pending central bank data and '
                'our December forecast. BNDES flows after September are estimates.',
                ['Month','Headline','Structural','Demand incl. BNDES'],monthly,kind='line'),
        exhibit('fig2','Figure 2. Gross general government debt','% of GDP. Both paths are Treasury projections.',
                'Treasury, December 2026 Fiscal Projections Report, Tables 26 and 28. '
                'The initial path excludes additional measures. Debt ratios use revised GDP. Primary balances use the November GDP vintage.',
                ['Year','Treasury reference','Treasury initial'],
                [[str(i['year']),i['reference'],i['initial']] for i in years],kind='line'),
        exhibit('fig3','Figure 3. The primary surplus needed to stabilize public debt',
                'Central government primary balances, % of GDP.',
                'Treasury, December 2026 Fiscal Projections Report, Tables 24 and 32. The required surplus keeps gross general '
                'government debt stable as a share of GDP under Treasury assumptions for other public sector flows.',
                ['Year','Required for stabilization','Treasury reference scenario'],
                [[str(i['year']),i['required'],i['central_primary']] for i in years if i['year']>=2026],kind='bar'),
        exhibit('fig4','Figure 4. Federal public debt maturities in 2027',
                'R$bn, principal and interest on market-held debt across all indexation types.',
                'Treasury, 2027 Annual Financing Plan, Figure 2. Outstanding as of December 10, 2026. Monthly amounts are rounded.',
                ['Month','Maturities'],[[m['month'],m['amount']] for m in debt['maturities']],kind='bar')]


def funding(debt, own, stn):
    o = debt['other']
    d = {row['year']:row for row in debt['debt']}
    peak = max(d, key=lambda y:d[y]['reference'])
    check(peak == 2031 and d[2032]['required'] < d[2032]['central_primary'], 'review debt peak and surplus crossover')
    prim = [r['primary'] for r in debt['financing']]
    needs = [r['needs'] for r in debt['financing']]
    same(prim[-1], own['primary'], 'house forecast in funding table')
    same(prim[2], stn['primary'], 'Treasury forecast in funding table')
    same(o['ipi_stn'], stn['reclass'], 'Treasury IPI')
    same(o['ipi_house'], own['reclass'], 'Own IPI')
    prim[-1], prim[2] = own['primary'], stn['primary']
    amounts = [needs[0]+prim[0]-p for p in prim]
    for n,m in zip(needs,amounts,strict=True):
        same(n,m,'financing proxy')
    t3 = exhibit('t3','Table 3. 2027 financing needs under alternative primary balance forecasts',
                 'R$bn','Treasury Annual Financing Plan, December Fiscal Projections Report (RPF), congressional budget, IFI and our calculations.',
                 ['R$bn']+[r['scenario'] for r in debt['financing']],
                 [['Primary balance'] + prim,['Net financing needs'] + amounts],(1,))
    req,pb = d[2027]['required'],d[2027]['central_primary']
    req32,pb32 = d[2032]['required'],d[2032]['central_primary']
    gap, above = req-pb, pb32-req32
    debt_ratio, growth, cost = o['debt_ratio'],o['real_growth'],o['real_cost']
    disc = o['discretionary']
    mid_stock, mid_share = sum(o['stock27'])/2, sum(o['float27'])/2
    mid_float = mid_stock*mid_share/100
    delta = (mid_float-o['stock26']*o['float26']/100)*1000
    same(delta, o['floating_change_bn'], 'Selic exposure')
    v = dict(growth26=o['growth_house'][0],growth27=o['growth_house'][1],
             g27=o['growth_stn'][0], g32=o['growth_stn'][1], s27=o['selic_stn'][0],
             s32=o['selic_stn'][1],selic27=o['selic_house'][0],selic28=o['selic_house'][1],
             ceiling=o['stn_ceiling_share'][0],peak_year=peak, peak=d[peak]['reference'],req27=req,pb27=pb,
             above25=d[2036]['reference']-d[2025]['reference'],reference36=d[2036]['reference'],
             initial36=d[2036]['initial'],gap27=gap,above32=above,pb_gain=pb32-pb,swing=gap+above,
             req_fall=req-req32,share=100*(req-req32)/(gap+above),cost=cost,growth=growth,
             debt_ratio=debt_ratio,illustrative=debt_ratio*(cost-growth)/(100+growth),
             sensitivity=debt_ratio/(100+growth),need28=o['measures'][0],need30=o['measures'][2],
             known30=o['identified'][2],missing30=o['measures'][2]-o['identified'][2],disc27=disc['2027'],
             disc30=disc['2030'],disc36=disc['2036'],start_surplus=o['start_surplus'],
             max_surplus=disc['2030']+o['start_surplus'],approved=prim[1],our_def=-prim[-1],ifi_def=-prim[3],
             ifi_gap=o['ifi_gap'],ifi_diff=o['ifi_gap']-prim[1],plan_tn=amounts[0]/1000,proposal=prim[0],
             ours_tn=amounts[-1]/1000,vs_plan=amounts[-1]-amounts[0],vs_budget=amounts[-1]-amounts[1],
             plan=amounts[0],float_due=o['floating_due_bn']/1000,
             concentration=100*sum(i['amount'] for i in debt['maturities'] if i['month'] in ('Mar','Sep'))/o['market_due_bn'],
             float26=o['float26'],float_min=min(o['float27']),float_max=max(o['float27']),mid_stock=mid_stock,
             mid_share=mid_share,float_change=round(delta,-1),mid_float=mid_float,liquidity=o['liquidity_months'])
    return t3,v


def show(n, places, sign=False):
    if n is None:
        return '—'
    v = f'{abs(n):,.{places}f}'
    if round(abs(n), places) == 0:
        return v
    return ('−' if n < 0 else '+' if sign else '') + v


def as_table(t):
    identifier, rows = t['id'], t['rows']
    kind = {'bridge':'box','t1':'annual','t2':'annual','t3':'fund','method':'method'}[identifier]
    html = [f'<div class="tablewrap" tabindex="0"><table id="{identifier}" class="{kind}"><thead><tr>']
    for name in t['columns']:
        name = escape(name).replace('E Own','E<br>Own').replace('E STN','E<br>STN')
        html.append(f'<th scope="col">{name}</th>')
    html.append('</tr></thead><tbody>')
    for i,row in enumerate(rows):
        c = 'total' if i in t['totals'] else ''
        if i == len(rows)-1 and identifier in ('t1','t2','bridge'):
            c = 'highlight'
        html.append(f'<tr class="{c}">')
        for n in row:
            if isinstance(n,str):
                html.append('<td>'+escape(n)+'</td>')
            elif n is None:
                html.append('<td>—</td>')
            else:
                if kind == 'annual':
                    s = show(n, 0 if i==0 else 2, sign=i>2)
                elif kind == 'fund':
                    s = show(n, 1, i==0)
                else:
                    s = show(n, 3, True)
                html.append(f'<td data-value="{n}" title="{show(n,6)}">{s}</td>')
        html.append('</tr>')
    html.append('</tbody></table></div>')
    table = ''.join(html)
    if kind in ('box','method'):
        return table
    title = '<h3>'+escape(t['title'])+'</h3>'
    if kind != 'fund':
        title += '<p class="caption">'+escape(t['unit'])+'</p>'
    return title+table+'<p class="caption"><b>Sources</b> · '+escape(t['source'])+'</p>'


def svg(t):
    """Draw the exact series exported to Excel. No raster assets or network calls."""
    k,rows,cols = t['id'],t['rows'],t['columns']
    bars = t['kind'] == 'bar'
    lo,hi,step = {'fig1':(-3.25,3.25,1),'fig2':(75,100,5),'fig3':(-1,5.7,1),'fig4':(0,695,200)}[k]
    allv = [n for row in rows for n in row[1:]]
    if min(allv)<lo: lo = step*math.floor(min(allv)/step)
    if max(allv)>hi: hi = step*math.ceil(max(allv)/step)
    left,right,bottom,top = 44, 748, 227, 31 if k!='fig4' else 9
    count,series = len(rows),len(cols)-1
    dx = (right-left)/(count if bars else count-1)
    X = lambda i:left+(i+(.5 if bars else 0))*dx
    Y = lambda y:bottom-(y-lo)*(bottom-top)/(hi-lo)
    colors = ['#153f65','#007975','#ad602c']
    if k=='fig1': colors = ['#7a8897','#153f65','#007975']
    if k=='fig2': colors = ['#153f65','#ad602c']
    lines = [f'<svg id="{k}" role="img" aria-label="{escape(t["title"])}" viewBox="0 0 788 257" '
             'xmlns="http://www.w3.org/2000/svg" font-family="Arial, sans-serif">']
    def label(x,y,s,color='#475f73',anchor='middle',size=13,weight=400):
        lines.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" fill="{color}" font-size="{size}" '
                     f'font-weight="{weight}">{escape(s)}</text>')
    def line(x,y,xb,yb,color,width=1,dash=''):
        lines.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{xb:.2f}" y2="{yb:.2f}" '
                     f'stroke="{color}" stroke-width="{width}"{dash}/>')
    for tick in range(math.ceil(lo/step)*step,math.floor(hi/step)*step+1,step):
        line(left,Y(tick),right,Y(tick),'#7290a2' if tick==0 else '#d5e0e7')
        label(left-9,Y(tick)+4,show(tick,0),anchor='end')
    for j,name in enumerate(cols[1:]):
        if series == 1: break
        x = left+j*(210 if series==3 else 315)
        line(x,13,x+24,13,colors[j],9 if bars else 3)
        label(x+32,18,name,colors[j],'start',14,700)
    if not bars:
        for j in range(series):
            groups = [(0, count, '')] if k!='fig1' else [(0,count-2,''),(count-3,count,' stroke-dasharray="6 4"')]
            for start,end,dash in groups:
                pairs = ' '.join(f'{X(i):.2f},{Y(rows[i][j+1]):.2f}' for i in range(start,end))
                lines.append(f'<polyline points="{pairs}" fill="none" stroke="{colors[j]}" '
                             f'stroke-width="{2.2 if k=="fig1" and j==0 else 2.8}" '
                             f'stroke-linejoin="round"{dash}/>')
    for i,row in enumerate(rows):
        x = X(i)
        if k != 'fig1':
            label(x,248,row[0],size=14)
        elif i==0 or row[0].endswith(('-06','-12')):
            label(x,248,{'01':'Jan','06':'Jun','12':'Dec'}[row[0][-2:]]+'-'+row[0][2:4],size=14)
        for j,n in enumerate(row[1:]):
            y = Y(n)
            col = colors[j] if k!='fig4' or row[0] not in ('Mar','Sep') else colors[1]
            data = f'data-value="{n}" data-row="{i}" data-col="{j+1}"'
            tip = f'<title>{escape(row[0])} · {escape(cols[j+1])} {show(n,3 if k=="fig1" else 1)}</title>'
            if not bars:
                r = 3.1 if k=='fig2' or i>=count-2 else 1.7
                lines.append(f'<circle {data} cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{col}">{tip}</circle>')
                if k=='fig2' and (i==count-1 or (j==0 and row[0]=='2031') or (not i and not j)):
                    label(x, y+19 if i<count-1 else y-8, show(n,1),col,size=14,weight=700)
            else:
                w = dx*(.57 if series==1 else .34)
                xc = x+(j-(series-1)/2)*(w+3)
                lines.append(f'<rect {data} x="{xc-w/2:.2f}" y="{min(y,Y(0)):.2f}" width="{w:.2f}" '
                             f'height="{abs(y-Y(0)):.2f}" fill="{col}">{tip}</rect>')
                if k=='fig4' or row[0] in ('2026','2027','2028','2032','2036'):
                    label(xc,y+14 if n<0 else y-6,show(n,1),col,size=12 if k=='fig3' else 13,weight=700)
    return ''.join(lines)+'</svg>'


def as_figure(t):
    return (f'<figure><h3>{escape(t["title"])}</h3><p class="caption">{escape(t["unit"])}</p>'
            +svg(t)+f'<figcaption class="caption">{escape(t["source"])}</figcaption></figure>')


def render(serial):
    context = dict(serial['narrative'])
    context.update({t['id']:as_table(t) for t in serial['tables']})
    context.update({t['id']:as_figure(t) for t in serial['charts']})
    template = (HERE/'reader_template.html').read_text(encoding='utf-8')
    def fill(m):
        value = context[m[1]]
        if isinstance(value,str):
            return value
        return format(value,m[2] or '').replace('-', '−')
    return re.sub(r'\{\{(\w+)(?::([^}]+))?\}\}',fill,template)


def validate_html(html_text, tables_json_object):
    """Compare the saved visible cells, numeric attributes and SVG geometry to their sources."""
    bullets = re.findall(r'<li>(.*?)</li>',html_text,re.S)
    check(len(bullets)==5 and not any(re.search(r'\d', item) for item in bullets[1:]), 'only the approved first bullet may include a year')
    check(bullets[0] == ('Structural fiscal tightening has moderated since 2025, while the fiscal impulse '
                         'to domestic demand has remained relatively modest.'), 'lead bullet')
    check(not re.search(r'(unallocated|Internal review draft|under review|provisionally|\bNaN\b|\{\{\w+|<script|<img|<iframe)',
                        html_text,re.I), 'stale template content, missing data or external asset')
    n = 0
    for t in tables_json_object['tables']+tables_json_object['charts']:
        tag = 'svg' if 'kind' in t else 'table'
        actual = re.findall(f'<{tag} id="{t["id"]}".*?</{tag}>', html_text, re.S)
        check(len(actual)==1, 'missing or duplicate '+t['id'])
        vals = [float(v) for v in re.findall('data-value="([^"]+)"',actual[0])]
        expected = [n for row in t['rows'] for n in row if isinstance(n,(int,float))]
        check(expected == vals, 'numeric data '+t['id'])
        n += len(vals)
        markup = as_figure(t) if 'kind' in t else as_table(t)
        check(markup in html_text, 'displayed data '+t['id'])
    check(html_text == render(tables_json_object), 'narrative differs from model')
    return n


def build(input_dir,output_dir):
    folder,out = Path(input_dir),Path(output_dir)
    out.mkdir(parents=True,exist_ok=True)
    debt = json.loads((HERE/'debt.json').read_text(encoding='utf-8'))
    tables,v,own,stn = fiscal_data(folder)
    t3,dv = funding(debt,own,stn)
    tables.append(t3)
    charts = figures(folder,debt)
    for j,m in ((1,'2025-12'),(2,'2026-12')):
        row = next(r for r in charts[0]['rows'] if r[0]==m)
        for n,val in zip(row[1:],(tables[2]['rows'][5][j+1],tables[2]['rows'][-1][j+1],tables[3]['rows'][-1][j+1]),strict=True):
            same(n,val,'rolling versus annual '+m)
    serial = {'tables':tables,'charts':charts,'narrative':{**v,**dv}}
    text = render(serial)
    n = validate_html(text, serial)
    (out/'tables.json').write_text(json.dumps(serial,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    (out/'Brazil_Fiscal_Outlook.html').write_text(text,encoding='utf-8')
    print(f'Validated {n} observations across {len(tables)} tables and {len(charts)} charts.')
    return serial


if __name__=='__main__':
    build(*sys.argv[1:3])
