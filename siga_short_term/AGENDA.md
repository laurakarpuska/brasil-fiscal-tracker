# Agenda de pesquisa

Atualizada em 23/11/2026.

## Concluído nesta etapa

- Repositório e destino confirmados: `laurakarpuska/brasil-fiscal-tracker/siga_short_term`.
- Documentação oficial do Siga e fontes de conciliação Tesouro identificadas.
- Alvo e modelo definidos no [documento de metodologia](docs/metodologia.md).
- Piloto de combustíveis transcrito de fonte publicada, com datas e natureza dos valores preservadas.
- Ferramentas iniciais para descoberta de recursos e validação de arquivo normalizado implementadas.
- Limitações de acesso registradas. A extração tabular própria permanece pendente.

## Sequência de execução

| Ordem | Entrega | Condição para considerar concluída |
| --- | --- | --- |
| 1 | Exportação estreita do piloto 2026 | Arquivo real, filtros, unidade, última atualização e corte registrados; total conferido no próprio portal |
| 2 | Pagamentos e RAP mensais de 2023–2026 | Fluxo mensal distinguido de acumulado; códigos e origem dos RAP preservados; lacunas identificadas |
| 3 | Base Tesouro valor pago e RTN | Arquivos reais baixados e últimas competências verificadas nas células; rubricas e unidades auditadas |
| 4 | Mapeamento para RTN | Classificação por ano e componente; conciliação das diferenças de cobertura, calendário e registro |
| 5 | Benchmark sazonal por componente | Validação por origem móvel, incluindo anos/mês fora da amostra; registro da informação disponível |
| 6 | Primeira estimativa corrente | Receitas, transferências e despesas com fonte e corte compatíveis, residual explicado e incerteza mensurada |
| 7 | Postergação de pagamentos | Comparação 2026 × 2023–25 no mesmo ponto do calendário, separando obrigações e estágio orçamentário |
| 8 | Integração anual | Soma de realizados e meses previstos, ponte para o cenário do repositório e explicação de revisões |

## Primeiras perguntas empíricas

1. Quanto da surpresa do RTN mensal já aparece no Siga e com qual antecedência?
2. Em quais componentes a diferença Siga–RTN é pequena e estável?
3. A desaceleração dos pagamentos aparece também no empenho/liquidação, ou apenas no caixa?
4. Qual parcela do saldo é compromisso liquidado, qual é RAP e qual obrigação precisa de fonte externa ao orçamento?
5. O padrão de 2026 permanece diferente após controlar sazonalidade, calendário de benefícios, precatórios e eventos?

## Limites ainda abertos

- Não foi identificada API pública documentada do Siga. A primeira rota é exportar uma consulta delimitada pelos instrumentos oficiais.
- Não há evidência de versões históricas intramensais disponíveis. Preservar snapshots a partir da primeira coleta; testes sobre dados revisados devem ser identificados.
- Ainda precisamos conferir cabeçalhos reais, valores de classificação e identificação das rubricas nos arquivos correntes.
- A diferença entre autorizado e pago não é o estoque total de obrigações; a diferença liquidado–pago exige perímetro compatível.
- Não fixar a última competência pelos nomes dos arquivos nem tratar data da pesquisa como data dos dados.

## Condição para divulgar a primeira projeção

Ter pelo menos a exportação corrente, receita e transferências atualizadas, histórico conciliado suficiente para comparar com o benchmark e um registro das rubricas/eventos ainda sem cobertura. Até lá, divulgar apenas pesquisa, referências observadas e cenários claramente condicionais.
