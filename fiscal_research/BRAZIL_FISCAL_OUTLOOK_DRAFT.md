# Five questions on Brazil’s fiscal outlook

*Working draft | 21 December 2026 | Internal review*

Brazil enters 2027 with a wide gap between the approved budget and our November baseline. The gap matters for the fiscal impulse, but the headline balance also hides the composition of adjustment. In 2025, temporary receipts fell sharply, while public credit expanded. We organize the evidence around five questions.

## 1. What is the fiscal impulse?

The observed central-government impulse is the negative change in the primary balance as a share of GDP. A positive number indicates easing. In 2025, the balance deteriorated by 0.07 percentage points of GDP. The latest rolling 12-month measure, through October 2026, instead signals 0.04pp of tightening relative to the preceding 12 months. The rolling comparison does not establish the full-year 2026 result.

The 2025 decomposition shows why the headline is only a starting point.

| Component | Contribution, pp of GDP |
|---|---:|
| Observed impulse | +0.07 |
| Activity adjustment | −0.06 |
| Nonrecurring revenue adjustment | −0.75 |
| Selected oil-price adjustment | −0.01 |
| Partial structural impulse | **−0.75** |
| Illustrative BNDES credit contribution | +0.17 |
| Partial impulse including credit | **−0.58** |

Figures may differ slightly from the sum of rounded entries. The structural proxy covers selected oil revenues and SPE-classified nonrecurring items. It is incomplete. The activity correction uses a two-sided output filter and unit revenue elasticity in the baseline. Across the tested specifications, the activity-adjusted impulse ranges from +0.01pp to +0.12pp. The small correction can change sign.

![Recent impulse decomposition](results/note_audit/grouped_2022_2025.png)

[Longer historical chart](results/note_audit/grouped_2010_2025.png) · [Methodology and sensitivity](NOTE_METHODOLOGY_REVIEW.md)

## 2. What explains the difference between the headline and the structural proxy?

Net nonrecurring revenue fell from 0.81% of GDP in 2024 to 0.06% in 2025 in the SPE classification. Removing that decline reveals a stronger improvement in the recurring balance. The SPE’s own structural measure implies 1.15pp of tightening, measured relative to potential GDP. Its broader commodity treatment and different denominator limit direct comparisons.

Public credit may have offset some of the tightening. BNDES gross disbursements rose from R$133.68bn to R$169.70bn, an increase of 0.19pp of GDP. Applying the investment response of 0.89 reais per real of credit reported by [Barboza, Sant’Anna and Furtado](https://doi.org/10.1007/s10368-026-00773-0) produces an illustrative 0.17pp contribution. Using the alternative coefficient of 0.46 produces 0.09pp.

These are scenarios. The research estimates an investment response over multiple periods. Our annual calculation assumes a timing mapping and equal output transmission per unit of credit-induced investment and budget impulse. Gross disbursements include unsubsidized lending and can replace private credit. A causal aggregate demand effect remains unidentified.

Treasury funding, guarantees, tax expenditures and financial subsidies require separate reconciliation. Tax expenditures already affect revenue, and funding flows can be financial transactions. Adding gross costs to the credit scenario risks double counting. The residual subsidy scenario adds about 0.01pp under explicit assumptions and is excluded from the central presentation.

[Credit scenarios](INTEGRATED_IMPULSE.md) · [Other quasi-fiscal channels](PARAFISCAL_AGGREGATE.md)

## 3. How much adjustment would stabilize debt?

Debt stabilization depends on the effective interest rate, nominal GDP growth and stock-flow adjustments. For a consistent general-government perimeter, let d be debt as a share of GDP, i the effective nominal interest rate, g nominal GDP growth and s the stock-flow adjustment as a share of GDP. The stabilizing primary surplus is

\[
p^* = \frac{i-g}{1+g}d_{t-1}+s.
\]

The following arithmetic illustrates sensitivity. It uses a hypothetical starting debt ratio of 90.00% of GDP and zero stock-flow adjustments. The interest rate is the effective rate on the debt stock.

| Effective interest rate | Nominal growth 6.00% | 8.00% | 10.00% |
|---|---:|---:|---:|
| 10.00% | 3.40% | 1.67% | 0.00% |
| 12.00% | 5.09% | 3.33% | 1.64% |

Entries are required primary surpluses as a share of GDP. They are illustrative and do not constitute our debt forecast. The central-government balance in this note cannot be directly substituted for the general-government balance. A full debt projection must reconcile coverage, interest accrual and stock-flow adjustments.

## 4. What does the 2027 budget imply for the impulse?

Congress approved a R$43.80bn primary surplus on 17 December. The target-compliance measure rises to R$108.50bn after authorized exclusions. Our November internal forecast, prepared before the final congressional text, showed a R$72.67bn deficit. The integral balance gap is R$116.47bn.

Using the same 2026 starting balance of −0.30% of GDP and the same 2027 GDP denominator gives the following comparisons.

| 2027 scenario | Primary balance, R$bn | Raw impulse, pp of GDP |
|---|---:|---:|
| Original proposal | +18.60 | −0.43 |
| Congress | +43.80 | −0.60 |
| IFI, October vintage | −86.10 | +0.29 |
| Internal, November vintage | −72.67 | +0.20 |

The internal easing combines a 0.57pp contribution from a lower net-revenue share and a −0.37pp contribution from a lower spending share. The full gap with Congress remains unallocated. Reconciling the final annexes is necessary to distinguish revenue assumptions, spending execution and timing. We have no defensible 2027 structural or credit impulse forecast yet.

[Budget comparison data](results/budget_comparison.csv) · [Congressional approval](https://www12.senado.leg.br/institucional/presidencia/destaque-noticia/congresso-nacional-aprova-orcamento-de-2027-e-analisa-vetos-presidenciais)

## 5. What financing can the market expect?

The Treasury’s 2027 annual financing plan puts federal financing needs at R$2.17tn, including R$2.05tn of domestic market maturities. The plan projects federal debt of R$10.90tn–R$11.50tn at end-2027. The liquidity reserve covers 6.60 months of obligations under the Treasury’s definition.

Maturities create a substantial refinancing requirement. The Treasury can draw on its reserve and vary issuance timing. The concentration of Selic-linked maturities gives it an opportunity to change the debt mix through new fixed-rate and inflation-linked issuance. Financing needs and net issuance differ because the latter also depends on cash management and other financing flows. The primary balance alone cannot determine market supply.

[2027 annual financing plan](https://www.tesourotransparente.gov.br/publicacoes/plano-anual-de-financiamento-paf/2027/114) · [Treasury release, 18 December](https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/dezembro/tesouro-nacional-estima-necessidade-de-r-2-17-trilhoes-para-financiar-o-governo-federal-em-2027)

## Scope and sources

The historical headline uses the BCB central-government primary balance. Revenue adjustments use RTN and SPE data, with a reconciliation retained in the series. State and municipal balances are outside the headline perimeter. A broader public-sector measure requires consistent consolidation of transfers and financial operations. The credit scenario is a sensitivity estimate in budget-equivalent units and should not be read as a GDP growth forecast.

[Historical components](results/historical_bars/annual_components.csv) · [Forecast inputs](data/internal_baseline.csv) · [SPE structural fiscal bulletin](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf)
