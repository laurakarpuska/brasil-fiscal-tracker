# Juros nominais: regressão exploratória e inputs de cenário

**Objetivo:** explicar/nowcastar juros nominais do **setor público consolidado** (BCB SGS 4616) usando Selic, IPCA, USD/BRL e persistência, com dados mensais e hipóteses para 2027–28. **Não confundir** com o custo efetivo contratual da DPF no [exercício de curva](../../primario_e_divida/README.md), que tem outra cobertura.

## Fontes e contexto

- [BCB SGS 4616](https://dadosabertos.bcb.gov.br/dataset/4616-nfsp-sem-desvalorizacao-cambial---fluxo-mensal-corrente---juros-nominais---total---setor-publi): juros mensais consolidados, R$ milhões.
- [BCB SGS 5760](https://dadosabertos.bcb.gov.br/dataset/5760-nfsp-sem-desvalorizacao-cambial--pib---fluxo-acumulado-em-12-meses---juros-nominais---total---): série de validação, juros 12m/PIB.
- [Tesouro RMD](https://www.tesourotransparente.gov.br/temas/divida-publica-federal/relatorio-mensal-da-divida): composição da DPF por indexador, vencimentos e custo médio.
- [Premissas do exercício de curva arquivado](../../primario_e_divida/data/inputs/assumptions.csv): custo efetivo anual **12,7605% (2027)** e **13,4354% (2028)**; são *benchmarks condicionais*, não projeções da NFSP.

A composição da DPF não esgota os juros da NFSP: BCB, swaps cambiais, ativos, dívida subnacional e efeitos patrimoniais importam. O BCB exclui a desvalorização cambial direta da dívida externa da série de juros, mas swaps podem afetá-la. Não atribuir ao coeficiente de câmbio o impacto contábil da reavaliação da DBGG.

## Execução

```bash
Rscript modelos_fiscais/juros_nominais/estimate.R drivers_monthly.csv
```

`drivers_monthly.csv` deve conter mês `YYYY-MM`, `selic_pct_pa`, `ipca_12m_pct`, `usdbrl`, `nominal_gdp_12m_brl_bn`, histórico e cenário até 2028. Sem esses inputs verificados, o script **falha em vez de inventar betas**. Saídas: `results/betas.csv`, `in_sample.csv` e `monthly_projection.csv`. A regressão é autorregressiva com sazonalidade e defasagens; **os coeficientes não são elasticidades causais**.

**Status:** script publicado, mas ainda não executado; não há betas estimados nem previsão resultante. É necessário importar histórico macro, fazer backtest com janelas móveis, conferir estabilidade e reconciliar previsões anuais com os juros NFSP/PIB. Um modelo mais estrutural deveria usar participação LFT/IPCA/prefixado, custo de refinanciamento, swaps e ativos remunerados.

## Hipóteses de trabalho do Year Ahead

Juros NFSP/PIB 2026 9,1%; 2027 8,8%; 2028 8,5%. Esses números são **inputs de cenário** a serem confrontados com a regressão, não resultados estimados. Selic 2027 estável e 2028 queda de 200bps (nível exato e calendário ainda a informar); câmbio, IPCA e PIB nominal precisam de série de projeção da equipe.

## Execução automatizada e pendências (19/11/2026)

- [GitHub Actions: Estimate nominal interest (R)](../../.github/workflows/estimate-nominal-interest.yml) executa `check_inputs.R` e `estimate.R`, publica `betas.csv`, `in_sample.csv` e `monthly_projection.csv` como artefatos **somente após execução bem-sucedida**.
- A entrada obrigatória é `modelos_fiscais/juros_nominais/drivers_monthly.csv` com histórico contínuo e cenário até 2028. O arquivo `drivers_template.csv` é apenas um modelo e não contém observações suficientes.
- **Não foram executadas regressões neste turno:** o runtime não tem R instalado e a base macro mensal necessária ainda não foi preenchida. Nenhuma elasticidade estimada está disponível; não usar valores ilustrativos como betas.
- A validação atual verifica integridade básica dos drivers, mas **não substitui backtest fora da amostra**, avaliação de estabilidade dos coeficientes, nem a conciliação com juros de 12 meses do BCB.
- O workflow é manual (`workflow_dispatch`) ou acionado por mudança nos inputs/código; não realiza commit automático de resultados.
