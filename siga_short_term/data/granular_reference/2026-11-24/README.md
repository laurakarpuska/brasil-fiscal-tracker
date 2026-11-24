# Referência granular RTN — 24/11/2026

Não é um nowcast SIGA. A taxonomia de 39 rubricas está definida; a base disponível permite construir 25 rubricas de pagamentos/repartição e 3 grupos de receitas (28 componentes) desde 2008. Os demais detalhes de receita permanecem sem observação; nenhuma distribuição proporcional. Todas as 1.350 identidades conferidas (6 por mês, 225 meses). Valores em R$ milhões correntes. Fonte: RTN setembro/2026, abas 1.1/1.2 e 1.5, arquivos congelados no repositório.

Teste cronológico de 36 meses, out/2023–set/2026: em cada origem, informação até t−2, métodos mesmos para 5 e 28 componentes (sazonal, mudança aditiva mediana 3 meses, crescimento mediano 3 meses com salvaguarda para razões fora [0.5,2] ou valores não positivos). Ajustes de caixa medianas dos 12 meses anteriores separadas para repartição/despesa. Teste retrospectivo de dados revisados, não vintages. A comparação é de **granularidade dos benchmarks sazonais RTN**, não valida o uso de informação SIGA contemporânea. Não se escolheu método usando o resultado de outubro. 

- 28_components / seasonal: RMSE 38.45 bi; MAE 22.01 bi; viés -0.75 bi.
- 28_components / additive3: RMSE 37.13 bi; MAE 23.41 bi; viés -0.53 bi.
- 28_components / growth3: RMSE 37.74 bi; MAE 24.40 bi; viés -1.83 bi.
- 5_components / seasonal: RMSE 38.45 bi; MAE 22.01 bi; viés -0.75 bi.
- 5_components / additive3: RMSE 37.64 bi; MAE 24.27 bi; viés -0.60 bi.
- 5_components / growth3: RMSE 39.11 bi; MAE 25.19 bi; viés -1.67 bi.

Reprodução: `node siga_short_term/scripts/build_granular_reference.mjs siga_short_term/config/granular_reference_2026-11-24.json /tmp/rtn-granular-new`. Código central executado com arquivos reais do GitHub, CLI não executada localmente neste ambiente. 
