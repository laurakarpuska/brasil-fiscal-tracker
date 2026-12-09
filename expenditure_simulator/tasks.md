# Expenditure simulator — delivery and validation log

Updated 9 December 2026. Branch: `expenditure-simulator`.

## Delivered in this increment

- [x] Import and version monthly IPCA and DBGG inputs; import official MTE UI and AEPS historical RGPS/BPC quantity/value data; import Bolsa Família December snapshots.
- [x] Build 2008–25 RTN cash expenditure components in constant prices with an exact residual reconciliation to total paid expenditure.
- [x] Compare candidate one-year forecasts by rolling origin; select on 2014–23 validation and report 2024–25 holdout separately.
- [x] Publish aggregate benchmark-method comparison and distinguish the best common log-trend benchmark from component-wise selection used in the policy projection.
- [x] Benchmark unanchored 2026/27 expenditure projections against Treasury RARDP, PLOA and IFI; retain and disclose the 2026 miss.
- [x] Reconcile PLOA budgetary and cash expenditure, Table 14/15 ceiling exclusions, primary-target exclusions and IFI/Treasury effective vs target-adjusted balances.
- [x] Add AEPS count × unit-value backtest gate. BPC passes both validation and holdout; RGPS fails the holdout comparison and remains on the direct cash-series method.
- [x] Implement LC 200, conditional LC 239, non-cumulative PEC central interpretation, cumulative 1.8% counterfactual and combined PEC + LC 239 scenarios with lagged debt triggers.
- [x] Verify PEC 26/2026's initial Senate text filed 8 Dec 2026; publish an article-level map that separates the FAQ-based central scenario input from measures not yet quantified in core paths.
- [x] Correct PEC fund accounting: investment is inside the ceiling and target. Surface the R$13.3bn unallocated additional gross-cut requirement in 2027.
- [x] Model health and education floors as non-additive cross-cutting overlays; calculate effective and target-adjusted primary balance and DBGG scenario paths.
- [x] Generate publication-style figures, standalone interactive dashboard, annual tables, machine-readable run report and unit/accounting tests.
- [x] Show all policy paths together on annual and cumulative savings charts; compute savings against LC 200 and publish combined-plan overlap and marginal effects.
- [x] Plot mandatory / flow-controlled and discretionary paths for all policy frameworks; add unconstrained demand, discretionary-first and pro-rata allocation views plus selected-year expenditure reconciliation.
- [x] Clean the simulator tree: remove superseded benchmark/workbook/palette artifacts and bytecode caches; add ignore rules, keep the dashboard source under `templates/`, and clarify the canonical model entry point.
- [x] Document sources, perimeters, formulas, assumptions, validation results, limitations and replication commands.

## Empirical results to retain in interpretation

- [x] Bottom-up `logtrend5` aggregate rolling-origin MAPE: 7.10% for 2014–25, 4.73% in 2014–19 and 9.46% in 2020–25.
- [x] Unanchored 2026 model underpredicts the fifth RARDP Treasury projection by 4.83%; 2027 is 2.72% below PLOA and 1.91% below IFI.
- [x] Report the PEC's R$13.3bn additional unallocated gross-cut residual; do not label it as an identified policy measure or estimated saving.
- [x] Maintain PLOA forecast anchors and macro/debt assumptions as explicit inputs, not estimated coefficients.

## Open research and data work

- [ ] Extend administrative drivers and rolling holdouts for payroll, unemployment insurance/abono, Bolsa Família, Fundeb and judicial payments. Current direct RTN trends are not causal driver estimates; several administrative panels are too short or scope-mismatched.
- [ ] Empirically identify how binding rules and statutory floors change expenditure by category. Current discretionary-first and pro-rata splits are accounting scenarios, not estimated or observed execution.
- [ ] Generalize the scenario engine so new policy modules can be added from a configuration file rather than hand-coded branches; keep module-level gross savings, net savings and interaction effects separate.
- [ ] Reconcile annual issued-benefit values and RTN cash timing, including formal/informal scope for unemployment insurance and a separate Treasury wage-bonus series.
- [ ] Extend and audit historical legal ceiling exclusions and health/education statutory denominators; replace the fixed outside-ceiling share and revenue-growth floor proxy.
- [ ] Complete a vintage-consistent consolidated-primary and debt stock-flow adjustment bridge; current debt model sets future SFA to zero.
- [ ] Re-estimate forecast rules when longer out-of-sample data accrue; test structural breaks and alternative training/holdout windows without reusing the holdout for tuning.
- [ ] Track PEC 26/2026 committee action, amendments and substitute text; revise the legal map and scenario inputs when an official text changes.
- [ ] Refresh PLOA/IFI/Treasury/PLDO vintages as they are revised; keep the old vintages for forecast evaluation.

## Last local verification

- `python expenditure_simulator/run_model.py` — completed; refreshed category paths, PEC 26/2026 legal mapping, figures, compact self-contained dashboard and machine-readable report.
- `python -m unittest discover -s expenditure_simulator/tests -v` — passed (9 tests), including all 150 scenario/allocation/year rows, PEC legal-mapping checks and exact expenditure reconciliation.
- `node --check` on the generated dashboard JavaScript — passed.
- PEC 26/2026 legal mapping — 18 provisions, distinguishing core inputs from measures without independent quantification.
- Maximum absolute category-to-total reconciliation error — below R$0.000001bn (floating-point residual only).
