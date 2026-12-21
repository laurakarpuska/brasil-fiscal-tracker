# Ajustes conservadores de commodities e operações quase fiscais

## Leitura da ponte de 2025

O hiato de atividade é um desvio do **nível** do PIB em relação ao potencial. Na nossa série, passa de +0,53% em 2024 para +0,22% em 2025. A receita cíclica estimada passa de 0,10 para 0,04 p.p. do PIB. Sua variação reduz o impulso observado em 0,06 p.p. A economia ainda está acima do potencial, mas o hiato diminui. Isso é compatível com crescimento real abaixo do potencial no período, segundo o filtro utilizado. A variação da receita/PIB também afeta o cálculo.

A correção de −0,75 p.p. por eventos não recorrentes é uma parcela. O proxy de −0,73 p.p. é o **resultado após** a correção de atividade e a retirada de não recorrentes. Esse proxy ainda exclui commodities.

| Etapa de 2025 | p.p. do PIB efetivo |
|---|---:|
| Observado | +0,07 |
| Ajuste só de atividade | −0,06 |
| Resultado ajustado só por atividade | +0,02 |
| Ajuste adicional de petróleo, cenário central | −0,01 |
| Resultado ajustado por atividade e petróleo selecionado | +0,00 |
| Correção por não recorrentes | −0,75 |
| Proxy estrutural parcial | −0,75 |
| Crédito BNDES, cenário 0,89 | +0,17 |
| Subsídio residual hipotético | +0,01 |
| Proxy ampliado condicional | −0,57 |

Os valores são calculados antes do arredondamento. O proxy estrutural publicado pela SPE implica impulso de −1,15 p.p. do PIB potencial em 2025. A diferença inclui métodos, denominadores e outros ajustes. A SPE também ajusta minério de ferro e receitas tributárias sensíveis a commodities. O nosso exercício parcial não replica a SPE.

## Petróleo

Usamos apenas as destinações federais identificáveis na tabela de royalties da ANP, comando da Marinha, MCT e Fundo Social. Excluímos estados, municípios, fundo especial e a rubrica conjunta de educação e saúde. A base não inclui participações especiais, óleo-lucro, tributos ou minério. A escolha reduz o escopo e pode deixar efeitos relevantes de fora. Os valores de distribuição da ANP são aproximações de receitas do primário federal, sem conciliação integral com o caixa do BCB.

Se O é a receita selecionada em % do PIB, P o Brent anual em dólares e P* a média dos cinco anos anteriores, a parcela cíclica do petróleo é O × [1 − (P*/P)^e]. A hipótese central é e = 1,00. Mantemos volume, câmbio e regras de distribuição nos valores observados. O Brent aproxima o preço relevante para a base brasileira. Não estimamos a elasticidade. Para o restante da receita, aplicamos o hiato HP e elasticidade unitária, retirando O da base antes do ajuste para evitar contar a receita selecionada duas vezes.

A sensibilidade usa médias retrospectivas de 3, 5 e 10 anos e elasticidades de 0,00, 0,50 e 1,00. São cenários, sem interpretação de intervalo de confiança. Preços nominais em dólares e médias históricas podem confundir mudanças permanentes com ciclos. Não há informação futura no preço de referência. O hiato HP continua bilateral e sujeito a revisões.

## Garantias e outros canais quase fiscais

O RMGH do Tesouro registra pagamentos e recuperações de contragarantias. Em 2024, os pagamentos menos recuperações foram R$ 11,42 bi; em 2025, R$ 10,83 bi. A diferença de fluxos não mede a perda esperada. Recuperações podem se referir a pagamentos de outros anos. Parte das obrigações é incorporada a contratos ou suspensa por legislação.

Mantemos o acréscimo autônomo de garantias em **zero no cenário conservador**. O efeito econômico permanece desconhecido. Para incluí-lo, precisaríamos separar operações financeiras, transferências primárias já registradas, perdas esperadas e recuperações por contrato. O mesmo cuidado vale para empréstimos do Tesouro a bancos públicos. Renúncias tributárias afetam a arrecadação observada, e seus níveis não constituem um impulso adicional. A transmissão do crédito e do subsídio é hipotética e pode se sobrepor aos canais orçamentários.

## Fontes e reprodução

- [ANP, participações governamentais](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/participacoes-governamentais), arquivos de royalties por ano.
- [EIA, Brent Europe Spot Price](https://www.eia.gov/dnav/pet/hist_xls/RBRTEa.xls).
- [Tesouro, RMGH de dezembro de 2025](https://www.tesourotransparente.gov.br/publicacoes/relatorio-mensal-de-garantias-honradas-rmgh/2025/12), tabelas 2 e 4.
- [SPE, boletim estrutural de 2025](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/transparencia-fiscal/boletim-resultado-fiscal-estrutural/2026/boletim-rfe-2025vf2.pdf).
- [Resultados de petróleo](results/conservative_adjustments/oil_sensitivity.csv) e [garantias](results/conservative_adjustments/guarantees.csv).
- [Fontes arquivadas e hashes](data/conservative_adjustments/manifest.json).

Execute `OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/conservative_adjustments.py` na raiz. A tabela de garantias transcreve os totais das tabelas 2 e 4 do RMGH. A série de petróleo cobre 2010–2025. Os resultados anteriores permanecem disponíveis em [Impulso ampliado](EXTENDED_IMPULSE.md).
