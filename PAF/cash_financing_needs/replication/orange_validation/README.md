# Orange series: executed reconciliation, 2026-11-25

## Decision
Use RMD 2.9 rows 33+36+37 (sign reversed), not row 32 unadjusted: this removes separately identified domestic exchanges and cancellations. No separate coupon or accrual addition. This is observed debt service in market, inclusive of actual early repayments, not pure ex-ante scheduled GFN. Add rolling consolidated primary deficit (SGS 5793) to rolling service / GDP (SGS 4382). The perimeter mismatch remains explicit.

## New evidence from original inputs
- RMD Sep26 Annex 2.9 note 6 defines current domestic payments as amortization and interest in market, excluding exchanges. Annex 1.3 NTN-C payments Jan/Jul 2025 = 4.193/4.153 BRL bn despite the only outstanding market NTN-C maturing Jan2031 (stock file Dec24 and Jun25). NTN-B payments in Feb/Aug/Nov25 despite no conventional NTN-B maturity in the preceding month stock. Strong evidence coupon payments are included. No separate coupon addition.
- Budget ND metadata explicitly specifies cash basis. Monthly domestic bond service matches RMD within BRL 0.5 million for all 18 months Jan25–Jun26. Annual 2025 domestic bond gap -0.000261 BRL bn; H1 2026 +0.000016 bn. This resolves the main concern about domestic coupon coverage.
- Budget ND 2025 total 1479.443164 vs adjusted RMD 1463.371122. Gap 16.072042 bn: domestic contractual payments absent from RMD 10.414335; external bond gap 0.213737; external contract gap 5.444231; domestic bond gap -0.000261. H1 2026 equivalent gap 3.398597 bn, composed of 1.729512 domestic contracts, 0.105922 external bonds, 1.563147 external contracts, 0.000016 domestic bonds. External residual is located, not fully explained transaction by transaction. Retain RMD as monthly DPF benchmark rather than splice a different perimeter.
- Cancellation in 2025 = 0.000235 BRL bn (0.235 million); earlier note reported wrong unit by factor 1000. 
- 2012 cancellations 105.687 bn, 2021 exchanges 68.249 bn; gross series was not consistently cash-only. Old vs adjusted orange (% GDP): 2012 10.051434 -> 7.856365; 2021 15.942374 -> 15.184485; 2024 12.781724 -> 12.781491; 2025 11.917725 -> 11.917723; Sep26 LTM 13.535436 -> 13.535433. Earlier charts should be regenerated with adjusted orange. Other indicators unchanged for now.
- Older annual domestic budget gaps remain, including 2010, 2016, 2017; 2021 gap is largely exchanges. Annex 1.3 notes identify dividend-linked/circular operations and other cash-impact exceptions. Not automatically removed, not certified. External early redemption row 37 also includes cancellations (note 8); cannot isolate from current annex.

## Executed reproducibility
237 RMD months (Jan07–Sep26), 210 overlap months with ND (Jan09–Jun26). Run.py executed using original four inputs, zipped locally, extracted into fresh temporary directory, rerun from a different working directory; all four output files byte-identical. Python standard library only. GitHub source code published, raw inputs and complete outputs still in downloadable frozen package, not committed. No claim full repo self-contained. ND update semestral, RMD monthly. Forecast remains separate and unvalidated.

## Sources
RMD vintage https://www.tesourotransparente.gov.br/publicacoes/relatorio-mensal-da-divida-rmd/2026/9 (Annexes 1.1, 1.3, 2.9).
ND metadata https://www.tesourotransparente.gov.br/ckan/dataset/a95da98c-a4ab-46d5-aadb-3bb270377b85/resource/e493a494-ee39-4269-ab7e-a7cc859cf9cc/download/Metadados---Execucao-Orcamentaria-e-financeira-da-Divida-Publica-Federal-por-ND.pdf
SGS 4382 and 5793 (https://api.bcb.gov.br/dados/serie/bcdata.sgs.4382/dados?formato=csv and https://api.bcb.gov.br/dados/serie/bcdata.sgs.5793/dados?formato=csv).
IMF MTDS 2019 https://www.elibrary.imf.org/view/journals/005/2019/002/article-A001-en.xml

## Status
Recent domestic cash service validated for operational monitoring; recent total is robust DPF-based proxy, not certified general-government GFN. Keep orange and green separate. No new metrics. Remaining: trace external contractual scope, reconcile older periods, harmonize primary perimeter, distinguish scheduled versus discretionary repayments, validate forecasts, commit all raw inputs and regenerate presentation charts. The main 2025 orange figure is unchanged.