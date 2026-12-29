# Brazil Public Sector & Debt Tracker
[Open the Excel workbook](Brazil_Public_Sector_Debt_Tracker.xlsx) · [Latest validated data and coverage](state.json) · [Frozen projections](frozen_forecasts.csv)

## Release control
Independent BCB SGS acquisition, no requirement for a new RTN or any Treasury catalog response. The initial official snapshot was downloaded on 29 December 2026; complete fiscal coverage through October, GDP through November. The BCB calendar lists the November release for 30 December (displayed time 11:30). To cover morning publication and subsequent retries, checks run at 08:45, 09:45, 11:45, 13:15, 16:15 and 19:15 Brasília weekdays. GitHub timing is best-effort; no webhook. The two fiscal workflows share one concurrency group, and a non-force push prevents overwriting concurrent analyst edits. A change to BCB source values or coverage creates an archive and revision log, only after tests pass. Partial releases fail safely; the next check retries. An identical hash does not regenerate a workbook or a commit.

The BCB workflow refreshes the structural workbook's BCB 4639 and GDP 4382 cells if necessary, without overwriting RTN, analyst one-off classifications, formulas or annual scenarios. It recalculates and validates the existing structural workbook only when cells changed. The above-line forecast remains under the separate RTN routine, and is not overwritten by below-line flows. This initial commit intentionally does not merge or alter the diverged review branch.

## Definitions and controls
- 13 official SGS series, 1997 onward where available (comparable consolidated data start December 2001; DBGG current method December 2006). Source signs archived unmodified, balance signs reversed to surplus-positive, interest positive. R$ million. Nominal = primary minus interest; consolidated = central + regional + SOE; regional = states + municipalities. Validate every comparable month to R$0.1 million; blanks never zeros.
- Rolling year sums only for complete 12-month windows; stocks and trailing GDP are end-month observations. Calendar year uses December only. Published debt ratios and independently calculated ratios are separate. October release initial backfill: primary surplus R$49.057bn; 12m deficit 0.3951% GDP; interest R$125.001bn; nominal deficit R$75.944bn; DBGG 83.28%, DLSP 69.34% on the newly downloaded SGS vintage.
- Net debt decomposition: change in DLSP/GDP = minus primary / end GDP + interest / end GDP + (change of net debt less nominal financing need) / end GDP + opening net debt × change in reciprocal GDP. Exact monthly and 12-month stock-flow residual; no claim that residual is FX. DBGG scope is general government, not the consolidated public sector. Gross debt bridge is only numerator change and GDP denominator. Official disaggregated issuance/redemption, liquidity, gross interest, FX and other stock-flow factors not yet imported; further decomposition stays pending rather than assigning consolidated interest to gross debt.
- Existing archived November 24 exploratory 12-month forecasts and November 18 debt scenarios are frozen in the Forecast variance tab. None is promoted to an approved public sector forecast. Main 2027 RTN house -0.4% and review-branch central-government calibration -0.5% are distinct and not scored against BCB. The branch discrepancy needs analyst reconciliation; no change to either. Future actuals stay blank. No approved monthly nominal/debt forecasts were found; do not infer a house forecast from annual conditional scenarios. Forecast variance is computed only where perimeter, period, and metric match.
- Every release retains full SGS raw JSON, manifest, historical revisions versus new observations. The initial archive is an official backfill, not a reconstruction of historic vintages. Each monthly release has a unique SHA-256 of normalized raw series.

## Tests and operation
```sh
python -m pip install -r public_sector/requirements.txt
python -m unittest discover -s public_sector -v
python public_sector/refresh.py --dry-run
python public_sector/sync_structural.py --check
```
The new workbook uses the existing Python automated workflow with Excel formulas and independently calculated caches, checked by openpyxl. The original official archived snapshot is used for end-to-end fixture reproduction, not synthetic data. A live source acquisition verifies completeness and accounting. Local tests passed on 29 December with the initial official snapshot. Live Github Actions execution is separately monitored; no claim of a confirmed server run until its result is inspected.

Sources: [BCB official calendar](https://www.bcb.gov.br/acessoinformacao/calendariobc?agenda=Estat%C3%ADsticas+fiscais&tituloAgenda=Calend%C3%A1rio+das+Estat%C3%ADsticas+fiscais); [SGS API](https://api.bcb.gov.br/); per-series metadata links in the workbook; [prior conditional debt work](../modelos_fiscais/reconciliacao_2026_2027.md).
