# Histórico dos cenários fiscais

![Histórico dos cenários](results/historical_scenarios/historical_scenarios.png)

O gráfico apresenta o orçamento desde 1998 e os quatro cenários desde 2013. A primeira variação usa 1997 como base. O crédito começa em 2013 porque a comparação exige dois anos completos de concessões da SGS 20694.

Os parâmetros reproduzem os cenários de [agregado parafiscal](PARAFISCAL_AGGREGATE.md). As linhas de subsídio são interrompidas em 2021, quando passamos à simulação da nova metodologia do OSU, e em 2025, quando descontamos também as atribuições de CME publicadas pelo MPO. Entre 2013 e 2020 usamos os valores publicados. Entre 2021 e 2024 usamos a ponte de metodologia do OSU. A atribuição de CME está indisponível para os demais anos. Nesses anos, o resíduo pode conter efeitos de juros e de carteira. A comparação entre períodos tem essa limitação.

O cenário de maior transmissão pode ser menor que o cenário ilustrativo quando a variação do crédito ou do subsídio é negativa. Os cenários não são limites estatísticos. O recorte de crédito cobre somente investimento de pessoas jurídicas com recursos do BNDES.

[Dados anuais](results/historical_scenarios/historical_scenarios.csv) · [Gráfico vetorial](results/historical_scenarios/historical_scenarios.svg)

Para reproduzir, execute `OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/plot_historical_scenarios.py`. A apresentação usa duas casas decimais. O CSV preserva a precisão dos cálculos.
