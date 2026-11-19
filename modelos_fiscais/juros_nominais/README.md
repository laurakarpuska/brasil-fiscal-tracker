# Juros nominais do setor público: modelo em 12 meses / PIB

## Pergunta
Projetar a despesa nominal de juros do setor público consolidado em % do PIB (NFSP), com Selic, IPCA e câmbio, distinguindo o exercício de custo da DPF em [primario_e_divida](../../primario_e_divida/README.md).

## Indicador correto
**BCB SGS 5760: juros nominais acumulados em 12 meses como % do PIB** é a variável dependente. A série de juros mensais **SGS 4616** é apenas fonte auxiliar para reconstruir e validar o acumulado em 12 meses. A primeira versão do modelo usava o fluxo de um mês anualizado e estava desalinhada com o conceito das projeções fiscais; está substituída (não comparar os R² das versões como se fossem o mesmo modelo).

As janelas móveis se sobrepõem em 11 meses. Por isso, a especificação principal explica a **diferença interanual** do indicador de 12 meses e das variáveis explicativas; uma regressão em níveis é mantida somente como benchmark. Mesmo a diferença interanual pode exibir erros autocorrelacionados: os erros-padrão convencionais não são robustos, e os betas não são causais.

### Modelos

- **Principal:** mudança em 12 meses nos juros nominais 12m/PIB ~ mudança da Selic média 12m defasada + mudança no IPCA 12m defasada + variação cambial em 12m defasada.
- **Benchmark:** nível dos juros nominais 12m/PIB ~ Selic média de 12 meses + IPCA 12m + variação cambial em 12 meses.

Trata-se de regressão exploratória, não de decomposição contábil. Mais à frente: participações Selic / IPCA / prefixados da DPF, custo dos swaps, juros de ativos e refinanciamento; testar estabilidade estrutural e predição fora da amostra antes de projetar 2027–28.

## Séries e execução

- BCB SGS **4189** Selic anualizada mensal; **13522** IPCA em 12 meses; **3696** média mensal USD/BRL; **4382** PIB nominal em 12 meses, R$ milhões; **4616** juros NFSP mensais, R$ milhões; **5760** juros NFSP 12m/PIB.
- [Script de extração](build_drivers.R) gera `data/drivers_history.csv` (histórico oficial); [checagem de drivers](check_inputs.R); [estimação](estimate.R); [GitHub Actions](../../.github/workflows/estimate-nominal-interest.yml) executa os scripts e disponibiliza CSVs no artifact.

A primeira execução [#2](https://github.com/laurakarpuska/brasil-fiscal-tracker/actions/runs/44593171362) foi bem-sucedida para o **modelo antigo (fluxo mensal anualizado)**, com 299 meses baixados, 295 observações ajustadas, R² ajustado 0,235. Esse R² **não descreve o modelo corrigido**. O novo código de variável dependente foi publicado em 19/11/2026; seus coeficientes e resultados dependem de uma nova execução do workflow.

Nenhuma projeção 2027–28 sai automaticamente da regressão, pois ainda requer trajetórias mensais explícitas para Selic, IPCA, câmbio e PIB nominal. Os juros de **9,1% (2026), 8,8% (2027), 8,5% (2028)** permanecem hipóteses de trabalho, não estimativas do modelo.

## Atenção

- A série NFSP consolidada **não corresponde** ao custo contratual da DPF. O BCB exclui desvalorização cambial direta da dívida externa no conceito de juros, mas swaps e outros efeitos entram.
- Checar mudanças de classificação, outliers, COVID, mudanças estruturais, autocorrelação e desempenho fora da amostra antes de aplicar betas.

## Especificação principal revisada: juros acumulados em 12 meses / PIB (19/11/2026)

**Decisão:** variável dependente oficial é a série BCB SGS **5760**, juros nominais do setor público consolidado acumulados em 12 meses em % do PIB. A regressão anterior sobre o fluxo mensal anualizado (`estimate.R`) passa a ser apenas benchmark e não deve determinar a projeção fiscal. A regressão principal está em [`estimate_rolling12.R`](estimate_rolling12.R).

- Regressão em níveis: `juros_12m_PIB ~ juros_12m_PIB_lag12 + Selic_media_12m + IPCA_12m_media_12m + variacao_log_cambio_12m`.
- As médias de Selic e IPCA são calculadas com 12 observações mensais. O câmbio é a variação logarítmica entre t e t-12, em %. O lag **12** da dependente reduz a persistência mecânica de usar a defasagem de apenas um mês sobre janelas sobrepostas.
- Erros-padrão HAC Newey-West com 11 defasagens corrigem parte da autocorrelação causada pela janela móvel. Coeficientes não devem ser interpretados causalmente.
- `results/rolling12/betas_hac11.csv` contém os parâmetros; `fitted_12m.csv` os ajustes; `diagnostics.csv` e `holdout_conditional.csv` a checagem dos últimos 36 meses contra benchmark do lag de 12 meses.
- **O holdout é condicional às variáveis macro efetivamente observadas**, e não uma previsão genuinamente em tempo real: projeções ex ante exigem caminhos futuros para Selic, IPCA, câmbio e PIB, com vintages coerentes. Não inserir os betas no Year Ahead até avaliar estabilidade e precisão, inclusive crise, swaps e dívida.
- O workflow produz arquivos como **artefatos do Actions**, sem commits automáticos de dados. O cenário de juros NFSP/PIB 9,1/8,8/8,5 permanece independente até revisão documentada.

## Resultados efetivamente executados — 19/11/2026

Run GitHub Actions [#44594754157](https://github.com/laurakarpuska/brasil-fiscal-tracker/actions/runs/44594754157) concluiu com sucesso e **gravou os arquivos no repositório** (caminho `data/drivers_history.csv` e `results/`). Fonte observada até setembro/2026.

| Especificação | n | R² ajustado | Diagnóstico |
|---|---:|---:|---|
| Variação anual dos juros acumulados em 12 meses | 273 | 0,503 | SE originais OLS; não usar significância sem HAC |
| Nível de 12 meses, sem lag dependente (benchmark) | 285 | 0,658 | SE originais OLS; janela sobreposta |
| Nível de 12 meses com dependente defasada 12 meses e erros HAC(11) | 275 | 0,632 | **Holdout condicional de 36 meses: RMSE 1,606 pp vs 0,839 pp para baseline y(t-12)** |

Na especificação HAC em nível: Selic média dos últimos 12 meses beta **0,209 pp do PIB por 1 pp da Selic** (HAC SE 0,035); IPCA média beta −0,010 (HAC SE 0,059); variação cambial 12m beta 0,0179 (HAC SE 0,0107). **Estatísticas preditivas insatisfatórias**: o modelo em nível perde do benchmark simples na amostra reservada, mesmo usando regressoras macro realizadas. R² histórico é insuficiente para escolher a projeção. Não traduzir coeficientes em elasticidades estruturais ou revisão automática dos 8,8% e 8,5%.

Os outputs auditáveis estão em [`results/rolling12/`](results/rolling12/) e [`results/`](results/); os dados efetivos estão em [`data/drivers_history.csv`](data/drivers_history.csv). Próxima melhoria prioritária: modelos de variação anual com HAC, janelas de treinamento móveis, quebras estruturais e benchmark forte fora da amostra; depois alimentar a projeção com a trajetória da Selic, IPCA e câmbio.
