# Siga Brasil: captura plurianual por Resultado EOF

**3.234 linhas capturadas diretamente da interface pública**, em
23/11/2026 às 19:39:04 UTC. Universo `LOA - Despesa Execução.unx`, revisão 11,
pasta `Universos/Universos_Gabinetes`, pelo
[acesso livre](https://www8.senado.leg.br/dwweb/autoLogon.html).
Fonte: **SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen)**.

A consulta não aplicou filtros e contém cinco objetos: `Ano/Mês (2009/12)`,
`Esfera (Cod/Desc)`, `Resultado EOF (Cod/Desc)`, `Pago` e `RP Pago`.
`source_row` é a numeração original da grade, preservada na captura.
O JSON contém todas as linhas de 1 a 3.234, sem lacunas ou duplicações.
Ele é uma captura pela interface de acessibilidade, **não um CSV/Excel
original exportado**. As ações de download não produziram arquivo local.

## Cobertura disponível e amostra utilizável

| Recorte | Cobertura observada | Uso |
| --- | --- | --- |
| Janeiro/2001–dezembro/2009 | 108 meses, com valores monetários e EOF indisponível | Arquivado; colunas primárias ficam vazias, sem imputar zero. |
| Janeiro/2010–outubro/2026 | **202 meses consecutivos** com categorias primárias identificadas | Candidato a regressão retrospectiva de despesa primária ampla. |
| Novembro/2026 | Mês da captura, em andamento | Mantido e marcado `current_partial_month`; excluído da estimação. |
| Períodos especiais | 235 linhas `AAAA/00` e uma linha `2013/13`, todas zeradas | Preservados em arquivo próprio; não são meses civis. |

São **311 meses civis contínuos** no arquivo mensal. O confronto com a base RTN
adquirida cobre 201 meses, janeiro/2010–setembro/2026. A coluna
`classification_available` indica existência de categorias primárias observadas,
sem certificar a exatidão do perímetro fiscal.

O universo genérico não fornece o objeto `Status Fechamento Mês` nesta consulta.
Por isso, meses anteriores à captura recebem
`past_calendar_month_status_unavailable`, nunca `closed`. Uma consulta separada
de metadados, capturada em 23/11/2026 às 19:50:15 UTC, informou **atualização
em 19/11/2026**, fonte **SIAFI** e periodicidade **DIÁRIO**. Essa data é do
universo e não certifica fechamento mensal nem o último dia efetivo de cada
observação. O objetivo literal é **“Despesas executados desde 2002”**, embora
a consulta de dados tenha retornado meses civis desde 2001; preservamos essa
discrepância, sem alterar o original ou descartar os dados observados.
A unidade permanece **`BRL_inferred`**:
a escala é consistente com a consulta independente de 2010 e o RTN, mas falta
confirmação explícita do metadado dos objetos. Nenhum deflator foi aplicado.

## Classificação e precisão

O primário amplo soma `Pago + RP Pago` nas esferas fiscal (`F`) e seguridade
(`S`), com EOF **1, 2, 3, 6, 7, 8 ou 9**, após conferir o código e o rótulo.
EOF 0 é financeiro. Os dois rótulos históricos do código 7 são preservados.
Não foram observados os códigos 4/5. Categorias não informadas, não aplicáveis,
rótulos não reconhecidos e esferas fora de F/S ficam em `unknown`.

**RP Pago é pagamento de restos a pagar**; EOF é uma classificação orçamentária.
Não foram aplicadas exclusões específicas de transferências, operações
intraorçamentárias ou outros ajustes fiscais. O agregado não reproduz
automaticamente a despesa exata do Governo Central no RTN.

Todos os cálculos usam `Decimal`. Os textos e os dois dígitos decimais exibidos
pela interface permanecem no detalhe. **17 linhas têm valores negativos** e
foram mantidas. Para avaliar cobertura, usa-se a soma de `abs(Pago) + abs(RP Pago)`:
valores não classificados podem se compensar. Em 2013, por exemplo, seu total
líquido é zero, mas suas magnitudes somam R$ 672.558,04 inferidos.
O maior percentual mensal não classificado desde 2010 é **0,000304743282%**
da magnitude total capturada. A pequena parcela não é imputada ao primário.

## Resultado EOF versus RP SIAFI

O [manual SIOP](https://www1.siop.planejamento.gov.br/siopdoc/doku.php/faq:alteracoes-orcamentarias)
identifica EOF como RP Atual no SIAFI e o distingue do RP de Lei. Isso não prova
que o antigo objeto `RP SIAFI` do Siga seja idêntico a um deles.
O [tutorial oficial da Fazenda, p. 14](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/relatorios-do-prisma-fiscal/tutoriais/tutorial-despesas-contigenciaveis.pdf)
descreve especificamente o campo EOF no Siga. A
[lista oficial de verificação do PLOA 2026, item 26](https://www1.siop.planejamento.gov.br/siopdoc/lib/exe/fetch.php/ploa%3Aquantitativo%3Alista_de_verificacao_do_quantitativo_ploa-2026.pdf)
utiliza o conjunto de RP 1/2/3/6/7/8/9 nos orçamentos fiscal e da seguridade.
Fontes, contextos históricos e limites estão em `classification_sources.json`.

A comparação independente de **2010 fecha exatamente o total geral e o
financeiro em cada um dos 12 meses**. O primário EOF soma
R$ 797.156.934.926,93 inferidos, **R$ 110.138,96 abaixo** da consulta anterior
por RP SIAFI. O valor não classificado aumenta na mesma quantia. As diferenças
concentram-se em RAP pago de janeiro, maio e junho. Portanto, preservamos os
dois objetos e vintages; não forçamos igualdade entre classificações.

O confronto RTN usa a aba 1.5, Valor Pago, da
[série histórica de setembro/2026](https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn/2026/9).
Compara separadamente despesa e despesa mais repartição de receita, sem somar
subcontas novamente. A proximidade numérica não certifica equivalência fiscal.

## Arquivos

- `siga_all_ui_capture.json`: original preservado byte a byte.
- `siga_expense_universe_metadata.json`: consulta original dos metadados, também preservada byte a byte.
- `manifest.json` e `diagnostics.json`: proveniência, definições, hashes e conferências.
- `rows.csv`: todas as 3.234 linhas, com rótulos, valores exibidos e decimais.
- `special_periods.csv`: as 236 linhas fora dos meses civis.
- `monthly.csv`: meses, grupos primário/financeiro/não classificado, cobertura e unidade.
- `yearly_coverage.csv` e `yearly_perimeter.csv`: cobertura e valores por ano e esfera.
- `comparison_2010.csv`: confronto com a consulta independente por RP SIAFI.
- `rtn_comparison.csv`: confronto mensal com o RTN Valor Pago.
- `classification_sources.json`: fontes oficiais para interpretar os objetos.

SHA256 do original:
`41e844a31a13c822af5670c54c5b44cef25326d8bbbe9891ad71ed234eadf6f5`.

Reprodução a partir da raiz do repositório, com a biblioteca padrão do Python:

```bash
python siga_short_term/scripts/process_siga_multiyear_ui.py \
  --capture siga_short_term/data/siga_direct/multiyear_2026-11-23/siga_all_ui_capture.json \
  --old-2010 siga_short_term/data/siga_direct/2010/siga_monthly.csv \
  --rtn siga_short_term/data/rtn/2026-09/rtn_value_paid_monthly.csv \
  --metadata siga_short_term/data/siga_direct/multiyear_2026-11-23/siga_expense_universe_metadata.json \
  --out siga_short_term/data/siga_direct/multiyear_2026-11-23
python -m unittest discover -s siga_short_term/tests -p test_process_siga_multiyear_ui.py -v
```

A seleção para regressão deve manter explícitas a unidade inferida, a ausência
do status de fechamento e a abrangência orçamentária. Não há concatenação com
Ipea ou RTN. Anos anteriores a 2010 podem ser investigados com GND e outros
classificadores em nova consulta; isso exige um mapeamento fiscal próprio,
sem distribuir os valores não informados por hipótese.
