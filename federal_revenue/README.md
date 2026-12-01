# Brazil Federal Revenue Monitor

Status: initial specification; ingestion and charts not yet validated or scheduled.

## Official sources
- Historical XLSX (1970–1993 and 1994–2025): https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/dados-abertos/receitadata/arrecadacao/serie-historica
- Monthly release archive: https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal
- October 2026 report: https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/relatorios/arrecadacao-federal/2026/analise-mensal-out-2026.pdf
- IBGE IPCA, BCB IBC-Br, IBGE labor market and activity, ANP oil royalties/production, Brent and FX.

## Pipeline
Discover official XLSX/PDF links; archive raw immutable files with SHA256, retrieval time, release date and reference month. Inspect layouts before writing adapters; normalize tax codes, nominal BRL million, period, vintage and source. Preserve revisions. Reconcile aggregate = RFB-administered + other agencies; avoid summing parent and child taxes. Use monthly IPCA levels for constant prices; compare with official real growth and flag rounding or missing inflation. Never silently impute actuals. Reconcile monthly reports against historical workbooks. Start with 1994 onward where comparable, retain earlier historical data separately. Bridge to RTN gross/net revenue separately, not by assuming identical coverage.

## Release-day chart pack
1. Monthly real collection: actual vs frozen own forecast, same price base.
2. Real YoY, YTD and trailing 12-month growth (ratio of sums).
3. Seasonally adjusted monthly level and 3m/3m annualized momentum; separately 3-month average YoY. Use documented X13 or validated alternative; flag endpoint revisions.
4. Real trailing 12-month revenue growth versus IBC-Br on comparable growth definitions.
5. Contributions in pp to real YoY by mutually exclusive tax category.
6. IRPJ/CSLL, payroll/IRRF labor, PIS/Cofins, import taxes, IOF.
7. Oil-related revenue, extraordinary measures and recurring revenue; classify only documented amounts, show unclassified residual.
8. Revenue/GDP and bridge to RTN.
9. Forecast errors vs own frozen estimates and timestamped consensus where available.

Output English PNG/SVG charts, PDF pack and CSV release summary. Historical window configurable; include sources, units, vintages, price base and actual/forecast distinction.

## Nowcast (phase 2)
Benchmark seasonal naive and rolling regression by tax group; add labor income, sales/services, imports, oil, FX, tax calendar, policy measures and SIAFI if authorized. Pseudo-real-time expanding-window evaluation against benchmarks; no look-ahead. Store forecast issue time, target period, model version, vintage, point estimate and uncertainty. External proprietary signals are not available to this model.

## Release workflow
Fetch daily with retry and content-hash deduplication; when a new official release is detected, validate, regenerate charts, compare with frozen forecasts, and prepare short English commentary: surprise, drivers, underlying momentum, implications for RTN and annual forecast. Publish only after checks pass. GitHub Actions scheduling remains pending.
