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
