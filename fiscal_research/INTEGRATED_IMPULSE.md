# Impulso fiscal e crédito

![Impulso fiscal e cenários](results/integrated_impulse/integrated_impulse.png)

O painel superior mostra a variação do primário do governo central, observada e ajustada pelo ciclo. O painel central acrescenta cenários de transmissão do crédito. O painel inferior mostra apenas esse acréscimo, para facilitar a comparação. Valores em pontos percentuais do PIB. Positivo indica expansão na convenção adotada.

## Como ler o agregado

Usamos o impulso orçamentário ajustado pelo ciclo, \(I^F=-100\Delta[(B-C)/Y]\), em que B é o primário do BCB, C é a receita cíclica estimada e Y é o PIB nominal. O ajuste usa um filtro HP e elasticidade unitária da receita. É uma aproximação de posição fiscal, sujeita a revisões.

O cenário de crédito é

\[
I^{eq}_t=I^F_t + (m_I/m_F)\,\eta_C\,100\Delta(L_t/Y_t).
\]

L é o desembolso nominal anual total do Sistema BNDES. η é a resposta acumulada do investimento por real de crédito. A razão entre a transmissão do investimento e a do orçamento, mI/mF, é fixada em 1,00 apenas para ilustrar. O cenário trata a mudança observada da razão crédito/PIB como se fosse um impulso de crédito e aplica a resposta de investimento ao longo do horizonte. A mudança observada pode refletir demanda por crédito, decisões antecipadas e o denominador. O resultado não é um efeito identificado sobre o PIB.

O crédito total inclui operações sem subsídio creditício e tem cobertura maior que as concessões de investimento a pessoas jurídicas da SGS 20694. Os coeficientes de investimento já incorporam a resposta de investimento ao crédito. Aplicar outra fração de adicionalidade sobre eles duplicaria esse desconto.

## Parâmetros e fontes

| Referência | R$ de investimento por R$ de crédito | Interpretação |
|---|---:|---|
| [Barboza & Vasconcelos (2019)](literature/README.md) | 0,46 | BVAR mensal. Conversão dos efeitos nos primeiros seis meses. |
| [Barboza, Sant’Anna & Furtado (2026)](literature/README.md) | 0,89 | Estimativa do artigo publicado. Preprint ANPEC de 2024 disponível no repositório. |
| Piloto, crédito por último | 0,75 | VAR trimestral, duas defasagens, 2002–2026. |
| Piloto, crédito primeiro | 1,09 | Mesmo VAR, ordenação alternativa. |

O piloto compara respostas acumuladas em seis trimestres, usando preços e escala nominal de referência de 2025. Os horizontes e métodos dos artigos diferem. Aplicamos seus coeficientes como cenários comparáveis por hipótese. A documentação do [piloto](MACRO_CREDIT.md) registra intervalos e sensibilidades. Na amostra iniciada em 2018, as duas ordenações produzem resultados muito distintos. Não há identificação externa de oferta de crédito.

O preprint ANPEC apresenta 0,89 no resumo e 0,96 no trecho de resultados. O cenário usa 0,89, também reportado no resumo do artigo publicado. [Grimaldi & Ornelas (2024)](literature/README.md) estudam uma mudança nas condições do subsídio. O estudo não fornece um coeficiente agregado de PIB para o OSU.

## Subsídio residual

O losango no painel central em 2025 acrescenta ao cenário 0,89 uma parcela hipotética do subsídio residual. Usamos a variação nominal do OSU após as atribuições conhecidas de método e custo de oportunidade. Atribuímos metade do saldo a política, metade à transmissão relativa, e descontamos metade em cada etapa de sobreposição com orçamento e crédito. Esses pesos são hipóteses.

O losango inferior mostra somente essa parcela. O saldo residual contém fatores não identificados e pode incluir composição da carteira. Os demais anos não recebem uma parcela de subsídio nesta versão, pois falta uma atribuição comparável do custo de oportunidade. Veja a [auditoria por programa](PARAFISCAL_AGGREGATE.md).

## Exemplo de 2025

| Cenário | p.p. do PIB |
|---|---:|
| Orçamento ajustado | +0,02 |
| Literatura 0,46 | +0,10 |
| Literatura 0,89 | +0,18 |
| Piloto 0,75 | +0,16 |
| Piloto 1,09 | +0,22 |
| Literatura 0,89 e subsídio hipotético | +0,19 |

Os totais usam valores antes do arredondamento. A [versão anterior](HISTORICAL_SCENARIOS.md), com crédito restrito da SGS 20694, permanece nas colunas legacy do CSV. A aplicação dos coeficientes do piloto a anos anteriores a 2002 é extrapolação.

## Reprodução

`OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/macro_credit.py`

`OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/integrated_impulse.py`

[Dados anuais](results/integrated_impulse/annual_scenarios.csv) · [Sensibilidade macro](results/integrated_impulse/macro_sensitivity.csv) · [Parâmetros](results/integrated_impulse/parameters.json) · [Fontes e hashes](macro_credit/source/manifest.json)

A sensibilidade varia amostra, defasagens, ordenação, horizonte e transmissão relativa. Os cenários não são intervalos de confiança. O CSV mantém a precisão dos cálculos e a apresentação usa duas casas decimais.
