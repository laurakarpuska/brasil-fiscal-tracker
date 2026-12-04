# IBGE quarterly GDP panel

The source is IBGE SIDRA table 1621, variable 584, Brazil, category 90707 in classification 11255: seasonally adjusted chained quarterly real GDP volume index, average 1995 = 100.

- [Official API query, 1996Q1–2026Q3](https://apisidra.ibge.gov.br/values/t/1621/n1/1/v/584/p/199601-202609/c11255/90707)
- [Raw response archived for this build](raw/1621_gdp_volume_sa_2026-12-04.json)
- [Processed quarterly levels](ibge_gdp_volume_sa.csv)
- [Query and SHA-256 manifest](source_manifest.json)

The processed file contains the source level and quarter only. The tracker derives q/q and y/y log changes as `100 × Δlog(index)`. The sample is the current revised vintage retrieved on 2026-12-04; it is not a real-time data vintage. Do not interpret the pseudo-out-of-sample exercise as a real-time forecast test.
