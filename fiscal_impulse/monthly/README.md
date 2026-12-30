# Brazil Fiscal Impulse — monthly tracker

A single operational workbook for monitoring Brazil's central-government fiscal position, updated alongside monthly fiscal releases. The historical and experimental models in the parent directory remain available, but this is the reference for the monthly workflow.

[**Open/download the workbook**](Brasil_Impulso_Fiscal_12m.xlsx) · [Update script](update_fiscal.py) · [Methodology in the workbook](Brasil_Impulso_Fiscal_12m.xlsx) · [Validation](validate.py)

[Research note, 29 December 2026](../notes/2026-12-29/README.md) — frozen analysis of this initial monthly vintage.

[Current calibrated forecast and release procedure](../../fiscal_refresh/README.md) · [Coverage](../../fiscal_refresh/state.json) · [Signed research package](../refresh/house_reconciliation/2026-12-29/publish/)

The scheduled RTN entry point is `python fiscal_refresh/run.py` at the repository root. The standalone source loader updates only the historical data. Use the shared entry point to apply the approved calibration, recalculate the two workbooks and validate the release.

## Initial complete window — October 2026

Initial vintage: 29 December 2026. Units: percentage points of GDP; positive = expansion.

| Indicator | 12-month impulse |
|---|---:|
| Observed fiscal impulse | −0.04 |
| Structural fiscal impulse | −0.72 |
| Demand fiscal impulse | −0.05 |

A substantial underlying fiscal tightening can coexist with a near-neutral cash-based demand impulse. The latter is a proxy, **not** an estimated causal effect on GDP.

![Dashboard, October 2026 vintage](dashboard_2026-10.png)

The picture and table are a dated snapshot, not a live dashboard. Open the workbook for updated numbers.

## Monthly routine

Use the [unified RTN refresh](../../fiscal_refresh/README.md) from the repository root. The scheduled routine pulls both trackers from the same official RTN, recalculates and validates their Excel formulas, preserves manual classifications, and publishes both workbooks together only after the checks pass.

To review inputs manually, enter verified exceptional items in **Monthly** (yellow inputs). Unknown values remain blank; enter zero only when verified. The latest complete window may lag the RTN because BCB and ancillary data are published separately. See the shared release state for coverage and unresolved classifications.

For a stand-alone local check: `python validate.py --file /path/to/recalculated.xlsx`. The stand-alone updater remains available, but use the integrated refresh for production publication.

## Workbook structure

| Sheet | Purpose |
|---|---|
| Dashboard | Current balances, impulses, decomposition and coverage |
| Monthly | Raw inputs, one-off ledger, cash dates and manual adjustments |
| Rolling 12m | Nominal rolling totals |
| % of GDP | Observed, structural and demand-equivalent balances |
| Fiscal Impulse | Changes relative to 12 months earlier, in GDP percentage points |
| Methodology | Definitions, source links, anchors, assumptions and reconciliation |
| Annual Comparison | Reviewed annual scenario decomposition (not mechanically refitted) |

## Two measures, one monthly dataset

Both measures start from BCB's observed central-government primary balance and adjust for the activity and oil cycles.

- **Structural impulse:** also removes temporary revenue/expenditure and adjusts payment timing. It measures movement in the underlying fiscal position, not the cash impact on demand.
- **Demand impulse:** retains temporary taxes and actual spending in their cash month, removes identified non-demand/deemed financial flows, and includes BNDES disbursements with a fixed transmission coefficient of 0.46. No alternative coefficient is used. The demand-equivalent balance uses a December 2022 credit reference; the impulse depends on changes in credit as a share of GDP, not that arbitrary level.

The impulse is minus the year-over-year change in each measure's rolling 12-month balance/GDP. The signs of the component adjustments are documented in the workbook.

### Non-recurring items

- 2022–24: quarterly SPE anchors reconciled with annual totals, with estimated within-quarter timing where necessary.
- 2025: IFI/SPE annual anchors; monthly allocation remains partially estimated.
- 2026: reconstructed IFI benchmark for exceptional revenue, R$7.5bn in Jan–May and R$27.5bn in Jan–Nov. Actual fiscal flows are used when available; installment collections, fuel tax relief and dividend deviations have explicitly estimated monthly profiles. Additional RFB observations outside the IFI benchmark are shown separately, not double-counted.
- Precatórios: the R$13.6bn cancellation is assumed to be reflected below the line; the exact fiscal-statistics bridge has not been established. Historical non-demand classification remains incomplete.
- Full monthly primary balance history starts January 1997. Full adjusted monthly inputs begin January 2022; earlier annual structural proxies are kept separate. The latest complete rolling window may lag the headline data.

### Monthly review fields

| Column(s) | Review |
|---|---|
| J:M | Total temporary-revenue override, output gap, other net one-offs, calendar |
| AB:AH | Classified exceptional receipts and rounding |
| AM | Manual identified non-demand adjustment |
| AJ:AK, AP | Treasury campaign financing, state support and actual dividends (official refresh) |

Blank and zero have different meanings. A missing required input leaves the relevant measure unavailable. All manual classifications are preserved by the updater.

## Sources

- [BCB SGS — primary balance (4639)](https://api.bcb.gov.br/dados/serie/bcdata.sgs.4639/dados?formato=json), [nominal GDP (4382)](https://api.bcb.gov.br/dados/serie/bcdata.sgs.4382/dados?formato=json), [BNDES (7415)](https://api.bcb.gov.br/dados/serie/bcdata.sgs.7415/dados?formato=json)
- [Treasury RTN historical series](https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b)
- [SPE structural fiscal result dataset](https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural/tabelas-de-dados/series_historicas_rfe_2025_2024.xlsx/view)
- [IFI December 2026 report](https://www12.senado.leg.br/ifi/pdf/raf119_dez2026.pdf)
- [ANP royalties](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/pg/royalties-uniao/) and [EIA Brent via FRED](https://fred.stlouisfed.org/series/MCOILBRENTEU)

The source links and historical release references are also retained in **Methodology**. The workbook contains the historical inputs and formulas required for the monthly monitor; it is not a raw-data archive or a complete from-scratch historical downloader.
