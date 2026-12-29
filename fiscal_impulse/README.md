# Brazil Fiscal Impulse Monitor

Start: 2026-11-25. Scope: central government first, general government later. Public-data research only.

## Monthly tracker (operational)

[**Open the monthly tracker**](monthly/README.md) — workbook, one-command Python update, dashboard snapshot, non-recurring ledger and validation. First complete vintage: October 2026. The monthly workbook distinguishes the structural impulse (positive = expansion) from a cash-based demand proxy. This is the operational reference; the older research definitions and benchmarks below are retained for comparison.

## Research notes

- [**Brazil’s Fiscal Outlook: A Near-Neutral Impulse and a Wide Fiscal Gap (29 Dec 2026)**](notes/2026-12-29/README.md) — seven-page note, updated monthly results, source and reproducible vintage.

## Historical research framework

Three complementary indicators:

| Pillar | Definition | Status |
|---|---|---|
| Fiscal stance | Negative change in cyclically adjusted primary balance (CAPB), in pp of potential GDP; report BCB-style detrended level separately | Official SPE 2023–25 stance ingested; own cycle adjustment pending |
| Fiscal demand impulse | Multiplier-weighted discretionary revenue and expenditure changes, with separate timing and sensitivity cases | SPE spending-only benchmark identified; full indicator pending |
| Structural fiscal adjustment | Change in structural primary balance (SPB), in pp of potential GDP; supplement with implemented permanent measures | Official SPE 2023–25 structural benchmark ingested; own replication pending |

**Positive** stance/demand = expansion; positive structural adjustment = consolidation. The unadjusted headline impulse is a diagnostic benchmark, NOT a cyclically adjusted stance or causal demand estimate.

- [Agenda](AGENDA.md)
- [Methodology and sources](METHODOLOGY.md)
- [Headline benchmark — first results](results/README.md)
- [Executable benchmark](scripts/headline.mjs)
- [SPE 2025 official benchmark, source status and diagnostics](data/spe/2026-11/README.md)
- [RTN–BCB–SPE annual bridge 1997–2025](results/spe_annual_bridge.csv) · [reproduction script](scripts/spe_bridge.mjs)
- [Existing RTN vintage and provenance](../siga_short_term/data/rtn/2026-09/README.md)
- [BCB panel metadata](../siga_short_term/data/bcb/manifest.json)
- [Fiscal measures tracker](../tracker/index.md)
- [Fiscal nowcaster](../siga_short_term/README.md)

All results must identify scope, vintage, units, denominator, sign, adjustment, methodology and validation status. Never infer missing data as zero; preserve original source and revision history. No automatic publication of estimates or confidential material.
