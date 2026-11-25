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
