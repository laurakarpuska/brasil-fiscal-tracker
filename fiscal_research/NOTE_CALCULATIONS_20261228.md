# Five Questions — numerical audit

This is the earlier audit vintage. The [closure exercises](FISCAL_CLOSURE_20261228.md) supersede its 2026–27 structural scenarios and PAF financing sensitivities. The original outputs remain available for comparison.

As of 28 December 2026. Amounts are R$bn unless noted. A positive impulse denotes expansion. Results and scenario grids are in [the machine-readable output](results/note_2027_audit.json). The script uses archived inputs and the separately recorded [source anchors](data/note_2027_audit_inputs.json).

## Q1 — Observed impulse

The October 2026 rolling-year BCB impulse is −0.0441 pp. Removing the September court-payment return from the latest window alone gives +0.0505 pp for R$12.8bn or +0.0564 pp for R$13.6bn. These are conditional event calculations. The exact BCB cash treatment and the absence of a comparable receipt in the preceding window remain unverified. The two amounts come from different Treasury disclosures.

## Q2 — Underlying position and credit

For 2025, the observed impulse is +0.0727 pp and the cycle-only proxy is +0.0164 pp. With the selected oil correction and SPE nonrecurring items, the partial structural impulse is −0.7451 pp. The oil correction covers selected federal royalties and uses a five-year trailing Brent reference with unit price elasticity.

Applying the literature's 0.46 and 0.89 investment responses to the change in total BNDES disbursements relative to GDP gives illustrative add-ons of 0.0870 and 0.1682 pp. The partial structural proxy plus these add-ons is −0.6581 and −0.5769 pp. This mapping assumes comparable timing and unit relative transmission. The separate residual subsidy scenario adds 0.0068 pp under additional assumptions. None of these is an identified GDP effect.

For 2027, the output includes a conditional cycle-only grid around the November internal forecast. It varies the assumed 2026 output gap, its change and revenue elasticity. The resulting range is −0.03 to +0.43 pp. It is a sensitivity range and omits nonrecurring and commodity adjustments. A full structural impulse for 2026–27 remains unestimated.

## Q3 — Debt stabilization

The archived model starts from projected end-2026 debt of 82.5% of GDP and assumes zero other debt-creating flows. Its 2027 nominal growth assumption is 6.3386%. The constant-cost model uses 13.0458% and the curve model 12.7605%. The annual stabilizing primaries are 5.2036% and 4.9823% of GDP, respectively.

The output varies each cost and nominal growth assumption by ±1 pp. Across the grid, the stabilizing primary ranges from 3.40% to 6.82% of GDP. The original constant-primary exercises to return to 82.5% debt by 2030 give 5.39% for the constant-cost model and 5.70% for the curve model. The archived stochastic median is 5.78%. These are replacement primary levels over the horizon. The model's original 2027 path includes an illustrative R$40bn pressure and a public-sector bridge. Its coverage differs from the central-government budget. No new debt forecast is asserted.

## Q4 — Budget and forecast

The Câmara's December autógrafo reports R$40.6bn primary surplus and R$67.9bn exclusions, yielding R$108.5bn for target compliance. The earlier working vintage used R$43.8bn and R$64.7bn. The new primary implies a −0.58 pp impulse relative to the internal November 2026 base, using the internal 2027 GDP denominator. The November internal forecast of −R$72.667bn implies +0.20 pp. IFI's October forecast of −R$86.1bn implies +0.29 pp. Both forecasts predate the final text.

The gap between the autógrafo and the internal forecast is R$113.267bn. An exploratory aggregate bridge compares net revenue (+R$178.0bn), spending (−R$42.133bn) and the autógrafo's other adjustments (−R$22.6bn). The internal spending series is residual. Cash and accrual treatments and detailed line items remain unverified, so these differences cannot be attributed to individual policies.

With spending and exclusions fixed, revenue shortfalls of R$40bn and R$80bn leave compliance balances of R$68.5bn and R$28.5bn. The latter is R$8.11bn below the lower band. These are mechanical sensitivities.

## Q5 — Financing

The PAF press release reports approximately R$2,171bn in net financing needs. Its primary assumption has not been verified. Holding every other flow fixed, the internal forecast would require R$113.267bn more financing than the autógrafo. The IFI scenario would require R$126.7bn more. If, and only if, the PAF uses the autógrafo primary, the corresponding illustrative net needs are R$2,284.3bn and R$2,297.7bn. These figures are not official projections of issuance.

The working estimate of LFT maturities is about R$1.18tn. The PAF's 47–51% floating-rate share range and 6.6 months of liquidity coverage frame the composition discussion. The amount of duration absorbed by banks and its effect on credit remain unidentified. Actual issuance also depends on the desired cash buffer, financial flows, intra-year issuance and buybacks.

## Reproduction

From the repository root, run `python fiscal_research/scripts/finalize_note_calculations.py` to rebuild the output. Run it with `--check` to verify the archived output and `python -m unittest discover -s fiscal_research/tests -p 'test_note_calculations.py' -v` for the accounting tests. The script uses the existing archived fiscal and debt inputs.
