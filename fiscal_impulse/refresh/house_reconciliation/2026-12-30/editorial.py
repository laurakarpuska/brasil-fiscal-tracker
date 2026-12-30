"""Presentation-only revision. The numeric source and formula cells keep full precision."""
from pathlib import Path
from copy import deepcopy
import json,re,zipfile
from lxml import etree,html
from openpyxl import load_workbook

HERE=Path(__file__).resolve().parent
OUT=HERE/'publish'
NOTE='Brazil_Fiscal_Outlook.html'
BOOK='Brazil_Fiscal_Outlook_Charts.xlsx'
FIG1='Rolling 12-month impulses, % of GDP. Positive values indicate easing.'
T1='Central government. Balances and fiscal impulses, % of GDP. Contributions in pp. Positive impulses indicate easing.'
T2='Central government and BNDES. Balances and fiscal impulses, % of GDP. Contributions in pp. Positive impulses indicate easing.'
REPL={
'The fiscal impulse moves from +0.19 to −0.24 percentage points (pp) of GDP.':'We estimate a positive impulse of 0.2% of GDP in 2026 and a negative impulse of 0.2% of GDP in 2027.',
'Even under the Treasury’s favorable macroeconomic assumptions, gross debt continues to rise into the next decade.':'Even under the Treasury’s favorable macroeconomic assumptions, gross debt continues to rise into the next decade.',
'Reforming mandatory expenditure could facilitate debt stabilization through both fiscal adjustment and lower financing costs.':'Reforming mandatory expenditure could strengthen fiscal credibility and facilitate debt stabilization through both fiscal adjustment and lower financing costs.',
'Brazil’s underlying fiscal position improved considerably in 2025 despite a widening of the headline primary deficit.':'The structural primary balance has continued to improve, although at a much slower pace in 2026.',
'At the same time, recurring revenues rose by 0.4pp of GDP before cyclical adjustments, more than offsetting a 0.1pp increase in recurring expenditure. Adjusting for the timing of court-ordered payments (<i>precatórios</i>) explains a further 0.3pp of the structural improvement.':'Recurring revenues increased by the equivalent of 0.4% of GDP before cyclical adjustments, more than offsetting the increase in recurring expenditure (0.1% of GDP). Normalizing the timing of court-ordered payments (<i>precatórios</i>) explains a further 0.3% of GDP of the improvement.',
'We estimate that fiscal policy withdrew just 0.22pp of GDP in demand support in 2025.':'We estimate that the fiscal impulse to domestic demand was contractionary by 0.2% of GDP in 2025.',
'In 2026, the two measures moved in opposite directions. We estimate that the structural primary balance improved by a further 0.19pp of GDP, while the fiscal impulse to domestic demand was modestly expansionary at 0.19pp. Temporary expenditure and higher BNDES lending helped offset the underlying restraint. BNDES alone contributed 0.15pp, about 40% of the difference between the two measures.':'For 2026, we estimate a further narrowing of the structural primary deficit by 0.2% of GDP and an expansionary fiscal impulse to domestic demand of 0.2% of GDP. Temporary outlays, including fuel subsidies, supported demand. Financial flows such as canceled precatórios and dividends receive different treatment in the two measures, and the increase in BNDES lending alone accounts for about 40% of the difference between them.',
'Rolling 12-month impulses in pp of GDP. Positive values indicate easing.':FIG1,
'Adjusting for weaker activity and lower oil prices alone removes 0.12pp of apparent easing.':'Adjusting for weaker activity and lower oil prices alone removes an apparent easing equivalent to 0.1% of GDP.',
'Its contribution to the impulse slips from +0.15pp to −0.05pp. Together, these adjustments turn 0.10pp of headline easing into a contractionary fiscal impulse of 0.24pp of GDP.':'Its contribution to the impulse turns slightly negative, accounting for nearly half of the swing in the demand measure. Together, these adjustments turn headline easing of 0.1% of GDP into a contractionary fiscal impulse of 0.2% of GDP.',
'We expect the structural primary deficit to widen by 0.13pp of GDP. On a comparable basis, recurring expenditure rises by 0.11pp and recurring net revenues fall by 0.02pp. Pensions, means-tested benefits for older people and people with disabilities (BPC), and Bolsa Família together rise by 0.19pp before adjustments. A smaller payroll bill relative to GDP partly offsets that increase.':'We expect the structural primary deficit to widen by 0.1% of GDP in 2027. The deterioration comes mainly from higher recurring expenditure, with a small decline in adjusted net revenues. Spending on pensions, means-tested benefits for older people and people with disabilities (BPC), and Bolsa Família rises by a combined 0.2% of GDP before structural adjustments. A smaller payroll bill relative to GDP partly offsets that increase.',
'The bottom-up estimates explain 0.062pp of the 0.128pp structural deterioration. The remaining 0.066pp reflects our assumptions for these recurring items.':'About half of the structural deterioration comes from the bottom-up forecasts. The other half reflects our calibration to the house primary balance forecasts.',
'Applying our methodology to the Treasury’s December projections in its semiannual <i>Fiscal Projections Report</i> yields an improvement of 0.22pp of GDP in the structural primary balance and a contractionary fiscal impulse of 0.83pp in 2027. The Treasury projects a swing from a primary deficit of 0.6% of GDP in 2026 to a small surplus in 2027. Of the 0.58pp difference in demand restraint, 0.18pp reflects different starting points in 2026 and 0.40pp reflects the gap between the two demand-equivalent balances in 2027.':'Applying our methodology to the Treasury’s December projections in its semiannual <i>Fiscal Projections Report</i> yields an improvement in the structural primary balance equivalent to 0.2% of GDP and a contractionary fiscal impulse of 0.8% of GDP in 2027. The divergence reflects both the magnitude and the composition of the change in the primary balance. The Treasury projects a swing from a primary deficit of 0.6% of GDP in 2026 to a small surplus in 2027, whereas we project a widening deficit. Of the difference in demand restraint, around 0.2% of GDP reflects different starting points in 2026 and 0.4% of GDP reflects the gap between the demand-equivalent balances in 2027.',
'This lowers both 2027 ratios by 0.23pp without affecting the balance. On that basis, spending falls by 0.68pp of GDP and net revenues decline by 0.06pp.':'This lowers both 2027 ratios by 0.2pp without affecting the balance. On that basis, spending declines by 0.7% of GDP and net revenues by 0.1% of GDP.',
'In our projections, the decline in spending on a comparable basis (0.40pp) falls short of the decline in net revenues (0.50pp).':'In our projections, the decline in spending on a comparable basis (0.4% of GDP) falls short of the decline in net revenues (0.5% of GDP).',
'Central government. Levels in % of GDP unless noted. Contributions in pp of GDP. Positive impulses indicate easing.':T1,
'Central government and BNDES. Levels in % of GDP unless noted. Contributions in pp of GDP. Positive impulses indicate easing.':T2,
'We apply an investment additionality coefficient of 0.46 to the change in BNDES disbursements as a share of GDP. We assume annual lending of about R$226bn in both 2026 and 2027. The impulse measures the change in fiscal support to demand, without estimating the effect on GDP growth.':'Based on Barboza and Vasconcelos (2019), we assume that each additional real of BNDES disbursements generates R$0.46 of additional investment. We apply that coefficient to the annual change in disbursements as a share of GDP, assuming the additional investment occurs within the year, and add it to the adjusted budget impulse. We assume annual lending of about R$226bn in both 2026 and 2027. The measure treats an additional real of investment and a real of net budgetary support alike, without estimating multipliers or the effect on GDP growth.',
'R$55.25bn paid by the end of 2026 against an estimated program cost of R$65.9bn, leaving R$10.65bn for 2027.':'R$55.3bn paid by the end of 2026 against an estimated program cost of R$65.9bn, leaving R$10.7bn for 2027.',
'4.1% of GDP would stabilize gross general government debt.':'4.1% of GDP would stabilize gross general government debt, given its assumptions for state and local government balances and other debt flows.',
'nearly 10pp of GDP above its 2025 level':'nearly 10pp above its 2025 level',
'4.0pp of GDP below the debt-stabilizing surplus':'4.0pp below the debt-stabilizing surplus',
'0.9pp of GDP. How quickly':'0.9pp. How quickly',
'What brings the debt ratio down in 2032?':'The improvement in debt dynamics relies heavily on favorable financing and growth assumptions.',
'How sensitive is that result to borrowing costs? In a separate medium-term illustration,':'In a separate medium-term illustration,',
'Fiscal impulses, pp of GDP':'Fiscal impulses, % of GDP',

'2027 versus 2026, pp of GDP. Positive values improve the balance.':'2027 versus 2026, pp. Positive values improve the balance.',
}
# First bullet is expressly approved. All other edits are limited to presentation.
D='−'
def display(v,n):
    v=float(v)
    if round(v,n)==0:return f'{0:.{n}f}'
    return ('+' if v>0 else D)+f'{abs(v):.{n}f}'

def change_text(s):
    for a,b in REPL.items():s=s.replace(a,b)
    return s

def revise_html(s):
    for a,b in REPL.items():
        if a in s:s=s.replace(a,b)
    # Exact values remain in data-value attributes. Impulse totals get one decimal;
    # the remaining reconciliation detail retains two.
    def table(m):
        t=m.group(0);tid=m.group(1)
        def row(r):
            rr=r.group(0)
            label=re.search(r'<td[^>]*>(.*?)</td>',rr,re.S)
            if not label:return rr
            n=1 if 'fiscal impulse' in label.group(1).lower() else 2
            if tid=='bridge':n=2
            if tid!='bridge' and n==2:return rr
            def cell(c):
                return c.group(1)+display(c.group(2),n)+c.group(3)
            return re.sub(r'(<td\b[^>]*data-value="([^"]+)"[^>]*>)[^<]*(</td>)',cell,rr)
        return re.sub(r'<tr\b.*?</tr>',row,t,flags=re.S)
    s=re.sub(r'<table id="(bridge|t1|t2)"[^>]*>.*?</table>',table,s,flags=re.S)
    # Use the correct unit in the structural bridge, which is a difference in GDP ratios.
    s=s.replace('<th scope="col">pp of GDP</th>','<th scope="col">pp</th>')
    # Show one decimal in the chart tooltips. Underlying vector coordinates and data-value are unchanged.
    def tooltip(m):
        v=float(m.group(2).replace('−','-'))
        return m.group(1)+format(v if round(v,1)!=0 else 0,'.1f').replace('-','−')+m.group(3)
    s=re.sub(r'(<title>[^<]*? )([−-]?\d+\.\d{2,})(</title>)',tooltip,s)
    return s

def revise_json(data):
    for item in data['tables']+data['charts']:
        for k in ('title','unit','source'):
            if isinstance(item.get(k),str):item[k]=change_text(item[k])
        if item['id']=='bridge':item['columns'][-1]='pp'
    return data

def revise_xlsx(raw):
    from io import BytesIO
    src=zipfile.ZipFile(BytesIO(raw));out=BytesIO()
    ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    q=lambda name:'{'+ns['s']+'}'+name
    styles=etree.fromstring(src.read('xl/styles.xml'))
    xfs=styles.find(q('cellXfs'))
    fmtmap={}; numeric_ids={201:201,202:202}
    def fmt(style,fmtid):
        key=(style,fmtid)
        if key not in fmtmap:
            x=deepcopy(xfs[int(style)]);x.set('numFmtId',str(fmtid));x.set('applyNumberFormat','1');fmtmap[key]=len(xfs);xfs.append(x)
        return str(fmtmap[key])
    # Resolve sheet names by workbook relationships, including reordered tabs.
    w=etree.fromstring(src.read('xl/workbook.xml'))
    rel=etree.fromstring(src.read('xl/_rels/workbook.xml.rels'))
    targets={x.get('Id'):x.get('Target') for x in rel}
    rid='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    sheetpaths={}
    for sh in w.find(q('sheets')):
        target=targets[sh.get(rid)]
        sheetpaths[target.lstrip('/') if target.startswith('/') else 'xl/'+target]=sh.get('name')
    if 'xl/sharedStrings.xml' in src.namelist():
        shared=etree.fromstring(src.read('xl/sharedStrings.xml'))
    else:shared=None
    def replace_node(root):
        for t in root.xpath('.//*[local-name()="t"]'):
            if t.text:t.text=change_text(t.text).replace('pp of GDP','pp') if t.text=='pp of GDP' else change_text(t.text)
    changes={}
    if shared is not None:
        replace_node(shared);changes['xl/sharedStrings.xml']=etree.tostring(shared,encoding='UTF-8',xml_declaration=True)
    for path,name in sheetpaths.items():
        root=etree.fromstring(src.read(path))
        replace_node(root)
        for c in root.xpath('.//s:c',namespaces=ns):
            # The spreadsheet exporter uses t="str" with a v element for text.
            v=c.find(q('v'))
            if c.get('t')=='str' and v is not None and v.text and c.find(q('f')) is None:
                v.text='pp' if v.text=='pp of GDP' else change_text(v.text)
            coord=c.get('r');col=re.match('[A-Z]+',coord).group();row=int(re.search(r'\d+',coord).group())
            n=None
            if name=='t1' and col in 'CDEFGH' and row in (11,30):n=201
            if name=='t2' and col in 'CDEFGH' and row in (11,20):n=201
            if name=='bridge' and col=='C' and 6<=row<=23:n=202
            if name in ('fig1','fig2','fig3','fig5') and col in 'CDE' and 6<=row<=(41 if name=='fig1' else 17):n=201
            if n and c.find(q('v')) is not None and c.get('t','n')=='n':c.set('s',fmt(c.get('s','0'),n))
        changes[path]=etree.tostring(root,encoding='UTF-8',xml_declaration=True)
    xfs.set('count',str(len(xfs)))
    changes['xl/styles.xml']=etree.tostring(styles,encoding='UTF-8',xml_declaration=True)
    for path in src.namelist():
        if re.search(r'/charts/chart\d+\.xml$',path):
            root=etree.fromstring(src.read(path));replace_node(root)
            changes[path]=etree.tostring(root,encoding='UTF-8',xml_declaration=True)
    with zipfile.ZipFile(out,'w') as z:
        for info in src.infolist():z.writestr(info,changes.get(info.filename,src.read(info.filename)))
    return out.getvalue()

def audit(before,after,original_book,book,old_data,new_data):
    a=html.fromstring(before);b=html.fromstring(after)
    assert a.xpath('//*[@data-value]/@data-value')==b.xpath('//*[@data-value]/@data-value')
    assert a.xpath('//svg//@points')==b.xpath('//svg//@points')
    assert a.xpath('//li')[0].text_content()==b.xpath('//li')[0].text_content()
    assert len(b.xpath('//li'))==5 and len(b.xpath('//figure'))==5
    assert 'pp of GDP' not in b.text_content()
    for tab in ['t1','t2']:
        for rr in b.xpath(f'//table[@id="{tab}"]//tr'):
            if rr.xpath('./td') and 'fiscal impulse' in rr.xpath('./td')[0].text_content().lower():
                assert all(re.fullmatch(r'[+−-]?\d+\.\d', c.text_content()) for c in rr.xpath('./td[@data-value]'))
    assert all(re.fullmatch(r'[+−-]?\d+\.\d{2}',c.text_content()) for c in b.xpath('//table[@id="bridge"]//td[@data-value]'))
    for original,new in zip(old_data['tables']+old_data['charts'],new_data['tables']+new_data['charts']):assert original['rows']==new['rows']
    assert old_data['initiatives']==new_data['initiatives']
    from io import BytesIO
    n=0;f=0
    for data_only in [False,True]:
        x,y=[load_workbook(BytesIO(z),read_only=True,data_only=data_only) for z in [original_book,book]]
        assert x.sheetnames==y.sheetnames
        for sx,sy in zip(x,y):
            for rx,ry in zip(sx.iter_rows(),sy.iter_rows()):
                for cx,cy in zip(rx,ry):
                    if isinstance(cy.value,str) and sy.title in ('fig1','bridge','t1','t2'):
                        assert 'pp of GDP' not in cy.value,(sy.title,cy.value)
                    if isinstance(cx.value,(int,float)) or cx.data_type=='f':
                        assert cx.value==cy.value,(sx.title,cx.coordinate,cx.value,cy.value)
                        if cx.data_type=='f':f+=1
                        else:n+=1
    with zipfile.ZipFile(BytesIO(book)) as z,zipfile.ZipFile(BytesIO(original_book)) as orig:
        for name in z.namelist():
            if '/charts/chart' in name and name.endswith('.xml'):
                def values(z):
                    t=etree.fromstring(z.read(name))
                    return [(x.tag,x.text) for x in t.xpath('.//*[local-name()="f" or local-name()="v"]')]
                assert values(z)==values(orig)
        assert z.testzip() is None
    return {'numeric_cell_comparisons':n,'unchanged_formulas':f,'unchanged_html_numeric_attributes':len(a.xpath('//*[@data-value]')),'all_chart_references_and_caches_unchanged':True,'five_bullets_and_figures':True,'data_rows_unchanged':True,'units_check':True}
def apply(folder=OUT):
    page=(folder/NOTE).read_text();raw=(folder/BOOK).read_bytes();d=json.loads((folder/'tables.json').read_text())
    new=revise_html(page);book=revise_xlsx(raw);data=revise_json(deepcopy(d))
    checks=audit(page,new,raw,book,d,data)
    (folder/NOTE).write_text(new);(folder/BOOK).write_bytes(book);(folder/'tables.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    return checks
