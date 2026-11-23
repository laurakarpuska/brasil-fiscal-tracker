# Treasury cash financing needs — 2026–27
Cutoff: 2026-11-23. BRL billions; positive deficits in financing table.

## Scope
Cash payments, not BCB accrual interest. Preserve consolidated forecasts: primary deficit 0.4/0.6% GDP, nominal deficit 9.7/10.0%, implied accrual interest 9.3/9.4%. Central-government primary assumed equal provisionally; reconcile separately. Do not add BCB accrual interest to STN cash service.

## Sources
- PAF 2026, pp 7–8 and 18–19: https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/53716_1714806/PAF_2026.pdf
- STN cash execution by expenditure nature: https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=execucao-orcamentaria-e-financeira-da-divida-publica-federal-por-nd
- Metadata: https://www.tesourotransparente.gov.br/ckan/dataset/a95da98c-a4ab-46d5-aadb-3bb270377b85/resource/e493a494-ee39-4269-ab7e-a7cc859cf9cc/download/Metadados---Execucao-Orcamentaria-e-financeira-da-Divida-Publica-Federal-por-ND.pdf
- September RMD (released Oct 29): https://www.tesourotransparente.gov.br/publicacoes/relatorio-mensal-da-divida-rmd/2026/9
- RMD stock 9383bn, 19.95% matures within 12 months (not calendar 2027): https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/novembro/divida-publica-federal-totaliza-r-9-383-trilhoes-em-setembro

## Provisional scenario, not validated forecast
2026 PAF initial-stock principal 1190.5, market cash interest 381.2, BCB interest 150.4. Published service 1722.1. IFI GDP proxy 13667.1. Add assumed cash primary deficit 54.6684 to service for simplified GFN 13.00% GDP. PAF net financing 1677.9 is a different object; do not add deficit to it.
2027 illustrative scenario only: scale initial-stock market principal and market interest by the ratio of September 2026 DPF maturing within 12 months (9383*0.1995) to PAF 2026 market maturities (1571.8). This ratio compares different windows and valuation conventions: it is explicitly a scenario proxy, NOT a calendar-year forecast. Hold BCB cash interest constant in BRL (150.4). GDP proxy 14533.4. Do not use for publication without validation.

## Required production estimation
Download cash execution CSV via CKAN resource metadata; preserve raw vintage and hash; inspect monetary units, payment codes, revisions and coverage. Aggregate monthly market principal plus refinancing (verify mutually exclusive categories), market interest/charges and BCB interest; exclude noncash BCB principal rollover and separately identify monetary policy operations. Reconcile annual service to RMD redemptions; investigate residuals rather than force equality. Use actual cash execution plus projected missing months in 2026. For 2027 obtain security-level stock and contractual payment calendar, project indexation, coupons, redemption and Q4 issuance; separate principal and interest in same accounting convention. Backtest against annual cash payments before publication. Bridge to accrual via perimeter, timing, indexation, swaps and other adjustments. A residual is not evidence of any individual component. Missing data remain missing; zero never imputed. No raw data downloaded or backtest performed in this initial module.
