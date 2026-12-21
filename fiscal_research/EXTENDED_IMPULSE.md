# Impulso fiscal ampliado

![Impulso fiscal ampliado](results/extended_impulse/extended_impulse.png)

## Como ler

Valores em p.p. do PIB, com sinal positivo para expansão. A série cobre 1998–2025. O gráfico separa a contabilidade do orçamento, a referência estrutural da SPE e os cenários de crédito. As linhas do terceiro painel têm transmissão hipotética.

| Camada | Cálculo e cobertura |
|---|---|
| Observado | Menos a variação anual do primário do governo central, em proporção ao PIB efetivo. |
| Ciclo de atividade | Ajuste próprio com hiato HP trimestral, elasticidade da receita de 1,00 e gasto acíclico. |
| Não recorrentes | Variação dos eventos líquidos identificados pela SPE. A correção é somada ao impulso ajustado. |
| Commodities e estrutural | A SPE publica o resultado estrutural com ajustes de atividade, petróleo, minério de ferro e não recorrentes. A série própria não separa o efeito de commodities. O estrutural da SPE é uma referência independente, em % do PIB potencial. |
| Crédito e parafiscal | Variação dos desembolsos anuais totais do Sistema BNDES em relação ao PIB, multiplicada por 0,89 como cenário de resposta do investimento. O crédito inclui operações sem subsídio. |
| Subsídio residual | Somente 2025. Atribuição parcial do OSU, com pesos hipotéticos para política, transmissão e sobreposição. Os demais anos ficam sem estimativa. |
| Quase fiscal | Operações de bancos públicos, garantias e operações do banco central podem gerar riscos ou transferências fiscais. Falta uma série de custo incremental líquido comparável. Não há acréscimo autônomo ao agregado. |

## Ponte e convenções

Se B é o primário observado, C a receita cíclica estimada e N a receita líquida de eventos não recorrentes, todos como proporção do PIB efetivo, o impulso observado é −ΔB. O impulso ajustado pelo ciclo é −ΔB + ΔC. O proxy sem não recorrentes é −ΔB + ΔC + ΔN. Não inclui ajuste próprio de commodities.

As variações de N usam dois anos da mesma edição da SPE. Até 2023, usa-se a planilha de 2024. Para 2024 e 2025, usa-se o boletim de 2025. Por isso a sequência de impulsos não equivale necessariamente à diferença de níveis de uma única edição. O recorte e as revisões da SPE podem diferir da série BCB. A comparação com o estrutural da SPE inclui também diferenças de denominador, método e cobertura. Não se interpreta a diferença como efeito puro de commodities.

Para crédito, somamos 0,89 × Δ(L/Y) ao impulso em unidades consistentes. A resposta estimada na literatura se refere ao investimento, com horizonte próprio. A razão entre sua transmissão ao produto e a do orçamento é assumida igual a 1,00. A variação de desembolsos não identifica um choque de oferta. O cenário não é uma estimativa causal do PIB. Veja [parâmetros e estudos](INTEGRATED_IMPULSE.md).

Em 2025 o custo creditício do OSU subiu R$ 29,15 bi. A ponte de método é −R$ 4,99 bi e a atribuição parcial ao custo de oportunidade é R$ 20,10 bi. O saldo de R$ 14,04 bi contém fatores não identificados. Aplicamos hipoteticamente 0,50 para política, 0,50 para transmissão e descontos de 0,50 em cada etapa de sobreposição. O acréscimo resultante é cerca de 0,01 p.p. do PIB. A auditoria está em [PARAFISCAL_AGGREGATE.md](PARAFISCAL_AGGREGATE.md).

## O que fica fora da soma

- Gastos tributários já afetam a arrecadação do primário. O estoque de renúncias estimadas no demonstrativo não representa um choque discricionário adicional.
- Subsídios financeiros e creditícios do OSU têm conceitos e registros distintos. Parte dos programas já aparece no orçamento ou no crédito. O custo de oportunidade não identifica uma decisão nova de política.
- Empréstimos do Tesouro a bancos públicos são operações financeiras. O principal, o subsídio implícito e a variação do crédito ao tomador não devem ser somados. Garantias são passivos contingentes e exigem informação sobre perdas esperadas, pagamentos e sobreposição.
- Operações monetárias ordinárias do BCB ficam fora. Para estimar um canal quase fiscal específico, é preciso identificar a transferência ou risco assumido e seu contrafactual.

A [base do OSU](../fiscal_impulse/data/osu_subsidies_annual.csv) contém níveis de gastos tributários e subsídios financeiros e creditícios para monitoramento. Essas séries não são parcelas adicionais do impulso. A cobertura de crédito do BNDES é mais ampla que a de crédito subsidiado.

## Resultado de 2025

| Componente | p.p. do PIB efetivo |
|---|---:|
| Observado | +0,07 |
| Correção de atividade | −0,06 |
| Ajustado por atividade | +0,02 |
| Correção por não recorrentes | −0,75 |
| Proxy estrutural sem commodities | −0,73 |
| Crédito, cenário 0,89 | +0,17 |
| Subsídio residual hipotético | +0,01 |
| Proxy ampliado condicional | −0,56 |

Os totais usam a precisão integral. A SPE reporta impulso estrutural de −1,15 p.p. do PIB potencial em 2025. O proxy ampliado não representa um impulso estrutural completo nem incorpora um valor identificado para operações quase fiscais.

## Fontes e reprodução

[Série anual e componentes](results/extended_impulse/annual_bridge.csv) · [Gráfico vetorial](results/extended_impulse/extended_impulse.svg) · [Nota metodológica da SPE](https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural/notas-metodologicas/nota-metodologica-rfe-2024-2023-_final.pdf/@@download/file) · [Boletim SPE 2025](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf/@@download/file)

Na raiz, execute `OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/extended_impulse.py`. Valores ausentes são mantidos vazios no CSV. As fontes e parâmetros de cada bloco estão documentados nas notas de [metodologia](METHODOLOGY.md) e [crédito](INTEGRATED_IMPULSE.md).
