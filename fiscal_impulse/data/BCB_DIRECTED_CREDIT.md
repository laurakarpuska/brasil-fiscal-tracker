# BCB directed-credit source data

Data cut: **4 December 2026**. These series are a separate credit-quantity monitor; neither is added to the BFDI accounting sensitivity.

## Official series

| SGS | Series | Unit and frequency | Archived coverage | Role and limitation |
|---|---|---|---|---|
| [20694](https://dadosabertos.bcb.gov.br/dataset/20694-concessoes-de-credito-com-recursos-direcionados---pessoas-juridicas---financiamento-de-invest) | Concessões de crédito direcionado para investimento por pessoas jurídicas com recursos do BNDES | R$ million; monthly flow of new contracted operations | 2011-03–2026-10 (188 observations) | Quantity monitor for one BNDES-resource corporate investment channel. Concessions are contracted operations; they are not the same as cash disbursements, incremental public support, or net additional credit. |
| [20604](https://dadosabertos.bcb.gov.br/dataset/20604-saldo-da-carteira-de-credito-com-recursos-direcionados---pessoas-juridicas---financiamento-co) | Saldo da carteira de crédito direcionado para pessoas jurídicas com recursos do BNDES | R$ million; end-of-month stock | 2007-03–2026-09 (235 observations) | Outstanding credit stock. Its change combines new loans, amortization, write-offs and other balance movements; it is not a flow of new fiscal stimulus. |

The raw CSV snapshots are direct exports of the BCB's [BCData/SGS JSON API](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20694/dados?formato=json) and [SGS 20604 endpoint](https://api.bcb.gov.br/dados/serie/bcdata.sgs.20604/dados?formato=json). The BCB Open Data Portal classifies both series as monthly and in R$ million; the 20694 series starts in March 2011 and 20604 in March 2007. The archived dates are the latest observations returned by the official API on the data-cut date. There are no duplicated or missing monthly observations within each archived span.

## Derived summary

Annual flows are sums of the monthly 20694 concessions. Full-year GDP shares use the OSU annual nominal-GDP denominator in [osu_subsidies_annual.csv](osu_subsidies_annual.csv). No annual GDP share is calculated for partial 2026. The 20604 stock ratio uses December observations for full years; September 2026 is reported only as a nominal stock and year-over-year nominal growth.

| Period | New concessions | Share of annual GDP | Matching-period nominal change |
|---|---:|---:|---:|
| 2024 | R$64.625bn | 0.5486% | +15.2% y/y |
| 2025 | R$91.823bn | 0.7208% | +42.1% y/y |
| 2026 Jan–Oct | R$69.489bn | — | +5.8% y/y |

The outstanding stock was R$434.847bn in December 2024 and R$482.112bn in December 2025; it was R$496.366bn in September 2026 (+9.2% nominal y/y against September 2025). These are nominal quantities. The 2026 comparison is not deflated and is not annualized.

## Interpretation and maintenance

These data add a directly observed credit-volume dimension to the project, but not a parafiscal *impulse*. The series do not identify why credit changed, what would have happened without public support, how much private lending was displaced, or the demand effect. The 20694 scope is narrower than total BNDES activity; do not describe it as total public or directed credit.

To refresh the snapshots from BCB:

```bash
python fiscal_impulse/scripts/update_parafiscal_credit.py
python fiscal_impulse/scripts/build_parafiscal_credit_monitor.py
```

The first command downloads the latest full series from BCB; the second validates the monthly calendar and rebuilds the annual/partial-year summary and SVG/PNG chart. The source pages publish data under the [Open Data Commons Open Database License](https://opendatacommons.org/licenses/odbl/).
