# Agenda: histórico longo e regressão simples

Atualizada em **23/11/2026** após a aquisição direta do Siga e a extensão RTN. A [página principal](README.md) reúne os modelos e resultados.

## Concluído

- **BCB:** 14 séries oficiais, originais e hashes; fiscal mensal do Governo Federal + BCB desde fev/1991, resultados em 12 meses/% do PIB desde dez/1991.
- **Siga direto, despesa:** captura de todas as 3.234 linhas do universo `LOA - Despesa Execução.unx`; 311 meses civis, jan/2001–nov/2026. A classificação EOF de 2001–2009 é não informada e não foi imputada.
- **Despesa classificável:** jan/2010–out/2026, 202 meses anteriores ao mês corrente; novembro parcial. Fechamento formal não observado e unidade `BRL_inferred` permanecem explícitos.
- **Metadados da despesa:** SIAFI, frequência diária, atualização em 19/11/2026. O objetivo do universo menciona início em 2002, embora a consulta devolva 2001; ambas as observações foram preservadas.
- **Verificação de 2010:** consulta anual independente com 116 linhas; totais mensais coincidem com o genérico. Reclassificação de R$ 110.138,96 inferidos entre primário e não informado documentada.
- **Receita direta de 2026:** 49 linhas, janeiro–novembro, bruta, dedução assinada, líquida, esfera e classificação primária/financeira. Novembro parcial; atualização em 19/11/2026.
- **Regressões Siga direto:** quatro especificações e persistência, 189 meses comuns, jan/2011–set/2026; avaliação cronológica dos últimos 24 meses e exercício para outubro.
- **RTN:** 357 meses oficiais, jan/1997–set/2026, receita, despesa, primário e reconciliação; ponte estimada em 345 meses. Valor Pago desde 2008 também preservado.
- **Referências anteriores:** piloto Ipea de 96 meses, sensibilidade classe 7, benchmark BCB de 417 pares e seis pontos IFI de 2022 mantidos separados. Planilhas IFI adicionais não forneceram nova série mensal total comparável.

## Próximas entregas

| Prioridade | Entrega | Condição de conclusão |
| --- | --- | --- |
| 1 | História de receita direta | Consultar universos anuais de execução observados desde 2004; verificar calendário, unidade e identidade bruta + dedução = líquida |
| 2 | Ponte para saldo primário | Conciliar repartição, deduções, operações intraorçamentárias, caixa e perímetro com RTN |
| 3 | Metadados e exportação | Confirmar unidade no dicionário, obter export nativo e evidência de fechamento; preservar a captura atual |
| 4 | Classificação de 2001–2009 | Consultas anuais ou outras dimensões com mapeamento fiscal justificado; verificar RAP de 2001 |
| 5 | Teste de antecipação | Preservar novas fotografias e calendário de divulgação; avaliar versões existentes antes do BCB |
| 6 | Componente nominal | Investigar juros e informação financeira antecipada, comparando sempre com persistência |
| 7 | Estabilidade | Examinar erros mensais, subperíodos e concentração de pagamentos em janelas comuns |

## Decisões metodológicas

O alvo principal é Governo Federal + Banco Central; o consolidado BCB inclui entidades fora da execução federal. A convenção é **saldo, superávit positivo**, e o modo principal usa **12 meses/% do PIB**.

Despesa primária ampla Siga inclui transferências ainda não conciliadas: é indicador explicativo, não despesa líquida RTN ou resultado primário. A receita líquida Siga também não é automaticamente líquida de repartição: em 2026 ela se aproxima da receita total RTN.

Manter bases e versões separadas. Não concatenar Ipea tratado com Siga direto nem preencher classificações ausentes com RTN. Histórico revisado permite avaliação retrospectiva, mas não reconstrói a informação disponível no passado.

Nenhuma atualização automática foi agendada. Os cenários anuais dos demais módulos permanecem independentes deste exercício.
