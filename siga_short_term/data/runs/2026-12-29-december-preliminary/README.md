# December 2026 — preliminary CGU-informed scenario (29 December 2026)

Not a certified Siga or a forecast revision. The frozen 2026 primary call in fiscal_impulse/annual/annual_comparison.csv remains -R$41.001bn. The historical split used there (revenue R$2,636.1bn, expenditure R$2,677.101bn) is conditional, not an independently forecast monthly rubric model. The original detailed December house forecast was not recovered. All figures here nominal R$bn, above-line unless indicated.

## Results

| Item | Exploratory December | December 2025 RTN where comparable |
|---|---:|---:|
| IRPJ + CSLL | 16.29 | 23.81 |
| IRPF + IRRF | 77.57 | 75.70 |
| PIS/Cofins | 48.44 | 45.61 |
| IPI | 8.04 | 8.22 |
| IOF | 9.26 | 8.80 |
| Import duty | 9.03 | 7.63 |
| Export duty | 3.15 | ~0 |
| Other RFB incl fuel CIDE | 6.26 | 4.94 |
| RGPS receipts | 93.63 | 92.05 |
| Dividends + JCP | 29.52 | 10.45 |
| Natural resources | 17.69 | 16.15 |
| Salary education + PSS | 8.48 | 7.91 |
| Other non-RFB incl concessions | 10.10 | 10.63 |
| Gross revenue | 337.44 | 312.02 |
| Revenue sharing | 70.09 | 61.90 |
| **Net revenue** | **267.35** | **250.13** |
| Pension benefits | 87.38 | 80.93 |
| Personnel | 49.50 | 46.35 |
| Unemployment and bonus | 5.10 | 4.74 |
| BPC | 11.51 | 10.52 |
| Fundeb complement | 5.62 | 4.86 |
| Court payments OCC | 0.91 | 1.07 |
| Ordinary subsidies | 3.84 | 4.07 |
| Other mandatory | 5.81 | residual |
| Bolsa Familia | 14.69 | 12.30 |
| Health flow | 17.30 | 16.71 |
| Other mandatory flow | 5.66 | residual |
| Discretionary | 33.40 | 35.18 |
| Fuel subsidies | 34.55 | not comparable |
| Other extraordinary | 0.64 | 0.64 |
| **Expenditure** | **275.90** | **228.02** |
| **Primary balance** | **-8.55** | **22.10** |
| **2026 primary balance (Jan-Nov -47.04 + scenario)** | **-55.59** | |

Compared to the annual sheet's implied December split (subtract Oct RTN cumulative and Nov release): net revenue 314.71 vs 267.35 (-47.36), spending 308.72 vs 275.90 (-32.83), balance +5.99 vs -8.55 (-14.54). The separately rounded official Jan-Nov primary implies +6.04. These are comparisons to the conditional split, NOT errors against separate original detailed monthly forecasts.

## Execution that is directly observed

CGU revenue snapshot last modified Dec 25; latest booking Dec 23. Dividend/JCP Dec 29.515, Jan-Nov 24.853, year through cutoff 54.368 vs annual classification proxy 32.2 (+22.17). Direct Union-only lines 54.005; historical all dividend/JCP 2025 CGU 50.087 vs RTN 49.797, Jan-Oct 2026 gap +0.09. Do not add announced Petrobras payouts again. Export duty 3.146 Dec, 22.559 YTD vs annual proxy 22.4 (+0.16). Current revenue category, excluding intra-budget revenue, net signed receipts. Neither CGU series is a guarantee against later reversals.

CGU expense snapshot last modified Dec 18: pension action 00SJ 65.41, BPC actions 00IN/00H5 6.16, Bolsa action 8442 14.69, unemployment/bonus selected actions 3.18, FPM/FPE actions 0044/0045 24.85. Raw GND 1+3+4 (includes sharing/intra-budget, not RTN primary expense) 203.86. Selected fuel actions 00YN/00YO/00YY total 12.198. User-supplied Santander report dated Dec 29: fuel paid 31.4 in December through 27 Dec, 52.1 YTD, budget 58.4. Use this newer number INSTEAD of older CGU fuel cash; 6.3 further payments possible within then-current budget, not guaranteed. Extraordinary credits Jan-Nov 31.1 + Dec fuel 31.4 = 62.5 already reported, above annual extraordinary proxy 55.2 by at least 7.3. Both dividend and extraordinary numbers in annual comparison were IFI proxies allocated within frozen headline. They cannot mechanically revise the official headline without confirming the original forecast's assumptions.

## Methods and uncertainty

For selected revenue lines: RTN Dec25 actual + difference between same calendar cutoff (23 Dec) CGU net signed bookings 2026 vs 2025. Dividends and JCP and export duty use observed current receipts; no further dividends assumed. Other RFB benchmark grows Dec25 ordinary residual by Jan-Oct growth excluding export duty; other non-RFB uses midpoint of Jan-Oct yoy and Aug-Oct median yoy seasonal estimates. Repartition and most ordinary spending use the same midpoint applied to 2025 Dec RTN; Bolsa uses max of seasonal benchmark and observed CGU action cash (not a certified RTN floor). Other mandatory residual uses Jan-Oct growth. Fuel uses midpoint of 31.4 and 37.7; other extraordinary uses 2025 Dec value. These are assumptions, not interpolations of daily expenses.

Sensitivity: fuel payments of 31.4 / 37.7 give December -5.40 / -11.70 (full-year -52.44 / -58.74), all else fixed. Discretionary benchmark ranges 25.46 (recent 3-month growth) to 41.34 (YTD growth). A pure RTN seasonal/YTD growth estimate for selected matched ordinary revenue/royalty lines instead of same-cutoff CGU adds 31.45 to primary balance, giving December +22.90 (FY -24.14) at unchanged spending; growth may overstate corporate recurring receipts after atypical payments. NOT a statistical confidence interval. A pseudo-backtest applying the same cut to Dec25 with Dec24 anchor underpredicted the matched tax/RGPS/resource/PSS/salary categories by ~26.9bn (ex dividends and export). Thus the CGU-anchored -8.55 is a low-confidence scenario, not evidence of a certain miss, and the annual call remains plausible. Don't average these models without a validated loss function. CGU December tax records have incomplete late-month coverage/bridge (2025 Dec CGU tax values often differ substantially from RTN despite Jan-Oct reconciliation); dates are accounting entries not assured cash settlement. No day-of-month extrapolation of expenditure or certification of RTN perimeter.

## Reproduce

Download the CGU raw files from official paths below under their original names and the RTN Oct workbook as rtn_oct.xlsx into the same directory as reproduce.py. Python with pandas, numpy, openpyxl. Run python reproduce.py. CGU current snapshot is vintage-specific: verify hashes, do not use later revisions silently. The frozen raw current 2026 vintages are also in data/daily_vintages/objects, documented in Dec28 manifest. The field selection is not a certified SIAFI/RTN bridge.

- https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/2026_Receitas.zip SHA256 be1a23916da23de58e5c565132531b94b51a0a20a72507e6c80d8fdaa462392e
- https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/2025_Receitas.zip SHA256 2b0d59f89d888a5d7532f6a5bb6304538ea979e4383a50bba0106281d7a2a509
- https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/2024_Receitas.zip SHA256 cf04949743f00d60be23b882f683e3308409b7e5338b6c0dd8ddfc340acdcd92
- https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/despesas-execucao/202612_Despesas.zip SHA256 c0553e97a14cc563809ee0b8ee4d593fec9bb00094db219e477dd8e5281d23e6
- https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx SHA256 611fed3087d140141549c71bdd201c588d9844af3e9b7cb3c87fa0a6123f77db
- November RTN evaluation in data/releases/2026-12-29; Dec 27 fuel from user-supplied Santander note, not independently verified against Siga (public report returned 404).

No official baseline change, no synthetic actuals.

## Machine-readable outputs (29 December)

- [december_rubrics.csv](december_rubrics.csv): 42 rows, individual taxes and spending categories, historical actual, cutoff observation when available, scenario, comparison/notes; totals and subtotals overlap components. Blank house forecasts are deliberately not imputed.
- [revenue_bridge.csv](revenue_bridge.csv): CGU–RTN source-level contrasts through Dec 23, yoy change, and seasonal alternative.
- [aggregate_forecast_bridge.csv](aggregate_forecast_bridge.csv): frozen annual split, implied December, revised scenario, primary contribution. Rounded Jan-Nov component sums differ from reported primary by R$0.053435bn; annual primary uses reported -47.04.
- [observed_execution.csv](observed_execution.csv): separate reported cash and raw CGU partial bookings, with cutoff and scope. [annual_rubric_check.csv](annual_rubric_check.csv): compares conditional annual analytical proxies; different-scope RFB atypicals are flagged, no numeric revision implied.
- [sensitivity.csv](sensitivity.csv) and [validation.csv](validation.csv): alternative assumptions, arithmetic check, and Dec25 pseudo-backtest (ordinary matched receipts -26.91bn error).
- Run `python publish_tables.py` after downloading the frozen inputs above; this imports and runs [reproduce.py](reproduce.py) and emits the tables. [November blast](../../releases/2026-12-29/blast.md).

The RFB report shows gross IRPJ/CSLL atypicals of R$22bn Jan-Nov at November prices, versus the annual model's IFI net atypical-tax proxy R$11bn; these are not a comparable difference and require classification reconciliation before revising structural inputs. No overwrite of the annual model.
