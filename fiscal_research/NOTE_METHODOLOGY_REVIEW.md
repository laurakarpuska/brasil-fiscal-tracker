# Methodology review for the working note

## Confidence and publication boundaries

| Measure | Assessment | Use |
|---|---|---|
| Observed primary impulse | High for archived accounting data, subject to revisions and perimeter | Main text |
| Activity-adjusted impulse | Moderate to low near the endpoint | Show as a range |
| Partial structural proxy | Conditional on SPE nonrecurring classifications and narrow oil model | Main text with coverage warning |
| SPE structural impulse | Independent benchmark with potential-GDP denominator | Compare direction and scope |
| BNDES transmission | Low for a causal demand effect | Scenario only |
| Other quasi-fiscal channels | Incremental effects unidentified | Separate monitoring |
| 2027 headline impulse | Arithmetic conditional on a forecast and common denominator | Scenario comparison |

## Sign and perimeter

With primary balance B and actual nominal GDP Y, observed impulse is −100 Δ(B/Y). A positive value denotes expansion. For a cyclical revenue component C in percent of GDP, the adjusted impulse is the observed impulse plus ΔC. Removing net nonrecurring revenue N adds ΔN to the impulse. These signs refer to impulses, not changes in the balance.

The primary balance is BCB central government, below the line. The activity adjustment uses RTN net revenues as a proxy for the BCB perimeter. We retain the BCB–RTN reconciliation. The two-sided HP filter uses quarterly real GDP and complete years through 2025. The baseline assumes unit revenue elasticity and acyclical spending. The retrospective filter is sensitive to endpoints and revisions.

## Sensitivity

The baseline 2025 activity-adjusted impulse is +0.02pp. Across penalties 400, 1,600 and 6,400 and revenue elasticities 0.80, 1.00 and 1.20, it ranges from +0.01 to +0.12pp. The activity correction ranges from −0.07 to +0.04pp. The sign of the correction can change.

Including GDP through 2026Q3 in the two-sided filter shifts the range of activity-adjusted impulses to +0.04–+0.10pp. The baseline penalty and elasticity then give a different estimate. This is a retrospective endpoint diagnostic. The fiscal data remain through 2025. The full grid is in [sensitivity_2025.csv](results/note_audit/sensitivity_2025.csv).

With the 2025Q4 endpoint, the partial structural estimate ranges from −0.76 to −0.65pp. For each specification, it remains negative after the SPE nonrecurring adjustment and selected oil correction. This result is conditional on the SPE classifications. The baseline oil model uses selected federal royalty destinations, a five-year trailing Brent reference and unit price elasticity. It excludes iron ore, special participation, oil-linked taxes and other exposures. The oil revenue proxy is removed from the activity-adjusted revenue base. The SPE uses a broader method and a different GDP denominator.

## Credit and quasi-fiscal policy

The BNDES scenario uses the change in gross annual disbursements relative to GDP. The 0.89 literature coefficient concerns an investment response over several periods. Applying it to an annual change in gross flows assumes a timing mapping and a relative output transmission of 1.00. Neither is identified. The alternative literature coefficient 0.46 gives a 2025 add-on of about 0.09pp under the same mapping. The VAR pilot is sensitive to identification and sample choice.

The residual subsidy scenario of +0.01pp in 2025 uses assumed policy, transmission and overlap shares. OSU costs include opportunity-cost and portfolio effects. Guarantees and Treasury funding can be financial transactions. Tax expenditures already affect measured revenue. No comprehensive quasi-fiscal impulse is identified. Keep all such costs out of the headline sum unless incremental effects and overlaps are reconciled.

## Forecast bridge

The archived November internal forecast has primary balances of −R$41.00bn in 2026 and −R$72.67bn in 2027. GDP assumptions are R$13,667.10bn and R$14,533.40bn. The implied raw impulse is +0.20pp. The congressional integral balance of +R$43.80bn gives −0.60pp against the same 2026 base. The R$108.50bn target-compliance measure includes exclusions. Do not compare it directly with the integral forecast.

The internal forecast predates the final congressional text. The R$116.47bn difference is unallocated. A forecast update requires the final detailed annexes and a reconciliation of coverage, exclusions and timing. No 2027 structural or credit impulse is asserted.

## Reproduction

Run `OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/note_audit.py` from the repository root after building [historical bars](HISTORICAL_BARS.md). Sources and assumptions are documented in [conservative adjustments](CONSERVATIVE_ADJUSTMENTS.md), [credit scenarios](INTEGRATED_IMPULSE.md) and the [budget manifest](data/budget_report_manifest.json).
