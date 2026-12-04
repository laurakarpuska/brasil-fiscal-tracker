# Parafiscal measurement audit

Data cut: **4 December 2026** · branch: `fiscal-impulse`.

## Decision

The current BFDI is not a validated fiscal-demand measure. Keep its calculation as a transparent accounting sensitivity, but do not use the arbitrary one-for-one total as a headline impulse or output contribution. Report the primary-balance benchmark, OSU credit-benefit cost, and directed-credit quantity/stock series separately until their perimeters and causal effects are reconciled.

## 1. Four different estimands

1. **Budgetary fiscal stance:** revenue and spending policy recorded in the primary accounts, ideally corrected for the cycle.
2. **Credit-subsidy cost:** OSU's estimate of the economic return gap on preferential public credit relative to the Treasury's funding opportunity cost.
3. **Directed-credit quantity:** newly contracted credit, cash disbursements, net credit growth, or outstanding balances.
4. **Output demand effect:** counterfactual real activity caused by an identified policy shock, conditional on monetary-policy response and the state of the economy.

These objects are related but not interchangeable. Equal percentage-point changes in a primary-balance ratio and an imputed credit-cost ratio do not imply equal output responses.

## 2. What the OSU credit-benefit series measures

The [January 2026 MTBFC](https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/subsidios/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-1/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-versao-janeiro-2026.pdf) compares returns on funds, programmes, and credit operations with the Treasury's cost of opportunity. For fund-based calculations, it compares observed net worth with the net worth that would result from compounding resources at the opportunity cost, adjusted for non-financial transfers. The reference rate is the average issuance cost of domestic federal debt over the previous twelve months.

The OSU annual amount is not new lending, the change in the credit stock, a cash budget outlay, or a direct estimate of demand. It can move with funding-cost benchmarks, portfolio composition, transfers, amortization, defaults, and methodology. Program values can be negative and must not be truncated at zero.

The 10th OSU edition illustrates this sensitivity. It attributes about R$12bn of the roughly R$19bn rise in the FAT credit benefit in 2025 to the higher average Treasury issuance cost. For FMM, about R$9.5bn of its R$15.5bn annual rise is attributed to the new estimation method and about R$1bn to funding-cost changes. Seven funds changed method in 2025; hypothetical comparable values are published for 2020–2024. Thus, a rise in the aggregate OSU credit amount is not, by itself, evidence of a comparable increase in new policy credit.

Sources: [OSU 2025, 10th edition](https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/orcamento-de-subsidios-da-uniao/relatorioosu_2025.pdf/@@display-file/file); [MTBFC, January 2026](https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/subsidios/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-1/manual-tecnico-dos-beneficios-financeiros-e-crediticios-mtbfc-versao-janeiro-2026.pdf).

### Programme-level extraction and method bridge

The official workbook's Tab_1 programme lines are now transcribed into [621 annual programme observations](data/osu_credit_programs_annual.csv) for 27 programmes (2003–2025). The extraction preserves numeric reports, blanks, and “n.d.” separately; it validates component sums only when every programme line is numeric. The [manifest](results/osu_credit_programs_extraction_manifest.json) records the workbook SHA-256, row coverage, status counts, and complete-year checks. Published 2020–2024 values use the prior method; 2025 is the first current-method year.

OSU 2025 Appendix C, Table 5 publishes simulations of the revised method for 2020–2024. The programme-level transcription and sum check are in [the bridge input](data/osu_credit_methodology_bridge_programs.csv), [the annual audit output](results/osu_credit_methodology_change_by_program.csv), and [the machine-readable validation](results/osu_credit_methodology_bridge_audit.json). Aggregate values below use the official totals; the component transcription differs by at most R$0.001 million (R$1,000), due to source rounding.

| Year | Published method (R$bn) | Revised-method simulation (R$bn) | Method-only change (R$bn) |
|---:|---:|---:|---:|
| 2020 | 8.843 | -3.957 | -12.800 |
| 2021 | 30.480 | 10.430 | -20.049 |
| 2022 | 95.204 | 84.907 | -10.298 |
| 2023 | 82.850 | 70.215 | -12.635 |
| 2024 | 50.498 | 45.507 | -4.991 |

For 2024, the largest offsets are FIES (-R$11.783bn) and FMM (+R$9.542bn); FDA (-R$1.572bn), FDNE (-R$0.819bn), and FDCO (-R$0.465bn) also lower the simulated estimate. The net -R$4.991bn is a measurement-method revision, not a reduction in credit supply, fiscal expenditure, or demand. “Other credit benefits” are unchanged by construction in Table 5.

![OSU 2025 programme-level methodology bridge](figures/osu_credit_methodology_bridge.svg)

## 3. Primary-accounting perimeter

The OSU says the credit-benefit estimate captures the economic effect on public debt, including its non-primary component. It also identifies programmes whose credit operations are partly recorded in the central-government primary result: FIES, Pronaf, Proex, and the Constitutional Financing Funds. Under *net lending*, some disbursements count as primary expenditure and repayments as deductions. The OSU calls the primary-accounting and credit-benefit views complementary.

This does not mean all OSU credit costs are counted in the primary balance, nor that all are outside it. It does mean the aggregate is not a demonstrably disjoint accounting partition. The BFDI adds the aggregate primary-balance change to the total OSU credit-cost change without a programme cash bridge, so it has no validated interpretation as net support or demand. Whole-programme subtraction would also be wrong where only part of a programme has primary impact.

The [programme scope crosswalk](data/osu_credit_primary_scope.csv) maps the OSU workbook rows to the report's primary-accounting discussion:

| OSU programme / group | Primary-accounting status in OSU | Implication |
|---|---|---|
| Constitutional Financing Funds (FNE, FNO, FCO) | Partial | The OSU does not report a primary-accounting split beside the aggregate credit-cost row. |
| FIES | Partial | A programme-specific primary expenditure component exists; the OSU credit-cost amount does not split it out. |
| Pronaf (financing) | Partial | Net-lending disbursements enter primary expenditure and repayments are deductions; no split is provided here. |
| Proex (financing) | Partial | Net-lending disbursements enter primary expenditure and repayments are deductions; no split is provided here. |
| Remaining individual credit-benefit rows | Not individually identified | Unknown is not zero; no programme-specific primary share is inferred. |

The crosswalk documents accounting scope only. It does not reconcile cash amounts, establish an overlap amount, or justify subtracting an entire programme from either series.

Financial subsidies are generally budgetary primary outlays and tax expenditures reduce measured primary revenue relative to a tax benchmark. They remain excluded from the BFDI. That exclusion does not resolve the credit-programme issue; reconciliation must match programme, period, perimeter, and accounting concept.

## 4. Directed-credit quantity monitor

We archived BCB monthly series [20694](https://dadosabertos.bcb.gov.br/dataset/20694-concessoes-de-credito-com-recursos-direcionados---pessoas-juridicas---financiamento-de-invest) and [20604](https://dadosabertos.bcb.gov.br/dataset/20604-saldo-da-carteira-de-credito-com-recursos-direcionados---pessoas-juridicas---financiamento-co). Series 20694 records new contracted PJ investment-credit operations using BNDES resources; 20604 records end-of-month outstanding stock. Coverage and definitions are in [BCB_DIRECTED_CREDIT.md](data/BCB_DIRECTED_CREDIT.md).

| Observation | New concessions (20694) | Outstanding stock (20604) |
|---|---:|---:|
| 2024 | R$64.625bn over the year; 0.5486% GDP | R$434.847bn in December |
| 2025 | R$91.823bn over the year; 0.7208% GDP | R$482.112bn in December |
| Latest archived | R$69.489bn in Jan–Oct 2026; +5.8% nominal y/y | R$496.366bn in September 2026; +9.2% nominal y/y |

The 2025 flow rose 42.1% nominally. The 2026 comparison is nominal and not annualized. The series are not deflated, do not identify net additionality or private-credit substitution, and cover only the BCB series' stated BNDES-resource corporate investment scope. They are not added to OSU or BFDI.

## 5. Status of the BFDI prototype

[
BFDI_t(\lambda)=-100\Delta(PB_t/Y_t)+\lambda\,100\Delta(C_t^{OSU}/Y_t).
]

The 2025 value at \(\lambda=1\) remains +0.3145 pp of GDP in the source panel: +0.0756 pp from the primary-balance change and +0.2389 pp from the comparable OSU credit-benefit change. The arithmetic is reproducible; its demand interpretation is not. \(\lambda=1\) is an arbitrary one-for-one coefficient, not a neutral or estimated weight. The existing OLS/HAC and pseudo-OOS results use primary-balance changes and do not validate BFDI or the BCB credit quantities. No causal output effect has been estimated for the parafiscal component.

## 6. Measurement stack and identification plan

Until an identified model is available, publish the vector, not one composite:

- **Fiscal benchmark:** primary-balance change and source-consistent BCB/SPE structural measure.
- **Credit cost:** OSU level and change by programme, with methodology vintage and drivers such as the Treasury issuance-cost benchmark.
- **Credit quantity:** BCB concessions and stocks; add BNDES disbursements only with explicit coverage and timing.
- **Demand effect:** counterfactual output response by instrument and horizon.

A model-based demand measure is
[
D_{t,h,s}=\sum_j m_{j,h,s}\,\varepsilon^{policy}_{j,t}/Y_t,
]
where \(\varepsilon^{policy}_{j,t}\) is an identified policy innovation and \(m_{j,h,s}\) its output response at horizon \(h\) and state \(s\). For directed credit, the shock must capture net additional credit relative to a credible counterfactual, including substitution from private borrowing. Gross concessions and OSU's imputed cost are not substitutes for that shock.

Next research steps:

1. Rebuild OSU cost by programme and vintage, separating funding-rate, policy/portfolio, accounting-transfer, credit-loss, and methodology contributions where data permit.
2. Map each programme's primary cash treatment to the OSU estimate on a common period and perimeter.
3. Separate contract, approval, and cash-disbursement dates; reconcile them with BCB credit concessions and stocks.
4. Estimate borrower/programme additionality with a credible design and test effects on total borrowing, including private-credit substitution.
5. Estimate output responses using identified local projections, SVAR, or equivalent; report instrument, horizon, sample, fiscal-news timing, monetary response, and uncertainty.
6. Repeat forecast evaluation with genuine real-time GDP and fiscal-data vintages.

## Replication

```bash
python fiscal_impulse/scripts/update_parafiscal_credit.py
python fiscal_impulse/scripts/build_parafiscal_credit_monitor.py
```
