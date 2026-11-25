# Brazil Fiscal Impulse Monitor

Start: 2026-11-25. Scope: central government first, general government later. Public-data research only.

Three complementary indicators:

| Pillar | Definition | Status |
|---|---|---|
| Fiscal stance | Negative change in cyclically adjusted primary balance (CAPB), in pp of potential GDP; report BCB-style detrended level separately | Methodology documented; cycle adjustment pending |
| Fiscal demand impulse | Multiplier-weighted discretionary revenue and expenditure changes, with separate timing and sensitivity cases | SPE spending-only benchmark identified; full indicator pending |
| Structural fiscal adjustment | Change in structural primary balance (SPB), in pp of potential GDP; supplement with implemented permanent measures | SPE benchmark identified; replication pending |

**Positive** stance/demand = expansion; positive structural adjustment = consolidation. The unadjusted headline impulse is a diagnostic benchmark, NOT a cyclically adjusted stance or causal demand estimate.

- [Agenda](AGENDA.md)
- [Methodology and sources](METHODOLOGY.md)
- [Headline benchmark — first results](results/README.md)
- [Executable benchmark](scripts/headline.mjs)
- [Existing RTN vintage and provenance](../siga_short_term/data/rtn/2026-09/README.md)
- [BCB panel metadata](../siga_short_term/data/bcb/manifest.json)
- [Fiscal measures tracker](../tracker/index.md)
- [Fiscal nowcaster](../siga_short_term/README.md)

All results must identify scope, vintage, units, denominator, sign, adjustment, methodology and validation status. Never infer missing data as zero; preserve original source and revision history. No automatic publication of estimates or confidential material.
