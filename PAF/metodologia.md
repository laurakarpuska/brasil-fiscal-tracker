# Metodologia — financiamento, dívida e primário

Data de corte: **17/11/2026**. Valores em **R$ bilhões**. Fontes identificadas por S01–S07 no [catálogo](sources/README.md).

## 1. Três conceitos que não devem ser intercambiados

- **Serviço da dívida:** principal e juros pagos. É necessário especificar se os valores são dotações orçamentárias, pagamentos de caixa ou vencimentos do estoque inicial.
- **Necessidade de financiamento:** serviço mais demais usos, descontadas as fontes disponíveis que não exigem emissão. O resultado depende do perímetro e das fontes consideradas.
- **Emissão de dívida:** captação necessária também para executar a estratégia de liquidez. Pode superar a necessidade de financiamento se o Tesouro acumular caixa ou ficar abaixo se consumir o colchão.

O exercício cobre o Tesouro/governo central. Não usar os juros líquidos por competência do setor público consolidado como substituto dos juros de caixa do Tesouro; os perímetros, os regimes de registro e os efeitos de swaps cambiais são distintos. Também não se trata apenas de títulos soberanos emitidos no exterior.

## 2. A conta oficial de 2026

S01, pp. 7–8, apresenta:

| Componente | R$ bi | Tratamento |
| --- | ---: | --- |
| Pagamentos da dívida — total publicado | 1.722,1 | Somar |
| Honras de garantias | 6,5 | Somar |
| Outras despesas orçamentárias financiadas por emissão | 336,0 | Somar |
| Recursos orçamentários destinados à dívida, sem emissão | 386,7 | Subtrair |
| **Necessidade líquida de financiamento** | **1.677,9** | **1.722,1 + 6,5 + 336,0 − 386,7** |

Como abertura do serviço, o PAF informa principal em mercado de **1.190,5**, juros em mercado de **381,2**, vencimentos em mercado de **1.571,8** e encargos da carteira do BCB de **150,4**. As parcelas arredondadas diferem em **0,1** dos subtotais publicados. Preservamos esses subtotais; não ajustamos uma linha silenciosamente para fechar a conta.

**Não acrescentar um déficit primário à necessidade líquida de 1.677,9.** A ponte oficial já trata despesas e recursos orçamentários. Seus 336,0 de outras despesas não são uma estimativa isolada do déficit primário. Reexpressar a conta como amortização + juros + déficit exige abrir essas categorias, identificar quais fluxos primários e financeiros já estão incluídos e reconciliar as fontes.

### Limite temporal do PAF

A metodologia do PAF (S01, pp. 18–19) usa os vencimentos do estoque em **31/12/2025**. Não inclui vencimentos e cupons gerados pelas emissões durante 2026 nem recompras, inclusive do Tesouro Direto. Os recursos estimados são entradas do próprio ano, sem incluir automaticamente superávits financeiros de anos anteriores. Portanto, a necessidade publicada no início do ano não é a emissão bruta que será observada ao final do ano.

O principal da carteira do BCB rolado sem caixa não integra captação em mercado. **Os encargos pagos ao BCB permanecem na conta.** Excluir toda a carteira do BCB, incluindo seus juros, subestimaria os desembolsos considerados pelo PAF.

## 3. A ponte a construir para 2027

S02, p. 5, traz **2.658,8 de amortização (GND 6)** e **826,2 de juros e encargos (GND 2)**, totalizando **3.485,0 de serviço orçamentário**. Não é uma necessidade de emissão em mercado.

A conciliação proposta é:

| Linha | Sinal na necessidade | Situação |
| --- | --- | --- |
| Serviço orçamentário: GND 6 + GND 2 | + | 3.485,0 |
| Principal da carteira do BCB rolado sem caixa | − | Pendente; manter juros do BCB |
| Demais ajustes de orçamento para caixa/perímetro/calendário | +/− | Pendente |
| Resultado primário integral | − superávit / + déficit | Cenários separados |
| Outros usos financeiros ainda não contabilizados | + | Pendente |
| Receitas financeiras do ano, sem emissão e fora do primário | − | Pendente |
| **Necessidade antes da gestão do colchão** | = | **Pendente** |
| Variação desejada do colchão de liquidez | + acumulação / − uso | Pendente |
| **Necessidade de emissão** | = | **Pendente** |

O ajuste de orçamento para caixa deve incluir diferenças entre autorização e execução, perímetro e pagamentos de emissões feitas no próprio ano/recompras. O objetivo desta ponte é o **ano-calendário completo**. Isso difere do recorte do estoque inicial do PAF; apresentar os dois lados com o mesmo nome não torna suas bases comparáveis.

O arquivo de hipóteses exige confirmação de `base_temporal_conciliada` antes de produzir um total. Dados ausentes propagam ausência. Um subtotal orçamentário conhecido continua disponível, mas não recebe o nome de necessidade de financiamento.

### Controles contra duplicação

- Não retirar o principal do BCB novamente no ajuste geral de caixa.
- Não somar atualização monetária ao GND 6 quando já estiver incorporada.
- Não deduzir receitas primárias depois de usar o resultado primário: já estão nele.
- Não deduzir uso de caixa acumulado como receita e novamente como redução do colchão.
- Não acrescentar cupons/emissões intranuais novamente se já incluídos na passagem do orçamento para caixa.
- O estoque da carteira do BCB não é sua amortização anual. Não aplicar a participação de 2026 como se fosse informação oficial de 2027.

S06 informa estoques e identificadores de títulos/contratos, mas não fornece a abertura de serviço de 2027 equivalente à tabela de S05. Por isso, a ponte permanece aberta.

## 4. Qual primário usar

O sinal dos dados de entrada é **positivo para superávit e negativo para déficit**. Para financiamento, inverte-se o sinal. Usar o resultado integral, antes de exclusões para cumprimento da meta: excluir uma despesa da aferição da meta não elimina seu pagamento.

| Referência | 2026 | 2027 | Natureza |
| --- | ---: | ---: | --- |
| RARDP 4º bimestre — antes do contingenciamento | −80,9368 | — | Projeção do Executivo |
| RARDP — após entrega do contingenciamento de 13,6454 | −67,2914 | — | **Cálculo nosso condicionado à execução** |
| PLOA 2027 — primário integral | — | +18,6 | Proposta do Executivo; não confundir com a meta de 73,2 |
| IFI — outubro/2026 | −60,3 | −86,1 | Projeção independente do governo central |
| Cenário próprio | Pendente | Pendente | Não inferir uma previsão própria a partir da meta |

PLOA e IFI são alternativas. Trocar somente o primário não transforma os juros e amortizações orçamentários em projeções da IFI. O cenário de primário deve aparecer pelo nome, com as demais hipóteses explícitas.

## 5. Diagnóstico da conta próxima de 19% do PIB

A origem exata da conta citada ainda precisa ser fornecida. Não concluímos que esteja errada. Identificamos, porém, uma combinação que poderia produzir dupla contagem.

S05, p. 50 do PDF, permite calcular os seguintes valores para dívida interna em mercado mais dívida externa, **sem o serviço da carteira do BCB**:

| Componente | R$ bi |
| --- | ---: |
| Principal sem atualização monetária | 1.324,2882 |
| Atualização monetária | 341,2629 |
| Principal com atualização monetária | 1.665,5511 |
| Juros reais e encargos | 480,7569 |
| Juros nominais e encargos, incluindo atualização | 822,0198 |

Duas somas coerentes dão o mesmo serviço de **2.146,3080**:

- 1.324,2882 de principal sem atualização + 822,0198 de juros nominais;
- 1.665,5511 de principal atualizado + 480,7569 de juros reais e encargos.

**Somar 1.665,5511 e 822,0198 contaria a atualização de 341,2629 duas vezes.** Com o PIB de 13.649,13 de S03, isso equivaleria a aproximadamente 12,2% + 6,0%, contendo uma duplicação de 2,5% do PIB.

Esta é uma ilustração de classificação: usa uma estimativa do PLOA original, PIB de uma revisão posterior e exclui juros da carteira do BCB. **Não é uma nova previsão de financiamento para 2026 nem uma validação das parcelas apresentadas pela usuária.** A decomposição original está no [CSV de diagnóstico](data/inputs/diagnostico_ploa2026.csv).

## 6. Conversão para percentual do PIB

Fórmula: `valor em R$ bi / PIB nominal em R$ bi × 100`.

- S03: PIB 2026 de **13.649,13**, grade SPE de 04/09/2026.
- S02: PIB 2027 de **14.782,9**, referência do PLOA.
- S04: PIB 2026 de **13.667,1** e 2027 de **14.533,4**, cenário IFI de outubro.

Converter o PAF de janeiro com o PIB de setembro é possível, mas deve ser rotulado como cálculo com referências temporais distintas. Não é um percentual publicado no PAF nem uma atualização oficial de suas necessidades. Para uma comparação final, escolher e documentar um conjunto consistente de projeções.
