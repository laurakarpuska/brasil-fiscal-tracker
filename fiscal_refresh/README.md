# Unified RTN release refresh

The two workbooks share **one official RTN release**:

- [Fiscal forecast (monthly, rolling 12m, % GDP, calendar year, vintage comparisons)](../siga_short_term/annual_revenue/integrated/presentation/Brasil_Fiscal_Forecast.xlsx).
- [Structural and demand fiscal impulse](../fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx).

## Operation

The scheduled workflow `annual-revenue-monitor.yml` checks the Treasury CKAN catalog at 12:30, 15:30 and 18:30 Brasília time on business days and 15:30 on weekends. GitHub schedules are best-effort, not a release webhook. Run manually from Actions → Fiscal trackers — RTN release → Run workflow. The optional force flag refreshes an unchanged release. Never install a second concurrent scheduler.

`python fiscal_refresh/run.py` discovers the latest monthly RTN workbook, downloads it once, records its SHA-256, and rejects rollback or an incompatible schema. The same bytes drive the detailed revenue/spending forecast and the structural workbook. The integrated model preserves the prior and original frozen vintages, isolates historical revisions, scores actual forecast errors by rubric, and rebases remaining 2027 months on new 2026 actuals using the existing approved drivers. The legacy revenue-only archive is also maintained. The [approved policy](../fiscal_impulse/refresh/house_reconciliation/2026-12-29/policy.json) fixes the central-government primary before target exclusions at −0.4% of GDP for 2026 and −0.5% for 2027. The [dated research package](../fiscal_impulse/refresh/house_reconciliation/2026-12-29/publish/) stays frozen. Use [state.json](state.json) and its `house_release` under [sources/house](sources/house/) for the current plan.

### If CKAN serves an older month

Read the reference month inside table 1.2. If it predates the latest release, recheck the last successful state, integrated manifest, RTN archive checksum and report month before using the exact last validated workbook. Record the stale catalog month, URL and hash separately on a refresh. Continue checking BCB, ANP and Brent. The job stops if the archive fails validation or a local file would roll back the series. The next scheduled job queries CKAN again. A newer valid release automatically supersedes the archive.

### How a new print changes the forecast

1. Reproduce the unadjusted integrated model from the exact RTN bytes and signed driver set. Compare every line to the archived plan at published precision. Reject already-calibrated input or a silent change to the approved parameters.
2. Replace actual months first. Apply the approved annual recurring tax, RGPS and BPC envelopes only to projected months. Recompute weights from eligible revenue bases net of policy overlays, the signed elasticities and ordinary benefit payment profiles excluding judicial amounts.
3. In `revision_bridge.csv`, show the difference from the original bottom-up balance split between outturn revisions and forecast rebasing. While a year is open, `revision_primary` is the additional recurring-tax change required to retain the original anchor after the three approved effects. It is a conditional reconciliation, with a positive sign for higher revenue. Calibration row 12 in the structural workbook uses the opposite sign because it displays a tax reduction. No reconciliation flows through dividends, concessions, one-offs, credit or the cycle. A negative eligible tax base after allocation blocks publication.
4. When all months are official, apply zero adjustments. Report the actual primary and its error against the original forecast. Keep the original targets and envelopes visible in the workbook. Score subsequent RTN releases against the preceding calibrated plan and preserve the comparator on reruns of the same release.
5. Refresh cash, dividends, extraordinary credits, electoral spending and the IPI reclassification from the plan. Recompute monthly and annual structural and demand measures using the signed macro, oil, credit and other conditional classifications. The historical and Treasury comparisons remain at their dated vintages. If a historical revision breaks a benchmark, publication stops for a documented rebase. RTN actual cash does not certify conditional adjustments.

The 2026 dividend reference is R$47.272686bn. Only the excess is removed from the structural measure. The demand measure removes all dividends and uses BNDES additionality of 0.46. A new RTN cannot change those rules. The input GDP denominators are R$13,667.1bn and R$14,533.4bn. An explicit policy migration must update the version and regression tests together.

The pipeline refreshes BCB primary/GDP/BNDES series, Brent and ANP royalties where available. BCB below-the-line data never substitutes for the Treasury above-the-line result, or vice versa. Missing observations and uncleared exceptional classifications are not zeros. The structural workbook retains reviewed inputs and stale/pending coverage explicitly: a new RTN does not by itself establish a new complete observed/structural/demand rolling window. The state reports missing classifications, source coverage and fuel carryover review. It will retry lagged sources even when the RTN checksum has not changed.

Monthly Brent comes from EIA, with FRED as a secondary source. The operational oil history starts in January 2014. For 2026 use the same ANP beneficiary workbook as the approved note. Check concession plus production sharing and select the Navy, science ministry and Social Fund by cash month. Limit official cells to the RTN cutoff even if ANP already reports December. For 2027 the CSV reader requires both production years to capture carryover. If either is unavailable, retain prior inputs and flag missing coverage. No oil update changes the signed macro scenario automatically.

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

Use `--ancillary-json` only in dry runs. To replay the signed November vintage with its original RTN and companion values already in the tracker, use the command below on the integration commit. The normal scheduled path downloads live sources. Later archive cutoffs block rollback.

```sh
python fiscal_refresh/run.py --rtn fiscal_impulse/refresh/source_snapshots/2026-12-29-rtn-nov/rtn.xlsx --asof 2026-12-30 --replay-signed --force --dry-run
```

Both scheduled jobs use the same concurrency group. The BCB job updates the public sector tracker independently and can write only its official primary and GDP observations to the structural workbook. Its validation compares protected house inputs and formulas before and after the change. The BCB archive and RTN state have independent dates. A new BCB print does not move the RTN forecast comparator.

The current model and workbook mapping cover 2026–27 and deliberately stop if a future RTN goes past December 2027, or the 2027 VAT reform rubrics are not identified. Extend the forecast horizon, GDP assumptions and template before publishing 2028. Update approved driver overrides and one-off classifications only after analyst review; no automatic discretionary parameter revisions.
