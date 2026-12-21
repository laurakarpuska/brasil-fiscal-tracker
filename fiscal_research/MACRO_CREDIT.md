# Crédito e investimento — piloto macro

## Resultado

No VAR trimestral, a razão entre respostas acumuladas do investimento e do crédito em seis trimestres é **R$ 1,09** por R$ 1,00 com crédito primeiro na ordenação e **R$ 0,75** com crédito por último. Amostra de 2002T1 a 2026T2, duas defasagens. Intervalos bootstrap de 90% condicionais ao denominador positivo são [0,59; 1,77] e [0,23; 1,31], respectivamente.

Esses números dependem da identificação recursiva. Não identificam isoladamente uma mudança exógena da oferta de crédito. A amostra iniciada em 2018 gera resultados muito mais instáveis, de −0,71 a 2,26 nas duas ordenações. Com quatro defasagens, os resultados da amostra completa são 1,58 e 1,27. O exercício é preliminar e não atualiza o agregado fiscal.

## Método

O VAR inclui crescimento logarítmico do crédito real do Sistema BNDES, da FBCF e do PIB, além da variação da Selic anualizada. Usamos a FBCF e o PIB dessazonalizados do IBGE. A SGS 7415 acumula desembolsos no ano. Recuperamos os fluxos mensais por diferenças, reiniciando em janeiro. Deflacionamos pelo IPCA antes de somar por trimestre. Incluímos indicadores de trimestre para a sazonalidade do crédito e da taxa. A Selic é a taxa efetiva acumulada no mês, composta no trimestre e anualizada.

A identificação de Cholesky ordena o crédito primeiro ou por último. A primeira hipótese permite resposta contemporânea do investimento ao crédito e exclui reação contemporânea do crédito às demais inovações. A segunda impõe resposta contemporânea nula do investimento ao choque de crédito. Ambas são discutíveis. Os intervalos usam 500 reamostragens wild dos vetores de resíduos. A razão soma as respostas em nível logarítmico de 0 a 5 trimestres e converte para reais com a razão entre FBCF e desembolsos nominais de 2025. É uma aproximação a preços fixos de referência.

## Limitações

O crédito cobre todo o Sistema BNDES, enquanto o indicador fiscal anterior usa concessões de investimento a PJ com recursos do BNDES. O crédito observado responde à demanda e à política econômica. O VAR omite crédito livre, expectativas e outras condições financeiras. O IPCA difere do deflator da FBCF. A razão de respostas acumuladas não é um multiplicador de PIB nem uma elasticidade isolada ao subsídio.

O próximo passo é testar controles adicionais e uma fonte externa de variação da oferta de crédito. O canal do subsídio exige identificar mudanças nas condições contratuais e seus efeitos separados dos desembolsos.

## Reprodução

`OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/macro_credit.py`

[Gráfico das respostas](macro_credit/results/investment_response.svg) · [Resultados por especificação](macro_credit/results/cumulative_summary.csv) · [Respostas por horizonte](macro_credit/results/impulse_responses.csv) · [Painel](macro_credit/results/quarterly_panel.csv) · [Fontes](macro_credit/source/manifest.json)
