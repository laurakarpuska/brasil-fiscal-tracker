# SPE benchmark and accounting bridge — 4 December 2026

Source: [SPE, Boletim Resultado Fiscal Estrutural 2025, November 2026](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf), printed pp. 4, 10–13, 16–18. Recent observations in [spe_published_recent.csv](spe_published_recent.csv) transcribed from numerical statements in text, not from graph positions. 2023 structural adjustment omitted until 2022 structural level is independently verified. Published values rounded to 0.01 pp. No CAPB level imputed from impulse changes.

[Workbook catalog](https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural/tabelas-de-dados) lists [2024 edition workbook](https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural/tabelas-de-dados/series_historicas_rfe_2025_2024.xlsx/view), published 19 March 2026 and updated 27 October 2026. No 2025 workbook located there. Direct XLSX request in runtime failed DNS; browser text access rejected spreadsheet content type. Latest PDF text was accessible but screenshot request failed cache miss. Thus exact historic workbook and quarterly inputs not acquired; no invented series, no original-file hash.

## Interpretation
- SPE headline is the BCB below-the-line primary balance, not the RTN above-the-line balance. The observed values for 2023–25 match the archived BCB published ratios exactly at published precision.
- SPE stance is negative annual change in cycle-adjusted balance; it retains nonrecurring flows. Structural adjustment is positive annual change in SPB, which removes nonrecurring effects as well. Stance is not a multiplier-weighted demand estimate.
- In 2025 the recurring primary balance improved 0.68 pp actual GDP while observed worsened 0.07 pp; the net contribution of nonrecurring items fell 0.75 pp. This bridge uses the same denominator and rounded published values. Do NOT interpret the difference between recurring and structural ratios as pure cycle because they use different denominators.
- In 2025, SPE's alternative nominal-gap structural primary balance is -0.51% potential GDP, versus -0.24% baseline. Excess tax offsets are retained in SPE baseline for conservatism; alternate adjustment is about +0.8 pp for consolidated public sector in 2025, NOT separately estimated for federal government. No automatic addition to federal primary.
- Distinguish cash-accounting bridges (RTN to BCB) from cycle/nonrecurrence corrections (BCB to SPE). Avoid double-removing PIS/Pasep, LC194, precatorios, tax offsets or transfers.

## Reproduction and validation
[Annual bridge output](../../../results/spe_annual_bridge.csv) includes all complete years 1997–2025. Calculations run directly on archived GitHub CSV contents using the same pure bridge function exported in [script](../../../scripts/spe_bridge.mjs). To reproduce from root:
```bash
node fiscal_impulse/scripts/spe_bridge.mjs /tmp/spe_annual_bridge.csv
diff fiscal_impulse/results/spe_annual_bridge.csv /tmp/spe_annual_bridge.csv
```
CLI wrapper not separately run here; logic executed and checked in JS. Diagnostics: [bridge_validation.json](bridge_validation.json). BCB SGS 4380 (monthly nominal GDP) and 4382 (rolling 12-month nominal GDP) checked internally; independent IBGE quarterly cross-check remains pending. Published BCB ratios, calculated ratios, RTN above/below and official SPE values are all preserved separately. No partial 2026 calendar year. This is a reconciliation and official benchmark ingestion, not independent SPE replication.

Source blob SHA: RTN 62047aecb76bce50c9749562ebb2c4edef09de38; reconciliation 0e12c41a1f0b0f33b28d1c1b07be1e8d269338a5; BCB c01e812974a8e67a1bd5d6f1132fb7078cc41dc8.

## Update: quarterly activity source

The current revised IBGE SIDRA seasonally adjusted real-GDP volume index through 2026Q3 is now archived and used for the separate quarterly predictive diagnostics. See [query, raw response, processed panel and hashes](../../ibge/README.md). This is a real GDP-volume series; it does not replace or independently reconcile the BCB nominal-GDP denominator used in the RTN and annual accounting ratios. True real-time vintages remain unavailable.
