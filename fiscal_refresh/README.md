# Unified RTN release refresh

The two workbooks share **one official RTN release**:

- [Fiscal forecast (monthly, rolling 12m, % GDP, calendar year, vintage comparisons)](../siga_short_term/annual_revenue/integrated/presentation/Brasil_Fiscal_Forecast.xlsx).
- [Structural and demand fiscal impulse](../fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx).

## Operation

The scheduled workflow `annual-revenue-monitor.yml` checks the Treasury CKAN catalog at 12:30, 15:30 and 18:30 Brasília time on business days and 15:30 on weekends. GitHub schedules are best-effort, not a release webhook. Run manually from Actions → Fiscal trackers — RTN release → Run workflow. The optional force flag refreshes an unchanged release. Never install a second concurrent scheduler.

`python fiscal_refresh/run.py` discovers the latest monthly RTN workbook, downloads it once, records its SHA-256, and rejects rollback or an incompatible schema. The same bytes drive the detailed revenue/spending forecast and the structural workbook. The integrated model preserves the prior and original frozen vintages, isolates historical revisions, scores actual forecast errors by rubric, and rebases remaining 2027 months on new 2026 actuals using the existing approved drivers. The legacy revenue-only archive is also maintained. The house call (2027: -0.4% of GDP, pre-PEC -0.6%) and the separately reviewed annual structural scenarios are not mechanically overwritten.

The pipeline refreshes BCB primary/GDP/BNDES series, Brent and ANP royalties where available. BCB below-the-line data never substitutes for the Treasury above-the-line result, or vice versa. Missing observations and uncleared exceptional classifications are not zeros. The structural workbook retains reviewed inputs and stale/pending coverage explicitly: a new RTN does not by itself establish a new complete observed/structural/demand rolling window. The state reports missing classifications, source coverage and fuel carryover review. It will retry lagged sources even when the RTN checksum has not changed.

## Validation and publication

1. Run revenue and integrated-model tests, plus release-discovery, accounting, idempotency and missing-input tests.
2. Stage the two updated workbooks, the integrated release archive and the legacy release archive in a disposable directory.
3. Recalculate formula caches using LibreOffice on copies, retaining the original workbook layouts, formulas and charts.
4. Independently check the 94 wide columns and monthly/rolling/annual/GDP totals, frozen vintages, headline/dashboard and reconciliation controls; independently check RTN identities, above/below-line bridge, structural and demand decompositions, annual scenario reconciliation, and preservation of manual classifications.
5. Only on success promote both workbooks, source snapshot, archive and `state.json`. The workflow publishes one non-force commit to main if changed. A concurrent main update blocks the push instead of discarding analysts' edits. Identical source and assumptions, with all sources current, generate no new commit; unchanged pending inputs also generate no commit.

`state.json` is the latest successful refresh, not proof that every data input is current. Source-level limitations and review flags remain visible. The full RTN raw XLSX is archived once per hash under `sources/rtn/`. `source_bcb_gdp.csv` is the historical nominal rolling 12-month GDP series (SGS 4382, R$ million); `gdp_allocation.csv` retains the previous forecast workbook's 2026–27 day-weighted GDP allocation. Future GDP is a proxy using the allocation shares rescaled to approved annual GDP; observed BCB GDP replaces it on publication.

## Local reproduction

From the repository root, with Python 3.12 and LibreOffice Calc installed:

```sh
python -m pip install -r fiscal_refresh/requirements.txt
python -m unittest discover -s fiscal_refresh -v
python fiscal_refresh/run.py --dry-run
# Or reproduce a downloaded official release:
python fiscal_refresh/run.py --rtn /path/to/official.xlsx --asof YYYY-MM-DD --dry-run
```

Offline ancillary fixtures are allowed only in dry-run mode; never promote fixture-based outputs to main. November 2026 was successfully reproduced locally with the genuine official RTN and a cached ancillary fixture: 372 months, 94 columns and 177,537 formula caches; 2026-11 RTN coverage but BCB observed/structural/demand coverage only through October in that fixture. The first live GitHub run must still establish live source availability, runner permissions and push success.

The current model and workbook mapping cover 2026–27 and deliberately stop if a future RTN goes past December 2027, or the 2027 VAT reform rubrics are not identified. Extend the forecast horizon, GDP assumptions and template before publishing 2028. Update approved driver overrides and one-off classifications only after analyst review; no automatic discretionary parameter revisions.
