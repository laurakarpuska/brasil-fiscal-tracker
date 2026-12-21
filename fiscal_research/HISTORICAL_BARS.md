# Composição histórica do impulso fiscal ampliado

## Gráficos

- [Orçamento e cenário de crédito, 1998–2025](results/historical_bars/core_1998_2025.png)
- [Orçamento, petróleo selecionado e crédito, 2010–2025](results/historical_bars/expanded_2010_2025.png)
- [Detalhe de 2022–2025](results/historical_bars/recent_2022_2025.png)
- [Custos e fluxos quase fiscais em painel separado](results/historical_bars/quasi_fiscal_footprint.png)

Os arquivos SVG estão na mesma pasta. As barras separam contribuições positivas e negativas. O losango preto indica a soma algébrica das parcelas exibidas, que pode ficar dentro da barra. Positivo indica expansão. As unidades são p.p. do PIB efetivo. O ponto destacado de 2025 acrescenta o cenário hipotético de subsídio residual.

## Construção

O impulso observado é a soma das contribuições de despesas, receitas líquidas e conciliação BCB–RTN. A parcela de receita já incorpora transferências. A conciliação preserva a diferença entre a apuração acima e abaixo da linha.

O ajuste de atividade é a variação da receita cíclica estimada com filtro HP e elasticidade unitária. A correção de não recorrentes é a variação do componente líquido identificado pela SPE. Cada variação usa uma única edição da SPE. Há mudança de edição entre 2023 e 2024. Os resultados não representam uma série de níveis de uma edição única.

A partir de 2010, incluímos a correção adicional do petróleo para royalties federais selecionados. A referência é a média nominal em dólares do Brent dos cinco anos anteriores. O cálculo retira esses royalties da base da correção de atividade antes de aplicar a correção de preço. Minério, participações especiais e tributos ligados ao petróleo ficam fora. Veja [a metodologia](CONSERVATIVE_ADJUSTMENTS.md).

O cenário de crédito soma 0,89 vezes a variação da razão entre desembolsos anuais totais do Sistema BNDES e PIB. A transmissão relativa do investimento ao produto é assumida igual à do orçamento. A série inclui crédito sem subsídio e pode refletir demanda por crédito. O cenário pode se sobrepor ao orçamento e não identifica um choque causal. Veja [os parâmetros](INTEGRATED_IMPULSE.md).

O subsídio residual tem estimativa hipotética somente em 2025. Não há imputação para os demais anos. A soma ampliada é parcial e condicional. Os dados disponíveis não identificam um impulso quase fiscal líquido completo.

## Cobertura

| Série | Período | Tratamento |
|---|---|---|
| Orçamento, ciclo e não recorrentes | 1998–2025 | Componentes do impulso |
| Crédito BNDES | 1998–2025 | Cenário de transmissão |
| Petróleo selecionado | 2010–2025 | Correção parcial de preços |
| Subsídio residual | 2025 | Cenário adicional pontual |
| Gastos tributários e subsídios financeiros e creditícios | 2003–2025 | Custos anuais publicados no OSU, fora da soma |
| Garantias honradas e recuperadas | 2016–2025 | Fluxo de caixa, fora da soma |

Gastos tributários afetam receitas e os custos creditícios podem se sobrepor ao orçamento e ao crédito. A série de subsídios creditícios tem revisão metodológica em 2025. As garantias recuperadas podem corresponder a pagamentos de anos anteriores. Pagamentos menos recuperações não medem a perda esperada ou a expansão da demanda. A cobertura desses indicadores não permite somá-los diretamente ao impulso.

## Arquivos

[Contribuições anuais](results/historical_bars/annual_components.csv) · [Custos e garantias](results/historical_bars/quasi_fiscal_footprint.csv) · [Fontes das garantias](data/conservative_adjustments/manifest.json)

As garantias de 2016–2020 usam a tabela 1 do RMGH de dezembro de 2020. As de 2021–2025 e as recuperações de 2016–2025 usam as tabelas 2 e 4 do RMGH de dezembro de 2025. As transcrições estão em [guarantees_historical.csv](data/conservative_adjustments/guarantees_historical.csv). As fontes e os limites dos dados de petróleo estão em [ajustes conservadores](CONSERVATIVE_ADJUSTMENTS.md).

Na raiz do repositório, execute `OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/historical_bars.py`. Para reconstruir a partir dos insumos, execute antes os scripts de [revisão](scripts/revised_impulse.py), [impulso ampliado](scripts/extended_impulse.py) e [ajustes conservadores](scripts/conservative_adjustments.py).
