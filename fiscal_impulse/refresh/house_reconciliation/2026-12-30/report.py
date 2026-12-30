"""Amend the dated research note, keeping the signed fiscal data intact."""
from pathlib import Path
from html import escape as esc
import re, json
from copy import deepcopy
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"2026-12-29"/"publish"
OUT=HERE/"publish"
NOTE="Brazil_Fiscal_Outlook.html"
BOOK="Brazil_Fiscal_Outlook_Charts.xlsx"
COLOR=['#193F60','#00827B','#C58542','#8BA8BD','#86516B']
TAGS=['Taxes and tax breaks','Spending rules and flexibility','Fiscal institutions and rules','Administration and temporary measures','Spending increases and financing']
TITLE='Figure 4. Fiscal initiatives by type and outcome'
SUB='Number of initiatives by announcement year. The last row shows the December package included in 2026.'
SOURCE=('Sources · Fiscal initiatives tracker, Ministry of Finance, Congress and enacted legislation through December 30, 2026. '
        'November 16 register plus the December 7 package. IFI, December report, Table 6. Each mechanism counts once. '
        'Adoption includes partial enactments and measures taken under existing authority. Direct changes affect federal pay, benefit amounts, indexation or eligibility. '
        'Each entry has equal weight, regardless of its fiscal impact.')
def require(ok,msg):
    if not ok: raise ValueError(msg)
def swap(txt,before,after,n=1):
    require(txt.count(before)==n,'Baseline changed at '+before[:80])
    return txt.replace(before,after)
def svg(data):
    # Horizontal stacked bars with an aligned outcome table. No separate scale for the subset.
    width,height=982,333
    max_n=max(r['announced'] for r in data)
    step=5 if max_n<=40 else 10
    end=((max_n+step-1)//step)*step
    scale=371/end
    out=[f'<svg id="fig4" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title4 desc4" xmlns="http://www.w3.org/2000/svg" font-family="Arial, sans-serif"><title id="title4">{TITLE}</title>',
         '<desc id="desc4">Bar length shows all initiatives announced, divided by type. The columns show adoption and changes to mandatory spending by direction.</desc>']
    def text(x,y,t,size=13,anchor='start',color='#213C51',bold=False,attrs=''):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{700 if bold else 400}" {attrs}>{esc(str(t))}</text>')
    def rect(x,y,w,h,c,attrs=''):
        out.append(f'<rect x="{x:.3f}" y="{y}" width="{w:.3f}" height="{h}" fill="{c}" {attrs}/>')
    for (x,y),l,c in zip([(4,6),(210,6),(467,6),(4,29),(331,29)],TAGS,COLOR):
        rect(x,y,12,12,c);text(x+19,y+11,l,13)
    rect(0,55,982,48,'#edf3f6')
    text(8,86,'Cohort',13,bold=True);text(111,86,'Initiatives by type',13,bold=True)
    text(537,86,'Announced',13,'middle',bold=True);text(627,75,'Passed',13,'middle',bold=True);text(627,92,'Congress',13,'middle',bold=True);text(710,86,'Adopted',13,'middle',bold=True)
    text(865,74,'Mandatory spending',13,'middle',bold=True)
    for x,l in zip([784,860,939],['Changed','Lower','Higher']):text(x,93,l,12,'middle',bold=True)
    rect(0,264,982,40,'#edf6f5')
    for t in range(0,end+1,step):
        x=111+scale*t
        rect(x,103,.85,201,'#CEDBE3');text(round(x,2),322,t,12,'middle','#536b7d')
    for i,row in enumerate(data):
        y=124+i*40
        text(8,y+5,row['label'],14,color='#006B64' if i==4 else '#1D405C',bold=True)
        x=111
        for j,c in enumerate(COLOR):
            n=row['mix'][j]; w=n*scale
            rect(x,y-11,w,22,c,f'data-value="{n}" data-kind="{j}"')
            out[-1]=out[-1].replace('/>',f'><title>{TAGS[j]} · {n}</title></rect>')
            if w>=10:text(round(x+w/2,2),y+4,n,11 if w<16 else 12,'middle','#FFFFFF' if j in (0,1,4) else '#112A3D',True)
            x+=w
        for k,(x,key) in enumerate(zip([537,627,710,784,860,939],['announced','congress','adopted','direct','lower','higher'])):
            text(x,y+5,row[key],15,'middle',['#163E65','#163E65','#163E65','#006B64','#006B64','#86516B'][k],k<4,f'data-value="{row[key]}"')
    out.append('</svg>')
    return ''.join(out)
def build_note(model):
    data=model['cohorts'];tot=model['all'];dec=data[-1];st=model['decisions']
    judicial=float(model['scores'][1]['ifi_2027_bn'])
    intro=(f'<p><strong>Will the December package slow mandatory spending?</strong> Congress approved {dec["adopted"]} of the {dec["announced"]} initiatives '
           'we identify in the government’s December package, some in modified form. The package left benefit indexation and statutory income thresholds unchanged. '
           f'Tighter procedures for awarding benefits in court could still save R${judicial:.1f}bn in 2027, according to the IFI. '
           'When the debt ratio rises, the new payroll cap limits increases to inflation but exempts existing legal obligations, court rulings and replacement hiring.</p>')
    lower=("zero","one","two","three","four","five")[tot["lower"]]
    body=(f'<p>Of the {tot["announced"]} initiatives we track since 2023, {tot["adopted"]} were adopted in full or in part. '
          f'Only {lower} tightened the rules governing recurring mandatory spending, all announced in 2024. '
          'Capping real minimum wage growth also restrains increases in the pension floor and the BPC. '
          'The other two measures narrowed eligibility for the wage bonus and restricted deductions in the BPC means test. '
          'Federal pay increases and higher Bolsa Família benefits raised the spending base.</p>')
    chart='<figure class="policy"><h3>'+TITLE+'</h3><p class="caption">'+SUB+'</p>'+svg(data)+'<figcaption class="caption">'+SOURCE+'</figcaption></figure>'
    # Preserve an accessible table on mobile and for readers who need exact values.
    cols=['Cohort',*TAGS,'Announced','Passed Congress','Adopted','Direct','Lower','Higher']
    rows=[[r['label'],*r['mix'],r['announced'],r['congress'],r['adopted'],r['direct'],r['lower'],r['higher']] for r in data]
    table='<details class="register"><summary>Figure 4 data and definitions</summary><div class="tablewrap" tabindex="0"><table id="initiatives"><thead><tr>'+''.join('<th>'+esc(x)+'</th>' for x in cols)+'</tr></thead><tbody>'
    for r in rows:table+='<tr>'+''.join('<td>'+esc(str(c))+'</td>' for c in r)+'</tr>'
    table+=(f"""</tbody></table></div><p class="caption">Of the December proposals, {st['enacted']} retained their core design, {st['modified']} were modified, {st['partial']} were partly adopted and {st['dropped']} were dropped. Congressional passage and adoption overlap. Adoption includes executive measures, court rulings and scheduled tax changes. The budget guidelines bill passed Congress but still awaited presidential assent at the cutoff. """
            'Lower and higher refer to the prior rule. A tighter rule need not lower nominal expenditure. '
            'The December row excludes measures already recorded under Complementary Law 239 and three provisions outside the December 7 announcement. '
            'The 2025–26 pay agreement is dated to 2024. The defense and Social Fund exemptions are dated to 2025. '
            'Coverage is selective. More detailed coding of the December package accounts for much of the increase in 2026. The count is separate from our two measures of fiscal impulse.</p></details>')
    old=json.loads((BASE/'tables.json').read_text())
    exhibits=deepcopy(old)
    f1=exhibits['charts'][0]; f5=exhibits['charts'][-1]
    caption=('Monthly fiscal tracker, December 29 vintage. Dashed lines show November Treasury cash flows and our December forecast. '
             'BNDES flows after September are estimates.')
    page=(BASE/NOTE).read_text()
    page=swap(page,'29 DECEMBER 2026','30 DECEMBER 2026')
    page=swap(page,f1['source'],caption)
    page=swap(page,'id="fig4"','id="fig5"')
    page=swap(page,'Figure 4. Federal public debt maturities','Figure 5. Federal public debt maturities',2)
    page=swap(page,'<p>The scope for achieving',intro+'\n'+chart+'\n'+table+'\n'+body+'\n<p>The scope for achieving')
    page=swap(page,'</style>','.policy svg{margin:12px 0 0}.register{margin:0 0 18px}.register summary{font:600 13px Arial,sans-serif;color:#18516b;cursor:pointer}.register table{min-width:880px}.register th{font-size:11px}@media(max-width:660px){.policy{overflow-x:auto}.policy svg{min-width:660px}}@media print{.register{display:none}}</style>')
    f1['source']=caption;f5['id']='fig5';f5['title']=f5['title'].replace('Figure 4.','Figure 5.')
    exhibits['charts'].insert(3,dict(id='fig4',title=TITLE,kind='composition_and_outcomes',unit=SUB,source=SOURCE,columns=cols,rows=rows))
    exhibits['initiatives']=model
    require(page.count('<figure')==5 and page.count('<li>')==5 and '<script' not in page,'note structure')
    require(len(re.findall('id="fig[1-5]"',page))==5,'IDs')
    require([int(v) for v in re.findall('data-value="([0-9]+)"',svg(data))]==[v for row in rows for v in row[1:]],'policy figure')
    for tag in ('table','svg'):
        for t in re.findall('<'+tag+' .*?</'+tag+'>',(BASE/NOTE).read_text(),re.S):
            require(t.replace('id="fig4"','id="fig5"').replace('Figure 4.','Figure 5.') in page,'changed original exhibit')
    (OUT/NOTE).write_text(page)
    (OUT/'tables.json').write_text(json.dumps(exhibits,ensure_ascii=False,indent=2)+'\n')
    return exhibits
