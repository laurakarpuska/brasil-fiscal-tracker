from math import isclose
import json,csv,hashlib,os,subprocess,io
from openpyxl import load_workbook
from pathlib import Path
title='Brazil’s Fiscal Outlook: A Near-Neutral Impulse and a Wide Fiscal Gap'
asof="29 December 2026"
urls={
 'rpf':'https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56653_1777987/RPF-dez26.pdf',
 'spe':'https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf',
 'ifi':'https://www12.senado.leg.br/ifi/pdf/raf119_dez2026.pdf',
 'ipea':'https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/12/261215_Nota-12-Siafi.pdf',
 'rfb':'https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf',
 'rardp':'https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56297_1778523/Relatorio_5__bimestre_2026_final.pdf',
 'rt':'https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56352_1822313/boletim_out26.pdf',
 'aug':'https://www12.senado.leg.br/ifi/pdf/raf115_ago2026.pdf',
 'bcb':'https://www.bcb.gov.br/estatisticas/estatisticasfiscais',
 'rpm':'https://www.bcb.gov.br/publicacoes/rpm',
 'oil':'https://www.eia.gov/dnav/pet/hist/RBRTEM.htm',
 'gdp':'https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9300-contas-nacionais-trimestrais.html',
 'loan':'https://dadosabertos.bndes.gov.br/dataset/desembolsos',
 'nine':'https://agenciabrasil.ebc.com.br/economia/noticia/2026-11/bndes-injetou-r-254-bi-de-credito-na-economia-de-janeiro-setembro',
 'art1':'https://doi.org/10.1016/j.najef.2018.12.013',
 'art2':'https://doi.org/10.1007/s10368-026-00773-0',
 'chamber':'https://www2.camara.leg.br/orcamento-da-uniao/raio-x-do-orcamento/2027/Raio_X_do_Orcamento_2027__Autgrafo_final.pdf',
 'cmo':'https://escriba.camara.leg.br/escriba-servicosweb/pdf/83437#page=3',
 'cbs':'https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/dezembro/comunicado-conjunto-receita-federal-do-brasil-2013-rfb-e-comite-gestor-do-ibs-2013-cgibs',
 'paf':'https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56587_1792888/PAF%202027.pdf',
 'gt':'https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/dezembro/relatorio-coordenado-pela-spe-subsidia-processo-de-governanca-de-gastos-tributarios',
 'sen':'https://legis.senado.gov.br/sdleg-getter/documento/download/ec76ee7e-29ed-4c98-8962-72d8e9778057?disposition=inline&ts=1796997439610#page=6',
 'imf':'https://www.imf.org/external/pubs/ft/tnm/2009/tnm0905.pdf',
}
def url(k):
 s,_,pg=k.partition('/')
 return urls[s]+('#page='+pg if pg else '')
# Fixed vintage: never silently recalculate a dated note from a revised workbook.
ROOT=Path(__file__).resolve().parent
TRACKER_COMMIT="fd6407c91fd151b4c00d24748699e3e93bde704f"
WORKBOOK_PATH="fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx"
WORKBOOK_SHA256="49f0f2bb9244165c181755008d46570275ec63d51c1fed3b20aae4cf45651083"
candidate=Path(os.environ.get("FISCAL_WORKBOOK", ROOT.parent.parent/"monthly"/"Brasil_Impulso_Fiscal_12m.xlsx"))
raw=candidate.read_bytes() if candidate.is_file() else b""
if hashlib.sha256(raw).hexdigest()!=WORKBOOK_SHA256:
    if "FISCAL_WORKBOOK" in os.environ:
        raise ValueError("Wrong workbook vintage; use the pinned commit.")
    raw=subprocess.check_output(["git","show",TRACKER_COMMIT+":"+WORKBOOK_PATH],cwd=ROOT)
    if hashlib.sha256(raw).hexdigest()!=WORKBOOK_SHA256:
        raise ValueError("Wrong workbook vintage.")
wb=load_workbook(io.BytesIO(raw),data_only=True)
imp=wb["Fiscal Impulse"]; gdp=wb["% of GDP"]; rolling=wb["Rolling 12m"]; monthly=wb["Monthly"]; meth=wb["Methodology"]
def record(r):
    return dict(month=imp.cell(r,2).value.strftime("%Y-%m"),balance=100*gdp.cell(r,3).value,
        observed=imp.cell(r,3).value,activity=imp.cell(r,4).value,oil=imp.cell(r,5).value,
        temporary=imp.cell(r,6).value,calendar=imp.cell(r,7).value,structural=imp.cell(r,8).value,
        bndes=imp.cell(r,9).value,non_demand=imp.cell(r,10).value,demand=imp.cell(r,11).value,
        bndes_flow=rolling.cell(r,9).value/1000,bndes_gdp=100*gdp.cell(r,9).value,
        temporary_gdp=100*gdp.cell(r,6).value,temporary_brl_bn=rolling.cell(r,10).value/1000)
selected=[record(r) for r in (332,344,356,366)]
oct25=record(354)
hist25,latest=selected[-2:]
recent=[record(r) for r in range(333,367)]
years=["2023","2024","2025","Oct-26¹"]
def val(x):
    return ("+" if round(x,2)>0 else "−" if round(x,2)<0 else "")+f"{abs(x):.2f}"
def row(a):return [val(x) for x in a]
def points(v):return f"{v:.1f}".replace("-","−")
def roundrow(v):return [points(x) for x in v]
def col(k):return row([x[k] for x in selected])
for x in selected+recent:
    assert isclose(x["structural"],sum(x[k] for k in ("observed","activity","oil","temporary","calendar")),abs_tol=1e-9)
    assert isclose(x["demand"],sum(x[k] for k in ("observed","activity","oil","bndes","non_demand")),abs_tol=1e-9)
assert all(round(latest[k],2)==v for k,v in {"observed":-.04,"structural":-.30,"demand":-.14}.items())
# The annual comparison contains the full reconciled, date-pinned inputs.
annual=wb["Annual Comparison"]
annual_rows={r:[annual.cell(r,c).value for c in range(3,9)] for r in list(range(8,34))+list(range(37,53))+list(range(57,91))}
annual_labels={r:annual.cell(r,2).value for r in annual_rows}
for c in range(1,6):
    assert abs(annual_rows[33][c])<1e-9 and abs(annual_rows[52][c])<1e-9
    assert isclose(annual_rows[32][c],sum(annual_rows[r][c] for r in range(13,31)),abs_tol=1e-10)
    assert isclose(annual_rows[51][c],sum(annual_rows[r][c] for r in range(42,50)),abs_tol=1e-10)
assert isclose(annual_rows[32][1],hist25["structural"],abs_tol=1e-9)
assert isclose(annual_rows[51][1],hist25["demand"],abs_tol=1e-9)
assert [round(annual_rows[32][c],2) for c in range(1,6)]==[-.64,-.37,.24,-.11,-.22]
assert [round(annual_rows[51][c],2) for c in range(1,6)]==[-.22,-.07,.02,.37,-.83]
urls['annual']='https://github.com/laurakarpuska/brasil-fiscal-tracker/tree/fd6407c91fd151b4c00d24748699e3e93bde704f/fiscal_impulse/annual'
urls['petro']='https://www.investidorpetrobras.com.br/en/shares-dividends-and-debts/dividends/'
urls['gecex']='https://www.in.gov.br/en/web/dou/-/resolucao-gecex-n-1.012-de-23-de-dezembro-de-2026-752630450'
urls['calendar']='https://legis.senado.gov.br/sdleg-getter/documento/download/f98c7c03-dc54-4ba9-a6e3-69d3c4fb0c00?disposition=inline'
GDP25,GDP26,GDP27=12818,13667.1,14533.4
def rc(b):
 return 100*(-41.001/GDP26-b/GDP27)
scenario=[18.6,40.6,8,-29.7,-72.667]
fin=[2171.2+18.6-i for i in scenario]
disc0=[100*1.025**n-90*1.03**n for n in range(5)]
disc1=[10]+[101.8*1.025**(n-1)-90*1.03**n for n in range(1,5)]
mats=[162.0,31.6,615.3,186.6,169.4,1.1,153.8,32.7,567.2,125.1,28.6,1.1]
req=[5.1,4.1,2.6,2.4,1.6,1.4,.8,.6,.6,.5,.7]
ref=[-.6,.1,.6,.9,1.3,1.3,1.4,1.4,1.4,1.5,1.5]
free0=[114,131,81,96,90,102,82,79,64,59,41]
free1=[122,133,89,103,81,64,58,71,50,18,-21]
for v,expected in [(rc(40.6),-.58),(rc(8),-.36),(rc(-72.667),.20),(rc(-29.7),-.10),(100*(2792/14650-2605/13628),-.06),(100*(2783/14650-2682/13628),-.68),(100*(77/13628+8/14650),.62)]:assert round(v,2)==expected,(v,expected)
assert abs(sum(mats)-2074.6)<.15
assert all(t>r for t,r in zip(req[:6],ref[:6])) and all(t<r for t,r in zip(req[6:],ref[6:]))
pages=[]
def page():
 pages.append([])
def el(t,*v):pages[-1].append((t,*v))
def p(txt):el('p',txt)
def q(txt):el('q',txt)
def f(txt):el('f',txt)
def s(txt):el('s',txt)
def h(txt):el('h',txt)
def tab(title,units,header,rows,widths,emphasis=()):el('tab',title,units,header,rows,widths,emphasis)
def chart(name,title,units):el('chart',name,title,units)
# The first two exhibits are a line-by-line bridge directly from the pinned workbook.
headings=['','2024A','2025A','2026E Own','2027E Own','2026E STN','2027E STN']
def annual_cell(r,v):
    if v is None:return '—'
    if r in (8,37):return f'{v:,.0f}'
    if r in (9,10,38,39):return f'{v:.2f}'
    if abs(v)<.005:return '0.00'
    return val(v)
labels={
    8:'Nominal GDP (R$bn)',9:'Net primary revenue (% GDP)',10:'Primary expenditure (% GDP)',
    11:'Accounting / rounding bridge (% GDP)',12:'Primary balance (% GDP)',13:'Headline fiscal impulse',
    14:'Economic cycle',15:'Oil price cycle',16:'Temporary oil export tax',17:'Other atypical taxes¹',
    18:'Special tax installments',19:'Temporary fuel tax relief',20:'Canceled precatórios (structural)',
    21:'Dividend deviation from recurring level',22:'Judicial deposits',23:'Unclaimed balances',
    24:'Concessions',25:'Other temporary revenue',26:'Extraordinary expenditure',27:'Election expenditure',
    28:'Financial aid to states',29:'Other temporary spending²',30:'Precatórios calendar normalization',
    31:'Structural primary balance (% GDP)',32:'Structural fiscal impulse',
    37:'Nominal GDP (R$bn)',38:'Net primary revenue (% GDP)',39:'Primary expenditure (% GDP)',
    40:'Accounting / rounding bridge (% GDP)',41:'Primary balance (% GDP)',42:'Headline fiscal impulse',
    43:'Economic cycle',44:'Oil price cycle',45:'Cash-basis reconciliation',46:'All dividends',
    47:'Canceled precatórios (cash receipts)',48:'Other net financial receipts³',
    49:'BNDES (0.46 × change in credit/GDP)',50:'Demand-equivalent balance (% GDP)',51:'Demand impulse'
}
def annual_table(first,last,title,unit,em):
    tab(title,unit,headings,
        [[labels[r]]+[annual_cell(r,v) for v in annual_rows[r]] for r in range(first,last+1)],
        [35.2]+[10.8]*6,[r-first for r in em])
page()
el('title',title)
el('bul','Brazil’s underlying fiscal tightening is fading: from 0.64pp of GDP in 2025 to an estimated 0.37pp in 2026. The drag on demand is much smaller (0.22pp and 0.07pp, respectively).')
el('bul','We project modest structural easing of 0.24pp of GDP in 2027 and a nearly neutral demand impulse. Applying our framework to the Treasury’s projections implies greater restraint on demand (0.83pp), but just 0.22pp of underlying tightening.')
el('bul','A near-neutral demand impulse should not be mistaken for a sustainable fiscal position. Our 2027 consolidated primary forecast falls 5.5–5.7pp of GDP short of the surplus needed to stabilize debt; even the Treasury sees gross debt rising to 92% of GDP by 2030.')
el('bul','Our primary forecast implies R$113bn more financing than the approved 2027 budget, just as R$1.18tn of Selic-linked bonds mature and the Treasury seeks to reduce their share of public debt.')
p('Brazil’s domestic demand is slowing as restrictive monetary conditions weigh on activity. We expect GDP growth to slow from 1.5% in 2026 to 0.6% in 2027. How much support can fiscal policy provide, and how much further adjustment is needed to stabilize debt? The primary balance alone is a poor guide to either.')
q('1. What has changed since 2024?')
p('In 2025 the central government deficit widened slightly, from 0.39% to 0.46% of GDP. But the headline balance masks a sizeable underlying adjustment. Temporary receipts fell from R$83.9bn in 2024 to R$20.7bn in 2025. Extraordinary dividends, concessions, judicial deposits and unclaimed balances accounted for much of this decline. The underlying primary deficit fell from 1.20% to 0.56% of GDP (Table 1). Recurring cash revenue rose by 0.40pp of GDP and recurring spending by 0.14pp; normalizing the 2024 payment calendar explains another 0.27pp of structural tightening.')
p('This did not translate into an equally large withdrawal of demand. Much of the 2024 revenue was financial in nature rather than a tax on current household or corporate income. The fall in these receipts in 2025 does not constitute a stimulus equivalent to a tax cut. Excluding all dividends and other identified financial receipts, rather than only their temporary component, and including higher BNDES lending leaves a smaller tightening of 0.22pp (Table 2).')
chart('impulse','Figure 1. Underlying fiscal effort versus demand support','Rolling 12-month impulse, pp of GDP. Positive denotes easing.')
s('Sources: reconciled monthly tracker, [BCB](bcb), [SPE](spe), Treasury, [IFI](ifi), EIA and BNDES. October royalties and credit include estimates. Demand impulse is a cash-based proxy, not a causal estimate of GDP.')
page()
q('2. Is the underlying adjustment continuing?')
p('It is, but at a slower pace. The structural and demand impulses were −0.30pp and −0.14pp in the 12 months through October. We estimate −0.37pp and −0.07pp for 2026 as a whole. New temporary taxes and canceled precatórios support the reported primary balance, while the rise in extraordinary spending masks some underlying tightening (−0.35pp adjustment to the headline impulse). BNDES credit adds 0.15pp to the demand measure, offsetting much of the remaining restraint.')
annual_table(8,32,'Table 1. From the headline to the structural fiscal impulse',
 'Central government. Levels as indicated; adjustment contributions and impulses in pp of GDP. Positive = easing.',[12,13,31,32])
s('A = actual; E = estimate. STN = our calculation using Treasury’s December reference scenario, not a Treasury impulse estimate. Each impulse compares with the preceding year in that same scenario; 2024 is the level base. Revenue is net of transfers; the accounting bridge reconciles RTN and BCB definitions or published rounding. ¹Historical other atypical taxes include all identified net tax items. ²Includes PSI, SOE capitalizations and the reconciliation residual. Source: [reconciled workbook and replication](annual), [Treasury Tables 18–23](rpf/67), [IFI](ifi) and our estimates. Unrounded figures sum to the totals.')
page()
q('3. What do the two measures imply for 2027?')
p('In our forecast the underlying adjustment reverses, but support to demand remains negligible. We expect 0.20pp of headline easing. Removing the effects of the economic and oil cycles reduces this to about 0.08pp; stripping out temporary items, including the expiration of taxes and lower extraordinary spending, brings the structural impulse to +0.24pp. The demand measure instead retains temporary taxes and actual cash spending, excludes all dividends and identified financial receipts, and adds the BNDES contribution. Lower financial receipts and a smaller credit-to-GDP ratio leave a near-zero impulse (+0.02pp).')
annual_table(37,51,'Table 2. From the headline to the demand impulse',
 'Central government and BNDES. Levels as indicated; contributions and impulses in pp of GDP. Positive = easing.',[41,42,50,51])
s('The demand measure adjusts for activity and oil, excludes identified financial flows without a direct contemporaneous demand effect, retains temporary taxes and actual cash expenditure, and adds weighted BNDES credit. ³Includes deposits and capitalizations, net. The demand-equivalent balance normalizes BNDES credit against its fixed 0.9675% of GDP benchmark, which cancels from the impulse. The cash reconciliation corrects the impulse; the accounting bridge reconciles balance levels. Sources: as in Table 1; [Barboza and Vasconcelos (2019)](art1).')
p('The Treasury’s scenario implies 0.83pp of demand restraint but just 0.22pp of structural tightening. Why? The assumed reduction in extraordinary expenditure alone adds back 0.56pp in the structural bridge; it is retained in the cash measure. The 0.82pp headline impulse gap also reflects the weaker Treasury starting point and much stronger 2027 balance. Its assumed dividend decline, versus the rise in our proxy, adds 0.26pp to the relative demand drag once financial receipts are excluded; more favorable activity assumptions offset 0.23pp.')
p('This is a proxy for the direction and magnitude of fiscal support, not a GDP impact: taxes and expenditures differ in incidence and subsidy payments may lag the consumption decision.')
page()
q('4. What assumptions drive the difference with the Treasury?')
p('The most important uncertainty in the comparison is cash expenditure. The [IFI](ifi/43) projects R$55.2bn in extraordinary spending in 2026 and R$21bn in January 2027 for fuel subsidies incurred in 2026. We allocate these amounts within our unchanged headline forecast. The Treasury uses R$76.4bn in 2026 and projects no opening of new extraordinary credits in 2027. Its report does not separately identify prior-year obligations paid in 2027. We allocate zero to that line in the Treasury bridge, pending confirmation; this is not evidence of zero carryover.')
p('Cash timing matters for interpreting the demand impulse. The IFI estimates R$20.8bn in fuel reimbursements through November, R$24.1bn in December and R$21bn in January. Households buying fuel at subsidized prices in 2026 received the benefit then, regardless of when suppliers are reimbursed. The cash-based demand measure retains the actual fiscal payment timing; it need not match the timing of household demand.')
p('Dividend assumptions also matter. Total dividends in the IFI forecast, which we use as a proxy, rise from R$32.2bn in 2026 to R$45.8bn in 2027. The Treasury projects a fall from R$55.4bn to R$33bn. IFI assumes oil prices affect dividends with a lag. For the structural classification, we update the IFI’s R$19.6bn January–November shortfall by the R$4.5bn portion of the announced December Petrobras extraordinary dividend attributable directly to the Union; we do not count all R$15.6bn distributed to shareholders. This is an annual extrapolation pending the December RTN, not an observed full-year dividend shortfall.')
p('The oil export tax adds R$22.4bn in estimated 2026 receipts in both bridges. Given the December extension, we allow R$9bn in 2027 versus the Treasury’s R$3bn residual proxy under expiry. These amounts are embedded in, not added to, the headline projections. We also correct the temporary shortening of the precatórios calendar from twelve to ten months in 2027 by an estimated R$8.5bn, solely in the structural measure.')
p('The IFI identified R$27.5bn in net temporary receipts through November, including the dividend shortfall. This is a year-to-date benchmark, not a full-year figure. Canceled precatórios are R$13.6bn in its structural classification, versus R$12.8bn of identified cash receipts in our demand bridge. We also do not add the R$11bn of further unusual corporate receipts identified by the RFB without reconciling their overlap with IFI.')
h('How much has BNDES offset fiscal restraint?')
p('BNDES disbursements rose from R$133.7bn in 2024 to R$169.7bn in 2025 and an estimated R$209.7bn in the 12 months through October 2026. Applying the unchanged 0.46 investment additionality coefficient adds 0.09pp to the 2025 demand impulse, 0.16pp in the latest rolling window and 0.15pp in our full-year 2026 estimate. We assume nominally unchanged disbursements at R$226.1bn in 2027, implying a modest negative contribution as GDP grows. This is a conditional assumption, not a published BNDES forecast.')

f('Method: [BCB](bcb), [RTN](rt), [SPE](spe), [IFI](ifi), [RARDP](rardp), [RFB](rfb), [BNDES](loan), [Petrobras dividends](petro), [oil-tax extension](gecex), and [court-order calendar](calendar). Activity correction uses unit revenue elasticity and acyclical expenditure; the Treasury output gap is inferred from the common potential path, not published by STN. Oil correction uses selected royalties and a rolling five-year Brent benchmark. We remove R$34bn of IPI compensation from the 2027 cycle base, not the headline. Other unallocated forecast items are assumed zero. The own revenue/expenditure split is conditional on the forecast primary, rather than an independent house forecast. 2026 annual estimates are distinct from October 12m actuals; within-year historical allocations and some financial classifications remain estimated. See the [source audit and replication](annual).')
page()
q('5. How far is Brazil from stabilizing its debt?')
p('Why does sizable fiscal restraint in the Treasury scenario still leave debt rising? The impulse measures a change in stance; debt stabilization requires a primary surplus sufficient to offset the interest-growth differential.')
p('Take 2027. In its December [Fiscal Projections Report](rpf), the Treasury estimates that a central government surplus of 4.1% of GDP would keep gross general government debt stable as a share of GDP. Meeting the midpoint of the primary target after exclusions would deliver a surplus of just 0.1% before exclusions.')
chart('debt','Figure 2. The primary surplus needed to stabilize gross debt','Central government, % of GDP. The required surplus holds the debt ratio at the preceding year’s level.')
s('Source is the [Treasury’s December report, Figure 29](rpf/55) and [Table 32](rpf/73). The reference scenario assumes the targets are met from 2027 and adds revenue from 2028. The stabilization requirement is recalculated each year at the previous year’s projected debt ratio.')
p('By 2032, the first year the debt ratio declines, the projected surplus exceeds the required one by 0.6pp. What accounts for the 4.6pp swing? The primary balance improves by 1.3pp. The remaining 3.3pp, or 72%, comes from the decline in the surplus required to stabilize debt.')
p('The Treasury’s benign macro assumptions do much of the work: real GDP growth rises from 1.8% in 2027 to 2.8% in 2032, and average Selic falls from 12.9% to 6.5%. Even so, gross debt rises from 83.8% of GDP in 2026 to 92.0% in 2030 and 92.1% in 2031. In 2036 it reaches 88% (96% without additional measures), nearly 10pp above 2025. Higher Selic explains 4pp of the 4.9pp upward revision since June.')
h('What if financing conditions improve more slowly?')
p('Keeping the Treasury’s primary path and substituting only the Focus survey’s Selic path raises projected debt by 9.5pp of GDP in 2035. Substituting growth as well adds another 7.8pp through the GDP denominator. With all the Focus assumptions, including the primary balance, the Treasury’s simulation puts debt at 114.7% of GDP, against 88.8% in its reference scenario.')
p('With opening debt at 84% of GDP, nominal growth of 6.34% and an effective nominal interest cost of 12.76–13.05%, we estimate a debt-stabilizing consolidated surplus of 5.1–5.3% of GDP. Against our consolidated primary deficit forecast of 0.4%, this implies a fiscal gap of 5.5–5.7pp (the improvement needed in the primary balance, not the nominal deficit). A 1pp decline in effective interest costs narrows the gap by roughly 0.8pp.')
f('Our calculation multiplies opening debt by the difference between the effective interest cost and nominal growth, divided by one plus nominal growth. It abstracts from other debt flows and uses a consolidated balance. The Treasury models central government requirements, regional balances and other flows separately. See [Tables 15 and 18](rpf/53), [Figure 28](rpf/54) and [Figure 34](rpf/62). The Focus simulation differs from the survey’s direct debt forecast.')
page()
q('6. How much adjustment does the 2027 budget deliver?')
p('The congressional budget implies 0.58pp of headline tightening relative to our 2026 deficit forecast of 0.30% of GDP; we expect 0.20pp of easing. With activity slowing, much hinges on the projected revenue gains.')
tab('Table 3. What alternative 2027 balances imply from our 2026 starting point','Central government. R$bn except for the last row. Balances include spending excluded from the target.',
['','Congress','Treasury¹','IFI','Our forecast'],[
['Net revenue','2,898.8','2,826.0','2,783.3','2,785.5²'],
['Primary spending','2,835.6','2,817.0','2,813.0','2,835.6²'],
['Cash adjustments','−22.6','—','—','−22.6²'],
['Primary balance','+40.6','+8.0','−29.7','−72.7'],
['Impulse, pp of GDP',*row([rc(i) for i in scenario[1:]])]],[36,16,16,15,17],[3,4])
s('Sources include the [congressional budget](chamber/2), [Treasury, Table 23](rpf/71), [IFI, Table 10](ifi/43) and our estimates. ¹Reference scenario. To isolate the 2027 differences we use our 2026 deficit of 0.30% of GDP and 2027 GDP of R$14,533bn throughout. ²Conditional split using budget spending and cash adjustments; not an independent forecast. Published totals differ slightly due to rounding.')
p('How demanding is the revenue assumption? Plugging the IFI’s revenue forecast into congressional spending and cash adjustments yields a R$74.9bn deficit, within R$2.2bn of our forecast. The entire R$113bn gap with the budget could arise on the revenue side, without a spending overrun.')
p('Congress added R$38.5bn in gross resource receipts. Even with Brent at US$95/bbl (our forecast: US$63), the increase in the Treasury’s net resource receipts from R$94bn to R$128bn is nearly offset in GDP terms by lower dividends. Our GDP forecast of 0.6% is also below the Treasury’s 1.8%.')
h('Where does the Treasury’s tightening come from?')
p('From its own 2026 deficit of R$77bn, the Treasury projects 0.62pp of tightening (Table 1). The apparent 0.18pp revenue gain reflects R$34bn in IPI compensation to states and municipalities now recorded as spending rather than a deduction from gross revenue.')
tab('Table 4. Reclassifying the IPI transfer changes the source of the adjustment','Treasury reference scenario, % of GDP. Last column in percentage points.',
['','2026','2027 reported','2027 recast','Change¹'],[
['Net revenue','19.12','19.29','19.06','−0.06'],
['Primary spending','19.68','19.23','19.00','−0.68'],
['Primary balance','−0.57','+0.05','+0.05','+0.62']],[31,13,21,19,16],[2])
s('¹Recast 2027 less 2026, calculated from [Treasury Tables 18–23](rpf/67) and [Box 1](rpf/18). We subtract R$34bn from both lines in 2027. We use the published balances and fiscal GDP of R$13,628bn and R$14,650bn. Rounded R$bn items need not add up.')
p('On a comparable basis the improvement comes from lower spending outside the ceiling: spending under the ceiling stays at 17.5% of GDP. The same recast of our conditional split gives a 0.36pp fall in revenue versus a 0.16pp fall in spending. Our easing thus reflects weaker receipts, not higher spending.')

page()
el('sub','The 2027 budget and the primary target')
p('A nearly neutral demand impulse is not the same as compliance with the fiscal rule. The primary forecast includes all cash spending; the statutory target does not.')
f('See the [congressional revenue review](cmo), [Treasury, pp. 20–21](rpf/24) and [expenditure assumptions](rpf/74). The Treasury retains the original proposal’s 2027 consumption-tax receipts. Under the [December agreement](cbs), collection of the new taxes starts March 1, subject to review by the full Supreme Court. Legacy collections, credits and refunds will determine the net cash impact.')
h('How far would that leave us from the target?')
p('The congressional budget allows R$67.9bn in exclusions, taking its R$40.6bn surplus to R$108.5bn for target purposes. Applying the same exclusions to our forecast leaves a R$4.8bn deficit. Closing the gap would require R$41bn to reach the lower bound and R$78bn to reach the midpoint. The Treasury would still have to finance the full cash deficit.')
p('The Treasury’s starting point is more favorable. Without additional measures, it estimates roughly R$10bn in headroom against the midpoint in 2027. Its reference scenario uses up that margin. From 2028, the calculation reverses.')
tab('Table 5. How much of the medium-term adjustment does the package cover?','% of GDP. The reference scenario uses additional revenue to reach the center of the target.',
['','2028','2029','2030'],[
['Adjustment required','0.50','1.10','1.50'],
['Quantified measures outside the projections','0.32','0.31','0.31'],
['Remaining adjustment, approximately','0.2','0.8','1.2']],[58,14,14,14],[2])
s('Sources are the [Treasury’s Tables 10 and 11](rpf/35) and our calculations. The last row assumes full implementation of quantified measures with no overlaps. The estimates reflect government announcements. Unquantified measures and interactions with spending floors can alter the amounts.')
p('In our December 9 assessment, we allowed for 0.2% of GDP in savings in 2027. The Treasury already incorporates part of the reduction in tax benefits under Complementary Law 239. Adding the full headline package to either projection would count some of the gains twice.')
p('The adjustment peaks at 1.7% of GDP in 2032, when the tax reform’s compensation and regional development funds together cost 0.7% of GDP. These outlays count toward the primary balance even though they sit outside the ceiling. As compensation payments wind down, the additional revenue requirement falls.')
f('See [IFI, pp. 42–46](ifi/42), the [budget’s target reconciliation](chamber/2) and [Treasury Box 3](rpf/35). The [review of tax incentives](gt) also matters for revenue. We assign no additional savings to the existing [restriction on renewals in 2027](sen) without evidence that a specific benefit assumed in the baseline will expire.')
page()
q('7. How much room is there to cut discretionary spending?')
p('Of the R$2.84tn in primary spending Congress approved for 2027, R$2.54tn is mandatory. The remaining R$300.5bn amounts to 2.1% of GDP, less than half the adjustment needed to stabilize debt in our exercise. Even this amount includes parliamentary amendments and spending needed to meet health and education floors.')
p('The Treasury’s projections suggest that raising more revenue can actually leave the government with less room to spend. In its reference scenario, higher collections raise the minimum amounts earmarked for health and education. Once the ceiling is growing at its 2.5% real maximum, it no longer rises with additional revenue. Spending floors still do.')
chart('space','Figure 3. How much discretionary spending is left after earmarks?','Executive branch, R$bn at 2026 prices, after health and education requirements and parliamentary amendments.')
s('Sources are [Treasury Figures 5](rpf/26) and [18](rpf/45). The initial scenario uses existing measures and spending freezes. The reference scenario raises revenue to meet target midpoints. Negative residuals indicate commitments exceeding the projected envelope.')
p('From 2030 the government has less uncommitted spending in the reference scenario than in the initial one. By 2036, the difference is R$62bn. In the reference scenario, commitments exceed the entire discretionary allocation by R$21bn. The calculation tells us when the projected spending mix ceases to be feasible under the rules.')
h('What does the 1.8% limit change in the meantime?')
p('Start with 90 of every 100 reais in mandatory spending growing at 3% a year in real terms. Reducing the ceiling’s growth rate from 2.5% to 1.8% cuts the residual by 9% in the first year. As long as the debt trigger remains active, the original ceiling remains the calculation base. By 2030, the cumulative discretionary cut is 17%, against 9% without the trigger.')
tab('Table 6. Discretionary spending under alternative ceilings','Illustration in constant prices. Spending subject to the ceiling equals 100 in 2026.',
['','2026','2027','2028','2029','2030'],[
['Original 2.5% ceiling',*roundrow(disc0)],
['1.8% trigger each year',*roundrow(disc1)]],[37,12,12,13,13,13],[1])
s('Our calculations based on [Treasury Box 3](rpf/37). This exercise isolates the trigger. Both paths use the same mandatory spending assumptions. The Treasury’s published paths in Figure 3 exclude this trigger.')
p('Even the maximum spending freeze in the initial scenario leaves a shortfall against the lower bound of R$60bn in 2029 and R$131bn in 2030, in 2026 prices. Measures that slow mandatory spending growth would allow more of the adjustment to persist without further curtailing investment or the provision of public services.')
f('In the [Treasury’s reference scenario](rpf/26), mandatory spending under the cap grows 2.8% a year in real terms. [Executive discretionary spending](rpf/70) falls from 1.8% of GDP in 2027 to 0.9% in 2036. This measure is narrower than the [congressional budget](chamber/2) classification. Lower additional revenue after 2032 also slows ceiling growth from 2034.')
page()
q('8. What does this imply for market borrowing?')
p('The Treasury needs to finance R$2.17tn next year under its [Annual Financing Plan](paf/6). The plan draws on the original budget proposal. Using the proposal’s R$18.6bn primary surplus as a starting point, our forecast adds R$91bn to financing needs. The difference relative to the budget approved by Congress is R$113bn.')
tab('Table 7. Sensitivity of 2027 financing needs to the primary balance','R$bn. All other financing flows held constant.',
['','Proposal','Congress','Treasury¹','Our forecast'],[
['Primary balance','+18.6','+40.6','+8.0','−72.7'],
['Net financing needs',*roundrow([fin[i] for i in (0,1,2,4)])]],[33,16,16,16,19],[1])
s('¹December fiscal report, reference scenario. Only the first financing figure is the [Treasury’s plan](paf/6). We change the plan one-for-one with the primary balance. Actual issuance also depends on cash management.')
p('How much duration will investors have to absorb? Floating-rate securities account for R$1.18tn of maturities. March and September alone account for 57% of all market debt falling due next year. That gives the Treasury two opportunities to replace part of the maturing Selic-linked debt with fixed-rate or inflation-linked bonds.')
chart('maturity','Figure 4. Federal debt maturities held by the market in 2027','R$bn, principal and interest. All indexation types.')
s('Source is the [2027 Annual Financing Plan, Figure 2](paf/7). The schedule reflects debt outstanding on December 10, 2026. It excludes maturities of bonds issued after that date.')
p('The Treasury targets a floating-rate share of 47–51% at end-2027, down from an estimated 51.3% this year. It targets 22–26% each for fixed-rate and inflation-linked debt. At the midpoint of its R$10.9–11.5tn debt range, even a 49% share would leave R$5.49tn outstanding, about R$410bn more than at end-2026. The Treasury can reduce the share of floating-rate debt while its exposure to the Selic in reais continues to rise.')
p('With a cash buffer covering 6.6 months of maturities and central bank charges, the Treasury can choose when to place duration. We would watch the volumes placed at the weekly four-year LTN auctions and the premium over secondary yields at the longer NTN-F auctions. If those premiums widen as issuance rises, a larger deficit will make it more expensive to change the debt mix.')
f('Sources include [Treasury financing targets, Table 2](paf/11), the [Treasury’s issuance strategy](strategy) and our calculations. The stock illustration uses R$9.896tn at end-2026 and the midpoints of both 2027 ranges. The financing plan is for federal public debt. The gross general government debt ratio in Figure 2 has broader coverage.')
urls['strategy']='https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/dezembro/tesouro-nacional-estima-necessidade-de-r-2-17-trilhoes-para-financiar-o-governo-federal-em-2027/'

# Reproduction manifest: tracker outputs and prior note's published anchors.
assert isclose(disc1[-1],8.331672724999962)
assert isclose(fin[-1],2262.467)
assert isclose((req[1]-req[6])/(req[1]-ref[1]-req[6]+ref[6]),3.3/4.6)
out={"vintage":"2026-12-29","tracker_commit":TRACKER_COMMIT,"tracker_sha256":WORKBOOK_SHA256,
     "units":"pp of GDP except where indicated","selected":selected,"october_2025":oct25,"rolling":recent,
     "annual_comparison":{"columns":headings[1:],"rows":[{"row":r,"label":annual_labels[r],"values":v} for r,v in annual_rows.items()]},
     "treasury_stabilization":{"years":list(range(2026,2037)),"required_pct_gdp":req,"reference_pct_gdp":ref,
         "closing_gap_rate_growth_share":(req[1]-req[6])/(req[1]-ref[1]-req[6]+ref[6])},
     "own_debt_exercise":{"opening_debt":.84,"nominal_growth":.063385795084546,"effective_cost":[.12760527206161637,.1304576043392689],
         "required_pct_gdp":[100*.84*(i-.063385795084546)/(1+.063385795084546) for i in [.12760527206161637,.1304576043392689]],"reference_deficit_pct_gdp":.4},
     "budget_2027":{"gdp_brl_bn":GDP27,"base_2026_gdp_brl_bn":GDP26,"base_2026_balance_brl_bn":-41.001,
         "scenarios":["proposal","congress","treasury","ifi","forecast"],"balance_brl_bn":scenario,
         "headline_impulse_pp":[rc(v) for v in scenario],"paf_net_needs_brl_bn":fin,"budget_forecast_gap":scenario[1]-scenario[-1]},
     "treasury_discretionary_space":{"years":list(range(2026,2037)),"initial_brl_bn":free0,"reference_brl_bn":free1},
     "illustrative_discretionary_ceiling":{"years":list(range(2026,2031)),"original":disc0,"trigger":disc1},
     "paf_market_maturity_brl_bn":mats,"sources":urls}
# The annual forecast bridge is fully reconciled to the new tracker. The preceding
# partial 2027 calculation remains archived in prior Git history.
out["conditional_forecast_2027"]={"structural_own_pp":annual_rows[32][3],
    "demand_own_pp":annual_rows[51][3],"structural_treasury_pp":annual_rows[32][5],
    "demand_treasury_pp":annual_rows[51][5],
    "nominal_gdp_brl_bn":annual_rows[8],"headline_balance_pct":annual_rows[12]}
out["budget_2027"].update({"congress_net_revenue_brl_bn":2898.8,"congress_primary_spending_brl_bn":2835.6,
    "cash_adjustments_brl_bn":-22.6,"ifi_net_revenue_brl_bn":2783.3,
    "ifi_hypothetical_balance_at_congress_spending":2783.3-2835.6-22.6,
    "recast_treasury":{"gdp_2026":13628,"gdp_2027":14650,"revenue_2026":2605,"revenue_2027":2826,
        "spending_2026":2682,"spending_2027":2817,"ipi_transfer":34,
        "revenue_change_pp":100*((2826-34)/14650-2605/13628),
        "spending_change_pp":100*((2817-34)/14650-2682/13628)},
    "fuel_reimbursement_shift_brl_bn":10,"headline_shift_pp":100*10*(1/GDP26+1/GDP27),
    "congress_exclusions_brl_bn":67.9,"forecast_balance_after_exclusions_brl_bn":-72.667+67.9,
    "adjustment_required_pct_gdp":[.5,1.1,1.5],"quantified_measures_pct_gdp":[.32,.31,.31],
    "remaining_adjustment_pct_gdp":[a-b for a,b in zip([.5,1.1,1.5],[.32,.31,.31])]})
out["paf_stock_illustration"]={"end_2026_stock_brl_tn":9.896,"end_2026_floating_share":.513,
    "end_2027_stock_brl_tn":(10.9+11.5)/2,"end_2027_floating_share":.49,
    "floating_change_brl_bn":1000*((10.9+11.5)/2*.49-9.896*.513)}
# Retain every exhibit directly alongside its source and calculation code.
out["tables"]=[{"title":a[0],"units":a[1],"columns":a[2],"rows":a[3]} for blocks in pages for k,*a in blocks if k=="tab"]
