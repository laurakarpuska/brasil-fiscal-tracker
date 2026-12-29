# Fiscal publication gate — 2026-12-29

**BLOCKED**: 2 critical failures; 4 pending releases.

| Test | Status | Severity | Expected | Observed | Difference | Source / reference | Action |
|---|---|---|---|---|---|---|---|
| beta central parameter | PASS | critical | 0.46 | 0.46 | 0.0 | Methodology!C7 / 2026-12-29 |  |
| credit_reference central parameter | PASS | critical | 0.009675012691627302 | 0.009675012691627302 | 0.0 | Methodology!C17 / 2026-12-29 |  |
| revenue_elasticity central parameter | PASS | critical | 1 | 1 | 0 | Methodology!C9 / 2026-12-29 |  |
| oil_elasticity central parameter | PASS | critical | 1 | 1 | 0 | Methodology!C10 / 2026-12-29 |  |
| Workbook baseline SHA | PASS | critical | 49f0f2bb9244165c181755008d46570275ec63d51c1fed3b20aae4cf45651083 | 49f0f2bb9244165c181755008d46570275ec63d51c1fed3b20aae4cf45651083 |  | monthly/Brasil_Impulso_Fiscal_12m.xlsx / 2026-12-29 |  |
| Monthly unique and continuous | PASS | critical | 408 | 408 | 0 | Monthly / 2026-12-29 |  |
| bcb_primary history reconciliation | PASS | critical | 0 | 0 | 0 | https://api.bcb.gov.br/dados/serie/bcdata.sgs.4639/dados?formato=json / 2026-10 | 358 comparable observations; see revisions.csv |
| bcb_primary coverage | PENDING_RELEASE | pending | 2026-11 | 2026-10 |  | https://api.bcb.gov.br/dados/serie/bcdata.sgs.4639/dados?formato=json / 2026-11 | BCB release scheduled 30 Dec 2026 |
| bcb_gdp history reconciliation | PASS | critical | 0 | 0 | 0 | https://api.bcb.gov.br/dados/serie/bcdata.sgs.4382/dados?formato=json / 2026-11 | 359 comparable observations; see revisions.csv |
| bcb_gdp coverage | PASS | critical | 2026-11 | 2026-11 |  | https://api.bcb.gov.br/dados/serie/bcdata.sgs.4382/dados?formato=json / 2026-11 | No forecast promoted to actual |
| bcb_credit history reconciliation | PASS | critical | 0 | 0 | 0 | https://api.bcb.gov.br/dados/serie/bcdata.sgs.7415/dados?formato=json / 2026-06 | 318 comparable observations; see revisions.csv |
| bcb_credit coverage | FAIL | warning | 2026-11 | 2026-06 |  | https://api.bcb.gov.br/dados/serie/bcdata.sgs.7415/dados?formato=json / 2026-11 | No forecast promoted to actual |
| RTN AQ history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AR history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AS history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AT history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AU history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AV history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN E history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AW history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AX history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AY history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-09 | 357 comparable observations; see revisions.csv |
| RTN AZ history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-09 | 357 comparable observations; see revisions.csv |
| RTN BA history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-09 | 357 comparable observations; see revisions.csv |
| RTN BB history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AP history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 58 comparable observations; see revisions.csv |
| RTN BC history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN BD history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN BE history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN BF history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN BG history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN BH history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN BI history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN BJ history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN BK history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| RTN AJ history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 58 comparable observations; see revisions.csv |
| RTN AK history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 58 comparable observations; see revisions.csv |
| RTN CS history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 comparable observations; see revisions.csv |
| Legacy extraordinary YTD vs exact cash | PASS | warning | 0 | 18.450356519999787 | 18.450356519999787 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-11 | Legacy YTD differs from exact revised RTN cash; structural formula uses BK, the exact monthly amount. |
| RTN above-line coverage | FAIL | critical | 2026-11 | 2026-10 |  | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-11 | November headline released but downloadable detailed file still October |
| RTN below-line coverage | PENDING_RELEASE | pending | 2026-11 | 2026-09 |  | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-11 | November BCB not released; October RTN bridge also missing |
| RTN net revenue | PASS | critical | 0 | 4.8603396862745285e-09 | 4.8603396862745285e-09 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 observations, BRL mn |
| RTN expenditure | PASS | critical | 0 | 0.0 | 0.0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 observations, BRL mn |
| RTN above-line | PASS | critical | 0 | 0.0 | 0.0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 observations, BRL mn |
| RTN below-line | PASS | critical | 0 | 3.637978807091713e-12 | 3.637978807091713e-12 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-09 | 357 observations, BRL mn |
| RTN gross revenue | PASS | critical | 0 | 0.0 | 0.0 | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-10 | 358 observations, BRL mn |
| RTN programmed split before 2008 | PASS | warning | Pre-2008 split not comparable | Use programmed total CS |  | RTN / 2007-12 | Mandatory-control/discretionary detail not available for early periods; expense total reconciles using RTN programmed total. |
| EIA Brent history reconciliation | PASS | critical | 0 | 0 | 0 | https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=RBRTE&f=M / 2026-11 | 155 comparable observations; see revisions.csv |
| EIA Brent coverage | PASS | critical | 2026-11 | 2026-11 |  | https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=RBRTE&f=M / 2026-11 |  |
| BNDES detailed data coverage | PENDING_RELEASE | pending | 2026-11 | 2026-09 |  | https://dadosabertos.bndes.gov.br/dataset/102e89ec-836a-4ae0-acc7-74ac2a804c1c/resource/179950b8-b504-4cc7-b0db-9c9eed99e9ba/download/desembolsos-mensais.csv / 2026-11 | Official detailed and size aggregate through September; October and November remain estimates |
| BNDES September YTD benchmark | PASS | warning | 135900 | 135903.65116529 | 3.6511652900080662 | https://dadosabertos.bndes.gov.br/dataset/102e89ec-836a-4ae0-acc7-74ac2a804c1c/resource/179950b8-b504-4cc7-b0db-9c9eed99e9ba/download/desembolsos-mensais.csv / 2026-09 | Exact sum versus published rounded 135.9bn |
| Follow-up snapshot SHA anp_royalties_2026.xlsx | PASS | critical | d23d1f45d4d2fd20f321eb55633c571fb7237fb452b66840bfc2640314c27e67 | d23d1f45d4d2fd20f321eb55633c571fb7237fb452b66840bfc2640314c27e67 |  | https://www.gov.br/anp/pt-br/assuntos/royalties-e-outras-participacoes/arq-royalties/tabelas-contendo-o-valor-mensal-dos-royalties-dos-beneficiarios/2026/royalties-tabelas-jan-dez-2026_03.xlsx/@@download/file / 2026-12-29 |  |
| Follow-up snapshot SHA rtn.xlsx | PASS | critical | 611fed3087d140141549c71bdd201c588d9844af3e9b7cb3c87fa0a6123f77db | 611fed3087d140141549c71bdd201c588d9844af3e9b7cb3c87fa0a6123f77db |  | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx / 2026-12-29 |  |
| Follow-up snapshot SHA ipea_nov.pdf | PASS | critical | 970ca04ad6afad4a2b866b9b30bddb321ccc5a5ce0155fb563d9580acaf3cf58 | 970ca04ad6afad4a2b866b9b30bddb321ccc5a5ce0155fb563d9580acaf3cf58 |  | https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/12/261215_Nota-12-Siafi.pdf / 2026-12-29 |  |
| Follow-up snapshot SHA spe2024.xlsx | PASS | critical | f402451f527dd49de0296a46202d933f7a37be308f3d16e9040c7c1f56d82d8a | f402451f527dd49de0296a46202d933f7a37be308f3d16e9040c7c1f56d82d8a |  | https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural/tabelas-de-dados/series_historicas_rfe_2025_2024.xlsx/@@download/file / 2026-12-29 |  |
| Follow-up snapshot SHA bndes_monthly_meta.json | PASS | critical | 193e69db7d11d5c53289bdc0a01d7b8ccd0f8488dea5bed50b3ea0ae6e268b6b | 193e69db7d11d5c53289bdc0a01d7b8ccd0f8488dea5bed50b3ea0ae6e268b6b |  | https://dadosabertos.bndes.gov.br/api/3/action/resource_show?id=179950b8-b504-4cc7-b0db-9c9eed99e9ba / 2026-12-29 |  |
| Follow-up snapshot SHA bndes_package.json | PASS | critical | 9c3f529b79a0441270f488a0c648a465d1af92fb5dd94484f98114618a830413 | 9c3f529b79a0441270f488a0c648a465d1af92fb5dd94484f98114618a830413 |  | https://dadosabertos.bndes.gov.br/api/3/action/package_show?id=desembolsos / 2026-12-29 |  |
| ANP royalty reconciliation: concession + sharing | PASS | critical | 0 | 9.5367431640625e-07 | 9.5367431640625e-07 | https://www.gov.br/anp/pt-br/assuntos/royalties-e-outras-participacoes/arq-royalties/tabelas-contendo-o-valor-mensal-dos-royalties-dos-beneficiarios/2026/royalties-tabelas-jan-dez-2026_03.xlsx/@@download/file / 2026-12 | BRL; total and beneficiary-level identities |
| ANP 2026 selected Union royalty coverage | PASS | critical | 12 | 12 | 0 | https://www.gov.br/anp/pt-br/assuntos/royalties-e-outras-participacoes/arq-royalties/tabelas-contendo-o-valor-mensal-dos-royalties-dos-beneficiarios/2026/royalties-tabelas-jan-dez-2026_03.xlsx/@@download/file / 2026-12 | Cash distribution month; same three beneficiaries as legacy model |
| ANP legacy beneficiary scope and cash month | PASS | critical | 0 | 0.0 | 0.0 | source_snapshots/2026-12-29/anp_2025.csv / 2025-12 | 2025 legacy cash amounts reproduced exactly; education/health and special participation excluded from selected measure |
| BNDES size aggregate versus transaction data 2026 | PASS | critical | 0 | 1.2005330063402653e-10 | 1.2005330063402653e-10 | https://dadosabertos.bndes.gov.br/dataset/desembolsos / 2026-09 | BRL mn; monthly cash flow, Jan-Sep |
| BNDES aggregate snapshot hash | PASS | critical | 8759cfaf1a7f31f60b782353c31227520b43535acd33bc2f8e4987b2559005d4 | 8759cfaf1a7f31f60b782353c31227520b43535acd33bc2f8e4987b2559005d4 |  | https://dadosabertos.bndes.gov.br/dataset/e8af6ed2-c028-4e63-bd28-dff6c31e42d5/resource/849cf14d-2dde-442d-9c67-3293b1833960/download/desembolsos-por-porte-de-empresa-desembolsos.csv / 2026-12-29 |  |
| Re-fetch source bcb_primary.json | PASS | critical | 032437cf2bfddbd373090e74262fd925f4697c59e9272dde444828b0ac49d989 | 032437cf2bfddbd373090e74262fd925f4697c59e9272dde444828b0ac49d989 |  | bcb_primary.json / 2026-12-29 | Identical vintage; if revised, explicit normalization and reconciliation required |
| Re-fetch source bcb_gdp.json | PASS | critical | ec62efc4e691a6a54a44658b4d9cba9eeca91572367def5646edb068663115b9 | ec62efc4e691a6a54a44658b4d9cba9eeca91572367def5646edb068663115b9 |  | bcb_gdp.json / 2026-12-29 | Identical vintage; if revised, explicit normalization and reconciliation required |
| Re-fetch source bcb_credit.json | PASS | critical | dc3b610213e04b14b497aaef3ce066056b6ed8bd96218886a31c505057fb98ae | dc3b610213e04b14b497aaef3ce066056b6ed8bd96218886a31c505057fb98ae |  | bcb_credit.json / 2026-12-29 | Identical vintage; if revised, explicit normalization and reconciliation required |
| Re-fetch source eia_brent.html | PASS | critical | 023b4e658cc2203830e7ec14fcd53b628b7998eef3c09013f74e07280fcdf1aa | 023b4e658cc2203830e7ec14fcd53b628b7998eef3c09013f74e07280fcdf1aa |  | eia_brent.html / 2026-12-29 | Identical vintage; if revised, explicit normalization and reconciliation required |
| Re-fetch source rtn.xlsx | PASS | critical | 611fed3087d140141549c71bdd201c588d9844af3e9b7cb3c87fa0a6123f77db | 611fed3087d140141549c71bdd201c588d9844af3e9b7cb3c87fa0a6123f77db |  | rtn.xlsx / 2026-12-29 | Identical vintage; if revised, explicit normalization and reconciliation required |
| IPEA preliminary November dividend | PASS | critical | 2.5 BRL bn | 2.5 BRL bn |  | https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/12/261215_Nota-12-Siafi.pdf / 2026-11 | Preliminary source, not RTN |
| IPEA November net revenue identity | PASS | critical | 191.9 | 191.89999999999998 | -2.842170943040401e-14 | https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/12/261215_Nota-12-Siafi.pdf / 2026-11 |  |
| IPEA November primary identity | PASS | critical | -9.5 | -9.5 | 0.0 | https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/12/261215_Nota-12-Siafi.pdf / 2026-11 |  |
| IPEA November spending identity | PASS | critical | 201.4 | 201.3 | -0.09999999999999432 | https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/12/261215_Nota-12-Siafi.pdf / 2026-11 |  |
| IPEA detailed estimate versus later RTN published headline | PASS | warning | -9.06 | -9.5 | -0.4399999999999995 | https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/12/261215_Nota-12-Siafi.pdf / 2026-11 | Rounded BRL bn; IPEA earlier estimate does not equal RTN. Revenue 191.9 vs 193.3; expense 201.4 vs 202.4. Do not combine line items without bridge. |
| CGU Jan-Nov plus December through 23 | PASS | critical | 54.368427 | 54.368427 | 0.0 | Pinned CGU extract / 2026-12-23 |  |
| Dividend coverage residual threshold | PASS | warning | 0 | 0.12679302651000057 | 0.12679302651000057 | RTN + IPEA + CGU vs all CGU / 2026-12-23 | BRL bn; 0.2bn tolerance for mixed scope and rounding; not final full-year RTN |
| Issuer distribution arithmetic | PASS | warning | 4.52712 | 4.52712 | 0.0 | https://agencia.petrobras.com.br/w/institucional/petrobras-aprova-pagamento-de-remunera%C3%A7%C3%A3o-extraordin%C3%A1ria-aos-acionistas-no-valor-de-r-15-6-bilh%C3%B5es / 2026-12-23 | Direct Union gross entitlement; no payer-level cash verification |
| Dividend payer-level extraordinary classification | FAIL | critical | All material cash payments classified | RTN payer-level detail through October; December pooled postings require identification |  | CGU, RTN, issuer disclosures / 2026-12-29 | Do not label residual or entire forecast miss extraordinary. See closeout issuer/date matches. Demand measure removes all dividends, not only one-offs. |
| Revenue model monthly/annual net 2026 | PASS | critical | 2604.46536 | 2604.46536 | 0.0 | 94f2aca0f38a531918db17779e144beef33615c8 / 2026 | Pinned line-by-line revenue workstream |
| Revenue model primary identity 2026 | PASS | critical | -39.810187 | -39.81018700000004 | -4.263256414560601e-14 | 94f2aca0f38a531918db17779e144beef33615c8 / 2026 |  |
| Revenue model monthly/annual net 2027 | PASS | critical | 2719.057523 | 2719.057525 | 2.000000222324161e-06 | 94f2aca0f38a531918db17779e144beef33615c8 / 2027 | Pinned line-by-line revenue workstream |
| Revenue model primary identity 2027 | PASS | critical | -139.142477 | -139.14247699999987 | 1.4210854715202004e-13 | 94f2aca0f38a531918db17779e144beef33615c8 / 2027 |  |
| SPE prior vintage 2024 net difference | PASS | critical | 0.6604214117005919 | 0.6604214117005919 | 0.0 | https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural/tabelas-de-dados/series_historicas_rfe_2025_2024.xlsx/@@download/file / 2024-12 | Old observed and recurring ratio, not the revised 2025 bulletin |
| SPE revised 2024 ledger vs published ratios | FAIL | warning | 0 | 12.00792985999999 | 12.00792985999999 | https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf / 2024-12 | External SPE benchmark, never used as model input or forced plug. See vintage forensic reconciliation; source confirmation still required. |
| Closeout source SHA camara_nov.pdf | PASS | critical | 9b0130062ca5bba6a21c57346d5a432414f30726721b453d9cf3e044a4e455e6 | 9b0130062ca5bba6a21c57346d5a432414f30726721b453d9cf3e044a4e455e6 |  | https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/Previa_Resultado_Primario_Acumulado_novembro20263.pdf / 2026-12-29 |  |
| Closeout source SHA camara_nov.txt | PASS | critical | edc13b3d294925b0d3f526991bd3f9a6b69377a7159f29052c27174f040ec613 | edc13b3d294925b0d3f526991bd3f9a6b69377a7159f29052c27174f040ec613 |  | https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/Previa_Resultado_Primario_Acumulado_novembro20263.pdf / 2026-12-29 |  |
| Closeout source SHA spe2024.pdf | PASS | critical | 14bab7504a94cba2053b0cef63b6e82c56791cc18b0f27a9e6b1f9bd666c6cb4 | 14bab7504a94cba2053b0cef63b6e82c56791cc18b0f27a9e6b1f9bd666c6cb4 |  | https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2025/boletim-rfe-24-semestre-1-25.pdf/@@download/file / 2026-12-29 |  |
| Closeout source SHA spe2024.txt | PASS | critical | 447520459df0bd5c0c4f11382fe18b223942ac2ae07e188546abb3c274dbef3d | 447520459df0bd5c0c4f11382fe18b223942ac2ae07e188546abb3c274dbef3d |  | https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2025/boletim-rfe-24-semestre-1-25.pdf/@@download/file / 2026-12-29 |  |
| Closeout source SHA spe2025.pdf | PASS | critical | 5d7ec334377a3ba7b755b38b88e7b132c5ff998200588157fe40390de188fdfa | 5d7ec334377a3ba7b755b38b88e7b132c5ff998200588157fe40390de188fdfa |  | https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf/@@download/file / 2026-12-29 |  |
| Closeout source SHA spe2025.txt | PASS | critical | 754c3688ee106f1fc79b72ab3e5cffcb610d06f5a99669d1c3097efe3e68da96 | 754c3688ee106f1fc79b72ab3e5cffcb610d06f5a99669d1c3097efe3e68da96 |  | https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf/@@download/file / 2026-12-29 |  |
| Closeout source SHA bndes_ri.html | PASS | critical | 58bff1b026f8cb8a0094cec41d8fe31322a5745c10e6783351d285e5953cc674 | 58bff1b026f8cb8a0094cec41d8fe31322a5745c10e6783351d285e5953cc674 |  | https://ri.bndes.gov.br/informacoes-financeiras/remuneracao-ao-acionista/ / 2026-12-29 |  |
| Closeout source SHA rtn_meta.json | PASS | critical | 8a2f4e82e32ff5a2f318431ce9f640ce6b2be7cb4c5139c17eeec13d790cddb6 | 8a2f4e82e32ff5a2f318431ce9f640ce6b2be7cb4c5139c17eeec13d790cddb6 |  | https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional / 2026-12-29 |  |
| Closeout source SHA cgu_dividend_records.csv | PASS | critical | 7b3dfbb2d9386ba3f05a27353f2303f5be8ae7471ff57700099d2a57b146b689 | 7b3dfbb2d9386ba3f05a27353f2303f5be8ae7471ff57700099d2a57b146b689 |  | https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/2026_Receitas.zip / 2026-12-29 |  |
| Closeout source SHA cgu_fuel_actions.csv | PASS | critical | 207538f6f3b2eeae7e3d64ba1969d127c13350d926e3882afdd7d705ec7c8a98 | 207538f6f3b2eeae7e3d64ba1969d127c13350d926e3882afdd7d705ec7c8a98 |  | https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/despesas-execucao/202612_Despesas.zip / 2026-12-29 |  |
| Closeout source SHA bcb_fx_daily.json | PASS | critical | 284c5d22a427ef226f1ab6b60c8a430bb5f88f150a81b3e41be0d76f6f3c28c8 | 284c5d22a427ef226f1ab6b60c8a430bb5f88f150a81b3e41be0d76f6f3c28c8 |  | https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01/01/2026&dataFinal=29/12/2026 / 2026-12-29 |  |
| Closeout source SHA petro_plan.pdf | PASS | critical | 1d46c97a53951f3746827f4bafed71f163bf16aa0ccdc99c049e3f84d2f99cc2 | 1d46c97a53951f3746827f4bafed71f163bf16aa0ccdc99c049e3f84d2f99cc2 |  | https://api.mziq.com/mzfilemanager/v2/d/25fdf098-34f5-4608-b7fa-17d60b2de47d/26978772-40d8-152f-6382-e2129398d21f?origin=1 / 2026-12-29 |  |
| Closeout source SHA petro_plan.txt | PASS | critical | e3d6e17ab1d4c60607b5507b1ec528314320c41524563a9005ead3623d530a7b | e3d6e17ab1d4c60607b5507b1ec528314320c41524563a9005ead3623d530a7b |  | https://api.mziq.com/mzfilemanager/v2/d/25fdf098-34f5-4608-b7fa-17d60b2de47d/26978772-40d8-152f-6382-e2129398d21f?origin=1 / 2026-12-29 |  |
| Closeout source SHA petro_ordinary.pdf | PASS | critical | 6e052a850ad597282b03f195c4e9aea0acc465ebfcf1ec16143e40a88e5982cb | 6e052a850ad597282b03f195c4e9aea0acc465ebfcf1ec16143e40a88e5982cb |  | https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/5add3c51-2b72-441a-b46f-c78ab8b8edd4 / 2026-12-29 |  |
| Closeout source SHA petro_ordinary.txt | PASS | critical | 6ceee1bf444f69c514e99dd9a10090519878375d4f08e22c5c737b130f0ab775 | 6ceee1bf444f69c514e99dd9a10090519878375d4f08e22c5c737b130f0ab775 |  | https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/5add3c51-2b72-441a-b46f-c78ab8b8edd4 / 2026-12-29 |  |
| Closeout source SHA petro_extra.html | PASS | critical | 086d70108cd009002fe12b6a512eb32c68f04c1c65d828b040d2726dbe1bb7c5 | 086d70108cd009002fe12b6a512eb32c68f04c1c65d828b040d2726dbe1bb7c5 |  | https://agencia.petrobras.com.br/w/institucional/petrobras-aprova-pagamento-de-remunera%C3%A7%C3%A3o-extraordin%C3%A1ria-aos-acionistas-no-valor-de-r-15-6-bilh%C3%B5es / 2026-12-29 |  |
| CONOF preliminary November Gross identity | PASS | critical | 255.2 | 255.20000000000002 | 2.842170943040401e-14 | https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/Previa_Resultado_Primario_Acumulado_novembro20263.pdf / 2026-11 | Rounded BRL bn; preliminary, no RTN upsert |
| CONOF preliminary November Net identity | PASS | critical | 192.7 | 192.7 | 0.0 | https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/Previa_Resultado_Primario_Acumulado_novembro20263.pdf / 2026-11 | Rounded BRL bn; preliminary, no RTN upsert |
| CONOF preliminary November Primary identity | PASS | critical | -9.2 | -9.200000000000017 | -1.7763568394002505e-14 | https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/Previa_Resultado_Primario_Acumulado_novembro20263.pdf / 2026-11 | Rounded BRL bn; preliminary, no RTN upsert |
| CONOF preliminary November Expenditure identity | PASS | critical | 201.9 | 201.9 | 0.0 | https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/Previa_Resultado_Primario_Acumulado_novembro20263.pdf / 2026-11 | Rounded BRL bn; preliminary, no RTN upsert |
| CONOF preliminary November Programmed identity | PASS | critical | 51.1 | 51.1 | 0.0 | https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/Previa_Resultado_Primario_Acumulado_novembro20263.pdf / 2026-11 | Rounded BRL bn; preliminary, no RTN upsert |
| CONOF November and Jan-Nov dividend | PASS | critical | [2.5, 24.8] | [2.5, 24.8] |  | https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/Previa_Resultado_Primario_Acumulado_novembro20263.pdf / 2026-11 |  |
| November headline reconciliation with rounded reported components | PASS | critical | 0 | 0.03999999999999382 | 0.03999999999999382 | RTN press reporting vs CONOF / 2026-11 | Rounding only. No allocation to individual rubrics. |
| RTN detailed November alternative retrieval | FAIL | warning | November detailed official RTN | https://www.tesourotransparente.gov.br/ckan/dataset/ab56485b-9c40-4efb-8563-9ce3e1973c4b/resource/527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6/download/seriehistoricaout26.xlsx |  | https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional / 2026-11 | Both November publication URLs 404 and ARIA 403. CONOF A1 provides detailed provisional coverage, not definitive actual. |
| RTN issuer subtotal 2026-01 | PASS | critical | 0.0052945599799999995 | 0.0052945599799999995 | 0.0 | RTN 1.2 rows 36–45 / 2026-01 |  |
| RTN issuer subtotal 2026-02 | PASS | critical | 1.79738571909 | 1.79738571909 | 0.0 | RTN 1.2 rows 36–45 / 2026-02 |  |
| RTN issuer subtotal 2026-03 | PASS | critical | 3.22081915608 | 3.2208191560800006 | 4.440892098500626e-16 | RTN 1.2 rows 36–45 / 2026-03 |  |
| RTN issuer subtotal 2026-04 | PASS | critical | 0.69760110052 | 0.69760110052 | 0.0 | RTN 1.2 rows 36–45 / 2026-04 |  |
| RTN issuer subtotal 2026-05 | PASS | critical | 2.2680933244799997 | 2.2680933244799997 | 0.0 | RTN 1.2 rows 36–45 / 2026-05 |  |
| RTN issuer subtotal 2026-06 | PASS | critical | 2.3855711861 | 2.3855711861 | 0.0 | RTN 1.2 rows 36–45 / 2026-06 |  |
| RTN issuer subtotal 2026-07 | PASS | critical | 6.460148000000001e-05 | 6.460148000000001e-05 | 0.0 | RTN 1.2 rows 36–45 / 2026-07 |  |
| RTN issuer subtotal 2026-08 | PASS | critical | 8.88105775343 | 8.881057753430001 | 1.7763568394002505e-15 | RTN 1.2 rows 36–45 / 2026-08 |  |
| RTN issuer subtotal 2026-09 | PASS | critical | 1.71204408174 | 1.71204408174 | 0.0 | RTN 1.2 rows 36–45 / 2026-09 |  |
| RTN issuer subtotal 2026-10 | PASS | critical | 1.25845749059 | 1.25845749059 | 0.0 | RTN 1.2 rows 36–45 / 2026-10 |  |
| CGU exact raw-extract coverage | PASS | critical | 54.368427 | 54.368427443150004 | 4.4315000735650756e-07 | https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/2026_Receitas.zip / 2026-12-23 |  |
| CGU direct Union coverage | PASS | critical | 54.005043 | 54.00504277489 | -2.251099999739381e-07 | https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/2026_Receitas.zip / 2026-12-23 |  |
| CGU December coverage | PASS | critical | 29.515245 | 29.51524540383 | 4.038300005504425e-07 | https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/2026_Receitas.zip / 2026-12-23 |  |
| BNDES issuer and RTN exact cash | PASS | critical | 7.60712898383 | 7.60712898383 | 0.0 | https://ri.bndes.gov.br/informacoes-financeiras/remuneracao-ao-acionista/ / 2026-08-25 |  |
| BNDES 2025 earnings payout within 60% cap | PASS | critical | 15.311231999999999 | 13.16668 | -2.144551999999999 | https://ri.bndes.gov.br/informacoes-financeiras/remuneracao-ao-acionista/ / 2025 | Declared principal by earnings vintage: cash uplifts not included; August complementary 35% category not automatically extraordinary. |
| Petrobras scheduled ordinary cash match 2026-11-23 | PASS | critical | 2.5212576 | 2.52134405958 | 8.645957999986464e-05 | Petrobras 2Q26 filing and CGU / 2026-12-21 | Matched aggregate daily amount, not separately identified payer; within announcement rounding. |
| Petrobras scheduled ordinary cash match 2026-12-21 | PASS | critical | 2.5212576 | 2.52134405958 | 8.645957999986464e-05 | Petrobras 2Q26 filing and CGU / 2026-12-21 | Matched aggregate daily amount, not separately identified payer; within announcement rounding. |
| 2026 FX daily coverage and unique dates | PASS | critical | 2026-12-29 | 2026-12-29 |  | https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01/01/2026&dataFinal=29/12/2026 / 2026-12-29 |  |
| Petrobras plan upper ordinary range | PASS | critical | 50 | 50 | 0 | https://api.mziq.com/mzfilemanager/v2/d/25fdf098-34f5-4608-b7fa-17d60b2de47d/26978772-40d8-152f-6382-e2129398d21f?origin=1 / 2026 |  |
| Petrobras 2Q distribution disclosed | PASS | critical | 17.376 | 17.376 | 0.0 | https://filemanager-cdn.mziq.com/published/25fdf098-34f5-4608-b7fa-17d60b2de47d/5add3c51-2b72-441a-b46f-c78ab8b8edd4 / 2026 |  |
| RPF published expenditure and ordinary subsidy source | PASS | critical | True | True | 0 | RPF Table 21 and Annex III / 2027 |  |
| IFI separate January fuel extraordinary credit | PASS | critical | 21 | 21 | 0 | IFI RAF119 Table 11 / 2027-01 |  |
| CGU selected fuel action cash snapshot | PASS | critical | 12.198 | 12.198178746049999 | 0.00017874604999867927 | https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/despesas-execucao/202612_Despesas.zip / 2026-12-18 | Exact action scope includes current payments and RAP paid; do not add to later reported 31.4. |
| SPE old 2024 discrepancy fingerprint | PASS | critical | 12.359 | 12.359693100270434 | 0.0006931002704337885 | https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2025/boletim-rfe-24-semestre-1-25.pdf/@@download/file / 2024 | Numerical match only: Petrobras extra dividend plus PSI Caixa; not proof of SPE coding cause. |
| SPE old 2021 discrepancy fingerprint | PASS | critical | 10.304 | 10.303998897459303 | -1.1025406969622509e-06 | https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2025/boletim-rfe-24-semestre-1-25.pdf/@@download/file / 2021 | Numerical match to Petrobras extra dividend; other vintages differ. |
| SPE new 2024 Petrobras fingerprint fits rounded ratios | PASS | critical | [94.23400480000001, 96.58985492] | 95.535 |  | https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf/@@download/file / 2024 | Hypothesis consistent with rounded headline, not confirmed. Model does not insert a residual. |
| RFB source text 253.923 | PASS | critical | published token | 253.923 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 242.634 | PASS | critical | published token | 242.634 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 3.605 | PASS | critical | published token | 3.605 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 19.384 | PASS | critical | published token | 19.384 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 22.000 | PASS | critical | published token | 22.000 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 8.000 | PASS | critical | published token | 8.000 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| IFI gross/net classification | PASS | critical | 27.5 | 27.5 | 0.0 | IFI RAF119 p29 / 2026-11 | Rounding and overlap; RFB 22 vs IFI 11 not additive |
| Precatório basis distinction | PASS | warning | 13.6 | 12.8 | -0.7999999999999989 | Existing classifications / 2026-11 | Structural IFI vs identified cash; do not count both in one measure |
| Dividend final RTN coverage | PENDING_RELEASE | pending | RTN full-year 2026 actual | Preliminary mixed execution through 23 Dec |  | RTN / IPEA / CGU / 2026-12-29 | Coverage reconciliation passed separately; final year not yet published |
| 2026E Own monthly/annual gdp | PASS | critical | 13667.1 | 13667.1 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual rev | PASS | critical | 2636.1 | 2636.1 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual expense | PASS | critical | 2677.101 | 2677.101 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual primary | PASS | critical | -41.001 | -41.001 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual export | PASS | critical | 22.4 | 22.4 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual atyp | PASS | critical | 11 | 11.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual install | PASS | critical | 6.5 | 6.5 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual relief | PASS | critical | -3.4 | -3.4 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual cancel | PASS | critical | 13.6 | 13.6 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual divdev | PASS | critical | -15.072685656838154 | -15.072685656838154 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual deposits | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual balances | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual concessions | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual other_rev | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual extra | PASS | critical | 55.2 | 55.2 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual election | PASS | critical | 4.9615 | 4.9615 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual aid | PASS | critical | 0.2663 | 0.2663 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual other_exp | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual cal | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual div | PASS | critical | 32.2 | 32.2 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual claimcash | PASS | critical | 12.8 | 12.8 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual other_fin | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual credit | PASS | critical | 226.06469 | 226.06469 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual cash_bridge | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual gap | PASS | critical | 0.35 | 0.3499999999999999 | -5.551115123125783e-17 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual price | PASS | critical | 89 | 89.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual ref | PASS | critical | 80.788 | 80.788 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual roy | PASS | critical | 9.398780426329333 | 9.398780426329333 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Own monthly/annual reclass | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2027E Own monthly/annual gdp | PASS | critical | 14533.4 | 14533.4 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual rev | PASS | critical | 2785.533 | 2785.533 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual expense | PASS | critical | 2858.2 | 2858.2 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual primary | PASS | critical | -72.667 | -72.66699999999996 | 4.263256414560601e-14 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual export | PASS | critical | 9 | 9.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual atyp | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual install | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual relief | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual cancel | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual divdev | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual deposits | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual balances | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual concessions | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual other_rev | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual extra | PASS | critical | 21 | 21 | 0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual election | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual aid | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual other_exp | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual cal | PASS | critical | 8.54 | 8.54 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual div | PASS | critical | 45.8 | 45.8 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual claimcash | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual other_fin | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual credit | PASS | critical | 226.06469 | 226.06469 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual cash_bridge | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual gap | PASS | critical | -0.19166666666666662 | -0.19166666666666662 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual price | PASS | critical | 63 | 63.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual ref | PASS | critical | 84.416 | 84.416 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual roy | PASS | critical | 6.653069290547729 | 6.653069290547729 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Own monthly/annual reclass | PASS | critical | 34 | 34.0 | 0.0 | Scenario allocation / 2027 |  |
| 2026E Treasury monthly/annual gdp | PASS | critical | 13628 | 13628.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual rev | PASS | critical | 2605 | 2605.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual expense | PASS | critical | 2682 | 2682.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual primary | PASS | critical | -77 | -77.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual export | PASS | critical | 22.4 | 22.4 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual atyp | PASS | critical | 11 | 11.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual install | PASS | critical | 6.5 | 6.5 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual relief | PASS | critical | -3.4 | -3.4 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual cancel | PASS | critical | 13.6 | 13.6 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual divdev | PASS | critical | 4.527314343161847 | 4.527314343161847 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual deposits | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual balances | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual concessions | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual other_rev | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual extra | PASS | critical | 76.4068 | 76.4068 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual election | PASS | critical | 4.9615 | 4.9615 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual aid | PASS | critical | 0.2663 | 0.2663 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual other_exp | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual cal | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual div | PASS | critical | 55.3986 | 55.398599999999995 | -7.105427357601002e-15 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual claimcash | PASS | critical | 12.8 | 12.8 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual other_fin | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual credit | PASS | critical | 226.06469 | 226.06469 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual cash_bridge | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual gap | PASS | critical | 0.35 | 0.3499999999999999 | -5.551115123125783e-17 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual price | PASS | critical | 92.3 | 92.3 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual ref | PASS | critical | 80.788 | 80.788 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual roy | PASS | critical | 9.747274532024688 | 9.747274532024688 | 0.0 | Scenario allocation / 2026 |  |
| 2026E Treasury monthly/annual reclass | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2026 |  |
| 2027E Treasury monthly/annual gdp | PASS | critical | 14650 | 14650.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual rev | PASS | critical | 2826 | 2826.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual expense | PASS | critical | 2817 | 2817.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual primary | PASS | critical | 8 | 8.000000000000053 | 5.3290705182007514e-14 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual export | PASS | critical | 3 | 3 | 0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual atyp | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual install | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual relief | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual cancel | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual divdev | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual deposits | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual balances | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual concessions | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual other_rev | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual extra | PASS | critical | 0 | 0 | 0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual election | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual aid | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual other_exp | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual cal | PASS | critical | 8.54 | 8.54 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual div | PASS | critical | 33 | 33.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual claimcash | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual other_fin | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual credit | PASS | critical | 226.06469 | 226.06469 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual cash_bridge | PASS | critical | 0 | 0.0 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual gap | PASS | critical | 0.99411797841168 | 0.9941179784116799 | -1.1102230246251565e-16 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual price | PASS | critical | 95.23 | 95.23 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual ref | PASS | critical | 85.076 | 85.076 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual roy | PASS | critical | 10.05669505617239 | 10.05669505617239 | 0.0 | Scenario allocation / 2027 |  |
| 2027E Treasury monthly/annual reclass | PASS | critical | 34 | 34.0 | 0.0 | Scenario allocation / 2027 |  |
| Historical structural impulse 2023-12 | PASS | critical | 1.6609083597943624 | 1.6609083597943626 | 2.220446049250313e-16 | Fiscal Impulse / 2023-12 |  |
| Historical demand impulse 2023-12 | PASS | critical | 2.202122870906108 | 2.202122870906108 | 0.0 | Fiscal Impulse / 2023-12 |  |
| Historical structural impulse 2024-01 | PASS | critical | 1.6015713076533502 | 1.6015713076533502 | 0.0 | Fiscal Impulse / 2024-01 |  |
| Historical demand impulse 2024-01 | PASS | critical | 2.0734144658408176 | 2.0734144658408176 | 0.0 | Fiscal Impulse / 2024-01 |  |
| Historical structural impulse 2024-02 | PASS | critical | 1.5227274663559858 | 1.5227274663559855 | -2.220446049250313e-16 | Fiscal Impulse / 2024-02 |  |
| Historical demand impulse 2024-02 | PASS | critical | 2.0836679391371797 | 2.0836679391371797 | 0.0 | Fiscal Impulse / 2024-02 |  |
| Historical structural impulse 2024-03 | PASS | critical | 1.3637173188467966 | 1.3637173188467966 | 0.0 | Fiscal Impulse / 2024-03 |  |
| Historical demand impulse 2024-03 | PASS | critical | 2.0226713799567344 | 2.0226713799567344 | 0.0 | Fiscal Impulse / 2024-03 |  |
| Historical structural impulse 2024-04 | PASS | critical | 1.123842674345383 | 1.123842674345383 | 0.0 | Fiscal Impulse / 2024-04 |  |
| Historical demand impulse 2024-04 | PASS | critical | 1.909484805871854 | 1.909484805871854 | 0.0 | Fiscal Impulse / 2024-04 |  |
| Historical structural impulse 2024-05 | PASS | critical | 1.066203217927785 | 1.0662032179277852 | 2.220446049250313e-16 | Fiscal Impulse / 2024-05 |  |
| Historical demand impulse 2024-05 | PASS | critical | 1.9676025262939896 | 1.9676025262939898 | 2.220446049250313e-16 | Fiscal Impulse / 2024-05 |  |
| Historical structural impulse 2024-06 | PASS | critical | 0.26839868317389937 | 0.26839868317389937 | 0.0 | Fiscal Impulse / 2024-06 |  |
| Historical demand impulse 2024-06 | PASS | critical | 1.5384367659300553 | 1.538436765930055 | -2.220446049250313e-16 | Fiscal Impulse / 2024-06 |  |
| Historical structural impulse 2024-07 | PASS | critical | 0.15181483656967187 | 0.1518148365696718 | -8.326672684688674e-17 | Fiscal Impulse / 2024-07 |  |
| Historical demand impulse 2024-07 | PASS | critical | 0.8016762319111795 | 0.8016762319111794 | -1.1102230246251565e-16 | Fiscal Impulse / 2024-07 |  |
| Historical structural impulse 2024-08 | PASS | critical | 0.5771381500633477 | 0.5771381500633477 | 0.0 | Fiscal Impulse / 2024-08 |  |
| Historical demand impulse 2024-08 | PASS | critical | 1.1035942871347388 | 1.1035942871347386 | -2.220446049250313e-16 | Fiscal Impulse / 2024-08 |  |
| Historical structural impulse 2024-09 | PASS | critical | 0.4834520409059686 | 0.48345204090596855 | -5.551115123125783e-17 | Fiscal Impulse / 2024-09 |  |
| Historical demand impulse 2024-09 | PASS | critical | 1.3277571279996419 | 1.3277571279996419 | 0.0 | Fiscal Impulse / 2024-09 |  |
| Historical structural impulse 2024-10 | PASS | critical | 0.8749402296463511 | 0.8749402296463512 | 1.1102230246251565e-16 | Fiscal Impulse / 2024-10 |  |
| Historical demand impulse 2024-10 | PASS | critical | 1.1227860726315384 | 1.1227860726315384 | 0.0 | Fiscal Impulse / 2024-10 |  |
| Historical structural impulse 2024-11 | PASS | critical | 0.9926307490626811 | 0.992630749062681 | -1.1102230246251565e-16 | Fiscal Impulse / 2024-11 |  |
| Historical demand impulse 2024-11 | PASS | critical | 0.6931906525349788 | 0.6931906525349788 | 0.0 | Fiscal Impulse / 2024-11 |  |
| Historical structural impulse 2024-12 | PASS | critical | -0.8886093138824609 | -0.8886093138824613 | -4.440892098500626e-16 | Fiscal Impulse / 2024-12 |  |
| Historical demand impulse 2024-12 | PASS | critical | -1.3913765804040081 | -1.3913765804040086 | -4.440892098500626e-16 | Fiscal Impulse / 2024-12 |  |
| Historical structural impulse 2025-01 | PASS | critical | -0.8545703493042407 | -0.8545703493042407 | 0.0 | Fiscal Impulse / 2025-01 |  |
| Historical demand impulse 2025-01 | PASS | critical | -1.3651461364970643 | -1.3651461364970643 | 0.0 | Fiscal Impulse / 2025-01 |  |
| Historical structural impulse 2025-02 | PASS | critical | -1.2605805885816541 | -1.2605805885816543 | -2.220446049250313e-16 | Fiscal Impulse / 2025-02 |  |
| Historical demand impulse 2025-02 | PASS | critical | -1.7681876918231638 | -1.768187691823164 | -2.220446049250313e-16 | Fiscal Impulse / 2025-02 |  |
| Historical structural impulse 2025-03 | PASS | critical | -1.1549744273999225 | -1.1549744273999225 | 0.0 | Fiscal Impulse / 2025-03 |  |
| Historical demand impulse 2025-03 | PASS | critical | -1.7806053527977448 | -1.7806053527977448 | 0.0 | Fiscal Impulse / 2025-03 |  |
| Historical structural impulse 2025-04 | PASS | critical | -1.2303754556917679 | -1.2303754556917683 | -4.440892098500626e-16 | Fiscal Impulse / 2025-04 |  |
| Historical demand impulse 2025-04 | PASS | critical | -1.8379779166031784 | -1.8379779166031789 | -4.440892098500626e-16 | Fiscal Impulse / 2025-04 |  |
| Historical structural impulse 2025-05 | PASS | critical | -1.524673928197215 | -1.524673928197215 | 0.0 | Fiscal Impulse / 2025-05 |  |
| Historical demand impulse 2025-05 | PASS | critical | -2.2180268371734204 | -2.218026837173421 | -4.440892098500626e-16 | Fiscal Impulse / 2025-05 |  |
| Historical structural impulse 2025-06 | PASS | critical | -1.4150692853044962 | -1.4150692853044964 | -2.220446049250313e-16 | Fiscal Impulse / 2025-06 |  |
| Historical demand impulse 2025-06 | PASS | critical | -2.1704984905954374 | -2.1704984905954374 | 0.0 | Fiscal Impulse / 2025-06 |  |
| Historical structural impulse 2025-07 | PASS | critical | -1.4248749605991553 | -1.4248749605991555 | -2.220446049250313e-16 | Fiscal Impulse / 2025-07 |  |
| Historical demand impulse 2025-07 | PASS | critical | -1.5030122069043086 | -1.5030122069043086 | 0.0 | Fiscal Impulse / 2025-07 |  |
| Historical structural impulse 2025-08 | PASS | critical | -1.4678252078627656 | -1.4678252078627654 | 2.220446049250313e-16 | Fiscal Impulse / 2025-08 |  |
| Historical demand impulse 2025-08 | PASS | critical | -1.4711281306103765 | -1.4711281306103763 | 2.220446049250313e-16 | Fiscal Impulse / 2025-08 |  |
| Historical structural impulse 2025-09 | PASS | critical | -1.3818272935149065 | -1.3818272935149065 | 0.0 | Fiscal Impulse / 2025-09 |  |
| Historical demand impulse 2025-09 | PASS | critical | -1.5209258739518103 | -1.5209258739518103 | 0.0 | Fiscal Impulse / 2025-09 |  |
| Historical structural impulse 2025-10 | PASS | critical | -1.6338313696049789 | -1.6338313696049789 | 0.0 | Fiscal Impulse / 2025-10 |  |
| Historical demand impulse 2025-10 | PASS | critical | -1.4900240685486683 | -1.4900240685486685 | -2.220446049250313e-16 | Fiscal Impulse / 2025-10 |  |
| Historical structural impulse 2025-11 | PASS | critical | -1.5974115907997266 | -1.5974115907997266 | 0.0 | Fiscal Impulse / 2025-11 |  |
| Historical demand impulse 2025-11 | PASS | critical | -1.1798518974085392 | -1.1798518974085392 | 0.0 | Fiscal Impulse / 2025-11 |  |
| Historical structural impulse 2025-12 | PASS | critical | -0.6394144299744144 | -0.6394144299744144 | 0.0 | Fiscal Impulse / 2025-12 |  |
| Historical demand impulse 2025-12 | PASS | critical | -0.21517516182073948 | -0.21517516182073948 | 0.0 | Fiscal Impulse / 2025-12 |  |
| Historical structural impulse 2026-01 | PASS | critical | -0.6492967251246138 | -0.6492967251246138 | 0.0 | Fiscal Impulse / 2026-01 |  |
| Historical demand impulse 2026-01 | PASS | critical | -0.19813743993069563 | -0.19813743993069563 | 0.0 | Fiscal Impulse / 2026-01 |  |
| Historical structural impulse 2026-02 | PASS | critical | -0.3678899968654801 | -0.3678899968654801 | 0.0 | Fiscal Impulse / 2026-02 |  |
| Historical demand impulse 2026-02 | PASS | critical | -0.002132450903945593 | -0.0021324509039455913 | 1.734723475976807e-18 | Fiscal Impulse / 2026-02 |  |
| Historical structural impulse 2026-03 | PASS | critical | -0.3318540523948834 | -0.33185405239488347 | -5.551115123125783e-17 | Fiscal Impulse / 2026-03 |  |
| Historical demand impulse 2026-03 | PASS | critical | 0.624384750863231 | 0.6243847508632309 | -1.1102230246251565e-16 | Fiscal Impulse / 2026-03 |  |
| Historical structural impulse 2026-04 | PASS | critical | -0.3367877903216048 | -0.3367877903216048 | 0.0 | Fiscal Impulse / 2026-04 |  |
| Historical demand impulse 2026-04 | PASS | critical | 0.5887164157295932 | 0.5887164157295932 | 0.0 | Fiscal Impulse / 2026-04 |  |
| Historical structural impulse 2026-05 | PASS | critical | 0.025464704800431393 | 0.025464704800431445 | 5.204170427930421e-17 | Fiscal Impulse / 2026-05 |  |
| Historical demand impulse 2026-05 | PASS | critical | 0.8700566495406844 | 0.8700566495406844 | 0.0 | Fiscal Impulse / 2026-05 |  |
| Historical structural impulse 2026-06 | PASS | critical | 0.07523923638038132 | 0.07523923638038127 | -5.551115123125783e-17 | Fiscal Impulse / 2026-06 |  |
| Historical demand impulse 2026-06 | PASS | critical | 0.9105973367138462 | 0.9105973367138462 | 0.0 | Fiscal Impulse / 2026-06 |  |
| Historical structural impulse 2026-07 | PASS | critical | -0.05013775556241107 | -0.05013775556241108 | -1.3877787807814457e-17 | Fiscal Impulse / 2026-07 |  |
| Historical demand impulse 2026-07 | PASS | critical | -0.011350865021844347 | -0.011350865021844358 | -1.0408340855860843e-17 | Fiscal Impulse / 2026-07 |  |
| Historical structural impulse 2026-08 | PASS | critical | -0.13872722772412843 | -0.13872722772412843 | 0.0 | Fiscal Impulse / 2026-08 |  |
| Historical demand impulse 2026-08 | PASS | critical | -0.004180883760878273 | -0.004180883760878302 | -2.862293735361732e-17 | Fiscal Impulse / 2026-08 |  |
| Historical structural impulse 2026-09 | PASS | critical | -0.2973409981227755 | -0.2973409981227755 | 0.0 | Fiscal Impulse / 2026-09 |  |
| Historical demand impulse 2026-09 | PASS | critical | -0.10551712949005032 | -0.10551712949005032 | 0.0 | Fiscal Impulse / 2026-09 |  |
| Historical structural impulse 2026-10 | PASS | critical | -0.3008918460086695 | -0.3008918460086695 | 0.0 | Fiscal Impulse / 2026-10 |  |
| Historical demand impulse 2026-10 | PASS | critical | -0.14252049874900707 | -0.14252049874900707 | 0.0 | Fiscal Impulse / 2026-10 |  |
| Revised actual impulse decomposition 2026-01 | PASS | critical | 1.4624011825060887e-05 | 1.4624011825059569e-05 | -1.3179832659276913e-18 | Independent ANP and BNDES delta calculation / 2026-01 |  |
| Revised actual impulse decomposition 2026-02 | PASS | critical | 0.00014991648219748376 | 0.0001499164821974837 | -5.421010862427522e-20 | Independent ANP and BNDES delta calculation / 2026-02 |  |
| Revised actual impulse decomposition 2026-03 | PASS | critical | 0.0006259763754504051 | 0.0006259763754503656 | -3.957337929572091e-17 | Independent ANP and BNDES delta calculation / 2026-03 |  |
| Revised actual impulse decomposition 2026-04 | PASS | critical | 0.0006811795612432661 | 0.0006811795612432503 | -1.5829351718288365e-17 | Independent ANP and BNDES delta calculation / 2026-04 |  |
| Revised actual impulse decomposition 2026-05 | PASS | critical | 0.0003550634660240131 | 0.000355063466023986 | -2.710505431213761e-17 | Independent ANP and BNDES delta calculation / 2026-05 |  |
| Revised actual impulse decomposition 2026-06 | PASS | critical | 0.0001709492176124181 | 0.0001709492176124039 | -1.4203048459560108e-17 | Independent ANP and BNDES delta calculation / 2026-06 |  |
| Revised actual impulse decomposition 2026-07 | PASS | critical | -0.0010711374973191056 | -0.0010711374973191058 | -2.168404344971009e-19 | Independent ANP and BNDES delta calculation / 2026-07 |  |
| Revised actual impulse decomposition 2026-08 | PASS | critical | -0.000658140148252147 | -0.0006581401482521473 | -3.2526065174565133e-19 | Independent ANP and BNDES delta calculation / 2026-08 |  |
| Revised actual impulse decomposition 2026-09 | PASS | critical | -0.000576737712919578 | -0.0005767377129195783 | -3.2526065174565133e-19 | Independent ANP and BNDES delta calculation / 2026-09 |  |
| Revised actual impulse decomposition 2026-10 | PASS | critical | -0.0014646157920460052 | -0.0014646157920460146 | -9.324138683375338e-18 | Independent ANP and BNDES delta calculation / 2026-10 |  |
| Treasury incremental carryover structural neutrality IFI total less reported Dec 27 cash, conditional | PASS | critical | -32.131093107425656 | -32.131093107425656 | 0.0 | RPF / IFI conditional cash bridge / 2027 |  |
| Treasury incremental carryover structural neutrality IFI total less full reported authorization, conditional | PASS | critical | -32.131093107425656 | -32.131093107425656 | 0.0 | RPF / IFI conditional cash bridge / 2027 |  |
| Treasury published baseline preserved | PASS | critical | 0 | 0 | 0 | RPF Table 21 / 2027 | No separately identified new extraordinary credit. Alternative cash scenarios above are not published Treasury forecast. Cash can settle 2026 obligations without new demand. |
| Structural decomposition 2025A | PASS | critical | -0.6394144299744138 | -0.6394144299744144 | -6.661338147750939e-16 | Monthly-derived annual model / 2025 |  |
| Demand decomposition 2025A | PASS | critical | -0.2151751618207387 | -0.21517516182073942 | -7.216449660063518e-16 | Monthly-derived annual model / 2025 |  |
| Structural decomposition 2026E Own | PASS | critical | -0.3694019153241668 | -0.3694019153241667 | 5.551115123125783e-17 | Monthly-derived annual model / 2026 |  |
| Demand decomposition 2026E Own | PASS | critical | -0.07285567640117763 | -0.07285567640117718 | 4.440892098500626e-16 | Monthly-derived annual model / 2026 |  |
| Structural decomposition 2027E Own | PASS | critical | 0.23675572435413356 | 0.2367557243541335 | -5.551115123125783e-17 | Monthly-derived annual model / 2027 |  |
| Demand decomposition 2027E Own | PASS | critical | 0.015235984527368407 | 0.015235984527368407 | 0.0 | Monthly-derived annual model / 2027 |  |
| Structural decomposition 2026E Treasury | PASS | critical | -0.11474837471976479 | -0.11474837471976476 | 2.7755575615628914e-17 | Monthly-derived annual model / 2026 |  |
| Demand decomposition 2026E Treasury | PASS | critical | 0.36747669024412866 | 0.3674766902441288 | 1.6653345369377348e-16 | Monthly-derived annual model / 2026 |  |
| Structural decomposition 2027E Treasury | PASS | critical | -0.22296995109785533 | -0.2229699510978553 | 2.7755575615628914e-17 | Monthly-derived annual model / 2027 |  |
| Demand decomposition 2027E Treasury | PASS | critical | -0.8283221505624586 | -0.8283221505624584 | 2.220446049250313e-16 | Monthly-derived annual model / 2027 |  |
| Regression 32 2025A | PASS | warning | -0.6394144299744142 | -0.6394144299744138 | 4.440892098500626e-16 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 32 2026E Own | PASS | warning | -0.3694019153241668 | -0.3694019153241668 | 0.0 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 32 2027E Own | PASS | warning | 0.2367557243541338 | 0.23675572435413356 | -2.498001805406602e-16 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 32 2026E Treasury | PASS | warning | -0.1147483747197648 | -0.11474837471976479 | 1.3877787807814457e-17 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 32 2027E Treasury | PASS | warning | -0.2229699510978549 | -0.22296995109785533 | -4.440892098500626e-16 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 51 2025A | PASS | warning | -0.2151751618207394 | -0.2151751618207387 | 6.938893903907228e-16 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 51 2026E Own | PASS | warning | -0.07285567640117718 | -0.07285567640117763 | -4.440892098500626e-16 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 51 2027E Own | PASS | warning | 0.01523598452736885 | 0.015235984527368407 | -4.423544863740858e-16 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 51 2026E Treasury | PASS | warning | 0.3674766902441291 | 0.36747669024412866 | -4.440892098500626e-16 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| Regression 51 2027E Treasury | PASS | warning | -0.8283221505624583 | -0.8283221505624586 | -3.3306690738754696e-16 | Pinned workbook vs new model / 2026-12-29 | Changed inputs require decomposition; no forced target |
| RPF full debt trajectory | PASS | critical | 12 | 12 | 0 | https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56653_1777987/RPF-dez26.pdf / 2026-12-29 |  |
| Debt dynamic 2027 | PASS | critical | 4.898210735586488 | 4.898210735586481 | -7.105427357601002e-15 | Conditional simulation, no stock-flow adjustment / 2027 |  |
| Debt dynamic 2028 | PASS | critical | 4.332432988277247 | 4.332432988277234 | -1.3322676295501878e-14 | Conditional simulation, no stock-flow adjustment / 2028 |  |
| Debt dynamic 2029 | PASS | critical | 4.524511298102354 | 4.524511298102333 | -2.042810365310288e-14 | Conditional simulation, no stock-flow adjustment / 2029 |  |
| Debt dynamic 2030 | PASS | critical | 4.725105395062556 | 4.725105395062537 | -1.9539925233402755e-14 | Conditional simulation, no stock-flow adjustment / 2030 |  |
| Debt dynamic 2031 | PASS | critical | 4.934592826370746 | 4.934592826370729 | -1.7763568394002505e-14 | Conditional simulation, no stock-flow adjustment / 2031 |  |
| Debt dynamic 2032 | PASS | critical | 5.153367877786195 | 5.153367877786181 | -1.4210854715202004e-14 | Conditional simulation, no stock-flow adjustment / 2032 |  |
| Debt dynamic 2033 | PASS | critical | 5.38184231571762 | 5.381842315717588 | -3.197442310920451e-14 | Conditional simulation, no stock-flow adjustment / 2033 |  |
| Debt dynamic 2034 | PASS | critical | 5.620446162227253 | 5.620446162227236 | -1.687538997430238e-14 | Conditional simulation, no stock-flow adjustment / 2034 |  |
| Debt dynamic 2035 | PASS | critical | 5.869628504394967 | 5.869628504394947 | -2.042810365310288e-14 | Conditional simulation, no stock-flow adjustment / 2035 |  |
| Debt dynamic 2036 | PASS | critical | 6.129858339565203 | 6.129858339565168 | -3.552713678800501e-14 | Conditional simulation, no stock-flow adjustment / 2036 |  |
| Medium-term stabilizing primary | PASS | critical | 3.9901477832512313 | 3.9901477832512318 | 4.440892098500626e-16 | Real effective cost 6%, real GDP 1.5%, debt 90% / 2026-12-29 |  |
| Funding identity proposal | PASS | critical | 2171.2 | 2171.2 | 0.0 | Original PAF and note scenario / 2026-12-29 |  |
| Funding identity congress | PASS | critical | 2149.2 | 2149.2 | 0.0 | Original PAF and note scenario / 2026-12-29 |  |
| Funding identity treasury | PASS | critical | 2181.7999999999997 | 2181.7999999999997 | 0.0 | Original PAF and note scenario / 2026-12-29 |  |
| Funding identity ifi | PASS | critical | 2219.4999999999995 | 2219.4999999999995 | 0.0 | Original PAF and note scenario / 2026-12-29 |  |
| Funding identity forecast | PASS | critical | 2262.4669999999996 | 2262.4669999999996 | 0.0 | Original PAF and note scenario / 2026-12-29 |  |
| Maturity aggregate | PASS | warning | 2074.6 | 2074.5 | -0.09999999999990905 | PAF note / 2026-12-29 | Rounded monthly bars |
| December preliminary cash bridge | PASS | warning | -55.590516 | -55.53708000000006 | 0.053435999999940975 | December preliminary archive (rounded Jan-Nov basis) / 2026-12-29 | BRL bn; scenario, not outturn |
| Conditional rolling year-end Own 2026 primary | PASS | critical | -0.29999780494764794 | -0.29999780494764794 | 0.0 | Scenario rollup / 2026-12 |  |
| Conditional rolling year-end Own 2026 struct | PASS | critical | -0.18764127812093223 | -0.18764127812093223 | 0.0 | Scenario rollup / 2026-12 |  |
| Conditional rolling year-end Own 2026 demand | PASS | critical | -1.0185764049311405 | -1.0185764049311405 | 0.0 | Scenario rollup / 2026-12 |  |
| Conditional rolling year-end Own 2027 primary | PASS | critical | -0.4999999999999997 | -0.4999999999999997 | 0.0 | Scenario rollup / 2027-12 |  |
| Conditional rolling year-end Own 2027 struct | PASS | critical | -0.4243970024750658 | -0.4243970024750658 | 0.0 | Scenario rollup / 2027-12 |  |
| Conditional rolling year-end Own 2027 demand | PASS | critical | -1.033812389458509 | -1.033812389458509 | 0.0 | Scenario rollup / 2027-12 |  |
| Conditional rolling year-end Treasury 2026 primary | PASS | critical | -0.5650132081009686 | -0.5650132081009686 | 0.0 | Scenario rollup / 2026-12 |  |
| Conditional rolling year-end Treasury 2026 struct | PASS | critical | -0.4422948187253342 | -0.4422948187253342 | 0.0 | Scenario rollup / 2026-12 |  |
| Conditional rolling year-end Treasury 2026 demand | PASS | critical | -1.4589087715764468 | -1.4589087715764468 | 0.0 | Scenario rollup / 2026-12 |  |
| Conditional rolling year-end Treasury 2027 primary | PASS | critical | 0.05460750853242357 | 0.05460750853242357 | 0.0 | Scenario rollup / 2027-12 |  |
| Conditional rolling year-end Treasury 2027 struct | PASS | critical | -0.21932486762747888 | -0.21932486762747888 | 0.0 | Scenario rollup / 2027-12 |  |
| Conditional rolling year-end Treasury 2027 demand | PASS | critical | -0.6305866210139882 | -0.6305866210139882 | 0.0 | Scenario rollup / 2027-12 |  |
