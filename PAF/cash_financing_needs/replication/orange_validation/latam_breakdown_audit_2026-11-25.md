# LatAm presentation: cash interest split audit — 2026-11-25
Supersedes the interpretation of 2025 broad interest vs 2027 PAF-share scenario as a declining time series. Keep the orange total and accrued carrying cost unchanged. The split remains a provisional classification-based scenario, not a contractual forecast.

## Executed raw-data check
Recovered frozen brazil_gfn_handoff.zip from Library and reprocessed original ND CSV (Latin-1, semicolon, Brazilian numeric format), filtering Carteira=MERCADO, excluding Interna/Contratual to approximate DPF scope. GND2 = interest and charges; GND6 adjustment codes {469074,46907203,46907603,46907703,46917603,46907202,46907602,46907702}; remaining GND6 = principal. ND monthly observations end June 2026. BRL bn:
| Period | GND6 ex-adjustment | GND2 | adjustment | ND service |
|---|---:|---:|---:|---:|
| 2025 H1 |604.037967|134.336566|113.826768|852.201301|
| 2025 H2 |360.138910|120.794392|135.894228|616.827530|
| 2025 FY |964.176877|255.130957|249.720996|1469.028830|
| 2026 H1 |517.961622|185.354553|139.170721|842.486896|

GND2 H1 YoY +38.0%; GND2 plus adjustment +30.8%; total -1.1%. ND metadata explicitly cash. RMD adjusted service FY25 1463.37112219558; H1 2026 840.817812. ND minus RMD 5.657708 / 1.669084 bn respectively, primarily external scope/residual. No exact allocation verified; for stacking only, amortization is an explicitly labeled residual, not pure observed principal.

## Scenario formulas
GDP (BRL bn) 12738.5656 / 13667.1 / 14533.4; primary deficits (% GDP) 0.43 observed / 0.40 / 0.60 working assumptions. S25=1463.37112219558 observed RMD; S26=1588.829791 observed Jan-Sep +125.391550 Q4 book calendar proxy; S27=1882.019004 RMD Sep26 book maturities (not full contractual payments).
For 2025 J=255.130957; A=249.720996 (observed budget GND2 and adjustment).
2026 H2 residual service=1714.221341-840.817812=873.403529. Use 2025 H2 observed ND category shares for remaining service (Jshare=120.794392/616.827530=0.1958317133; Ashare=135.894228/616.827530=0.2203115480). J26=185.354553+873.403529*Jshare=356.394662; A26=139.170721+873.403529*Ashare=331.591605. Hold these 2026 projected annual shares fixed for 2027: J27=391.280584; A27=364.049663. No contract-level 2027 forecast. Alternative PAF26 interest share 381.2/1571.8=24.2524% yields 3.14% GDP for 2027, but comparability with GND2 or GND2+adjustment is not established. PAF26 p7 and p18 rechecked; excludes future same-year issues and discretionary early redemption.
Amortization excluding indexation=P=S-J-A (explicit balancing residual); broad interest proxy=J+A; narrow interest=J; narrow amortization=S-J. GFN=100*S/GDP+primary. 
| % GDP | 2025A | 2026E | 2027E |
|---|---:|---:|---:|
| Amortization excluding adjustment (residual) |7.524546|7.508799|7.752410|
| GND2 |2.002823|2.607683|2.692285|
| Monetary/FX adjustment |1.960354|2.426203|2.504917|
| Broad cash interest proxy |3.963177|5.033886|5.197203|
| Narrow amortization incl adjustment (residual) |9.484900|9.935002|10.257327|
| Service |11.487723|12.542685|12.949613|
| Primary deficit |0.43|0.40|0.60|
| GFN |11.917723|12.942685|13.549613|
| Accrued carrying cost |6.907824|7.846872|8.151022|

2027 rise in projected interest is mechanical under constant 2026E share, not independent evidence of future evolution. Both scenarios show higher interest than 2025; actual H1 2026 also rises. No causal attribution to LFT or identification of unpaid current-period interest. The broad classification includes monetary/FX adjustment (explicit FX adjustment negligible in FY25) and charges; not a verified exact nominal coupon/discount/interest split. Do not call it a measured lifetime cash-interest measure or harmonized LatAm data. 2026-27 GDP and primary assumptions not reconfirmed; forecast service uses incomplete book maturities (2027 partial contractual sensitivity 14.32% GFN). Primary consolidated vs market DPF perimeter remains mixed. 
Sources: original handoff ZIP (ND and RMD), [2026 PAF](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/53716_1714806/PAF_2026.pdf), [ND metadata](https://www.tesourotransparente.gov.br/ckan/dataset/a95da98c-a4ab-46d5-aadb-3bb270377b85/resource/e493a494-ee39-4269-ab7e-a7cc859cf9cc/download/Metadados---Execucao-Orcamentaria-e-financeira-da-Divida-Publica-Federal-por-ND.pdf), [Chamber study 16/2025](https://www2.camara.leg.br/orcamento-da-uniao/estudos/2025/Estudon16_2025DividaPublicaConciliacaoLOA_EstatisiticasDepMauroBenevides.pdf) p24. No new raw data or automated forward model. Use explicit provisional labels in any presentation.