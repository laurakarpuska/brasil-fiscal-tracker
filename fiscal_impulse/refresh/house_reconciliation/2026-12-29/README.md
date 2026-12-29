# Brazil’s Fiscal Outlook: A Near-Neutral Impulse and a Wide Fiscal Gap

**29 December 2026 | Research forecast before exclusions from the primary balance target**

Open [the note](publish/Brazil_Fiscal_Outlook.html), [the operating tracker](publish/Brasil_Impulso_Fiscal_12m.xlsx), [the editable exhibits](publish/Brazil_Fiscal_Outlook_Charts.xlsx) or [the audit](publish/Fiscal_Audit.md). These are the products of the calibrated release. The previous conditional review and the initial annual comparison remain available in the parent directories.

## Working with the model

Start in **Annual Comparison** for the house and Treasury results. To review the adjustments, use **Calibration**, **Allocation**, **Bottom up**, **By category** and **Annual categories**. The projected cash flows feed **Monthly projection**, **Scenario rollup** and **Forecast 12m**. **Audit** flags changes in the primary target and reconciliation differences. **Monthly** retains the original history with the source revisions. A latest complete historical window of October is consistent with November above-line RTN data. The two series have different publication calendars. Use **Coverage** and **Sources** for their definitions.

The second workbook provides editable native Excel charts and five tables. The two workbooks are self-contained snapshots. Regenerate them together after changing the source model.

| Data file in publish | Unit and interpretation |
|---|---|
| monthly_plan.csv | R$bn, 81 entries per month for 2026–27. Only leaves add. Transfer leaves are deductions. Memos overlap other rows. |
| weights.csv | Tax base and elasticity or ordinary benefit cash profile. Only forecast months carry weights. |
| annual_by_rubric.csv | Model baseline, signed change, final result and actual versus forecast cash by line. |
| monthly_scenarios.csv and annual.csv | R$bn, except output gap in percent, Brent in USD/bbl and impulses in pp. The GDP denominator is nominal. |
| rolling.csv | Trailing 12 months. Balances are percentages of GDP. Positive impulses mean easing. |
| changes.csv | Changes in balances and their opposite signs as contributions to easing. |
| anchor_bridge.csv and calibration_effects.csv | Nominal reconciliation and changes in the impact of the approved calibration between years. |
| Table_1_structural.csv and Table_2_demand.csv | The numerical decomposition with checks. The first year has no prior-year contribution in the annual comparison. |
| tables.json | Common exhibit and narrative inputs to the note and its Excel exhibits. |
| Source_Manifest.json and Fiscal_Audit.json | Input provenance, original test history, individual negative tests and output digests. |

## Offline reproduction

Run from the directory containing this README in a full checkout or extracted ZIP. The reference runtime used Python 3.12, Node 24, openpyxl 3.1.5 for readback, lxml and the existing @oai/artifact-tool spreadsheet runtime. The builder reads CODEX_PRIMARY_RUNTIME_NODE and CODEX_PRIMARY_RUNTIME_NODE_MODULES, or resolves node from PATH and @oai/artifact-tool in a local node_modules folder. No access to public data servers is needed for this vintage.

```sh
python rebuild.py rebuilt-2026-12-29
```

Choose a new directory. This runs two complete builds, validates the delivered XLSX files and the HTML, checks forecast sensitivity, tests altered copies and compares every output byte before releasing either build. For a faster read-only verification of the delivered products, run the command below.

```sh
python verify.py publish
```

The standalone package includes frozen inputs, the original historical workbook, the annual regressions and the full precision integrated cash file. The audit evidence directory retains the earlier tests, including the unresolved requirement to identify every dividend payer for an actual close. The production controls use the approved **forecast** benchmark and leave missing observations unreported.

## Refresh and source replay

The review branch and main differ. The integrated release is pinned to main at 5d016ef5eeff8e252b14bbaaa8e5f05311aa22a7. The review inputs are pinned to a342e934f54e756bfa2627f6edaac7231d1a53e6. The full RTN replay is optional after downloading the standalone package. In a Git checkout with both commits, use the following commands from this folder to replay the upstream release in a new temporary directory. This leaves the repository and its previous vintages unchanged.

```sh
repo=$(git rev-parse --show-toplevel)
work=$(mktemp -d)
git -C "$repo" archive 5d016ef5eeff8e252b14bbaaa8e5f05311aa22a7 siga_short_term/annual_revenue | tar -x -C "$work"
git -C "$repo" archive a342e934f54e756bfa2627f6edaac7231d1a53e6 fiscal_impulse/refresh/source_snapshots/2026-12-29-rtn-nov/rtn.xlsx | tar -x -C "$work"
python prepare.py "$work" "$work/replay"
cmp inputs/precise.csv "$work/replay/precise.csv"
```

For a new integrated release, run the following command, using its release directory and a fresh destination.

```sh
python vintage.py /path/to/integrated/releases/NEW_VINTAGE /path/to/new-comparison
```

The routine preserves actuals, recalculates weights for open months and isolates changes from revisions versus future projections. A closed year is reported as realized. Any remaining difference against the approved anchors in an open forecast year is shown explicitly. A separate review is required to change the economic assumptions or fuel carryover. Publication of the dated note cannot silently absorb new data. No job or write to main is scheduled by these scripts.
