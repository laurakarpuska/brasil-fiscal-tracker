# Methodology

## Accounting and impulse

A surplus is positive. For a balance B and nominal GDP Y, the raw impulse is -100 times the annual change in B/Y. A positive value indicates expansion in this accounting convention. BCB central-government below-the-line results and RTN above-the-line flows are reported separately. Their difference is retained. The RTN decomposition is the change in the expenditure share minus the change in the net revenue share. It closes to the RTN balance change, not necessarily to the BCB change.

The historical inputs are the October 2026 RTN and BCB monthly vintage and the archived IBGE seasonally adjusted quarterly real GDP index. The RTN–BCB monthly source is joined on month and uses the BCB rolling nominal GDP at December for annual denominators. Source hashes and validation are in data/monthly_2026-10/manifest.json. The nominal denominator is the BCB GDP vintage in the bridge. The latest complete common year is 2025. The monthly 12-month benchmark and SPE spending-weighted IEG remain in fiscal_impulse. SPE multipliers are model-dependent and do not identify the effect of a current package.

## Cycle and structural position

The baseline applies a two-sided HP filter with penalty 1,600 to log quarterly real GDP, using complete years through 2025. The annual gap is the log ratio of the sum of observed quarterly index levels to the sum of exponentiated trend levels. A revised-data, two-sided filter uses future observations and has endpoint uncertainty. It is not a production-function estimate of potential output.

For net revenue R and elasticity e, estimated cyclical revenue in actual-GDP percentage points is 100(R/Y)[1-exp(-e gap)]. Baseline e is one. The expenditure elasticity is zero. Subtract this cyclical revenue from the BCB primary ratio to obtain a conditional CAPB proxy. This uses RTN net revenue as a proxy for the BCB perimeter. The sensitivity grid uses penalties 400, 1,600 and 6,400 and elasticities 0.8, 1.0 and 1.2. These are assumptions, not confidence intervals.

The structural proxy subtracts SPE's published net nonrecurring component, in actual-GDP units, from the CAPB proxy. The 2024 workbook supplies 1997–2022 and the 2025 bulletin supplies 2023–2025. The change in the hybrid proxy is left blank in 2023 because the SPE vintage changes. The older workbook and newer bulletin are also reported separately in spe_published.csv. The workbook contains quarterly observations through 2025Q2 and annual observations through 2024. This combines two methodologies and does not independently reproduce SPE's commodity, tax-base or potential-output adjustments. SPE structural balances use potential GDP and are kept in a separate column. Missing one-offs remain missing.

## Credit and quasi-fiscal channels

OSU credit-benefit costs, new BNDES-resource investment credit (BCB SGS 20694), and outstanding credit (SGS 20604) measure different objects. The existing fiscal_impulse audit documents the 2025 OSU method change and partial overlap with primary accounts. The BFDI is an accounting sensitivity and is not a validated demand impulse.

The new credit sensitivity uses the change in contracted BNDES investment credit as a share of GDP. It multiplies this change by assumed additionality and an assumed demand coefficient. It is a scenario illustration conditional on constant additionality, timing and coefficients. Contracting differs from disbursement. Private substitution, amortization, fiscal cost and the monetary response are not identified. No scenario is added to the headline balance change. In 2025 the credit-flow share rose by about 0.172 pp; with 50% additionality and coefficient 0.5 the illustrative effect is 0.043 pp. This is not a GDP forecast.

## Budget bridge

The PLOA and IFI figures come from the repository's transcribed comparison and require line-by-line source validation. The approved congressional figures are from the Senate's 17 December report. The congressional text was sent for sanction at that source date. The internal baseline is the 30 November draft, with revenue and GDP marked provisional in its source. Its spending is residual. All fiscal differences are in R$bn.

The Senate reports a R$31.5bn net revenue revision versus the proposal. The remaining -R$6.3bn change is unallocated across spending and other adjustments pending detailed annexes. The R$64.7bn difference between integral and target balances is the implied exclusion total. Risk scenarios hold exclusions and spending fixed. The budget comparison uses the internal 2027 GDP for every scenario and the internal 2026 central-government balance as the common starting point. It is a comparison convention.

Original package estimates are from the Executive's 7 December presentation. EC 143 and Law 15.588 changed legal status and scope. The R$78.4bn original spending estimate, R$22bn revenue estimate and R$60.8bn LC 239 aggregate sum to R$161.2bn in the original presentation. This is not a validated incremental primary improvement. Measures can overlap, reallocate spending or change payment timing. Do not add the register to the approved budget.

## Sources

- [BCB fiscal statistics](https://www.bcb.gov.br/estatisticas/estatisticasfiscais)
- [SPE RFE 2025](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf)
- [Congressional budget approval](https://www12.senado.leg.br/institucional/presidencia/destaque-noticia/congresso-nacional-aprova-orcamento-de-2027-e-analisa-vetos-presidenciais)
- [Executive package FAQ](https://www.gov.br/secom/pt-br/acompanhe-a-secom/noticias/2026/12/nova-etapa-de-plano-fiscal-equilibra-contas-e-amplia-investimentos-sem-cortar-direitos/faq-2013-plano-do-equilibrio-das-contas-crescimento-economico-e-incentivo-ao-investimento.pdf/@@download/file)
- [EC 143 promulgation](https://www12.senado.leg.br/noticias/materias/2026/12/11/congresso-promulga-emenda-do-ajuste-que-pode-poupar-r-1-trilhao-em-10-anos)
- [PL 6155 legislative record](https://www.camara.leg.br/proposicoesWeb/fichadetramitacao?idProposicao=2662639)

## Rolling and forecast measures

Monthly rolling impulses compare the last 12 months with the preceding 12 months. Quarter-end series sample the same windows at quarter end. These measures overlap and cannot be summed across quarters. The October 2026 reading therefore differs from the September quarter-end reading.

Forecast cycle scenarios use the archived November internal revenue and spending baseline with hypothetical 2026 output gaps of -1%, 0% and 1%, and changes of -1, 0 and 1 pp. They apply the same revenue elasticity formula as the historical proxy. No forecast gap is asserted and no one-offs are forecast. The forecast vintage is independent of the updated historical data.

## Data refresh

The BCB source downloader reports historical identity discrepancies before 2010, including small amounts in old nominal currency series and rounded percentage series. The refresh retains the original source values, requires no failures from 2010 onward, and records the original validation status. RTN identities are separately checked by its extractor. The refreshed data are written to a new directory and can be selected with FISCAL_MONTHLY_FILE.

The SPE workbook is archived at data/spe_2024/series_historicas_rfe_2025_2024.xlsx with its SHA-256 and source URL in the adjacent manifest. Extract it with python fiscal_research/scripts/extract_spe.py. The workbook's quarterly ratios are used as published. Year-on-year changes are calculated within vintage. The newer bulletin's figures are rounded to 0.01 pp.

The congressional final report, section 1.4, identifies the exclusion components. Its URL and PDF hash are recorded in data/budget_report_manifest.json. The reported total is used in risk calculations because rounded components need not sum exactly.
