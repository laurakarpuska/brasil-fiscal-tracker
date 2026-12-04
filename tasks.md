# Tasks — Brazil Fiscal Impulse Tracker

Updated: 2026-12-04
Working branch: `fiscal-impulse`
Base branch: `main` (read-only for this project)

## Completed in this work session

- [x] Confirm `fiscal-impulse` exists and starts from the current `main` commit.
- [x] Diagnose the prior task-file write failure: repository-root `tasks.md` was absent (GitHub contents API returned 404); create this file on the working branch.
- [x] Audit the existing headline monthly series, RTN–BCB bridge, source vintages, and forecast inputs before extending them.
- [x] Verify current BCB model documentation and distinguish the Copom fiscal regressor from the older 2011 impulse formulas.
- [x] Locate source-backed Brazilian and international multiplier studies.
- [x] Inspect the official OSU 2025 workbook and confirm its annual subsidy categories and coverage.

## Current milestone

- [ ] Document the BCB model, legacy benchmarks, literature, own metric, parafiscal accounting, and limits.
- [ ] Reproduce and validate the existing headline benchmark from source files.
- [ ] Build an annual historical panel of official fiscal/structural benchmarks and OSU parafiscal subsidy measures.
- [ ] Integrate internal, IFI, RARDP, and PLOA primary-balance projections without splicing incompatible perimeters.
- [ ] Run and document econometric/pseudo-out-of-sample diagnostics and robustness cases.
- [ ] Produce publication-quality figures and a single reproducible build command.
- [ ] Update project and repository READMEs with results and reproduction instructions.

## Open research/data requirements

- [ ] Acquire a public, vintage-consistent quarterly SPE structural-balance workbook and reproduce its complete historical series.
- [ ] Recover the current BCB model's outlier, cycle-adjustment, and detrending procedure; public documentation does not specify an exact replication algorithm.
- [ ] Obtain category-level historical spending data that maps one-to-one to SPE IEG groups, especially GND 4 investment.
- [ ] Reconcile OSU tax-expenditure estimates and credit/financial subsidy costs against RTN, budget outlays, and public-credit flows before adding them to a composite.
- [ ] Add historic directed-credit flows and guarantee-equivalent costs with documented coverage and vintages.
- [ ] Build genuine real-time vintages; current retrospective tests use revised data.

## Rules

- Keep all writes and commits on `fiscal-impulse`; do not modify or merge into `main`.
- Preserve source vintages, units, scope, sign, and missing values.
- Do not turn blank observations into zero or present approximate replication as exact.
- Keep accounting impulse, structural stance, multiplier-weighted demand, and parafiscal fiscal-equivalent measures distinct until their perimeter and identification are reconciled.
