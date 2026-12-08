# Brazil Expenditure Simulator — v0.1

Illustrative scenario engine, not a forecast. Run `python expenditure_simulator/simulate.py` to generate CSV. All values in constant 2027 BRL bn. Original cap grows 2.5%; annual reduction and cumulative 1.8% are alternative legal interpretations. Trigger is an exogenous scenario, not a debt forecast. Mandatory components have configurable growth rates, initially all 2.7%; unconstrained discretionary demand is held flat in real terms. The working-note PLOA benchmark (2576.5 ceiling, 2304.3 mandatory) is not independently audited; component breakdown has a 9.3 reconciliation residual included in other mandatory. The existing governo_central CSV uses a different perimeter and is not yet audited; do not merge automatically.

## Pending validation
- Reconcile PLOA and IFI source tables and cap exclusions; isolate residual.
- Import historical RTN and harmonize rubrics.
- Estimate separate RGPS, BPC, payroll, Fundeb and other legal drivers; validate out of sample.
- Confirm PEC base and trigger, implement LC239 execution separately.
- Add outside-cap expenditure, primary balance and debt feedback.
- Run tests and produce publication charts.
