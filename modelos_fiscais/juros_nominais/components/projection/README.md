# Projeção fiscal 2027–2028

## Cenário base concluído — 19/11/2026

| % do PIB, exceto onde indicado | 2027 | 2028 |
|---|---:|---:|
| **Juros nominais do setor público consolidado** | **9,46** | **9,34** |
| Resultado primário | −0,70 | −0,60 |
| **Resultado nominal** | **−10,16** | **−9,94** |
| Dívida líquida do setor público, fim do ano | 76,73 | 82,03 |
| **Dívida bruta do governo geral, fim do ano** | **88,29** | **93,47** |
| PIB nominal, R$ bilhões | 14.533,4 | 15.457,7 |

Os resultados são projeções condicionais efetivamente calculadas. O primário e o PIB são premissas; juros e dívida líquida são resolvidos conjuntamente. A dívida bruta usa fechamento próprio descrito abaixo. Sinais negativos representam déficits.

O modelo projeta juros ainda elevados apesar da queda da Selic. O crescimento das exposições compensa parte do alívio da taxa; além disso, o grupo de outros juros líquidos torna-se menos negativo. O déficit nominal permanece próximo de 10% do PIB. A trajetória da DBGG parte de **82,5% do PIB em dezembro/2026**, projeção da IFI preservada do projeto, e não de um estoque observado.

## Componentes dos juros

| % do PIB | 2027 | 2028 |
|---|---:|---:|
| Selic | 6,76 | 6,42 |
| IPCA/INPC | 1,71 | 1,76 |
| Prefixados | 1,53 | 1,56 |
| Demais juros líquidos | −0,54 | −0,40 |
| **Total, antes do arredondamento das parcelas** | **9,46** | **9,34** |

A projeção da Selic explica a queda de 0,34 pp nessa parcela entre 2027 e 2028. O aumento dos demais componentes compensa cerca de 0,22 pp, deixando queda de apenas 0,12 pp nos juros totais. São contribuições da simulação, não decomposição causal de política fiscal.

## Premissas utilizadas

| Premissa | 2027 | 2028 | Origem |
|---|---:|---:|---|
| Selic, fim de ano, % a.a. | 12,75 | 11,00 | Focus, mediana agregada em 13/11/2026 |
| Câmbio, fim de ano, R$/US$ | 5,45 | 5,48 | Mesmo Focus |
| IPCA anual | 4,00% | 4,00% | Premissa já arquivada no projeto |
| PIB real | 1,80% | 2,30% | Premissa já arquivada no projeto |
| Crescimento nominal do PIB | 6,3386% | 6,3598% | Níveis de PIB já arquivados |
| Primário consolidado | −0,70% | −0,60% | Cenário arquivado, sem pressão ilustrativa |

O Focus é consenso de mercado compilado pelo BCB; as projeções fiscais deste exercício são nossas. A inflação de 2027 foi mantida em 4%, conforme a premissa original, embora o Focus utilizado traga inflação diferente. Assim, esta é uma combinação explícita das premissas do projeto com o Focus para Selic e câmbio, não reprodução integral do cenário Focus.

Para o fechamento de 2026: PIB nominal de R$13.667,1 bilhões; Selic de 13,75% e câmbio de R$5,40 no fim do ano; dados macro completos de outubro preservados. Novembro/dezembro têm IPCA de 0,35%/0,61% do Focus. O primário de Q4 é uma ponte que mantém o ritmo do déficit de 0,52% do PIB observado nos 12 meses até setembro, distribuído pelos três meses. Isso não constitui projeção do resultado primário de todo o ano de 2026.

A taxa Selic acumulada apenas em parte de novembro não foi tratada como taxa do mês completo. Interpolamos a Selic anual linearmente entre âncoras; PIB de 12 meses e câmbio são interpolados em log. As taxas mensais futuras da Selic e do IPCA são equivalentes compostas das taxas anuais. Os R$40 bilhões de despesa adicional entram apenas no cenário adverso.

## Modelo e fechamento dos estoques

Utilizamos os coeficientes estimados na amostra completa de janeiro/2004 a setembro/2026, documentados no [modelo principal](../README.md). As equações de juros em 12 meses/PIB são aplicadas a dezembro de cada ano. Assim, o numerador corresponde aos juros do ano calendário.

Os juros projetados aumentam o déficit nominal; esse financiamento altera as exposições que determinam os juros. Resolvemos esse sistema por ponto fixo em cada ano. Para distribuir os fluxos dentro do ano, usamos pesos proporcionais à exposição anterior vezes a Selic mensal no componente Selic, exposição anterior para IPCA/prefixados e pesos uniformes no restante. Em 2026, os fluxos observados de janeiro a setembro são preservados, e apenas o valor residual anual é distribuído em Q4.

Essa distribuição mensal é uma hipótese temporal explícita. As equações estimadas são satisfeitas em dezembro; os valores intermediários de 12 meses são somas dos fluxos distribuídos, não previsões adicionais da regressão em cada mês. A inversão direta mês a mês da regressão acumulada foi descartada porque produzia juros prefixados negativos; a ponte anual resolve isso sem piso arbitrário nem mudança dos coeficientes.

A necessidade líquida de financiamento é distribuída entre Selic/IPCA/prefixados nos pesos de setembro/2026, normalizados pela soma dessas exposições: **63,31% / 19,63% / 17,05%**. Esses pesos descrevem a variação das exposições líquidas, não a composição de emissões brutas. As demais posições líquidas ficam constantes em reais, exceto posições cambiais, cujo nocional equivalente em moeda estrangeira é mantido constante e reavaliado pelo câmbio.

$$N_t=N_{t-1}+J^{NFSP}_t-P_t+V^N_t.$$

O primário P é positivo quando há superávit. A reavaliação cambial patrimonial é separada do resultado de swaps já contido nos juros. Os atrasos do modelo em 2028 utilizam valores anteriormente projetados, sem observações futuras.

## Ponte para dívida bruta

Os juros do modelo são líquidos e consolidados. Para projetar juros apropriados à DBGG, mantemos a diferença observada nos últimos 12 meses até setembro/2026:

$$j^{DBGG}_y=j^{NFSP}_y+0{,}508889919\quad\text{pontos do PIB}.$$

O BCB reporta R$1.273,144 bilhões de juros da DBGG nesse período, frente a R$1.204,961 bilhões de juros consolidados líquidos. Usamos o mesmo PIB do modelo para a diferença. A série extraída, o hash e as posições das células estão em [gross_bridge.json](inputs/gross_bridge.json) e [gross_interest_12m_monthly.csv](inputs/gross_interest_12m_monthly.csv).

$$d^B_y=\frac{d^B_{y-1}}{1+g_y}+j^{DBGG}_y-p_y+v^B_y.$$

Nessa equação, as razões são frações. Reavaliamos separadamente o principal cambial bruto observado em setembro/2026, R$507,440 bilhões, mantendo seu nocional equivalente constante. O primário consolidado é usado como aproximação do primário do governo geral, preservando a hipótese do projeto. Os demais ajustes de financiamento, patrimônio e cobertura ficam iguais a zero. A diferença bruta–líquida implícita é mostrada nas saídas, mas seus ativos e ajustes não são modelados individualmente.

**A ponte fixa de juros, a composição marginal e os ajustes nulos são hipóteses de fechamento**, não identidades entre os dois conceitos de dívida nem relações estimadas. Portanto, o resultado da DBGG depende delas e da âncora inicial de 82,5%. A equação antiga com custo de carteira de 12,76%/13,44% é preservada apenas como comparador: dá 88,18%/94,65% do PIB sem os R$40 bilhões. Esse custo não foi utilizado como Selic.

## Sensibilidades

| Juros nominais, % do PIB | 2027 | 2028 |
|---|---:|---:|
| Selic 1 pp abaixo da trajetória base | 8,94 | 8,73 |
| **Base** | **9,46** | **9,34** |
| Selic 1 pp acima da trajetória base | 9,98 | 9,94 |
| Despesa adicional de R$40 bilhões em 2027 | 9,47 | 9,37 |

Os choques de Selic valem para todos os meses de 2027–2028, mantendo os demais caminhos macro constantes. A exposição reage ao financiamento em cada cenário. São sensibilidades condicionais, não intervalos de confiança, e não incluem reações endógenas de inflação, câmbio ou prêmio de risco.

## Reprodução e validação

Na pasta `components`, execute:

```sh
python forecast_components.py
python close_fiscal_projection.py
```

Os inputs e coeficientes salvos permitem reprodução offline. A tabela principal está em [fiscal_projection_base.csv](results/fiscal_projection_base.csv); todos os cenários estão em [fiscal_projection.csv](results/fiscal_projection.csv). `annual.csv` inclui 2026 para juros e DLSP; seus campos de primário/nominal de 2026 são apenas a ponte anualizada identificada no próprio arquivo e não são publicados na tabela final.

As quatro equações anuais e a distribuição mensal fecham com resíduo inferior a R$10; a identidade da DLSP fecha a precisão numérica. Os fluxos mensais de Selic/IPCA/prefixados são positivos, sem aplicação de piso. A identidade da dívida bruta é verificada separadamente. Resultados e hipóteses estão nos JSONs da pasta `results`.

Fontes: [BCB — Focus de 13/11/2026](https://www.bcb.gov.br/content/focus/focus/R20261113.pdf); [BCB — tabelas fiscais de outubro/2026](https://www.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/202610_Tabelas_de_estatisticas_fiscais.xlsx); [BCB — nota fiscal de 29/10/2026](https://www.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/202610_Texto_de_estatisticas_fiscais.pdf); premissas e metadados originais do projeto preservados em `inputs/`.
