# Outubro de 2026: nominal e dívida líquida em % do PIB

**Corte: 23/11/2026. Horizonte: outubro de 2026.** A referência de trabalho para o setor público consolidado é **saldo nominal de −9,4893% do PIB, acumulado em 12 meses**, e **DLSP de 70,2939% do PIB, estoque no fim de outubro**. A dívida usa uma ponte com o nominal previsto e ajuste patrimonial esperado igual a zero. A especificação que estima esse ajuste pelo câmbio observado produz **69,6215% do PIB**.

Adotamos **70,3%** como primeira referência estatística: a ponte sem ajuste e o AR(1) chegam a valores próximos e tiveram os menores erros de dívida consolidada no teste recente. **69,6%** fica como sensibilidade explícita ao modelo de ajustes. Esta decisão de apresentação usa a comparação retrospectiva; não constitui validação independente de uma seleção de modelo. O script preserva todas as especificações e não seleciona automaticamente uma vencedora.

**Informação adicional de primário:** a [prévia corrente de cerca de R$ 52 bilhões](previa_primario_outubro.md) substitui a persistência como leitura da execução primária de outubro. Mantendo juros, demais setores e ajustes constantes, a ponte com a prévia Ipea levaria o nominal consolidado a −9,3740% e a dívida sem ajuste a 70,1785%. Essa sensibilidade fica separada dos modelos estimados nesta nota, porque o nominal AR(1) + Siga não contém primário como componente explícito.

## 1. Projeções e perímetros

| Indicador | Governo Federal + BCB | Setor público consolidado |
| --- | ---: | ---: |
| Nominal observado em setembro, 12 meses/% PIB | −8,6600 | −9,5200 |
| **Nominal previsto em outubro, AR(1) + Siga, 12 meses/% PIB** | **−8,5695** | **−9,4893** |
| Saldo nominal de outubro implícito na previsão, R$ bilhões | −61,5234 | −83,9297 |
| Dívida líquida observada em setembro, estoque/% PIB | 61,5500 | 70,0000 |
| **Dívida líquida em outubro, ponte sem ajuste, estoque/% PIB** | **61,7131** | **70,2939** |
| Dívida líquida em outubro, AR(1), estoque/% PIB | 61,8837 | 70,2793 |
| Dívida líquida em outubro, ponte com ajuste pelo câmbio, estoque/% PIB | 60,9730 | 69,6215 |

Nominal usa a convenção **saldo, superávit positivo**: −9,4893 significa déficit de 9,4893% do PIB. Dívida líquida positiva representa um estoque de passivos líquidos. **Somente o nominal é somado em 12 meses.** Para a dívida, o numerador é o estoque no fim do mês e o denominador é o PIB corrente dos últimos 12 meses, conforme o [manual fiscal BCB, pp. 36–39](https://www.bcb.gov.br/ftp/infecon/Estatisticasfiscais.pdf).

O consolidado é o perímetro da DLSP total. Cada ponte usa nominal e dívida do mesmo perímetro. O Siga descreve a execução federal; no consolidado é um indicador parcial, sem representar toda a execução dos governos regionais e estatais. O novo exercício conserva a projeção nominal de Governo Federal + BCB anteriormente publicada.

Fontes dos cálculos: [previsões](../data/forecast_nominal_debt/2026-11-23/forecasts.csv), [decomposição](../data/forecast_nominal_debt/2026-11-23/debt_bridge_components.csv), [resumo e hashes](../data/forecast_nominal_debt/2026-11-23/summary.json), [painel fiscal BCB](../data/bcb/bcb_monthly.csv) e [painel de dívida](../data/bcb_debt/2026-11-23/monthly.csv).

## 2. Dados e histórico

| Variável | Governo Federal + BCB | Consolidado | Unidade / cobertura recebida |
| --- | --- | --- | --- |
| Nominal mensal | SGS4573 | SGS4583 | NFSP em R$ milhões; GC fev/1991–set/2026; consolidado dez/2001–set/2026 |
| Nominal em 12 meses | SGS5717 | SGS5727 | NFSP em % PIB; GC dez/1991–set/2026; consolidado nov/2002–set/2026 |
| Dívida líquida em reais | SGS4468 | SGS4478 | Estoque em R$ milhões; GC fev/1991–set/2026; consolidado dez/2001–set/2026 |
| Dívida líquida/PIB | SGS4503 | SGS4513 | Estoque/% PIB; GC jan/2002–set/2026; consolidado dez/2001–set/2026 |
| PIB de 12 meses | SGS4382 | SGS4382 | R$ milhões; disponível até out/2026 |
| Dólar compra, fim do mês | SGS3695 | SGS3695 | Unidade monetária corrente/US$; recebida desde fev/1953, R$/US$ desde jul/1994 |

As histórias longas ficam preservadas. A comparação de modelos utiliza **189 meses comuns, jan/2011–set/2026**, porque o Siga primário classificável começa em 2010 e exige soma de 12 meses e uma defasagem. Não estendemos a amostra com classificações imputadas ou séries de outro perímetro.

A nova coleta de dívida está em [bcb_debt/2026-11-23](../data/bcb_debt/2026-11-23/README.md), com seis séries, JSON originais, metadados, data real de aquisição, hashes e reprodução offline. Há **595 verificações** de estoque/PIB contra a razão oficial, todas com diferença inferior a 0,005 p.p., compatível com o arredondamento publicado.

Foram preservadas as diferenças entre início de catálogo e primeira observação recebida. Por exemplo, a SGS4503 não entregou dez/2001. A cobertura consolidada segue o perímetro sem Petrobras e Eletrobras, retroativo a dez/2001 no [catálogo oficial](https://dadosabertos.bcb.gov.br/dataset/4513-divida-liquida-do-setor-publico--pib---total---setor-publico-consolidado).

**Diferença de publicação:** a [nota BCB de 29/10/2026](https://www.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/202610_Texto_de_estatisticas_fiscais.pdf) informa déficit nominal consolidado de 9,51% do PIB em setembro. A fotografia SGS5727 usada aqui tem 9,52%. Conservamos ambas as fontes e não atribuímos uma causa não verificada para a diferença.

## 3. Regressão nominal

O indicador Siga é a soma em 12 meses de Pago + RP Pago primários amplos, esferas fiscal e seguridade, dividida pelo PIB SGS4382. Os reais inferidos da captura são convertidos para milhões. A classificação e as limitações de unidade e fechamento são as do [piloto direto](piloto_siga_direto.md).

Para cada perímetro, a especificação usada na ponte é:

\[
\widehat y_t=\widehat\alpha+\widehat\rho y_{t-1}+\widehat\beta x_t.
\]

`y` é saldo nominal em 12 meses/% PIB e `x` é despesa Siga em 12 meses/% PIB. Estimamos também Siga isolado, AR(1), AR(1) + Siga defasado e persistência. Os [coeficientes](../data/forecast_nominal_debt/2026-11-23/coefficients.csv) incluem erros-padrão HAC/Bartlett com 11 defasagens, sem interpretação causal.

No consolidado, a equação da amostra completa é:

\[
\widehat y_t=0{,}565615+0{,}964118\,y_{t-1}-0{,}037215\,x_t.
\]

Para outubro, `y(set) = −9,52` e `x(out) = 23,554101`, produzindo `ŷ(out) = −9,489347`. O ganho incremental no teste é pequeno; o modelo depende fortemente do último nominal observado.

### Comparação nominal no consolidado

RMSE em pontos percentuais do PIB. Teste out/2024–set/2026, 24 previsões de um passo.

| Modelo | Previsão out/2026 | RMSE | MAE |
| --- | ---: | ---: | ---: |
| Siga isolado | −7,9340 | 1,2859 | 1,2670 |
| AR(1) | −9,5108 | 0,3718 | 0,2585 |
| AR(1) + Siga do mês | −9,4893 | 0,3652 | 0,2558 |
| AR(1) + Siga defasado | −9,5482 | 0,3744 | 0,2644 |
| Persistência | −9,5200 | 0,3725 | 0,2575 |

AR(1) + Siga do mês reduz o RMSE em **1,94%** frente à persistência no consolidado. Em Governo Federal + BCB, o ganho permanece **6,57%**, com RMSE 0,3444 contra 0,3686. Essas diferenças não demonstram ganho estatisticamente significativo nem antecipação em tempo real.

## 4. Da previsão nominal ao estoque de dívida

Seja `G_t` o PIB nominal de 12 meses em R$ milhões, `N_t` o saldo nominal mensal com superávit positivo, `D_t` a dívida líquida em R$ milhões e `A_t` o ajuste entre estoques e fluxos. Primeiro recuperamos o fluxo de outubro compatível com a previsão de 12 meses:

\[
\widehat N_t=\frac{\widehat y_t}{100}G_t-\sum_{j=1}^{11}N_{t-j}.
\]

Os onze fluxos da soma são observados e anteriores ao mês previsto. Depois:

\[
\widehat D_t=D_{t-1}-\widehat N_t+\widehat A_t,
\qquad
\widehat d_t=100\frac{\widehat D_t}{G_t}.
\]

O saldo nominal mensal **previsto** entra na ponte, inclusive no teste histórico. Usar o nominal realizado do próprio mês nessa etapa produziria uma avaliação artificialmente favorável. Os resultados de outubro não contêm alvo fiscal observado, pois as séries recebidas terminam em setembro.

No consolidado, os onze saldos nominais de nov/2025 a set/2026 somam **−R$ 1.193,560 bilhões**. A previsão de −9,489347% aplicada ao PIB de **R$ 13.462,356 bilhões** implica nominal mensal de **−R$ 83,930 bilhões**. É uma conversão da regressão de 12 meses; não foi estimada uma regressão independente para o fluxo mensal.

### Duas hipóteses para o ajuste

**Ponte sem ajuste:** `Â_t = 0`. É um benchmark transparente para o valor esperado do resíduo; não afirma que os ajustes efetivos serão zero.

**Ponte com câmbio:** calculamos nos meses de treinamento `A_t = D_t − D_(t−1) + N_t` e estimamos:

\[
100\frac{A_t}{G_t}=a+b\log\left(\frac{e_t}{e_{t-1}}\right)+u_t.
\]

`e` é a taxa de **compra no fim do mês, SGS3695**, escolhida pela convenção do [manual BCB, p. 10](https://www.bcb.gov.br/ftp/infecon/Estatisticasfiscais.pdf). SGS3696 é venda no fim do mês e fica como dado auxiliar; SGS3698 é venda média. Não houve escolha entre compra e venda por desempenho.

No consolidado, os coeficientes são `a = −0,016130` e `b = −14,471681`. A passagem de R$ 5,1803 para R$ 5,4206 por dólar implica `Δlog(e) = 0,045344` e ajuste previsto de **−0,672327 p.p. do PIB**, ou **−R$ 90,511 bilhões**.

O resíduo `A` reúne câmbio, paridades externas, reconhecimento de dívida, privatizações e outros fatores. A regressão com dólar é uma aproximação estatística desse conjunto; o coeficiente não mede diretamente a carteira cambial do setor público. A sensibilidade de 69,6% depende dessa aproximação.

### Decomposição da DLSP consolidada de outubro

| Componente | Contribuição / nível em p.p. do PIB |
| --- | ---: |
| DLSP oficial de setembro | 70,000000 |
| Diferença de arredondamento: estoque/PIB menos razão oficial | +0,002712 |
| Novo denominador PIB de 12 meses | −0,332299 |
| Déficit nominal mensal previsto | +0,623440 |
| **DLSP prevista sem ajuste** | **70,293853** |
| Ajuste estimado pela regressão com câmbio | −0,672327 |
| **DLSP prevista com ajuste cambial** | **69,621526** |

O estoque previsto é **R$ 9.463,209 bilhões** sem ajuste e **R$ 9.372,698 bilhões** com o ajuste estimado. Os números completos, em R$ milhões e p.p., estão na [decomposição reproduzível](../data/forecast_nominal_debt/2026-11-23/debt_bridge_components.csv).

## 5. Avaliação da dívida e uso da previsão

| Modelo | Out/2026 consolidado | RMSE consolidado | MAE consolidado | RMSE Governo Federal + BCB |
| --- | ---: | ---: | ---: | ---: |
| Persistência | 70,0000 | 0,5349 | 0,4525 | 0,5286 |
| AR(1) da razão dívida/PIB | 70,2793 | 0,4222 | 0,3527 | 0,3944 |
| Passeio aleatório com tendência média | 70,1694 | 0,4477 | 0,3737 | 0,4290 |
| Ponte nominal, ajuste zero | 70,2939 | 0,4170 | 0,3167 | 0,4287 |
| Ponte nominal, ajuste previsto pelo câmbio | 69,6215 | 0,4752 | 0,3781 | 0,4651 |

A ponte sem ajuste reduz o RMSE consolidado em **22,05%** frente à persistência. AR(1) tem desempenho próximo. A ponte cambial melhora a persistência em **11,17%**, mas tem erro maior que as duas primeiras alternativas. No perímetro federal, AR(1) teve o menor erro de dívida; a tabela de projeções mantém as duas pontes para que seus conceitos sejam comparáveis entre perímetros.

No consolidado, a média de observado menos previsto é +0,0191 p.p. na ponte sem ajuste e +0,0024 p.p. na cambial. O menor viés da segunda não implica maior precisão: seu MAE e RMSE são maiores. As métricas completas, inclusive viés, estão no resumo reproduzível.

A diferença entre 70,3% e 69,6% é **sensibilidade a especificação**, não intervalo de confiança. Não calculamos intervalo de previsão a partir do erro-padrão dos coeficientes nem tratamos RMSE como cobertura probabilística.

O procedimento usa treino crescente de **165 a 188 meses**, sempre estritamente anterior à observação avaliada, nos mesmos 24 meses para todos os modelos. PIB, Siga e câmbio contemporâneos entram como informação condicionante observada. As séries são revisadas: isso não comprova que todos os insumos estivessem disponíveis na data histórica de cada previsão. O mesmo bloco de teste já foi examinado na etapa nominal anterior, portanto não é uma validação final independente da escolha de modelos.

O próximo resultado observado permitirá iniciar uma avaliação prospectiva desta fotografia. O [calendário BCB](https://www.bcb.gov.br/estatisticas/notas_calendario?modalAberto=Acesso_antecipado_estatisticas) agenda as estatísticas fiscais de outubro para **30/11/2026, 11h30**. Este exercício é de um passo para outubro; as premissas anuais pertencem aos seus módulos específicos.

## 6. Reprodução

A partir da raiz do repositório, com Python 3.10+ e NumPy:

```bash
python siga_short_term/scripts/download_bcb_debt.py \
  --as-of 2026-11-23 \
  --from-bundle siga_short_term/data/bcb_debt/2026-11-23 \
  --out /tmp/bcb_debt_rebuild

python siga_short_term/scripts/estimate_nominal_debt.py \
  --as-of 2026-11-23 \
  --forecast-month 2026-10 \
  --allow-inferred-brl --allow-unconfirmed-month-close \
  --out /tmp/nominal_debt_rebuild

python -m unittest discover -s siga_short_term/tests -v
```

Usar pastas novas em `--out`. Os parâmetros Siga reconhecem hipóteses exploratórias de unidade e fechamento; não certificam metadados ausentes. A captura parcial de novembro fica excluída.

O diretório de resultados contém amostra, coeficientes, ajuste na amostra, **480 previsões de teste**, **20 previsões de outubro** e **100 decomposições das pontes**. O arquivo `fitted.csv` é ajuste dentro da amostra completa, distinto de `holdout.csv`. A procedência registra os hashes dos insumos e scripts. O [manifesto de dívida](../data/bcb_debt/2026-11-23/manifest.json) conserva a aquisição real dos dados originais.

**Crédito:** Banco Central do Brasil — SGS e Manual de Estatísticas Fiscais; SIGA Brasil — Senado Federal, Consultoria de Orçamentos e Prodasen. Modelos e cálculos: este projeto.
