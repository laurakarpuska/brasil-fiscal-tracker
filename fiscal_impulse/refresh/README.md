# Monthly refresh — 29 December 2026 review branch

This module extends, rather than replaces, the existing seven-tab operational workbook and the pinned historical note. The original note remains a dated release. Run from the repository root:

    python fiscal_impulse/refresh/run.py --as-of 2026-12-29 --snapshot fiscal_impulse/refresh/source_snapshots/2026-12-29

The snapshot replays downloaded bytes; without it, the command attempts official acquisition. The source manifest and audit are emitted even when the publication gate fails. The review outputs are explicitly non-publishable when critical inputs are missing. The source workbook is not overwritten. No silent carry-forward is allowed. A source downloaded successfully but covering an older month is not proof of a current observation. A future scheduled release is tagged pending, not failed acquisition.

Forecast assumptions in config/assumptions.json originate in the existing annual workbook, not the HTML. The conditional monthly allocation uses historical seasonal weights and dated overrides, preserving annual totals. Review scenario outputs remain separate from observed data. Annual cycle/oil corrections use the original annual average-gap/price method, not sums of separately calculated month corrections. Historical reference values are read from the existing workbook. Debt source extracts are from RPF Tables 21, 26, 28, 32. A medium-term conditional debt simulation is not an official house path.

The new chart workbook and review HTML consume the same results JSON; the original dated note wording and charts are preserved in the note archive. Do not present unresolved 2027 Treasury cash carryover or partial November data as observed or certified.

Dependencies: Python 3.11+ and openpyxl (reading existing source workbooks); Node's @oai/artifact-tool for workbook output. The source PDFs can be obtained from URLs and checked against manifest hashes. This is a staged review workflow; it does not change the release branch or claim an independent 2027 monthly forecast. The workbook's original historical methodology and sources remain authoritative.

### One-command replay and live acquisition

    bash fiscal_impulse/refresh/refresh.sh 2026-12-29 fiscal_impulse/refresh/source_snapshots/2026-12-29

Add --live with a NEW, nonexistent snapshot directory to acquire fresh bytes. Update the dated RFB/IFI/RPF report URLs in config/source_urls.json whenever new releases arrive. The shell returns 2 when the publication gate is blocked; review artifacts are still saved. A nonzero code other than 2 indicates a run or output failure. It never moves the publication branch.

The 2026/27 monthly forecasts use historical seasonal shares and dated exceptional payments. Monthly nominal GDP is a calendar-day allocation of the annual level, not an official monthly GDP series. The 2025 calibrated proxy used for projected rolling windows is separate from reported historical results. The original Annual Comparison sheet in the review copy links its projected inputs to the monthly Scenario rollup, which uses Methodology for beta and elasticities. The Python config must be changed and rerun to propagate workbook edits into the independent chart/HTML files; those are refresh snapshots. The original production workbook remains unchanged until the gate clears.

The full BNDES detail CSV is approximately 770 MB; version the monthly aggregate, original URL/hash, record counts and extraction script, not the huge detail file. The official RTN source workbook and PDF extracts can be replayed from the supplemental snapshot package. If the source payload is not present, retrieve it into a NEW snapshot; never silently replace an archived snapshot.

### Follow-up on the 29 December vintage

The review branch includes the revenue workstream at main commit 94f2aca0f38a531918db17779e144beef33615c8. The source follow-up snapshot contains ANP's full beneficiary cash-distribution workbook, IPEA preliminary November report, BNDES size aggregate, and refreshed RTN/SGS/Brent. The one-command replay uses both dated snapshots; set `FISCAL_EVIDENCE` to the alternate path if needed. `--live` acquires both source groups into new directories. The URLs and dates are explicitly pinned to this release; for a later vintage update the source config, target coverage and dated November/December evidence (followup.py). Raw files remain downloadable from the manifest and must be hash-verified to replay this vintage. The versioned normalized extracts and report preserve all used numerical inputs; very large originals are not duplicated in Git.

The follow-up inserts ANP selected Union royalties into Monthly!I for January–December, and official detailed BNDES YTD into Monthly!G for July–September. It retains BNDES estimates for October onward; it does not fabricate an RTN or BCB actual for November. The independently recalculated October 12-month results replace the previous review series in the chart pack. Source geography is cash month, and the model's selected beneficiary scope is identical to 2025. Special participation and the education/health bucket remain outside that selected measure; broader RTN natural resources are still represented separately.

Dividend cash coverage is reconciled across RTN, IPEA and CGU. The issuer-specific gross entitlement from Petrobras is classified as extraordinary on announcement; payer-level actual settlement is not confirmed. The recurring benchmark is a model assumption, not observed cash. The fixed recurring reference and unchanged net deviation are alternative sensitivities. The annual revenue model inputs are pinned and its implied primary balances are conditional, not an official house forecast. The 2027 fuel payment sensitivity separates cash inclusion from structural reclassification. Publication stays blocked where evidence is incomplete.

The original HTML text and production workbook are not overwritten. Review HTML adds an original annual RPF Treasury reference/initial line chart; the charts workbook includes the same native editable series, separate from the conditional debt path. Review artifacts and audit reports are generated from one numeric result JSON. 

### Four-item closeout (29 December, later review)

The closeout is integrated into the dated replay. `closeout.py` reads the pinned source files and compact extracts. The two CGU raw ZIPs are unchanged from the short-term workstream (SHA-256 in retrieval.json); the full selected dividend records and fuel actions are versioned, not guessed. To re-extract from the original ZIPs, download both exact originals into the closeout snapshot and run `python fiscal_impulse/refresh/closeout.py` only after verifying their hashes. Re-extraction regenerates compact extracts and their manifest; use a fresh copy for other vintages. The official November detailed RTN remains unavailable (October workbook, 404 publication URLs, 403 ARIA). CONOF Appendix A1 supplies 47 preliminary rubrics at nominal 2026 prices, reconciled to the rounded released headline with unapportioned revenue and expense revisions. No preliminary values replace the actuals.

The RTN issuer-level history (table 1.2 lines 37–45) is extracted for every month of Jan–Oct 2026 and reconciled to the aggregate. BNDES's May/August payments match its issuer disclosures and the CGU bookings exactly. The disclosed 2025-earnings payout is within its ordinary 60% limit. The Petrobras November/December ordinary dates match CGU booked amounts within published rounding; the December 23 pooled posting does not identify individual payers. The Petrobras issuer-announced extraordinary entitlement is distinct from a conditional SPE-style annual cap using the five-year plan and actual daily FX through the cutoff. Neither proxy is automatically inserted into the house structural estimate. The unidentified amount is not classified as exceptional. Final payer classification continues to block publication.

The RPF scenario remains the published baseline with no separately identified extraordinary fuel carryover. IFI's BRL21bn is a separate 2027 payment estimate; the original PLOA carries no extraordinary credit. The as-of source bridge also shows conditional cash of BRL13.8bn or BRL7.5bn if the IFI total program envelope is held constant and the subsequently reported 2026 cash or budget is assumed paid, respectively. These scenarios do not imply zero actual January payment or a new extension. An incremental cash payment is neutral for the structural balance when fully extraordinary; the demand-equivalent cash convention registers it without asserting GDP impact.

The external SPE 2024 discrepancy is separately tested as a warning, not a model input. The previous-vintage adjustment gap of BRL12.359693bn is numerically consistent with Petrobras BRL12.131bn plus PSI Caixa BRL0.228bn. In 2021 the gap matches Petrobras BRL10.304bn alone. The revised 2024 ratio-implied gap is BRL12.00793bn and the Petrobras fingerprint falls within the published ratio-rounding interval. These signatures are not proof of SPE's internal calculation error. Do not force the tracker to reproduce them. The source discrepancy remains open for SPE confirmation. The historical house model and original note are unchanged.

The additional outputs are `november_conof.csv`, `november_rtn_bridge.csv`, `dividend_rtn_payers.csv`, `dividend_event_matches.csv`, `fuel_carryover_evidence.csv`, `spe_forensic.csv`, and the refreshed audit, Excel and HTML review copies. The gate still returns 2 until critical missing sources are resolved.

### Fast RTN release intake (publication-day workflow)

On publication day run the following. The first stage discovers the historical workbook from the Treasury's CKAN resource, package and publication links; candidates must contain the required month and satisfy the fiscal identities. The candidate filename is never proof of vintage.

```bash
python fiscal_impulse/refresh/rtn_release.py --as-of 2026-12-29 \
  --out fiscal_impulse/refresh/source_snapshots/2026-12-29-rtn-new \
  --previous fiscal_impulse/refresh/source_snapshots/2026-12-29/rtn.xlsx
```

If the RTN landing page or catalog has not yet updated, use the official original directly. There is no need to edit code, paste numbers, or wait for the catalog.

```bash
bash fiscal_impulse/refresh/refresh_rtn.sh 2026-12-29 \
  fiscal_impulse/refresh/source_snapshots/2026-12-29-rtn-new \
  --xlsx /path/to/serie_historica_nov26.xlsx \
  --pdf /path/to/boletim_nov26.pdf --pdf /path/to/sumario_executivo_nov26.pdf
```

Existing validated release replay (does not download or overwrite it):

```bash
FISCAL_RTN_RELEASE=fiscal_impulse/refresh/source_snapshots/2026-12-29-rtn-nov \
  bash fiscal_impulse/refresh/refresh.sh 2026-12-29 fiscal_impulse/refresh/source_snapshots/2026-12-29
```

The intake creates a manifest including SHA-256, source provenance, actual last month and accounting identity residuals; full nominal detail CSV (generated, not duplicated in Git), and all changed mapped historical observations. The supplied original XLSX and PDFs are preserved. A missing, stale, corrupt or internally inconsistent file fails instead of falling back to October. On repeat, use another dated output directory or replay the verified release. New actual RTN cash replaces November estimates in each relevant series; headline BCB is still unavailable for November, so the full structural and demand impulse are not promoted to actual. Annual assumptions remain unchanged; December cash residuals incorporate November exactly. The model keeps the RTN above-line 12-month balance separate. October and earlier mapped historical revisions are applied and audited individually.

The fast RTN intake is calendar-driven and reusable for later months. The **full** review still has dated non-RTN source evidence, forecasts and individual adjustment classifications; it deliberately refuses to auto-certify a later vintage until those inputs are refreshed. This is not a scheduled or unattended release to main.
