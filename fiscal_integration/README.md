# Fiscal integration: actuals, recurring trends and fiscal impulse

## Single source, distinct analytical views

The validated RTN vintage is authoritative for central-government above-the-line cash actuals; SGS is authoritative for BCB below-the-line balance, nominal GDP, debt and credit. The RTN–BCB bridge must remain explicit. The official RTN amounts, reported real series and BCB stocks/flows are never overwritten by analytical adjustments. The signed house plan and archived research releases are separate, immutable vintages.

The chartbook is the operational view of actuals and the structural workbook calculates the underlying position and demand impulse. Both are being connected to one event register, not independently identify or subtract the same event. The chartbook's current discretionary event ledger is not a complete structural event register. The structural base includes statistical/cycle adjustments, historical SPE/IFI estimates and monthly allocation assumptions, which are not necessarily cash events.

## Implemented phase 1: reconciliation without changing calibration

```
python fiscal_integration/reconcile.py --output chartbook/latest/integration_audit.json
python -m unittest discover -s fiscal_integration -v
```

Checks the common RTN rubrics across the whole observed history with BRL 0.1mn tolerance and the declared RTN cutoff. Reports independent BCB central primary and nominal GDP diagnostics (different release vintages may create differences). Every chartbook event is cross-referenced against structural coverage, estimated historical net adjustments, capitalization and non-demand fields. An audit PASS confirms common RTN actuals, **not** that the classification migration has been approved. The integration audit is a separate published artifact; it changes neither workbook.

Baseline (RTN and BCB November 2026): 359 months × 14 RTN rubrics = 5,026 matching pairs; two BCB series × 359 months = 718 matching pairs. November primary balance and GDP below the line match exactly. Three pre-2024 event months include two outside the structural monthly adjustment coverage; do not convert missing estimates to zero.

## Implemented phase 2a: common evidence registry; structural reclassifications pending

`event_registry.csv` replaces the two legacy chartbook ledgers as calculation input. Its 17 initial rows preserve the approved chartbook treatment and carry structural, demand and overlap decisions. Both the chartbook generator and reconciliation consume this file. The structural workbook still computes its original formulas; no new deduction or forecast revision is authorized by the registry. Each refresh exports the observed structural crosswalk and hashes both snapshots. The standalone ZIP uses those exact released snapshots. The two old chartbook CSV files are migration references only.

## Phase 2b: analyst-approved reconciliation

One event ID, official source/date/revision, RTN parent and leaf rubric, accounting perimeter, cash month and accrual month if different, nominal amount in BRL million, observed/estimated/forecast status, source vintage/hash, evidence and reviewer. Add independent columns for recurring cash presentation, structural adjustment, demand treatment, fiscal-target exclusions, and existing SPE/IFI benchmark overlap (allocated/replaced/residual). Maintain a separate versioned forecast overlay and statistical adjustment table for output gap, oil price, recurring dividend reference, BNDES and tax elasticities. Missing amounts stay null. Aggregate estimates represent a parent with explicit allocations and residuals, not additive to its children. Corrections append a vintage rather than rewriting old releases.

Use [classification_rules.csv](classification_rules.csv) as a starting policy crosswalk, not as automatic event-level authorization.

Priority cases:
- Petrobras 2010, Petrobras and Emgepron 2019: official chartbook cash/accounting facts; structural monthly adjustments before 2022 not available. Extend source coverage separately, not by applying zero to every unknown month.
- Campo de Marte 2022: R$23.9bn in August RTN; older structural estimates are anchored to SPE aggregates. Replace the corresponding component of the existing benchmark only after confirming overlap and residual; do not add R$23.9bn to the net temporary total. Demand treatment requires separate evidence of the cash/financial effect.
- SOE capitalization 2024/25: structural annual estimate allocated to December; reconcile actual cash date and RTN leaf before chartbook deduction.
- FIPEM 2026: recorded R$3.5bn February and R$5.5bn March; recurring Pé-de-Meia program and budget-perimeter change; retain in underlying spending unless a specifically documented temporary component is isolated. A separate comparable-perimeter sensitivity is not a structural correction.
- November 2026 temporary cash expense incomplete; missing is not zero. Fuel subsidies sit in extraordinary credits, not discretionary spending. Atypical corporate tax amounts and temporary oil export tax must reconcile with IFI benchmark coverage and gross/net revenue; never add to the official RTN aggregate.

## Phase 3: single production flow

1. Fetch RTN/BCB once per official release and validate archive/version; publish raw nominal/real and monthly mapped actuals.
2. Resolve the approved event registry and check amount, timing, parent-child overlap, legal scope, sign and cash/accrual reconciliations.
3. Generate chartbook reported and comparable series (same-month official RTN real/nominal factor, then 12m/12m growth); generate structural primary (remove cycle/oil and reviewed nonrecurring effects); generate demand-equivalent primary (remove identified non-demand financial flows, retain demand-relevant temporary taxes/spending and apply signed BNDES coefficient 0.46). Legal target exclusions are an independent bridge, never a substitute for recurring or structural classification.
4. Reconcile reported primary, structural balance, demand equivalent, and each component. Preserve the currently signed 2026/27 central-government primary anchors, approved forecast drivers, 2026 dividend reference, GDP, credit and all historical research archives. Any changed historical structural or demand estimate needs a before/after bridge and an explicit approval.
5. Publish both workbooks and standalone package after validation. The standalone chartbook consumes the approved released event ledger snapshot and does not require GitHub or the forecast workbook. The internal unified package can additionally ship the structural model.

This is a staged migration, not a claim that the historical one-off reconciliation is complete.
