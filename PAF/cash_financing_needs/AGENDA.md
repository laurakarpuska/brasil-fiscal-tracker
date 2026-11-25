# Living research agenda
Updated 2026-11-24.
## Objective
Transparent, reconcilable cash GFN for Brazil, separate from accrued debt carrying cost.
## Current findings and decisions
- December legacy proposal decomposed redemptions; January correspondence used issuance as historical reference and maturities for forecasts. Exact formulas unavailable. Neither legacy double counting nor conceptual break is confirmed.
- Retain orange cash proxy and green accrual cost separately. Legacy blue series are hypotheses, not confirmed reproductions.
- Maturity carrying values differ from future contractual payments. Model coupons and principal separately.
- RMD external FX treatment and full coupon coverage require metadata confirmation.
## Priorities
1. Publish frozen inputs and revised code; test clean checkout.
2. Verify RMD coupon coverage, FX treatment, institutional perimeter and IMF MTDS reference.
3. Produce discussion email and charts with uncertainty explicitly labeled.
4. Complete contractual coverage, backtest and automate official ingestion; calibrate macro assumptions later.
## Knowledge and evidence
- [Debt concepts reference](replication/debt_concepts_reference.md)
- [Cash versus accrual examples](replication/cash_vs_accrual_instruments.md)
- [Extraction](replication/validated_extraction.md)
- [Model validation](replication/model_validation.md)
- [Checkpoint](replication/STATUS_2026-11-24.md)
## Maintenance protocol
Update agenda after each substantive work session. Record date, discovery, evidence/source, decision and rationale, unresolved questions, next action, and actual execution status. Distinguish confirmed facts, hypotheses, and provisional results. Keep README for reproducibility; maintain KNOWLEDGE.md, DECISIONS.md and VALIDATION.md or clearly linked equivalent notes. Never mark a task complete without evidence. Preserve superseded interpretations with explicit correction rather than silently overwriting the research record.

## 2026-11-25 — orange validation milestone
- [Executed reconciliation and revised methodology](replication/orange_validation/README.md); [standalone raw-input runner](replication/orange_validation/run.py).
- Domestic coupon coverage supported by RMD note and coupon-only payment months; domestic cash payments match budget within BRL 0.5m monthly Jan25–Jun26.
- Use current domestic and external current/early payment rows of Annex 2.9, excluding identified exchanges and domestic cancellations. Correct historical 2012/2021 materially; 2025 11.92%, Sep26 LTM 13.54% unchanged. Rebuild charts; do not overwrite old audit evidence.
- Budget gap 2025 located by scope/category; external contractual residual not fully reconciled. Earlier monthly discrepancies and external cancellations unresolved. Full cash GFN perimeter/forecast not certified.
- Local frozen raw-data package rerun in fresh directory, byte-identical outputs; code published here, complete raw inputs not uploaded. Continue handoff work only after validation status is clear.
- Prioritize orange monitoring; other lines retained as audit, no new indicators.

## 2026-11-25 — historical/forward consistency
- [PAF bridge and daily feasibility](replication/orange_validation/paf_daily_bridge.md). PAF 2026 pages 7 and 18 independently rechecked: opening market DPF cash service 1571.8bn, of which interest 381.2bn, not net financing needs 1677.9bn. PAF excludes payments on same-year future issues and discretionary early redemptions. Forecast the same observed gross payment concept by modeling these additions consistently.
- Frozen historical runner reexecuted in a fresh output directory; all outputs identical. No full forward model or daily observed GFN validated. Need contractual-flow backtest vs PAF, daily source coverage test, complete raw-input upload, clean clone and projection reconciliation. Original legacy method unavailable; no claim of empirically superior forecasts.

## 2026-11-25 — optional Orange+ companion
- [Orange+ definition and implementation gates](replication/orange_validation/orange_plus.md). Cash GFN unchanged; add only current-window remuneration still unpaid at endpoint, not all accrued interest or accrual less total interest payments. Separate FX valuation and specify indexation/effective-interest convention. Monthly rolling windows require cohort allocation. Official monthly stock metadata supports security-level approximation but not full identification. Historical purple is sensitivity only. No numeric validation or new model execution; forward cash GFN and clean handoff remain primary.

## 2026-11-25 — three-series presentation
- [Recalculated table and forecast assumptions](replication/orange_validation/presentation_2026-11-25.md). Corrected cash orange and raw RMD carrying cost checked; Orange+ remains prior maturity-share sensitivity, not measured unpaid interest. 2025 11.92/17.59/6.91, Sep26 LTM 13.54/19.87/7.78, 2026E 12.94/19.42/7.85 (% GDP; cash/illustrative plus/green). Year-end projection uses provisional Q4 carrying-value maturity calendar, not full contractual flows. Local chart and CSVs executed; full inputs and chart not yet synchronized. Do not claim completed forward or Orange+ validation.

## Revision communication and Orange+ overlap
- [Revision bridge and intertemporal accounting](replication/orange_validation/revision_communication.md). Compare old presentation 18.9/18.8 with revised 11.92/12.94 (2026E provisional). Do not attribute the full difference to double counting without the original spreadsheet and matched vintages. Orange+ original is not additive across years even if within-window overlap is eliminated. Net deferred-interest change would be a different accrual-style metric, not validated. Recommend cash GFN and separate carrying cost; finish forecast before final circulation.

## Handoff after email
- [External reproduction instructions](replication/orange_validation/HANDOFF.md). Frozen ZIP with raw inputs and original presentation runner tested in fresh directory; email table byte-identical. GitHub now has a separate presentation runner with assertions and frozen maturity shares. Raw files still require transfer, GitHub-only clean clone not tested. Live ingestion and contractual forecast validation remain open.

## 2027 presentation addendum
- [Frozen 2027 scenario](replication/orange_validation/forecast_2027_addendum.csv) uses prior forecast inputs: GDP 14533.4bn, primary deficit 0.6% (not reconfirmed team forecast), book maturities 1882.019004bn, accrued 1184.620623bn. Cash proxy 13.55%, accrued 8.15%; partial contractual alternative 14.32%. Interest split extrapolates 2026 PAF share only, not 2027 contractual decomposition. Deferred interest left missing because opening 2027 maturity share is not established. No new contractual model execution; addendum not integrated into main runner yet.

## 2026-11-25 — operational handoff checkpoint
- Added orange_validation/run_all.py and pinned requirements.txt. Verified editable 2027 assumptions exist. Single command requires frozen raw inputs; GitHub runner not independently tested.
- Extracted original handoff ZIP in fresh directory and executed historical and presentation scripts successfully; reproduced 2025 11.9177229364, Sep26 13.5354329348, 2026E 12.9426852915 cash proxy and original three-series table.
- Direct git ls-remote failed DNS resolution for github.com in execution environment. Connector text writes succeed but raw ZIP upload and clean clone remain blocked. Live official ingestion, automated refresh, contractual forecasts and scheduled workflow not completed. Do not claim production readiness. See UPDATE.md for refresh triggers.

## Revised LatAm interest classification — 2026-11-25
User-selected presentation convention: cash interest payments = paid GND2 plus monetary and FX adjustment paid at redemption classified under GND6. This is a broad cash remuneration/indexation measure, not pure economic interest; no unpaid accrual. User supplied GND2-only percentages 2.00/2.61/2.69 and broad percentages 3.96/5.03/5.20 for 2025/26/27. 2025 realized budget execution; 2026 H1 actual plus H2 estimated using 2025 payment seasonality; 2027 extrapolate 2026 interest share of total service; amortization residual. GFN unchanged 11.92/12.94/13.55 under prior provisional assumptions. 2027 total from Sep26 RMD annex 3.1 book-value maturity profile plus primary deficit, not full contractual cash forecast. These new split values are user-provided, not independently re-extracted or validated in this round; supersede prior presentation split for discussion, pending implementation and reconciliation. Rounded shares may differ slightly; preserve unrounded inputs in production.

## 2026-11-25 — LatAm presentation split
- [Audit and methodology](replication/orange_validation/latam_breakdown_audit_2026-11-25.md), [reproduction script](replication/orange_validation/latam_breakdown.py), [output CSV](replication/orange_validation/latam_breakdown.csv).
- Re-executed locally against frozen handoff ZIP, reading original ND CSV and frozen adjusted RMD monthly output. Reproduced broad interest (GND2 + monetary/FX adjustment) 3.96/5.03/5.20 and narrow GND2 2.00/2.61/2.69 (% GDP, 2025A/2026E/2027E). Both conventions preserve GFN 11.92/12.94/13.55. Amortization is a balancing residual. H1 2026 actual broad payments +30.8% YoY; old PAF-share 2027 split not comparable.
- 2026 uses H1 observed plus H2 2025 shares; 2027 fixes 2026E shares. Neither is a contractual forecast. Raw handoff ZIP remains external to GitHub; no live ingestion, full contractual projection or LatAm harmonization validated. Do not claim self-contained clean clone. Run: python latam_breakdown.py /path/to/brazil_gfn_handoff.zip > latam_breakdown.csv.
