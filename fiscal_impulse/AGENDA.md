# Research agenda — fiscal impulse

## Phase 0 — common observed baseline (in progress, 2026-11-25)
- [x] Create project in existing private fiscal tracker.
- [x] Identify BCB 2011 fiscal impulse box, BCB 2024 IS specification, SPE structural balance and expenditure impulse.
- [x] Reuse archived RTN September 2026 and BCB nominal GDP panel; construct headline benchmark and verify primary balance identity.
- [x] Internal GDP and primary/GDP validation: 29 complete years, 1997–2025; calculated BCB ratios match published rounding (max 0.004965 pp); 4380 vs 4382 maximum annual GDP difference BRL 0.2m.
- [ ] Independently cross-check GDP against IBGE quarterly national accounts and preserve its vintage.
- [x] Locate SPE 2025 bulletin (Nov 2026), 2024 workbook landing page, and 2023 methodological note (Jan 2025); ingest exact prose-published 2023–25 benchmarks.
- [x] Reconcile RTN above-the-line to below-the-line BCB, including PIS/Pasep, LC194, cash/accrual, Itaipu, statistical discrepancy, 1997–2025; 1997 sub-million residual explicitly retained.
- [ ] Acquire official XLSX (DNS and unsupported-content-type blocker) and latest methodological note; record SHA256, workbook schema and source vintage.

## Phase 1 — fiscal stance
- [x] Ingest published SPE headline and stance 2023–25; match headline with published BCB ratio exactly at 2 decimals.
- [ ] Obtain full quarterly historical CAPB and reproduce SPE adjustment algorithm before estimating ourselves.
- [ ] Implement BCB 2011 Dutch and OECD methods with exact conventions; benchmark historical table.
- [ ] Reconstruct elasticities by tax base; sensitivity to output gap, commodity prices, expenditure automatic stabilizers.
- [ ] Approximate BCB 2024 fiscal regressor: central-government cycle/outlier-adjusted primary balance relative to trend; document detrending and filter endpoint uncertainty. Do not call exact replication until verified.
- [ ] Quarterly panels and monthly rolling nowcast; distinguish q/q, y/y and annual comparisons.

## Phase 2 — fiscal demand impulse
- [ ] Reproduce official SPE spending-only IEG (including its precatorio timing convention).
- [ ] Reconcile nonoverlapping RTN spending groups and net tax revenue categories, including revenue sharing; separate direct federal demand from intergovernmental transfers.
- [ ] Construct event-level adjustment ledger with statutory date, cash date, beneficiary, permanence, GDP-normalized amount and expected transmission.
- [ ] Compare literature multipliers by instrument and horizon; avoid applying cumulative four-quarter multipliers to every quarter. Include sensitivity bands, not confidence intervals.
- [ ] Add revenue side and distributed lags, distinguish accounting changes from shocks and avoid causal claims without identification. Assess monetary policy response and risk premium separately.

## Phase 3 — structural fiscal adjustment
- [x] Ingest exact published SPE SPB levels 2023–25 and verify 2024/25 changes.
- [ ] Replicate full SPE structural primary balance independently, distinguishing cyclical and nonrecurring components.
- [ ] Decompose changes: cycle, commodity effects, one-offs, residual structural; reconcile exactly to observed primary.
- [ ] Link legislative tracker and realized implementation; distinguish durable measures, tax-base drift, timing and temporary measures.
- [ ] Report positive consolidation in pp GDP, and separate structural balance level from fiscal sustainability.

## Phase 4 — forward-looking monitor
- [ ] Integrate documented RTN/nowcast inputs and annual scenario projections for 2027–28; label forecasts and never silently extend actuals.
- [ ] Publish three charts, contributions, vintage/revision table, and methodological sensitivities.
- [ ] Expand to regional governments / general government with consolidation of transfers.
- [ ] Validate out-of-sample and establish revision log; no look-ahead in pseudo-real-time tests.

Completion requires source-backed numbers, scripts, tests, reconciliation, and limitations. Update this agenda and results at each material milestone.
