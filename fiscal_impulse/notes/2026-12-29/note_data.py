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
TRACKER_COMMIT="2127d6fb4ceff4202056986108279edbe4f5ae50"
WORKBOOK_PATH="fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx"
WORKBOOK_SHA256="11351c0175e460996f665338cd09cd2ee87bbbb71d66e4e83c64f78f527d07ad"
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
assert all(round(latest[k],2)==v for k,v in {"observed":-.04,"structural":-.72,"demand":-.05}.items())
assert meth["C228"].value==27500 and isclose(meth["D228"].value,27500)
assert meth["C229"].value==7500 and isclose(meth["D229"].value,7500)
ifi=[{"item":meth.cell(r,2).value,"benchmark_brl_bn":meth.cell(r,3).value/1000,"reconstructed_brl_bn":meth.cell(r,4).value/1000} for r in range(222,228)]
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
page()
el('title',title)
el('bul',f'We estimate an underlying fiscal tightening of {abs(hist25["structural"]):.2f}pp of GDP in 2025 and {abs(latest["structural"]):.2f}pp in the 12 months through October 2026. The demand impulse was close to neutral ({val(hist25["demand"])}pp and {val(latest["demand"])}pp, respectively).')
el('bul','We expect headline fiscal easing of 0.2% of GDP in 2027 against a budgeted tightening of 0.6%. The difference would add R$113bn to the Treasury’s financing needs.')
el('bul','Even if Brazil meets its primary targets, the Treasury sees debt rising through 2031. Between 2027 and 2032, the surplus needed to stabilize debt falls by 3.3pp of GDP. The projected surplus rises by just 1.3pp.')
p('Brazil’s domestic demand is slowing as restrictive monetary conditions weigh on activity. With GDP growth likely to slow from 1.5% this year to 0.6% in 2027, how much support can the economy expect from fiscal policy?')
q('1. How has the fiscal impulse changed since 2023?')
p('The central government gave a sizeable boost to demand at the start of President Lula’s third term and withdrew much of it in 2024. Since then, the headline balance has moved little. But it matters whether we are asking how much fiscal policy supports demand today or how much the underlying fiscal position has improved.')
tab('Table 1. The central government’s fiscal impulse','Percentage points of GDP unless indicated. Positive denotes easing.',
['',*years],[
['Primary balance, % of GDP',*col('balance')],
['Observed impulse',*col('observed')],
['Activity and oil adjustments',*row([x['activity']+x['oil'] for x in selected])],
['Net temporary items and calendar',*row([x['temporary']+x['calendar'] for x in selected])],
['Partial structural impulse',*col('structural')],
['Demand impulse, incl. BNDES',*col('demand')]
],[42,14,14,14,16],[4,5])
s('¹12 months through October 2026, compared with the preceding 12 months; 2023–25 are calendar years. Sources: [BCB](bcb), [SPE](spe), Treasury, [IFI](ifi), BNDES, EIA and our calculations. The measures use the same rolling nominal GDP denominator. Totals use unrounded figures.')
p(f'Temporary receipts net of temporary spending fell from 0.81% of GDP in 2024 to 0.06% in 2025. With the reported deficit little changed, the government had to replace most of these resources. That pattern persisted: in the year through October, net temporary items fell from {oct25["temporary_gdp"]:.2f}% to {latest["temporary_gdp"]:.2f}% of GDP, accounting for {abs(latest["temporary"]):.2f}pp of the {abs(latest["structural"]):.2f}pp underlying tightening. The headline impulse was just {val(latest["observed"])}pp.')
p('This does not mean domestic demand faced a fiscal drag of that size. Temporary taxes and spending affect incomes while they are in place. We retain them in the demand measure, exclude identified financial transactions without a direct demand effect, and add the contribution from BNDES lending.')
f('We estimate cyclical revenue from a two-sided HP filter on quarterly GDP through 2025 and [BCB output gaps](rpm) for 2026, with unit revenue elasticity and acyclical spending. The oil correction compares selected royalties with a five-year Brent reference at fixed volumes and exchange rates. Our estimates are partial structural and cash-based demand proxies, not fiscal multipliers.')
page()
q('2. How much has public credit offset budgetary restraint?')
p(f'BNDES disbursements rose from BRL {hist25["bndes_flow"]:.1f}bn in 2025 to an estimated BRL {latest["bndes_flow"]:.1f}bn in the 12 months through October 2026. Applying the R$0.46 of additional investment per real lent estimated by [Barboza and Vasconcelos (2019)](art1) to the change in lending as a share of GDP adds {hist25["bndes"]:.2f}pp to the 2025 impulse and {latest["bndes"]:.2f}pp to the latest rolling measure. We assume investment occurs within the year and give it the same weight as budgetary easing.')
chart('impulse','Figure 1. Underlying fiscal effort versus demand support','Rolling 12-month fiscal impulse, pp of GDP. Positive denotes easing.')
s('Source: monthly fiscal tracker, BCB, Treasury, IFI, SPE, EIA and BNDES. October credit and royalties include estimated observations. The demand proxy is not a causal GDP estimate.')
tab('Table 2. From the budget to cash-based demand support','Percentage points of GDP. The three components sum to the demand impulse.',
['',*years],[
['Observed + activity + oil',*row([x['observed']+x['activity']+x['oil'] for x in selected])],
['BNDES contribution',*col('bndes')],
['Identified non-demand adjustment',*col('non_demand')],
['Demand impulse',*col('demand')]
],[42,14,14,14,16],[3])
p(f'Credit support has increased, but it would be misleading to add it directly to the structural impulse. Excluding identified non-demand items subtracts {abs(hist25["non_demand"]):.2f}pp in 2025 and {abs(latest["non_demand"]):.2f}pp in the year through October. The resulting demand impulse moves from {val(hist25["demand"])}pp to {val(latest["demand"])}pp. Fiscal policy has not provided much of an additional cushion to the slowdown.')
h('What do we know about temporary measures through November?')
p('The [IFI’s December report](ifi/29) identifies R$27.5bn in exceptional receipts through November: R$19.4bn in oil export duties, R$11bn in exceptional corporate tax collections, R$13.6bn in returned funds for canceled precatórios and R$6.5bn in special installments, partly offset by R$3.4bn in fuel tax relief and a R$19.6bn dividend shortfall relative to its benchmark. We reconstruct receipts month by month, rather than holding their GDP share fixed.')
p('We treat returned court deposits and exceptional dividend flows as financial adjustments in the demand proxy; we assume the R$13.6bn is recognized in the BCB primary balance. The exact below-the-line bridge is not yet available. Temporary spending, including extraordinary credits and election funding, remains in the demand measure in the cash month. The historical reconstruction uses quarterly SPE anchors for 2022–24; some monthly allocations remain estimates.')
f('The November IFI benchmark is not a November rolling fiscal estimate: the latest complete window is October. We do not extrapolate unknown December items. Monthly installment, fuel-tax and dividend profiles are estimated, and the 2025 monthly profile remains estimated from annual anchors, and historical financial classifications remain partial. RFB identifies R$11bn of further unusual corporate tax receipts outside the IFI benchmark; we do not add them without reconciliation. BNDES investment additionality is uncertain and does not identify a GDP multiplier.')
page()
q('3. How much of the fiscal gap closes through higher primary surpluses?')
p('How can fiscal policy provide so little support to demand and still leave debt rising rapidly? The impulse measures the change in the primary balance. What matters for debt is how far the balance itself falls short of the surplus needed to stabilize it.')
p('Take 2027. In its December [Fiscal Projections Report](rpf), the Treasury estimates that a central government surplus of 4.1% of GDP would keep gross general government debt stable as a share of GDP. Meeting the midpoint of the primary target after exclusions would deliver a surplus of just 0.1% before exclusions.')
chart('debt','Figure 2. The primary surplus needed to stabilize gross debt','Central government, % of GDP. The required surplus holds the debt ratio at the preceding year’s level.')
s('Source is the [Treasury’s December report, Figure 29](rpf/55) and [Table 32](rpf/73). The reference scenario assumes the targets are met from 2027 and adds revenue from 2028. The stabilization requirement is recalculated each year at the previous year’s projected debt ratio.')
p('By 2032, the first year the debt ratio declines, the projected surplus exceeds the required one by 0.6pp. What accounts for the 4.6pp swing? The primary balance improves by 1.3pp. The remaining 3.3pp, or 72%, comes from the decline in the surplus required to stabilize debt.')
p('The Treasury assumes real GDP growth picks up from 1.8% in 2027 to 2.8% in 2032, while the average Selic falls from 12.9% to 6.5%. Even so, debt rises from 83.8% of GDP in 2026 to 92.1% in 2031. At 88% in 2036, it is nearly 10pp above its 2025 level. Without additional measures, it reaches 96%. Of the 4.9pp upward revision to the 2036 forecast since June, the higher Selic path alone accounts for 4pp.')
h('What if financing conditions improve more slowly?')
p('Keeping the Treasury’s primary path and substituting only the Focus survey’s Selic path raises projected debt by 9.5pp of GDP in 2035. Substituting growth as well adds another 7.8pp through the GDP denominator. With all the Focus assumptions, including the primary balance, the Treasury’s simulation puts debt at 114.7% of GDP, against 88.8% in its reference scenario.')
p('We see less scope for rates to fall in 2027. With opening debt at 84% of GDP, nominal growth of 6.34% and an effective nominal interest cost of 12.76–13.05%, the consolidated surplus needed to stabilize debt is 5.1–5.3% of GDP. Against our consolidated deficit forecast of 0.4%, the gap is 5.5–5.7pp. A 1pp decline in the effective cost would narrow it by about 0.8pp.')
f('Our calculation multiplies opening debt by the difference between the effective interest cost and nominal growth, divided by one plus nominal growth. It abstracts from other debt flows and uses a consolidated balance. The Treasury models central government requirements, regional balances and other flows separately. See [Tables 15 and 18](rpf/53), [Figure 28](rpf/54) and [Figure 34](rpf/62). The Focus simulation differs from the survey’s direct debt forecast.')
page()
q('4. How much adjustment does the 2027 budget deliver?')
p('The budget approved by Congress implies a 0.58pp of GDP tightening relative to our full-year 2026 forecast (a primary deficit of 0.30% of GDP). We expect a 0.20pp headline easing. With activity slowing, much hinges on how much of the increase in revenue assumed in the budget actually materializes.')
tab('Table 3. What the different 2027 projections imply for the headline impulse','Central government. R$bn except for the last row. Balances include spending excluded from the target.',
['','Congress','Treasury¹','IFI','Our forecast'],[
['Net revenue','2,898.8','2,826.0','2,783.3','—'],
['Primary spending','2,835.6','2,817.0','2,813.0','—'],
['Cash adjustments','−22.6','—','—','—'],
['Primary balance','+40.6','+8.0','−29.7','−72.7'],
['Impulse, pp of GDP',*row([rc(i) for i in scenario[1:]])]],[36,16,16,15,17],[3,4])
s('Sources include the [congressional budget](chamber/2), [Treasury, Table 23](rpf/71), [IFI, Table 10](ifi/43) and our estimates. ¹Reference scenario. To isolate the 2027 differences we use our 2026 deficit of 0.30% of GDP and 2027 GDP of R$14,533bn throughout. Dashes indicate no separate estimate. Published totals differ slightly due to rounding.')
p('How demanding is the revenue assumption? Take the IFI’s revenue forecast and hold spending and cash adjustments at their budgeted levels. The result is a deficit of R$74.9bn, within R$2.2bn of our forecast. The entire R$113bn gap with the budget could therefore arise on the revenue side, with no spending overrun.')
p('Congress added R$38.5bn in gross oil royalties and related receipts during the budget process. The Treasury assumes Brent averages US$95/bbl next year. Even at that price, the increase in federal natural resource receipts after transfers, from R$94bn to R$128bn, is almost entirely offset as a share of GDP by lower dividends. Slower growth also matters. We expect 0.6% GDP growth against the Treasury’s 1.8%.')
h('Where does the Treasury’s tightening come from?')
p('Starting from its own 2026 deficit of R$77bn, the Treasury projects a 0.62pp improvement in 2027. Net revenue appears to rise by 0.18pp of GDP. But the Treasury now records R$34bn in compensation for lost industrial products tax (IPI) receipts as spending. Previously, it deducted the transfer to states and municipalities from gross revenue.')
tab('Table 4. Reclassifying the IPI transfer changes the source of the adjustment','Treasury reference scenario, % of GDP. Last column in percentage points.',
['','2026','2027 reported','2027 recast','Change¹'],[
['Net revenue','19.12','19.29','19.06','−0.06'],
['Primary spending','19.68','19.23','19.00','−0.68'],
['Primary balance','−0.57','+0.05','+0.05','+0.62']],[31,13,21,19,16],[2])
s('¹Recast 2027 less 2026, calculated from [Treasury Tables 18–23](rpf/67) and [Box 1](rpf/18). We subtract R$34bn from both lines in 2027. We use the published balances and fiscal GDP of R$13,628bn and R$14,650bn. Rounded R$bn items need not add up.')
p('On a comparable basis, virtually all of the improvement comes from lower spending outside the ceiling. Spending under the ceiling stays at 17.5% of GDP. The Treasury assumes no new extraordinary appropriations, and only ten months of new court orders enter the 2027 budget. The usual twelve-month window returns in 2028.')
f('See the [congressional revenue review](cmo), [Treasury, pp. 20–21](rpf/24) and [expenditure assumptions](rpf/74). The Treasury retains the original proposal’s 2027 consumption-tax receipts. Under the [December agreement](cbs), collection of the new taxes starts March 1, subject to review by the full Supreme Court. Legacy collections, credits and refunds will determine the net cash impact.')
page()
el('sub','The 2027 budget and the primary target')
p('A shift of just R$10bn in the timing of fuel subsidy payments could account for two-thirds of the fiscal easing we forecast for next year.')
h('How much of the apparent easing would reach households?')
p('The IFI estimates that the government reimbursed fuel suppliers R$20.8bn through November. It assumes a further R$24.1bn in December and R$21bn in January for fuel sold this year. A household that paid less to fill its tank in November received the benefit then, irrespective of when the Treasury reimburses the supplier.')
p('Moving R$10bn of payments from December into January improves this year’s balance and worsens next year’s by about 0.07% of GDP each. The measured 2027 impulse rises by 0.14pp, even if the subsidy and the price at the pump are unchanged.')
p('The activity and selected oil adjustment alone would reduce the 2027 headline impulse from +0.20pp to +0.08pp, before the revised nonrecurring and financial adjustments or BNDES lending. We do not project either complete adjusted measure until those inputs are available. The timing of fuel reimbursements is one reason to be cautious about translating even modest headline easing into stronger household spending.')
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
q('5. How much room is there to cut discretionary spending?')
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
q('6. What does this imply for market borrowing?')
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
     "units":"pp of GDP except where indicated","selected":selected,"october_2025":oct25,"rolling":recent,"ifi_revenue":ifi,
     "ifi_jan_may_brl_bn":meth["D229"].value/1000,"ifi_jan_nov_brl_bn":meth["D228"].value/1000,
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
# Arithmetic retained from the 28-Dec version; the forecast is conditional,
# not an extrapolation of the newly reconstructed structural/demand measures.
from math import exp
gdp_forecast=[12817.533,13667.1,14533.4]
balances=[-.45786587793454475,-100*41.001/gdp_forecast[1],-100*72.667/gdp_forecast[2]]
gaps=[.22384308889742474,sum([.5,.4,.4,.1])/4,sum(.1+(-.6-.1)*i/6 for i in range(1,5))/4]
revenues=[18.198161076952076,100*2636.1/gdp_forecast[1],100*2720.8/gdp_forecast[2]]
brent_hist=[70.86,100.93,82.49,80.52,69.14]
prices=[69.14,89,63]
refs=[75.352,sum(brent_hist)/5,(sum(brent_hist[1:])+89)/5]
royalties=[7.30147953569*price/69.14 for price in prices]
oil_share=[100*r/y for r,y in zip(royalties,gdp_forecast)]
activity_adjustment=[(r-o)*(1-exp(-gap/100)) for r,o,gap in zip(revenues,oil_share,gaps)]
oil_adjustment=[o*(1-ref/pr) for o,ref,pr in zip(oil_share,refs,prices)]
pre_oneoffs_2027=balances[1]-balances[2]+activity_adjustment[2]-activity_adjustment[1]+oil_adjustment[2]-oil_adjustment[1]
assert round(pre_oneoffs_2027,2)==.08
out["conditional_forecast_2027"]={"nominal_gdp_brl_bn":gdp_forecast,"annual_balance_pct":balances,"gap_pct":gaps,
    "net_revenue_pct_gdp":revenues,"brent_assumption_usd":prices,"brent_reference_usd":refs,
    "royalties_brl_bn":royalties,"output_gap_adjustment_pct":activity_adjustment,"oil_adjustment_pct":oil_adjustment,
    "impulse_before_oneoffs_and_credit_pp":pre_oneoffs_2027}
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
