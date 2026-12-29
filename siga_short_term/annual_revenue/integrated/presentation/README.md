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

1. Run the integrated `monitor.py --xlsx <official RTN.xlsx> --asof <YYYY-MM-DD>`
   and preserve the resulting release. Keep the previous monthly plan frozen.
2. Refresh the BCB SGS 4382 rolling nominal GDP CSV (columns `period`,
   `value_brl_mn`), and the documented monthly GDP allocations in the structural
   workbook's Monthly projection sheet if assumptions change.
3. Run:

   ```sh
   python presentation/prepare_wide.py \
     <official-RTN.xlsx> <Brasil_Impulso_Fiscal_12m.xlsx> \
     <source_bcb_gdp.csv> <new-release/monthly_plan.csv> \
     <frozen-prior/monthly_plan.csv> <wide-data.json>
   node presentation/build_wide.mjs <wide-data.json> \
     <new-release/benchmark_comparison.csv> <Brasil_Fiscal_Forecast.xlsx>
   ```

   Python requires openpyxl (reading only). Node requires @oai/artifact-tool to
   author the workbook. The benchmark file's sibling summary.csv supplies IFI
   headline values. The current view covers 1997–2027; extend the model horizon
   and GDP allocations together when adding another forecast year.

4. Check the Methodology reconciliation controls, compare all forecast revisions
   and review unallocated or coverage residuals before interpreting the results.
   Do not force the working bottom-up estimate to equal the approved house
   forecast. Do not combine above-the-line RTN with below-the-line BCB balances.

The November 2026 release was ingested using official RTN table 1.2 from
`serie_historica_nov26.xlsx` (SHA-256
`9b95efdeb917ea9245ba70e5957690469f2bd8d4069954f6787fba0e8dadb1d2`).
The historical workbook is the layout and GDP-allocation reference, not the
source of the new RTN historical fiscal figures.

The workbook's forecast-vintage comparison holds the GDP denominator fixed to
isolate fiscal changes; it does not pretend to have old company-level dividend
forecasts. Missing benchmark/decomposition values are left blank.
