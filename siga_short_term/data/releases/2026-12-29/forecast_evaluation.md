# November 2026 RTN release — 29 December (provisional detail)

**Headline in line with our latest call.** Actual -R$9.06bn; Laura confirmed the prior house estimate was -R$9.5bn, implying a +R$0.44bn surprise. The original forecast file/date has not yet been recovered; do not confuse this value with the Ipea forecast (also -R$9.5bn, 15 December) or the early frozen 24 November seasonal benchmark. BBG median -R$9.2bn as reported by Santander (user-supplied commentary).

| Forecast vintage | Forecast (R$bn) | Actual - forecast (R$bn) |
|---|---:|---:|
| Latest house forecast, confirmed by Laura | -9.50 | +0.44 |
| BBG median (secondary) | -9.20 | +0.14 |
| Ipea 15 December (external) | -9.50 | +0.44 |
| 24 November run, early seasonal benchmark only | -15.750 | +6.690 |

The 24 November run used the SIGA universe updated 19 November and was explicitly not an intramonth granular nowcast. The 28 December acquisition manifest has CGU snapshots, not a SIGA or forecast refresh. Do not diagnose a house model miss by scoring the early scenario as the latest call. Preserve the frozen forecasts. Obtain the original latest forecast and its source/coverage metadata before attributing its error across rubrics.

## Main numbers and interpretation

- Net revenue R$193.3bn (+10.5% real yoy); expenditure R$202.4bn (+3.2%). Rounded figures reconcile to -R$9.1bn.
- Jan-Nov deficit R$47.04bn vs R$83.8bn in 2025, improvement approximately R$36.8bn. Revenue +6.7%, spending +4.7% real yoy. 12-month deficit -0.18% GDP; constant-price figure R$23.8bn (Santander chart). Do not treat the constant-price figure as a nominal flow.
- Oil-related receipts helped; resource revenue +R$9.2bn real yoy and crude oil export tax R$3.6bn, before sharing. Cofins -15.6%, IOF -6.3%, labor withholding -6.8%; corporate-tax payments included atypical items. Do not sum these as a net revenue contribution.
- Pension benefits +R$2.2bn, extraordinary credits +R$2.2bn and wage bonus/unemployment insurance +R$1.3bn yoy; discretionary spending -1.7%. Improvement is revenue-led, not evidence of an aggregate expenditure contraction. Oil revenue and atypical payments warrant separate structural classification.
- Jan-Nov target exclusions R$60.9bn, adjusted balance reported +R$13.8bn (rounded), not final below-the-line LDO assessment. December fuel execution is key: Santander reports R$52.1bn paid by 27 December vs R$58.4bn allocated; not independently verified here.

## Annual bridge (conditional, not a forecast revision)
The 29 Dec annual comparison retains 2026 central primary -R$41.001bn and GDP R$13,667.1bn. Given Jan-Nov -R$47.04bn, December must post +R$6.039bn to deliver that forecast. -0.30% GDP before exclusions. At R$77bn annual exclusions, adjusted primary would be +R$36.0bn (conditional on actual exclusions and RTN/BCB bridge). RARDP after contingency projects -R$77bn, implying December -R$29.96bn. Do not change the annual baseline merely because November was in line; December cash execution and revenue settlement are key.

## Source / coverage
- [Folha, 29 Dec](https://www1.folha.uol.com.br/mercado/2026/12/contas-publicas-tem-deficit-de-47-bilhoes-no-ano-ate-novembro-melhor-resultado-de-lula-3.shtml)
- [UOL, 29 Dec](https://economia.uol.com.br/noticias/redacao/2026/12/29/contas-do-governo-tem-deficit-de-r-91-bilhoes-em-novembro.ghtm)
- [Official RTN index](https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn): November bulletin absent at collection; the official October publication remains latest at that moment.
- [Ipea preview, 15 Dec](https://www.ipea.gov.br/cartadeconjuntura/index.php/2026/12/estimativa-preliminar-do-resultado-primario-do-governo-central-em-novembro-de-2026/)
- Santander release commentary supplied by Laura, 29 Dec, for rounded components, consensus and 12m. No independent official workbook check yet.
- [Annual comparison](../../../../fiscal_impulse/annual/annual_comparison.csv), [old frozen run](../../runs/2026-11-24/forecast.csv).

The primary release snapshot is updated here; the historical RTN workbook, granular 39-rubric series and BCB interest/nominal/debt remain unchanged pending the official underlying files and November BCB release. No synthetic actuals or recalibration to the result.

## Additional 29 December archive

- [Market blast](blast.md); [November RTN line-by-line available highlights](november_rtn_highlights.csv), identified as secondary unless specifically confirmed by RFB. Remaining official RTN granular workbook reconciliation is outstanding.
- [RFB official November report Tables I/I-A/II/II-A, 36 rows](rfb_november_rubrics.csv) and [published nonrecurring adjustment table](rfb_adjusted_receipts.csv), distinct from RTN net receipts. RFB Nov real growth 7.97%; excluding R$8bn atypical IRPJ/CSLL (oil-sector companies) and R$3.605bn oil export duty, 2.81%. RFB reports Jan-Nov gross atypical IRPJ/CSLL R$22bn at November prices; do not substitute for IFI net tax items in fiscal impulse without reconciliation. RFB Cofins -1.21% real vs secondary RTN -15.6%; these measures have different collection/perimeter definitions and should not be silently combined.
- RFB input: https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf (SHA256 e1e5e0b1b897902adb7f4a6d1c70882f0c7b7c6367a5c18acf4ae568b284e6f4; `pdftotext -layout rfb_nov.pdf rfb_nov.txt; python extract_rfb.py`).
- Fuel tax exemption: https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/novembro/governo-federal-prorroga-ate-9-de-dezembro-a-desoneracao-da-gasolina-e-do-etanol/ (PIS/Cofins/CIDE on gasoline and PIS/Cofins on ethanol); extended through Dec 31. Crude oil 12% duty extended by 60 days starting Jan 1, 2027: https://www.in.gov.br/en/web/dou/-/resolucao-gecex-n-1.012-de-23-de-dezembro-de-2026-752630450 .
- [December preliminary reconstruction](../../runs/2026-12-29-december-preliminary/README.md): scenario -8.55bn December, -55.59bn calendar year, against frozen -41.001bn. Low confidence; preserve annual call.
