# Fiscal forecast workbook (wide)

[Open the latest Excel workbook — November 2026 RTN](Brasil_Fiscal_Forecast.xlsx).

This is the analyst-facing view of the integrated model, not a replacement for
the normalized monthly plan or its release vintages.

The workbook follows the long-history structural tracker: a row per month, a
column per RTN rubric, identical column order in Monthly, Rolling 12m, % of GDP
and Calendar year. The 2026-27 view uses the same columns. All fiscal flows are
nominal and in R$ million (dashboard in R$ billion); GDP ratios use nominal
12-month GDP. Forecast months are highlighted and all modeled subtotals and
rolling windows reconcile through Excel formulas. Memo columns overlap other
columns and must not be added.

## Build after each RTN release

Use the [shared RTN refresh](../../../../fiscal_refresh/README.md) at the repository root. The portable Python refresh preserves this workbook's layout and formulas, updates the complete monthly series and frozen prior vintage, recalculates its formula caches, and validates every line of its rolling, annual and GDP views. The original Node build script remains a template construction tool rather than a scheduled dependency.

Future GDP follows the approved annual GDP assumptions in the release snapshot and documented allocation shares; observed SGS 4382 values replace the proxy. The forecast horizon is 1997–2027: extend the layout and model before adding another forecast year. Review unallocated or coverage residuals and preserve the distinction between the working bottom-up estimate, approved house call and below-the-line BCB balance.

The November 2026 release was ingested using official RTN table 1.2 from
`serie_historica_nov26.xlsx` (SHA-256
`9b95efdeb917ea9245ba70e5957690469f2bd8d4069954f6787fba0e8dadb1d2`).
The historical workbook is the layout and GDP-allocation reference, not the
source of the new RTN historical fiscal figures.

The workbook's forecast-vintage comparison holds the GDP denominator fixed to
isolate fiscal changes; it does not pretend to have old company-level dividend
forecasts. Missing benchmark/decomposition values are left blank.
