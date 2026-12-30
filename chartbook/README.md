# Brazil Fiscal Chartbook

Live actuals only; the RTN and BCB pipelines and house forecast assumptions are untouched.

- [November 2026 research note (frozen vintage)](notes/2026-11/README.md)
- [Live Excel chartbook](latest/Brazil_Fiscal_Chartbook.xlsx) (created by Actions)
- [Live chart data, PNG and SVG](latest/figures/) (created by Actions)
- [Source cutoffs and checksums](latest/state.json)

## Revenue composition
Revenue shares use nominal RTN table 1.2 trailing 12 months, divided by gross revenue before transfers. Cofins and selected-four coverage are memo columns (Cofins is within consumption taxes). Contributions use real RTN table 1.2-A: category change in trailing 12 months relative to the previous 12 months, divided by prior-period total gross revenue, times 100. Seven mutually exclusive categories exhaust the official total. Other revenues = RFB-administered + non-administered + signed tax incentives − corporate taxes − labor IRRF − IPI/PIS/Cofins − natural resources − dividends; RGPS is separate. Other is calculated from official parents, not plugged to gross revenue. The oil export tax is not separately isolated in the historical RTN table, and stays within the remaining RFB component. Both sheets expose reconciliation gaps. Current chart legend weights are linked to the latest nominal shares.

## Automatic refresh
The dedicated workflow runs after either upstream workflow succeeds, on chartbook source changes, by manual dispatch and on scheduled retries. It reads the RTN archived spreadsheet referenced by `fiscal_refresh/state.json` and validates its hash, metadata and official row labels. The BCB snapshot is sourced independently from the validated BCB tracker and live official SGS, retaining the newer validated vintage. Partial or regressing releases cannot replace a newer validated observation. The workbook includes source tables, auditable Excel formulas, 12-month real growth and % GDP, 10 native charts, and a separate reconciliation tab. The live chartbook additionally writes PNG/SVG/CSV for all ten charts. The note and its illustrations are frozen, not rewritten with subsequent data. Raw BCB vintage data are retained in Git history; raw RTN is retained upstream.

The official gross debt factors chart is updated only if the BCB PDF explicitly identifies the required YTD factors; otherwise the previous chart is retained with the vintage date and `debt_factors_current=false` in state. The difference between reported change and the displayed factors is labeled other/rounding. Release commentary items in `../fiscal_integration/event_registry.csv` require analyst review; not an automatically inferred historical series. Mandatory and discretionary are RTN classification, not fiscal-rule coverage. No automatic reclassification of tax one-offs.

Automatic commits stage only `chartbook/latest`, only on source/code/ledger changes. A failed push triggers a rebuild against the current main, not an overwrite. Original forecasts remain untouched.

## Reproduce locally
```sh
pip install -r chartbook/requirements.txt
python chartbook/refresh.py
python chartbook/validate_chartbook.py chartbook/latest/Brazil_Fiscal_Chartbook.xlsx
```
For a frozen fixture use `--rtn-file`, `--bcb-json`, `--press-pdf`, `--asof` and a separate `--output`. The special `--november-fixture` validator checks November 2026 values against the frozen official input, not new vintages.

### Historical discretionary one-off adjustment (November 2026 vintage)
- **Charts** contains editable charts; **Chart data** contains formula-linked series for all charts, including contribution/debt data. All histories remain in the workbook.
- **One-off ledger** records verified amount, month, RTN row, classification and source. **Structural crosswalk** is a dated export of observed structural and demand components from the structural primary workbook (not forecasts). **One-off monthly** reconciles reported and adjusted real values and both rolling growth rates, using the official monthly RTN 1.2-A/1.2 deflator. It excludes only vetted discretionary events. Mandatory one-offs and revenue adjustments are not removed from discretionary spending.
- The ledger is deliberately partial: 2010 Petrobras capitalization, 2019 Petrobras contract payment and Emgepron, 2022 Campo de Marte. FIPEM capitalization in 2026 is documented but retained in the baseline because Pé-de-Meia is recurring and its 2026 budget inclusion changes the comparison basis. Do not infer one-offs from growth spikes.
- The GitHub refresh automatically exports the observed structural reference; amend only the canonical `fiscal_integration/event_registry.csv` after source-level review. The old chartbook ledgers are frozen migration references. The standalone ZIP consumes the published snapshots. New months without a structural snapshot are flagged. Existing vintages and house forecasts are not touched.
