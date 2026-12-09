# Brazil Expenditure Simulator

## Status and intended use

This branch contains a reproducible empirical benchmark and a 2027–36 policy scenario engine. It is **not a single official forecast and not yet a fully identified structural expenditure model**. The historical expenditure block is estimated from Treasury cash data; component forecasts are reduced-form trend rules selected by rolling-origin validation. The post-2027 macro path, spending-rule mechanics, cap-excluded share, and several policy paths are explicit assumptions. See `results/run_report.json` for machine-readable estimates and limitations.

The current empirical benchmark uses monthly Treasury expenditure paid data for 2008–September 2026, annualizes 2008–25, deflates to 2025 prices, and forecasts one year ahead. Separate administrative count/value drivers are used only where their out-of-sample gains survive the prespecified comparison against the direct cash series.

## Main empirical findings

| Exercise | Result | Interpretation |
|---|---:|---|
| Bottom-up `logtrend5` aggregate rolling-origin backtest, 2014–25 | MAPE 7.10%; MAE R$157.1bn; RMSE R$225.3bn (2025 prices) | Forecast method comparison, not coefficient precision |
| Same method, 2014–19 | MAPE 4.73% | Pre-pandemic window |
| Same method, 2020–25 | MAPE 9.46% | Material deterioration in the pandemic/post-pandemic window |
| Unanchored 2026 model vs Treasury RARDP | R$2,564.4bn vs R$2,694.5bn (−4.83%) | Meaningful underprediction; not calibrated away |
| Unanchored 2027 model vs PLOA / IFI | R$2,753.2bn vs R$2,830.1bn / R$2,806.9bn (−2.72% / −1.91%) | External benchmark comparison before applying the PLOA scenario anchor |
| AEPS count × unit-value extension, BPC | Validation MAPE 0.21%; 2024–25 holdout 2.29%, vs direct RTN 3.35% / 4.79% | Adopted for BPC forecast growth under the two-window rule |
| AEPS count × unit-value extension, RGPS | Validation MAPE 0.04%; holdout 4.12%, vs direct RTN 2.77% / 0.72% | Rejected despite very low validation error; RGPS uses direct cash trend |

Forecasts are one-year-ahead rolling-origin comparisons for 2014–25, with 2014–23 used to select methods and 2024–25 held out for later evaluation. Across aggregate alternatives, common bottom-up `logtrend5` has 8.15% validation MAPE and 1.83% holdout MAPE; the component-wise validation-selected combination used for the scenario projection has 9.66% and 0.86%, respectively. The holdout has only two forecasts and cannot outweigh validation performance on its own. We retain component-level selection for projection transparency, but show the simpler logtrend benchmark beside it and flag aggregate method selection as open research. See `results/benchmark_method_summary.csv`; component scores and errors are in `results/backtest_scores.csv` and `results/rolling_origin_predictions.csv`.

## Sources and imported data

| Input | Coverage / role | Source and handling |
|---|---|---|
| RTN paid expenditure | Monthly 2008–Sep 2026; historical component model | Treasury Result of the National Treasury (RTN) detailed monthly data, imported in `data/rtn_paid_selected.csv` and `../siga_short_term/data/rtn/2026-09/rtn_value_paid_monthly.csv`; paid cash is distinct from authorization and budget appropriation |
| IPCA | Monthly Jan 2008–Dec 2025 | BCB SGS 433; monthly flows deflated observation by observation into 2025 R$ |
| DBGG | Monthly through Oct 2026 | BCB SGS 13762; latest level starts debt simulations at 83.7% of GDP |
| RGPS and BPC administrative drivers | Historical annual count/value supplement through 2023; monthly count/value tables for 2024–25 | AEPS official archives, parsed by `scripts/import_aeps_driver_history.py`; year-end counts through 2023, 2024–25 monthly average stock and December position |
| UI administrative series | 2000–Jan 2025 in the source workbook; cash values through Apr 2025 | Ministry of Labour and Employment (MTE), Seguro-Desemprego statistical tables; formal-worker coverage only |
| Bolsa Família | Dec 2023, Dec 2024 and Dec 2025 recipient/family snapshots | MDS municipal payment workbooks; Alagoas 2025 uses November because no December workbook was available |
| PLOA/IFI cash lines | 2027 | Official PLOA/IFI cash projection table; component anchors are selected lines plus transparent residuals |
| Ceiling and target | 2027 PLOA, 2028–30 PLDO, scenario extension to 2036 | Budgetary ceiling exclusions and primary-target exclusions are kept in separate output tables |

Import manifests record URLs, retrieval date, checksums where the source is downloaded, and scope decisions. The Treasury historical cash components reconcile exactly to total primary expenditure by assigning an explicit residual to `Other_mandatory`; this is an accounting residual, not an observed homogeneous program series.

### Component map and driver limits

The cash history separates RGPS, payroll, BPC, Fundeb, judicial/OCC, Bolsa Família, other flow-controlled spending, discretionary spending, and an `Other_mandatory` residual. RTN reports abono salarial and unemployment insurance jointly. UI is proxied with MTE formal-worker cash payments; wage bonus is the residual of the combined RTN line. For the 2027 anchor, the two are split using the latest complete MTE share (2024, 56.15%). This is a scope-mismatched proxy, not a separately reported Treasury split.

Only RGPS/BPC have a sufficiently long official administrative count/value series in the current import. The BPC extension uses AEPS year-end benefit stock and annual issued value per December benefit; it is forecast-selected only because it beats the direct RTN method in both validation and holdout. RGPS is not adopted because its holdout error is worse. Payroll, UI/wage bonus, Fundeb, judicial payments, Bolsa Família and remaining categories currently use direct RTN reduced-form trends. One-year Bolsa Família and payroll snapshots are descriptive, not a time-series driver estimate. No component growth entry in `results/projection_growth_used.csv` should be interpreted as a causal elasticity.

## PLOA, IFI and Treasury reconciliation

`results/projection_reconciliation.csv` reports the perimeters separately:

- PLOA Table 14 primary appropriations: R$3,418.4506bn, including R$592.3622bn in revenue-sharing transfers. Net budgetary primary expenditure is R$2,826.0884bn.
- Table 14 in-ceiling budgetary appropriation is R$2,576.5441bn against an individualized limit of R$2,576.5446bn; the R$0.0005bn difference is display rounding. Table 15's authoritative ceiling-exclusion total is R$249.5444bn. Detailed Table 15 rows are nested or overlapping; only its official total is additive. Revenue-sharing transfers are outside primary expenditure and must not be added to Table 15.
- PLOA's 2027 financial/cash projection is R$2,830.1bn spending and R$2,848.7bn net primary revenue, for an effective primary balance of R$18.6bn. Cash expenditure exceeds net budgetary appropriation by R$4.0116bn; the model keeps this timing/scope bridge explicit instead of treating the two as interchangeable.
- IFI's 2027 cash projection is R$2,806.9bn expenditure and R$2,720.8bn net revenue, for a −R$86.1bn effective balance. Relative to IFI, PLOA assumes R$127.9bn more revenue and R$23.2bn more spending, leaving a R$104.7bn primary-balance gap.
- PLOA target exclusions total R$64.7356bn (including R$59.1804bn of precatórios outside the target, R$5.0bn strategic defence and R$0.5552bn temporary health/education). Thus PLOA target-adjusted primary balance is R$83.3356bn. Precatórios within the target still affect effective expenditure and balance.
- Treasury's fifth 2026 RARDP projection has effective primary balance −R$89.3065bn, reported target exclusions R$76.9847bn and target-adjusted balance −R$12.3218bn.

The PLOA/IFI source CSV is `../governo_central/projecoes_2027_ploa_ifi.csv`. Full budgetary/cash bridges, selected line differences and both legal exclusion schedules are included as CSVs for independent inspection.

## Estimation and projection method

1. Monthly RTN cash spending lines are joined to the total paid series, MTE UI cash, and BCB IPCA. RTN lines are converted from R$ million to R$ billion, and monthly observations are CPI-deflated before annual aggregation.
2. Components are forecast with three candidate rules: last observation (`naive`), mean of the last three annual log changes (`mean3`), and five-year log-linear trend (`logtrend5`), with growth winsorized at ±30% for numerical stability. Select each component's rule by mean absolute percentage error over rolling one-year origins 2014–23. Report the untouched 2024–25 holdout separately.
3. The BPC/RGPS administrative extension forecasts benefit stock and real annual amount per December benefit separately. It is accepted only if MAPE beats the selected direct RTN method in both validation and holdout windows.
4. Unanchored estimates are compared with Treasury 2026 RARDP, PLOA 2027 and IFI 2027. The policy engine then anchors 2027 components to the PLOA cash table; this is an explicit official projection anchor, not a fit to the model's estimate.
5. From 2028, component levels evolve at the selected reduced-form real growth rates plus the assumed GDP deflator. Revenue real growth (3.0%), real GDP growth (2.3%) and deflator (3.0%) are explicit scenario inputs, not estimated forecasts.

## Fiscal frameworks and scenarios

- **LC 200 baseline:** expenditure-ceiling real growth is 70% of net revenue real growth after a prior target hit and 50% after a miss, bounded at 0.6%–2.5%; the nominal deflator is then applied.
- **LC 239 conditional:** when the prior target is missed, the scenario assumes contingency adoption and limits the ceiling growth rate to 2.0% real or the LC 200 rule, whichever is lower. For 2027 the ceiling is reconstructed from the 2026 base, IPCA, statutory 2% increment and adjustment shown in the source law. The adoption of contingency measures is a scenario, not an estimated political response.
- **PEC central interpretation:** the initial text of PEC 26/2026 was filed in the Senate on 8 Dec 2026. It triggers when DBGG/GDP rises in the year before PLOA preparation and says the temporary limit on real expenditure growth must be below 1.8%, without incorporating that reduction into the limit's base. The model maps the trigger to DBGG at *t−2* versus *t−3*, holds the LC 200 path as the base, and uses the official FAQ's R$17.3bn 2027 standalone gap in each trigger year, indexed by the deflator. The R$17.3bn annual amount is an FAQ-based scenario input, not an amount in the constitutional text; its exact future-year legal equivalent remains uncertain.
- **PEC cumulative 1.8% counterfactual:** only this separate counterfactual compounds 1.8% real annual expenditure growth after the trigger. It is not the central interpretation.
- **PEC + LC 239:** combines the cap restrictions in a separate scenario.

The filed text requires at least half of total primary-expenditure savings to contribute to the primary result until debt stabilizes; the model sends half of gross cuts to the primary result and half to the investment fund. Its projected debt ratio rises through 2036, so the minimum remains active in the modeled horizon. Since reinvesting half of gross cuts leaves only half as net cap relief, the FAQ's 2027 standalone R$17.3bn net gap requires R$34.6bn gross cuts. Identified amendment and administrative cuts total R$21.3bn, so the model displays R$13.3bn of additional **unallocated required gross cuts**. It does not assign this residual to programs or treat it as estimated savings. The FAQ's R$78.4bn headline expenditure package is catalogued in `results/pec_announced_measures.csv`; article-by-article mechanisms and current model treatment are in `results/pec26_legal_mapping.csv`. Administrative and amendment cuts enter only as an aggregate target; tax-expenditure, party-fund, credit-offset, Fundeb, precatório and benefit-management effects are not separately quantified in core paths. The proposed digital-services CIDE and other revenue measures remain separate from spending savings and outside the revenue path until their bases, rates and implementation are specified.

### Savings by plan and interaction accounting

Every plan is compared with `LC200_baseline` using the same revenue and macro paths. Annual net cash-spending savings equal baseline total primary expenditure minus scenario total primary expenditure; positive numbers mean lower expenditure. This includes the PEC investment-fund spending inside the ceiling, so the comparison is net of reinvestment. Cumulative savings sum annual differences in constant 2027 reais; they are not discounted present values.

The fiscal rule feeds target attainment back into future ceiling growth. A policy path can therefore save spending in early years and later have a higher ceiling than the baseline; negative annual savings are possible even when cumulative savings remain positive. Read annual, cumulative and debt effects together.

`results/plan_savings_comparison.csv` reports annual and cumulative savings, primary-balance gains, DBGG changes, PEC gross cuts and the unallocated adjustment. `results/plan_interactions.csv` compares standalone LC 239 and central PEC savings with the combined scenario. The interaction is `combined − (LC239 standalone + PEC standalone)`: a negative amount is savings erosion from overlap; it must not be assigned to either policy twice. The cumulative path uses the same constant-2027-real convention. The 1.8% path is shown as a separate counterfactual and is not added to the PEC central path.

To add a future plan, implement its rule in `simulate_scenario`, register its display label, classification, constituent policy modules and additivity note in `SCENARIO_REGISTRY`, and add an explicit combination path before treating its savings as additive. The generated registry and interaction tables then make the inclusion and overlap assumptions visible.

### Mandatory / flow-controlled and discretionary paths

The dashboard also plots mandatory / flow-controlled and discretionary spending for every framework, alongside a common unconstrained-demand view. The fiscal rules in this version constrain aggregate expenditure; they do not identify which account takes the adjustment. The chart therefore offers two transparent **accounting allocations**, not estimates of realized program execution:

- **Discretionary first:** preserves the broad mandatory / flow-controlled group and assigns in-ceiling reductions to discretionary expenditure first; mandatory / flow-controlled expenditure falls only after discretionary in-ceiling demand is exhausted.
- **Pro rata:** allocates the in-ceiling nonfund spending envelope in proportion to the two groups' modeled demand.
- **Unconstrained demand:** displays the component-driver projection before ceilings; this path is common across policy rules.

All components except the RTN discretionary account are grouped as “mandatory / flow-controlled” for this display. That broad grouping contains residual and flow-controlled items and should not be read as a legal classification of each item. The model's fixed outside-ceiling share is distributed uniformly across component groups. PEC investment-fund spending is shown separately and included in the total. Every cap-adjusted group split reconciles to scenario cash expenditure. Health and education floors remain aggregate, cross-cutting constraints: because their component attribution is not identified, neither allocation should be interpreted as estimating how the floors change the composition of actual spending. The selected-year accounting table and `results/component_group_scenario_paths.csv` expose these choices and the reconciliation error.

### Health and education floors

Health and education are modeled as cross-cutting in-ceiling constraints, carved from the flexible expenditure envelope and never added to aggregate primary spending a second time. The PLOA floor values are scaled with projected net revenue because a complete annual statutory revenue denominator series is not imported. PLOA LOA appropriations are also shown as slack proxies. These are policy-floor overlays, not department-level estimates; `results/floor_overlay.csv` preserves the separate values and assumptions.

### Primary balance and debt

The engine reports effective primary balance as net primary revenue less total cash expenditure. Target-adjusted balance adds the target exclusions from its separately documented vintage schedule; it does not remove those amounts from effective expenditure. DBGG evolves using the standard debt-ratio identity: prior debt times `(1 + effective nominal interest)/(1 + nominal GDP growth)` less the consolidated public-sector primary balance as a share of GDP. The central-to-public primary balance bridge is the historical median; effective nominal interest is a recent-history proxy. Future stock-flow adjustments are set to zero. Revenue, GDP, debt interest and primary balance paths are scenarios, not market forecasts.

## Outputs

- `results/annual_projection.csv`: all five scenario paths, 2027–36, annual components, expenditure ceiling, primary balances, triggers and DBGG.
- `results/annual_projection_central_pec.csv`: central non-cumulative PEC path.
- `results/dashboard.html`: self-contained interactive dashboard with all scenarios on shared savings, debt, mandatory / flow-controlled and discretionary charts; the allocation selector changes the category split, and the year selector updates the savings, interaction and category accounting tables. No external JavaScript or service dependencies.
- `results/plan_savings_comparison.csv`, `results/plan_interactions.csv`, `results/policy_scenario_registry.csv`: auditable net-savings, marginal and overlap accounting for policy combinations.
- `results/component_group_scenario_paths.csv`: unconstrained component demand and both cap-adjusted category accounting allocations for every plan, with scenario totals and reconciliation errors.
- `results/pec26_legal_mapping.csv`: article-level mapping of the initial PEC 26/2026 text to modeled, partially modeled and unquantified policy measures.
- `results/figures/`: publication-style PNGs for historical/composition, ceiling scenarios, all-plan savings, mandatory / flow-controlled and discretionary paths, primary balance, debt, rolling forecast errors and sensitivity.
- `results/backtest_scores.csv`, `results/benchmark_backtests.csv`, `results/model_vs_official_benchmarks.csv`, `results/sensitivity_grid.csv`: model diagnostics.
- `results/projection_reconciliation.csv`, `results/ceiling_exclusions.csv`, `results/primary_target_exclusions.csv`, `results/component_classification_map.csv`, `results/pec_announced_measures.csv`: source/accounting maps.
- `results/run_report.json`: key results, assumptions and limitations.

Repository layout is now explicit: imported inputs in `data/`, data-import scripts in `scripts/`, the dashboard source in `templates/`, generated tables/figures in `results/`, and regression tests in `tests/`. `run_model.py` is the canonical entry point; `simulate.py` and `structural.py` are compatibility aliases that invoke the same model. The superseded `benchmark_2027.csv`, unreferenced raw MTE workbook copy, unused generated chart-palette file and Python bytecode caches were removed; the MTE importer fetches and fingerprints the official workbook on replication.

## Limitations and next research steps

1. The 2020–25 holdout MAPE is almost twice the 2014–19 error; the 2026 official benchmark miss is material. No retrospective calibration was used to hide it.
2. Annual component series are short and many have breaks, composition changes, small denominators or only a few administrative observations. Trend methods do not identify population, eligibility, wage, indexation or policy elasticities.
3. RGPS/BPC administrative annual issued values are not comparable one-for-one with RTN cash timing; MTE UI covers formal workers and stops in Apr 2025; the abono/UI split remains estimated by proxy.
4. Historical ceiling-excluded cash items are not fully mapped. The model holds the 2027 PLOA-implied out-of-ceiling share fixed in future years.
5. Floor denominators use net-revenue growth proxies; spending composition within health and education is not separately modeled.
6. 2028–30 target exclusions are PLDO aggregates; target and outside-precatório extensions for 2031–36 are scenario paths with older-vintage information. Targets are not treated as observed data.
7. The DBGG bridge, interest proxy and zero future stock-flow adjustment do not substitute for a full Treasury–BCB flow-of-funds reconciliation.
8. PEC 26/2026 is a filed proposal, not enacted law. The central annual R$17.3bn cap-gap is an FAQ-based operationalization of the text's temporary below-1.8% rule, not a statutory amount. Headline measures are not equivalent to net realized savings; benefit, judicial, precatório, tax expenditure, tax-credit-offset and Fundeb effects need measure-by-measure budget, cash, ceiling, target and revenue mapping. The Senate may amend the filed text.
9. Component forecast rates are empirical reduced-form selections, not structural causal estimates. The model is suitable for transparent scenario comparison and ongoing research, not as a stand-alone official fiscal forecast.
10. The mandatory / flow-controlled versus discretionary allocation under a binding ceiling is not empirically identified. The two dashboard splits are accounting alternatives; component-level adjustment incidence, floor attribution and legal classification require better administrative and budget execution data.

## Replication

From the repository root, Python 3.10+ is recommended:

```bash
python -m pip install -r expenditure_simulator/requirements.txt
python expenditure_simulator/scripts/import_bcb_debt.py
python expenditure_simulator/scripts/import_bcb_ipca.py
python expenditure_simulator/scripts/import_mte_ui.py
python expenditure_simulator/scripts/import_admin_data.py
python expenditure_simulator/scripts/import_aeps_driver_history.py
python expenditure_simulator/run_model.py
python -m unittest discover -s expenditure_simulator/tests -v
```

The importers fetch public-source vintages and may need network access. For strict replication, retain the output manifests and source archive hashes. The test suite checks component accounting, official 2027 anchors, ceiling/fund/primary-balance identities, statutory scenario paths, PEC 26/2026 legal-mapping coverage, category reconciliation, non-additive floors, backtest artifacts and dashboard generation.

## Primary source links

- [Treasury RTN and data catalog](https://www.tesourotransparente.gov.br/ckan/dataset/resultado-do-tesouro-nacional)
- [BCB SGS time series](https://www3.bcb.gov.br/sgspub/)
- [AEPS](https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/aeps)
- [MTE unemployment insurance statistics](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/estatisticas-trabalho/seguro-desemprego)
- [PLOA 2027](https://www.gov.br/planejamento/pt-br/assuntos/orcamento/orcamento/orcamentos-anuais/2027)
- [IFI fiscal projections](https://www12.senado.leg.br/ifi)
- [Government PEC announcement (7 Dec 2026)](https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/nova-etapa-de-plano-fiscal-equilibra-contas-e-amplia-investimentos-sem-cortar-direitos)
- [Official PEC FAQ](https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf)
- [PEC 26/2026 — initial text and Senate status](https://www25.senado.leg.br/web/atividade/materias/-/materia/176820)
- [LC 239/2026](https://www.planalto.gov.br/ccivil_03/leis/lcp/Lcp239.htm)
