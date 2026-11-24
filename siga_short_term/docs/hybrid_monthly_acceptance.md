# Monthly hybrid pilot: acceptance and reproducibility

The parameterized runner replaces hardcoded months in the frozen primary pilot. It requires normalized CGU inputs, RTN reference and monthly SIGA config; does not download or classify raw sources. Run from repo root:

```bash
node siga_short_term/scripts/project_hybrid_monthly.mjs siga_short_term/data/hybrid_run/2026-11-24/monthly_input.json siga_short_term/data/granular_reference/2026-11-24/history.csv siga_short_term/config/run_2026-11-24.json /tmp/hybrid-new.json
```

The frozen primary reproduces October +51.9186bn and November +4.5276bn. Historical ratio extrema are a sensitivity, not a confidence interval. Do not promote the pilot to production: CGU revenue is revised launch-date data; ratios have wide dispersion and coverage may differ. Within-block ambiguous allocation remains provisional. Require actual archived snapshots at matching cutoffs, exact source hashes, reconciliation of ambiguous and unmatched amounts, and prospective forecast errors before certification. The raw STN workbook supplied by user has SHA256 ebca7f83ceb50189b106babc9c6c6475c43d317599b796b436fdf67b07c81727; the connector cannot upload local binary bytes directly. Archive it by authenticated git from a machine with the file (no credentials in scripts): copy to siga_short_term/data/source_acquisition/2026-11-24/raw/limite-gastos-lc200set26.xlsx, verify hash, git add and commit/push. Never claim archived until remote blob verified. Preserve source edition and avoid overwrite. The original is 25 MB and below GitHub's ordinary per-file limit.
