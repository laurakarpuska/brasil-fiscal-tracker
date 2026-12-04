# Tasks — Brazil Fiscal Impulse Tracker

Updated: 2026-12-04 · working branch: `fiscal-impulse` · base branch `main` is read-only for this project.

## Completed

- [x] Confirm the working branch and diagnose the earlier task-file write error; create this root task file on `fiscal-impulse`.
- [x] Confirm the GitHub repository is private before documenting the existing unsubmitted Year Ahead forecast draft.
- [x] Audit the current RTN, BCB, SPE, OSU, IBGE and projection inputs before building the extension.
- [x] Verify the current BCB description of the Copom model system and document the public fiscal regressor's limited specification.
- [x] Transcribe the BCB June 2011 IMF/OECD/Dutch impulse table and publish formulas, values and replication limits.
- [x] Archive the SPE IEG annual vintages (2002–2024 and updated 2017–2026 projection) and rolling-four-quarter observations (2023Q1–2025Q4).
- [x] Independently reproduce the RTN monthly headline series and accounting identities.
- [x] Build annual BFDI candidate with OSU credit support, preserve published and harmonized variants, and keep the 2020 method-break value blank.
- [x] Integrate internal, IFI, RARDP pre/post-contingency and PLOA primary-balance scenarios without splicing unmatched cases.
- [x] Run the 24-model HAC robustness grid, expanding-window pseudo-OOS checks and target-information timing test.
- [x] Produce source-backed result tables, diagnostics and publication-quality SVG figures.
- [x] Archive BCB SGS 20604 and 20694 monthly histories and build a separate flow/stock monitor through September/October 2026.
- [x] Extract 621 OSU programme-year values from 2003–2025 with SHA-256 provenance and preserve blank, n.d., and reported statuses.
- [x] Transcribe and validate the OSU 2025 Appendix C programme bridge for 2020–2024; publish a primary-accounting scope crosswalk.
- [x] Add and run five regression checks for extraction status, source manifest, method bridge, programme scope, and material programme-level revisions.
- [x] Audit the OSU/primary-accounting perimeter conceptually; downgrade the one-for-one BFDI to a descriptive sensitivity pending program-level reconciliation.
- [x] Update project/root READMEs, methodology, literature review, agenda, results note and source provenance.

## Open research and data requirements

- [ ] Recover the current Copom regressor's exact outlier, cyclical-adjustment, trend, endpoint and vintage procedures.
- [ ] Independently recompute the BCB 2011 table from the original-vintage elasticities, potential-output series and government flows.
- [ ] Acquire a vintage-consistent SPE RFE workbook and independently reproduce the complete historical structural-balance series.
- [ ] Obtain category-level flows for an independent IEG calculation, especially investment (GND 4), and reconcile source vintage/timing.
- [ ] Reconcile OSU credit-benefit cost by programme with primary-budget cash treatment of FIES, Pronaf, Proex and Constitutional Financing Funds; separate funding-cost, portfolio, and methodology drivers. The OSU Appendix C method bridge is transcribed, but it is not the cash reconciliation.
- [ ] Estimate net additional directed credit against a credible borrower/programme counterfactual; BCB concessions and stock are quantity monitors only.
- [ ] Add other quasi-fiscal channels only with source-backed coverage.
- [ ] Reconcile OSU tax and financial benefits with recorded primary revenue and expenditure before adding to BFDI.
- [ ] Build genuine real-time data vintages and repeat the out-of-sample evaluation without revised-data look-ahead.
- [ ] Develop identified local projections or structural fiscal shocks with transparent assumptions, policy timing and monetary-policy response.
- [ ] Extend to general government after intergovernmental transfers can be consolidated consistently.

## Reproducibility rules

- Keep all commits on `fiscal-impulse`; never edit or merge into `main` as part of this task.
- Preserve original source files, vintages, units, scope, sign and missing values.
- Do not interpolate blanks, conflate published value transcription with independent calculation, or call a proxy a causal multiplier.
- Keep the observed balance change, Copom conditioning variable, SPE IEG, SPE structural balance, and BFDI candidate as distinct measures.
