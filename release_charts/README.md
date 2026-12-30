# Fiscal release chart pack

Quick publication graphics; **RTN above-the-line and BCB below-the-line remain separate**. English labels, PNG/SVG and the exact plotted CSVs in `latest/`.

- RTN release summary (front page): real primary balance in rolling 12m and comparable YTD, five-year comparison of real YTD revenue/expenditure growth, and long-run revenue/expenditure ratios to GDP.
- RTN revenue/spending: monthly and YTD real YoY, rolling twelve-month real YoY, mandatory/discretionary and additive contributions to total real spending growth. Monthly flows are deflated individually with IPCA (SGS 433) before aggregating.
- RTN fiscal position: net revenue, primary expenditure and primary balance as a percent of rolling nominal GDP (official SGS 4382 only).
- BCB: consolidated/central/regional primary, nominal balance and interest, gross/net debt and the most recent month by sector. The raw BCB input must pass the existing public-sector validation gate.
- Only rows explicitly marked Actual in the RTN workbook enter charts. Mandatory = pension + personnel + other mandatory + mandatory flow-controlled. These are NOT in/out-of-fiscal-rule classifications. Reconciling the latter requires the official fiscal-rule execution perimeter, including exclusions; no proxy is supplied.
- Separate cutoffs in `coverage.json`; the latest BCB/RTN month may differ. All plotted data are exported for editing and for use in the house chart template.

```bash
pip install -r public_sector/requirements.txt pandas matplotlib
python release_charts/build.py
# For rapid release preview before the scheduled BCB tracker update:
python release_charts/build.py --live-bcb --out /tmp/fiscal-release-preview
```

IPCA raw official observations are archived in latest/ipca_raw.json; if live IPCA is unavailable, the generator can use that archive only if the RTN cutoff is covered.

Default reads the archived, validated BCB snapshot identified by state.json; preview reads the live official SGS API and validates all required series but does not overwrite the tracker. The standalone chart workflow runs after the underlying monitors, uses their shared concurrency group, and commits only if plotted data or release coverage change. A chart failure does not prevent the source trackers' independently validated commits.
