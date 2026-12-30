# Brazil’s Fiscal Outlook: A Near-Neutral Impulse and a Wide Fiscal Gap

**30 December 2026** · [Research note](publish/Brazil_Fiscal_Outlook.html) · [Chart workbook](publish/Brazil_Fiscal_Outlook_Charts.xlsx) · [Initiatives](../../../../tracker/structural_adjustment/2026-12-30/README.md) · [Audit](publish/audit.json) · [Input and output hashes](publish/manifest.json)

## Publication scope

This edition adds Figure 4 to the debt section and renumbers debt maturities as Figure 5. The figure tracks adoption, congressional passage and direct changes to mandatory spending. The December row is a subset of the 2026 announcements. The 2023–26 counts cover a selected register. The 2026 increase reflects more detailed coverage of the December package.

The underlying two impulse measures, the primary balance calibration and the funding scenarios retain the December 29 forecast vintage. The source caption for Figure 1 identifies the November Treasury basis explicitly. The new policy register has no write path to the signed model or monthly RTN and BCB processes. An IFI estimate in the commentary illustrates a potential cash saving. It does not enter the forecast.

## Files and reproduction

Run from the repository root or the root of the downloadable archive.

```sh
python fiscal_impulse/refresh/house_reconciliation/2026-12-30/build.py
```

Requirements are Python 3.10+, lxml, openpyxl for read-only verification, Node with @oai/artifact-tool (tested on 2.8.268) and a headless LibreOffice installation. The build uses the same spreadsheet runtime as the signed publication. Set NODE_MODULES to the full path of a node_modules directory containing that package if it is outside the project. Set PREVIEW to a local directory for worksheet images. The archive includes all data and the predecessor files required for this update. The software runtimes are separate.

1. [register.py](register.py) checks each source key against the prior register, reproduces the original exhibit and writes the legal register, the bridge and the cohort counts.
2. [report.py](report.py) reads the frozen December 29 HTML and tables, generates the new panel and checks the preexisting exhibits. All figure data, including selected IFI inputs, are in [tables.json](publish/tables.json).
3. [update.mjs](update.mjs) imports the signed chart workbook. It creates two editable charts linked to formulas on fig4, a December reconciliation and the Register and Evidence tabs. The Register inputs drive the charts. Editing the mandatory direction of M049 must change the total by one. The build then restores M049.
4. [build.py](build.py) creates clickable source links, checks the linked values and recalculates a copy in LibreOffice. It verifies 631 unchanged cells, 210 formulas, six native charts, 404 linked category and value points and 169 source links. The source audit checks link targets against the register. It does not require every external URL to be live during an offline build.

## Release checks

Eight negative tests cover duplicate IDs, missing sources, unsupported direct effects, discarded measures, amendments outside the cohort, an inverted expansion sign, double counting LC 239 and premature assent. The signed base and assumptions remain untouched. The two final local runs of this release produced identical bytes for the three CSV outputs, HTML, Excel, tables, audit and manifest. For later releases, create a new dated folder and revise the cohort and policy tests alongside the underlying evidence. Keep subsequent changes separate from this cutoff.

## Final editorial review

The editorial pass is part of build.py and runs after the original numerical and independent spreadsheet recalculation checks. [editorial.py](editorial.py) revises the output presentation only. The headline, structural and demand impulses use % of GDP and one decimal. Reconciliation detail uses two decimals and pp for changes in GDP ratios. The chart data and formulas retain full precision. Policy-rate forecasts and the BNDES additionality coefficient retain their original precision. The December initiative counts, debt paths, primary-balance anchors and funding scenarios are unchanged.

The review incorporates the author's annotated draft and reader review, emphasizing the 2026 versus 2025 comparison, the different composition and magnitude of the Treasury forecast, the direct drivers of mandatory spending, explicit calibration assumptions, and the distinction between central government and consolidated public sector debt arithmetic. It keeps the approved first bullet and the five-bullet structure. The original December 29 publication is preserved.

The audit compares the numeric attributes of every HTML exhibit, the original workbook's formula text and numeric cell values, the chart references and caches, and all numeric exhibit arrays before and after the presentation pass. The editorial pass also checks that the impulse rows use one decimal and structural reconciliation uses two decimals. Rounding is exclusively a display operation.
