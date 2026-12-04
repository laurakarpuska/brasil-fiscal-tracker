# Research agenda — Brazil Fiscal Impulse Tracker

Updated: 4 December 2026 · working branch: `fiscal-impulse`.

## Phase 0 — observed benchmarks and reproducibility

- [x] Reproduce the RTN monthly headline benchmark (1997-12–2026-09), accounting decompositions and identities.
- [x] Bridge RTN above-the-line to BCB below-the-line, retaining Itaipu, cash/accrual, PIS/Pasep, LC194 and statistical discrepancy.
- [x] Validate central-government primary balance ratios against the BCB published data to rounding precision.
- [x] Add IBGE SIDRA quarterly real-GDP levels, raw response, source query, vintage and SHA-256 manifest.
- [x] Extract OSU 2025 workbook categories and preserve the published/new-method credit bridge for 2020–2025.
- [x] Transcribe 621 programme-year values (27 programmes, 2003–2025), preserve blank and n.d. statuses, hash the workbook, and validate complete-year component sums.
- [x] Archive BCB SGS 20604 and 20694 monthly data and build a separate credit-flow/stock monitor through the latest available months.
- [x] Make the full panel, results, figures and tests reproducible from one build command plus the OSU extraction command.

## Phase 1 — BCB and structural stance

- [x] Document the current Copom semi-structural model's fiscal regressor and its role in the IS equation.
- [x] Transcribe the published BCB 2011 IMF/OECD/Dutch impulse table at its source precision and document each formula.
- [x] Preserve published SPE RFE, stance and structural-adjustment measures for 2023–2025.
- [ ] Recover the current Copom regressor's outlier treatment, cyclical adjustment, detrending filter, endpoint rule and real-time vintage; public documentation is incomplete.
- [ ] Re-estimate the BCB 2011 formulas from original-vintage actual/potential output, elasticities, and primary revenue/expenditure inputs; current result is an exact transcription of published table, not an independent recomputation.
- [ ] Obtain the vintage-consistent quarterly SPE RFE workbook and independently reproduce the full historical structural primary balance.
- [ ] Build a CAPB/RFE sensitivity to alternative output-gap, commodity and one-off treatments after source reconciliation.

## Phase 2 — demand impulse and parafiscal extension

- [x] Archive the SPE IEG published annual values (2002–2024, December 2025 vintage) and updated annual estimates/projection (2017–2026, February 2026 vintage) as separate source editions.
- [x] Archive the published SPE rolling-four-quarter IEG (2023Q1–2025Q4), including the reported precatório re-timing convention.
- [x] Define a provisional BFDI accounting measure that includes the OSU credit-benefit equivalent and a transparent credit weight; retain it as a descriptive sensitivity after the construct-validity audit.
- [x] Separate BCB directed-credit concessions and outstanding stock from OSU subsidy cost; publish neither as an output impulse.
- [x] Apply the OSU's official new-method backcast and leave the 2020 BFDI observation blank at the method break.
- [ ] Obtain category-level source flows to independently recompute IEG and map spending groups to the SPE definitions, especially GND 4 investment.
- [x] Establish the conceptual overlap between OSU credit-cost totals and programmes partly recorded in the primary balance; document OSU cost-of-funds and methodology channels.
- [x] Transcribe OSU Appendix C Table 5 by programme; reconcile the five annual totals to the official bridge within published rounding and publish a primary-scope crosswalk.
- [ ] Reconcile actual primary components and OSU cost by programme; estimate net additional lending including private-credit substitution before using a composite score.
- [ ] Add directed-credit flows, guarantees, public-bank/quasi-fiscal operations, FGTS/FAT, state-owned enterprises and regional governments with consolidated perimeters.
- [ ] Reconcile tax expenditures and financial benefits against primary revenue and expenditure before extending the composite.
- [ ] Add revenue-side and instrument-level multipliers only after category flows, timing, horizon and identification are documented.
- [ ] Add an event ledger that separates announcement, legal approval, cash execution and expected demand-incidence dates.

## Phase 3 — econometric validation

- [x] Estimate a 24-specification OLS/HAC robustness grid for RTN/BCB fiscal-balance changes at 1/2/4-quarter lags, q/q and y/y GDP growth, with and without COVID quarters.
- [x] Run expanding-window pseudo-OOS comparisons using a two-quarter-lagged fiscal input and a target-outcome perturbation check.
- [x] Record the weak/non-robust in-sample and predictive evidence and make no causal claim.
- [ ] Acquire real-time GDP and fiscal-data vintages; repeat expanding-window tests using the information available at each forecast origin.
- [ ] Estimate identified shocks/local projections with transparent restrictions and sensitivity to announcements, cash timing, fiscal news and monetary response.
- [ ] Assess regime and state dependence only after constructing a harmonized quarterly panel with sufficient effective sample.

## Phase 4 — monitor and communication

- [x] Integrate internal Year Ahead, IFI, RARDP and PLOA primary-balance paths with source/status/perimeter labels; keep unmatched PLOA 2027 comparison blank.
- [x] Produce publication-quality SVG charts for headline, BFDI, OSU support, published IEG, structural balance, projections and regression diagnostics.
- [x] Update project README, results README, task list, source notes, and reproducible commands.
- [ ] Add quarterly revisions/vintage tracking and automated data-source change checks.
- [ ] Expand to general government after transfer consolidation and a consistent denominator are built.

Completion standard: explicit benchmark and extension, exact units/sign/perimeter/vintage, source-backed inputs, fully reproducible code, reconciliation and tests, and a clear distinction between estimated facts, published values, scenarios and open conjectures.
