# Brazil’s Fiscal Outlook: A Near-Neutral Impulse and a Wide Fiscal Gap

**29 December 2026 — private research working draft**

[Read the note (Markdown)](Brazil_Fiscal_Outlook.md) · [PDF](Brazil_Fiscal_Outlook_2026-12-29.pdf) · [Self-contained HTML](Brazil_Fiscal_Outlook_2026-12-29.html)

## What changed

This is the successor to the 28 December seven-page draft. The new rolling monitor replaces the former provisional 2026 calculation and the two credit sensitivities. The rest of the fiscal outlook retains its December Treasury report, 2027 budget and Annual Financing Plan analysis. Previously cited figures in those sections were carried forward, not newly sourced or reforecast.

| Impulse (pp of GDP) | 2023 | 2024 | 2025 | 12m to Oct 2026 |
|---|---:|---:|---:|---:|
| Observed | +2.96 | −2.03 | +0.07 | −0.04 |
| Partial structural | +1.66 | −0.79 | −0.75 | −0.72 |
| Demand, including BNDES | +2.75 | −1.84 | −0.10 | −0.05 |

Calendar years 2023–25; the latest column compares the 12 months through October 2026 with the preceding 12 months. Credit and royalties include estimates. The November revenue reconstruction is not a November rolling result. No 2026 full-year or 2027 complete structural/demand forecast is inferred from incomplete inputs. The 2027 headline forecast and conditional activity/oil calculation are preserved.

## Reproduce

Use a checkout of the private repository. From this directory:

```bash
python -m pip install -r requirements.txt
python build_note.py
```

This produces the PDF, HTML, Markdown, four vector figures and `results.json`. For HTML and Markdown without PDF, use `python build_note.py --html-only`. The ReportLab PDF is the default; optional Chromium printing requires Playwright and an installed Chromium browser.

The dated note is locked to the exact [tracker vintage](https://github.com/laurakarpuska/brasil-fiscal-tracker/blob/2127d6fb4ceff4202056986108279edbe4f5ae50/fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx). The builder verifies its SHA-256 and reads cached Excel results, including the impulse decomposition and IFI reconciliation. If the operational tracker has since changed, the builder retrieves the original workbook with `git show` at the pinned commit. Keep the Git history available (or set `FISCAL_WORKBOOK` to an exact downloaded copy of that vintage).

- `note_data.py`: source text, direct workbook extraction, source URLs and calculations. Treasury, IFI, budget and PAF inputs inherited from the previous note are identified by source in the text and kept as explicit numerical anchors, not re-downloaded.
- `build_note.py`: renders the same source to Markdown, self-contained HTML, vector figures and PDF.
- `render_pdf.py`: portable vector PDF exporter.
- `results.json`: unrounded tracker results, published/scenario anchors, arithmetic and table contents.
- `figures/`: reproducible SVG figures; no separate manual chart inputs.

No separate duplicate workbook is stored here. The [monthly tracker](../../monthly/README.md) contains the inputs, formulas, methodology and monthly official-data updater. Its original history remains pinned so the note can still be replicated after subsequent releases.

## Validation and limitations

The build checks both impulse identities, IFI revenue totals (R$7.5bn and R$27.5bn), 2027 scenario arithmetic, and the previously reported debt and expenditure exercises. The PDF has seven pages. The demand indicator is a cash-based proxy, not an identified effect on GDP. Historical financial classification and parts of the within-year one-off allocations remain estimated; the precise below-the-line bridge for canceled precatórios is not established. The previous note's archived reports are linked, not copied; replication of the numbers is from the saved workbook and transcribed source anchors rather than a new source download.
