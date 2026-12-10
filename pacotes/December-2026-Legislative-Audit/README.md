# Brazil Fiscal Package — documentary audit (10 Dec 2026 snapshot)

This is an in-progress bottom-up audit of PEC 26/2026 and PL 6.155/2026. The repository branch is `december-2026-legislative-audit`. The official source corpus and first-pass analysis are kept separate from media coverage.

## Current status

- 88 official records captured in the source manifest; each downloaded record has a SHA256 hash.
- Câmara amendment list reconciles to 41 floor amendments; all 41 original PDFs are included in the separate `official_source_archive.zip` deliverable.
- Senado matter page yields 26 linked records for PEC 26/2026 at capture; this includes the initial text, reports, three amendments and requests. The live matter page, plenary session page and voting register are separately archived as three additional snapshots.
- Câmara Open Data API provides the PL's full procedural timeline and recorded votes; reports PRLP 1–4, the report on floor amendments, final Chamber text and transmission record are archived.
- Article-level text comparison for the initial PL against the Chamber-approved text is generated in `article_redline.csv` and `article_redline.md`. Article matching after renumbering is only a first-pass lexical match, not a legal conclusion.
- The audit is not complete: the 10 Dec Senate session page is suspended and does not show a PEC decision; a paragraph/clause redline across all versions, one-to-one final disposition of every amendment/destaque, DOU follow-through, and economic quantification remain open.

## Files

- `source_manifest.csv` / `.json`: official source URL, document identity, stage, local archive path, bytes and SHA256.
- `change_register.csv`: all 41 Chamber floor amendments, with proponents, official summaries, source links and extracted PDF text. Economic estimates remain `NA` where unsupported.
- `article_redline.csv` / `.md`: original PL vs. Chamber-approved text by article, including full normalized text.
- `master_database.xlsx`: filterable amendment register, official-source archive and validation counts.
- `dashboard.html`: local interactive filter over the 41 amendments.
- `executive_summary.md`, `economic_report.md`, `tasks.md`: current findings and precise open work.
- `sources/`: official PDFs, HTML snapshots and API JSON. No media files are used as evidence.

## Reproduce

Requirements: Python 3.12, `pdftotext`, `openpyxl`.

```bash
python collect_official_sources.py
python build_deliverables.py
python build_redline.py
```

The collectors use official Câmara, Senado and Câmara Open Data API endpoints. Hashes apply to the bytes actually downloaded; changing query timestamps may change transport metadata or produce a new snapshot, so preserve each snapshot as captured.

## Method

1. Establish the available document universe from official matter, amendments, timeline, vote and plenary records.
2. Preserve all procedural states, including withdrawn/rejected proposals; do not treat them as enacted law.
3. Compare exact official versions before assigning economic materiality.
4. Keep `NA` for missing estimates. Distinguish government estimates from independent calculations.
5. Use current law as economic counterfactual and original bill as legislative counterfactual. D19 scale: original commitment = 100%, using comparable denominators. Do not aggregate unlike fiscal mechanisms.
6. Review economic incidence, earmarks, recurring versus one-off effects, timing, financing, behavior, and stock/flow overlaps before quantifying.

`source_manifest` is the captured snapshot, not proof that the official universe is complete. See `tasks.md` for the reconciliation gates.
