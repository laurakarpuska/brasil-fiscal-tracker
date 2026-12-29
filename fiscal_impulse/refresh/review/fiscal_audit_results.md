# Fiscal publication gate — 2026-12-29

**BLOCKED**: 6 critical failures; 2 pending releases.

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
| BNDES detailed data coverage | FAIL | critical | 2026-11 | 2026-09 |  | https://dadosabertos.bndes.gov.br/dataset/102e89ec-836a-4ae0-acc7-74ac2a804c1c/resource/179950b8-b504-4cc7-b0db-9c9eed99e9ba/download/desembolsos-mensais.csv / 2026-11 | 770 MB transaction-level file aggregated by cash disbursement month. No Oct or Nov detailed data. |
| BNDES September YTD benchmark | PASS | warning | 135900 | 135903.65116529 | 3.6511652900080662 | https://dadosabertos.bndes.gov.br/dataset/102e89ec-836a-4ae0-acc7-74ac2a804c1c/resource/179950b8-b504-4cc7-b0db-9c9eed99e9ba/download/desembolsos-mensais.csv / 2026-09 | Exact sum versus published rounded 135.9bn |
| ANP 2026 selected Union royalty coverage | FAIL | critical | Verified target-month observation | failed |  | https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/pg/royalties-uniao/royalties-uniao-2026.csv/@@download/file / 2026-11 | 2026 selected Union series not listed on ANP open-data page; no substitution of total royalties. |
| RFB source text 253.923 | PASS | critical | published token | 253.923 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 242.634 | PASS | critical | published token | 242.634 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 3.605 | PASS | critical | published token | 3.605 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 19.384 | PASS | critical | published token | 19.384 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 22.000 | PASS | critical | published token | 22.000 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| RFB source text 8.000 | PASS | critical | published token | 8.000 |  | https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-nov-2026.pdf / 2026-11 |  |
| IFI gross/net classification | PASS | critical | 27.5 | 27.5 | 0.0 | IFI RAF119 p29 / 2026-11 | Rounding and overlap; RFB 22 vs IFI 11 not additive |
| Precatório basis distinction | PASS | warning | 13.6 | 12.8 | -0.7999999999999989 | Existing classifications / 2026-11 | Structural IFI vs identified cash; do not count both in one measure |
| Dividend reconciliation | FAIL | critical | RTN confirmed annual amount | 54.005043 |  | CGU archive through Dec 23 versus own 32.2 / 2026-12-29 | Direct Union lines imply provisional 21.805bn above old full-year proxy; reconcile before changing house forecast |
| Treasury 2027 carryover | FAIL | critical | Cash payment allocation | Unallocated zero |  | RPF vs IFI RAF119 / 2026-12-29 | IFI projects BRL21bn in January; RPF no new credits does not establish no cash payments |
| Historical SPE 2024 itemized bridge | FAIL | critical | 0 | 12.008 | 12.008 | Prior audit / SPE benchmark / 2026-12-29 | BRL bn unclassified aggregate vs itemized gap; preserve old results pending reconciliation |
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
