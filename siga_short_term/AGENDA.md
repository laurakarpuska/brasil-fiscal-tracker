# Agenda: projeção bottom-up pela execução do Siga

Atualizada em **23/11/2026** após correção do objetivo: construir primeiro a previsão própria por receitas, transferências e despesas. Os modelos agregados e prévias externas têm papel auxiliar. A [página principal](README.md) distingue entregas concluídas e etapas pendentes.

## Insumos e benchmarks concluídos

- **BCB:** 14 séries oficiais, originais e hashes; fiscal mensal do Governo Federal + BCB desde fev/1991, resultados em 12 meses/% do PIB desde dez/1991.
- **Siga direto, despesa:** captura de todas as 3.234 linhas do universo `LOA - Despesa Execução.unx`; 311 meses civis, jan/2001–nov/2026. A classificação EOF de 2001–2009 é não informada e não foi imputada.
- **Despesa classificável:** jan/2010–out/2026, 202 meses anteriores ao mês corrente; novembro parcial. Fechamento formal não observado e unidade `BRL_inferred` permanecem explícitos.
- **Metadados da despesa:** SIAFI, frequência diária, atualização em 19/11/2026. O objetivo do universo menciona início em 2002, embora a consulta devolva 2001; ambas as observações foram preservadas.
- **Verificação de 2010:** consulta anual independente com 116 linhas; totais mensais coincidem com o genérico. Reclassificação de R$ 110.138,96 inferidos entre primário e não informado documentada.
- **Receita direta de 2026:** 49 linhas, janeiro–novembro, bruta, dedução assinada, líquida, esfera e classificação primária/financeira. Novembro parcial; atualização em 19/11/2026.
- **Regressões Siga direto:** quatro especificações e persistência, 189 meses comuns, jan/2011–set/2026; avaliação cronológica dos últimos 24 meses e exercício para outubro.
- **RTN:** 357 meses oficiais, jan/1997–set/2026, receita, despesa, primário e reconciliação; ponte estimada em 345 meses. Valor Pago desde 2008 também preservado.
- **Dívida líquida e câmbio BCB:** seis séries adicionais, originais e metadados. Estoque federal desde fev/1991; DLSP consolidada desde dez/2001; razões estoque/PIB verificadas em 595 observações. Câmbio compra e venda de fim de mês preservados, compra SGS3695 usada no modelo.
- **Benchmarks de nominal e dívida:** regressões agregadas e pontes de estoque, com dados/histórico preservados. Não derivam de um primário bottom-up próprio. [Nota](docs/nominal_divida_liquida.md).
- **Prévias externas:** Ipea e Conof documentados exclusivamente para comparação; nenhum valor externo é entrada ou meta do modelo próprio. [Nota](docs/previa_primario_outubro.md).
- **Referências anteriores:** piloto Ipea de 96 meses, sensibilidade classe 7, benchmark BCB de 417 pares e seis pontos IFI de 2022 mantidos separados. Planilhas IFI adicionais não forneceram nova série mensal total comparável.

## Entrega principal em construção

| Prioridade | Entrega | Condição de conclusão |
| --- | --- | --- |
| 1 | Execução detalhada de outubro | Receitas por natureza; despesas por ação, natureza, UO, EOF e atributos necessários ao de–para; soma confere com consulta total |
| 2 | Classificação fiscal | Mapear cada linha aos blocos receita, repartição ou despesa; manter ambiguidades visíveis e impedir dupla contagem |
| 3 | Pontes contábeis por componente | Conciliar Valor Pago com Pagamento Efetivo, identificar intraorçamentárias e extras Siafi, estimar apenas ajustes identificados |
| 4 | Primário bottom-up próprio | Somar componentes observados/projetados com memória de cálculo e informar cobertura e sensibilidade de cada ajuste |
| 5 | Nominal e dívida coerentes | Acrescentar juros BCB compatíveis, demais perímetros e ajustes patrimoniais à projeção própria |
| 6 | Histórico comparável mais longo | Ampliar extração granular e receita anual desde 2004; avaliar pontes e benchmarks em amostras comuns |
| 7 | Versões e informação disponível | Preservar snapshots e comparar com resultados posteriormente publicados; confirmar unidade/fechamento/exportação |

## Decisões metodológicas

A construção começa no primário mensal do Governo Central em conceito RTN, acima da linha. A ponte ao Governo Federal + BCB vem depois e mantém ajustes separados. O consolidado exige acrescentar explicitamente outros perímetros. A convenção é **saldo, superávit positivo**.

Primeiro construir os fluxos mensais em reais. Depois somar doze fluxos para primário/nominal e dividir pelo PIB de doze meses. Dívida é estoque no fim do mês, sem soma de estoques. Juros pagos do orçamento não substituem automaticamente juros BCB por competência.

Benchmarks agregados não ocupam a posição de previsão própria. Uma conta aritmeticamente correta ou uma prévia externa próxima do resultado não valida o modelo que ainda não foi construído. A comparação externa deve ocorrer após produzir o resultado a partir das fontes e regras escolhidas.

Despesa primária ampla Siga inclui transferências ainda não conciliadas: é indicador explicativo, não despesa líquida RTN ou resultado primário. A receita líquida Siga também não é automaticamente líquida de repartição: em 2026 ela se aproxima da receita total RTN.

Manter bases e versões separadas. Não concatenar Ipea tratado com Siga direto nem preencher classificações ausentes com RTN. Histórico revisado permite avaliação retrospectiva, mas não reconstrói a informação disponível no passado.

Nenhuma atualização automática foi agendada. Os cenários anuais dos demais módulos permanecem independentes deste exercício.
