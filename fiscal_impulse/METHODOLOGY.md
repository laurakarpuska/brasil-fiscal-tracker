# Methodological specification (v0.1, 2026-11-25)

## Common accounting

Government central RTN above-the-line, nominal BRL million. Net revenue R = total revenue minus sharing; primary expenditure G; primary surplus P = R - G. BCB nominal GDP rolling 12-month series is a preliminary scaling denominator. Use rolling 12-month sum of flows divided by published rolling nominal GDP at month end; do not sum the already rolling GDP series. End-quarter rolling-year levels are not seasonally adjusted quarterly flows. Annual comparisons are December-to-December. September 2026 is rolling-year, not 2026 full-year. No target exclusions from observed expenditures. Preserve below-the-line comparison independently.

Headline diagnostic H(t) = -(P12(t)/Y12(t) - P12(t-12)/Y12(t-12))*100. Decompose exactly as change in expenditure share minus change in net revenue share. In nominal GDP ratios, changes can include denominator, composition and cycle effects.

## Pillar 1 — stance

CAPB = cyclically adjusted primary balance, retaining genuine demand-relevant one-offs for this convention; report both nominal balance adjusted and % potential GDP. Stance = -change(CAPB share); positive expansion. Separately, BCB-style stance level = minus deviation of cycle/outlier-adjusted primary balance from trend; this is not the same as change in CAPB. Document time horizon and vintage-specific potential GDP. BCB 2011 methods: fixed-base IMF-style, moving-base Dutch, estimated-elasticity OECD. Reproduce original equations, data/units and benchmarks before applying updated sample.

## Pillar 2 — demand

Benchmark official SPE IEG, spending only: sum over expenditure groups of four-quarter multipliers times changes in expenditure/GDP shares. SPE 2025 bulletin reports personnel 0.74, transfers 2.68, investment 3.45, other 0.74. These are published model-dependent estimates, not chosen central calibration. Full proposed indicator = spending contributions minus revenue contributions using positive magnitudes for tax multipliers. Distinguish unadjusted official benchmark, cycle-adjusted accounting proxy, and identified dynamic shocks. Apply each multiplier at its estimated horizon, avoid double-counting lags. Consider redistribution, oil windfalls, concessions, dividends, precatorios, subsidies, public credit and tax compensation separately. No causal attribution from observed ratio changes alone.

## Pillar 3 — structural adjustment

SPB removes cyclical effects, commodity-price deviations and nonrecurring events in line with SPE conventions; use potential GDP and documented vintage. Structural adjustment = change in SPB share; positive consolidation. Maintain bridge observed = structural + cyclical + one-offs (and any denominator/reconciliation adjustment explicitly identified). A structural balance estimate is not automatically a measure of permanent legislation; cross-check fiscal measures and execution.

## Verified official reference catalog (2026-11-25)

- BCB, Relatorio de Inflacao, June 2011, box Impulso Fiscal: https://www.bcb.gov.br/content/ri/relatorioinflacao/201106/RELINF201106-ri201106b2p.pdf
- BCB, Relatorio de Inflacao, June 2024, p. 99, IS equation: https://www.bcb.gov.br/content/ri/relatorioinflacao/202406/ri202406p.pdf — defines fiscal regressor as central government primary balance corrected for outliers, cycle-adjusted and detrended. Exact filter/outlier implementation not yet verified.
- SPE structural fiscal balance, methodology, data, R code: https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural
- SPE published workbooks: https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural/tabelas-de-dados — latest workbook verified in this catalog is 2024; bulletin includes preliminary 2025 H1. Do not assume later vintages acquired.
- SPE, Impulso Estrutural do Gasto, 2024 and preview 2025: https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/conjuntura-economica/estudos-economicos/2025/boletim-ieg-2024-previa-de-2025.pdf
- RTN: https://www.tesourotransparente.gov.br/ckan/dataset/resultado-do-tesouro-nacional ; archived edition and provenance linked in project README.

Status: official references identified, headline diagnostic implemented. SPE files not yet downloaded; no estimates of CAPB, SPB or multiplier-weighted demand have been produced. 
