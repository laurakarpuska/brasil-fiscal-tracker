# Headline benchmark — v0.1 (2026-11-25)

Not adjusted for the economic cycle, one-offs or multipliers. Not any of the three final indicators.

[Full monthly CSV](headline_monthly.csv). RTN Sep 2026 vintage, archived BCB GDP panel; independent GDP provenance validation pending. 357 RTN monthly observations; 346 rolling-year ratios (1997-12 to 2026-09); 334 year-on-year impulses. BCB panel has an existing overall identity-check warning; only its GDP denominator is used here. No validation of the whole panel is implied.

| End month | Primary balance (% GDP) | Revenue contribution (pp) | Spending contribution (pp) | Headline impulse (pp) |
|---|---:|---:|---:|---:|
| 2019-12 | -1.287 | -0.640 | 0.210 | -0.430 |
| 2020-12 | -9.767 | 2.407 | 6.074 | 8.481 |
| 2021-12 | -0.389 | -1.696 | -7.682 | -9.378 |
| 2022-12 | 0.460 | -0.892 | 0.043 | -0.850 |
| 2023-12 | -2.088 | 1.039 | 1.509 | 2.548 |
| 2024-12 | -0.364 | -0.977 | -0.746 | -1.724 |
| 2025-12 | -0.484 | 0.042 | 0.078 | 0.120 |
| 2026-09 | -0.385 | -0.454 | 0.523 | 0.069 |

Positive impulse = expansion relative to previous rolling year. Revenue contribution = negative change in net revenue share; expenditure contribution = change in expenditure share. These are accounting contributions, not causal GDP effects. September 2026 compares Oct 2025–Sep 2026 with Oct 2024–Sep 2025, not calendar 2026 vs 2025.

Calculated directly from archived GitHub CSV contents with JavaScript. Max monthly net-revenue minus spending identity residual: 0.000e+0 BRL million; gross revenue minus sharing residual: 4.860e-9 BRL million; max contribution bridge residual: 1.288e-14 pp. Standalone Node script written to reproduce calculations; CLI execution not yet tested in this environment.

Reproduce from repository checkout (Node.js 18+):
```bash
node fiscal_impulse/scripts/headline.mjs /tmp/headline_reproduced.csv
diff fiscal_impulse/results/headline_monthly.csv /tmp/headline_reproduced.csv
```

Source blob SHAs: RTN 62047aecb76bce50c9749562ebb2c4edef09de38; BCB c01e812974a8e67a1bd5d6f1132fb7078cc41dc8. See project methodology and agenda for next steps.
