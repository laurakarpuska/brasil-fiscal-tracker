# Fiscal monitoring — monthly forecast workstream

Updated 18 November 2026. **Working models; not yet a validated JPMorgan house forecast.**

## Files and versions

- [Reconciliation 2026–27](../reconciliacao_2026_2027.md) — annual debt sensitivity compared with September BCB anchor; identifies the 2026 closing-date gap and the illustrative R$40bn pressure in 2027.
- [Archived original Excel](../../primario_e_divida/sources/Brasil_Fiscal_Divida_Integrado.xlsx) — unchanged, 9 November vintage.
- [Editable Excel charts](../../primario_e_divida/excel/Graficos_Primario_Divida.xlsx) — presentation workbook, not a recalculating forecast.
- [Debt sensitivity inputs](../../primario_e_divida/data/inputs/assumptions.csv) and [reproduced outputs](../../primario_e_divida/data/results/annual_results.csv).
- Monthly below-the-line workbook: **not yet committed as validated forecast**; preliminary versions were generated in ChatGPT and need historical backfill, formula checks and alignment with the annual model.

## Required workbook tabs

1. `Historical BCB`: official observations and vintages.
2. `Monthly R$bn`: primary (central/regional/SOE), NFSP nominal interest, nominal balance, nominal GDP, DLSP/DBGG stocks, gross interest, net issuance, liquidity operations, FX and stock-flow adjustments.
3. `12m R$bn`: 12-month sums of primary, nominal interest and nominal balance; **debt remains a month-end stock**.
4. `% GDP`: 12-month flow totals and month-end debt stocks divided by the same trailing nominal GDP denominator.
5. `Assumptions`: primary, growth, rates, issuance, FX, cash management and approved measures; assumptions carry dates.
6. `Annual`: December 12-month flow sums and December debt ratios.
7. `Validation`: fiscal identities, data completeness, bridge residuals and scenario reconciliation.

## Next validation steps

- Backfill monthly BCB history from official API/series and statistical tables.
- Reconcile DBGG September–December 2026 including interest accrual, issuance/redemption, liquidity operations and nominal GDP.
- Align 2027 annual assumptions and monthly cash flows, without automatically including the adverse R$40bn pressure or the full unapproved PLP 299 package.
- Publish final monthly Excel and an update script together with reproducible validation output. Until then, **do not use a debt trajectory near 84% of GDP as the bank's baseline**.

See also the [model index](../README.md).
