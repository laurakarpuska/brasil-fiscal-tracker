# Brazil’s Fiscal Outlook: A Near-Neutral Impulse and a Wide Fiscal Gap

**29 December 2026 — reconciled research draft (revision 2)**

[PDF](Brazil_Fiscal_Outlook_2026-12-29.pdf) · [Self-contained HTML](Brazil_Fiscal_Outlook_2026-12-29.html) · [Research text (Markdown)](Brazil_Fiscal_Outlook.md)

## What changed

Replaces the first 29 December draft with the empirically reconciled tracker and the complete annual scenario comparison. The prior draft remains in Git history at commit `98112156cff651ff2dd9f5456f7dd396df6f9703`. Tables 1 and 2 are linked directly to the **Annual Comparison** sheet, including 2024 and 2025 reported balances, the 2026/27 own and Treasury forecasts, and every adjustment line. Positive impulse means easing. The monthly chart is recomputed from the reconciled October vintage, not the old preliminary estimate.

| Impulse (pp GDP) | 2025 A | 12m to Oct 2026 A | 2026 E own | 2027 E own | 2026 E Treasury | 2027 E Treasury |
|---|---:|---:|---:|---:|---:|---:|
| Headline | +0.07 | −0.04 | −0.16 | +0.20 | +0.11 | −0.62 |
| Structural | −0.64 | −0.30 | −0.37 | +0.24 | −0.11 | −0.22 |
| Demand | −0.22 | −0.14 | −0.07 | +0.02 | +0.37 | −0.83 |

The Treasury impulse is a **conditional application of our framework** to its December reference scenario, not a published Treasury fiscal-impulse series. The 2026 annual columns are projections and the October column is a realized rolling window with estimated adjustment inputs. The 2027 own headline is unchanged; its net revenue/spending split is conditional, and Treasury’s 2027 extraordinary credit cash carryover is unallocated pending confirmation. Dividend cash and extraordinary classification, oil tax extension, precatórios calendar, and BNDES assumptions are documented in [annual/README.md](../../annual/README.md). No new multipliers or credit sensitivities. BNDES coefficient 0.46 and baseline unchanged.

The debt stabilization, fiscal rules, expenditure and funding/LFT sections retain the earlier calculations and published source anchors. The 2027 required central-government primary surplus is 4.1% of GDP (2.6% is 2028), per RPF Figure 29. The budget/forecast funding difference is R$113bn; the R$91bn difference is relative to the original PAF starting point. The financing exercise is an all-else-equal cash need, not a prediction of extra bond issuance.

## Reproduce

From this directory in the private repository:

```sh
python -m pip install -r requirements.txt
python build_note.py
```

This produces the PDF, HTML, Markdown, four vector figures and `results.json`. For HTML/Markdown only: `python build_note.py --html-only`. The default PDF uses ReportLab. The optional Chromium exporter requires Playwright and a compatible Chromium browser.

The note is pinned to [tracker commit fd6407c](https://github.com/laurakarpuska/brasil-fiscal-tracker/blob/fd6407c91fd151b4c00d24748699e3e93bde704f/fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx). Workbook SHA-256: `49f0f2bb9244165c181755008d46570275ec63d51c1fed3b20aae4cf45651083`. The builder verifies the hash and retrieves the pinned Git version if the operational workbook has changed. Alternatively set `FISCAL_WORKBOOK` to the exact downloaded vintage.

- `note_data.py`: source prose, direct cached workbook extraction, scenario anchors, calculations and tables.
- `build_note.py` and `render_pdf.py`: editable HTML/Markdown/vector figures and PDF.
- `results.json`: unrounded annual/rolling series, table and chart values, debt, budget, spending and funding calculations.
- `figures/`: generated SVG figures.
- [Annual replication](../../annual/annual_comparison.py) independently calculates the bridge and exports the CSV; the workbook carries the formulas and source audit.

Validation: all rolling and annual impulse identities checked; both Table 1 and Table 2 match the pinned workbook's calculations, including historical 2025; funding, target and discretionary arithmetic retained. The nine-page PDF was rendered and checked for layout and readability. Debt and financing anchors are from the earlier published exercises and sources; not reforecast for this revision. The remaining assumptions are forecasts or conditional allocations, not verified December outturns.
