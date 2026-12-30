# Fiscal forecast workbook (wide)

[Open the latest Excel workbook](Brasil_Fiscal_Forecast.xlsx).

This workbook shows the calibrated monthly plan. The original bottom-up release
and its earlier vintages remain separate.

The workbook follows the long-history structural tracker: a row per month, a
column per RTN rubric, identical column order in Monthly, Rolling 12m, % of GDP
and Calendar year. The 2026-27 view uses the same columns. All fiscal flows are
nominal and in R$ million (dashboard in R$ billion); GDP ratios use nominal
12-month GDP. Forecast months are highlighted and all modeled subtotals and
rolling windows reconcile through Excel formulas. Memo columns overlap other
columns and must not be added.

## Build after each RTN release

Use the [shared RTN refresh](../../../../fiscal_refresh/README.md) at the repository root. The portable Python refresh preserves this workbook's layout and formulas, updates the complete monthly series and frozen prior vintage, recalculates its formula caches, and validates every line of its rolling, annual and GDP views. The original Node build script remains a template construction tool rather than a scheduled dependency.

The [approved policy](../../../../fiscal_impulse/refresh/house_reconciliation/2026-12-29/policy.json)
sets central government primary anchors before exclusions at −0.4% of GDP in
2026 and −0.5% in 2027. The dashboard uses GDP at approval to show each
anchor in reais. The GDP history uses SGS 4382 when observed and documented
allocation shares for the remaining months. Extend the model and layout
before adding a forecast year beyond 2027.

Dashboard columns F and G show the signed effects of recurring taxes,
RGPS and BPC on the original bottom-up balance. Tax reconciliation shows
any separate adjustment required after revisions to receipts or spending.
Only forecast months may change. Closed years report the RTN outturn and
the error against the original call. The RPF comparison uses the Treasury's
published primary balance, which can differ from rounded revenue less spending.

The shared job passes the calibrated monthly plan to `prepare_wide.py` as
the current plan. It rejects a raw current plan. The frozen comparator can
be a legacy bottom-up vintage for the first comparison. The Dashboard,
Prior forecast, Forecast variance and Methodology sheets identify its basis
and release. The benchmark CSV and IFI figures still come from the underlying
integrated release.

The November 2026 release was ingested using official RTN table 1.2 from
`serie_historica_nov26.xlsx` (SHA-256
`9b95efdeb917ea9245ba70e5957690469f2bd8d4069954f6787fba0e8dadb1d2`).
The historical workbook is the layout and GDP-allocation reference, not the
source of the new RTN historical fiscal figures.

The workbook's forecast-vintage comparison holds the GDP denominator fixed to
isolate fiscal changes; it does not pretend to have old company-level dividend
forecasts. Missing benchmark/decomposition values are left blank.
