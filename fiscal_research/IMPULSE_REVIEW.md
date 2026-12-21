# Revisão do impulso fiscal

## Medida principal

Com superávit positivo, o impulso observado é -Δ(B/Y), em que B é o resultado primário do governo central do BCB e Y é o PIB nominal. Um valor positivo indica expansão na convenção contábil. A medida principal ajustada é -Δ[(B - C)/Y], com C representando a receita cíclica estimada. Nas tabelas, as razões e contribuições são expressas em pontos percentuais do PIB efetivo.

Estimamos o hiato h pelo log da razão entre o PIB real observado e a tendência HP bilateral, usando o índice trimestral dessazonalizado do IBGE até o último ano completo. A referência usa λ=1.600 e elasticidade da receita líquida ε=1. A receita ajustada é R exp(-εh), de modo que C/Y = (R/Y)[1-exp(-εh)]. A despesa é considerada acíclica. A série é uma aproximação condicional e revisável.

## Composição e conciliação

Definimos W = B_BCB − (R_RTN − G_RTN). A identidade em razões ao PIB é

`I_ajustado = Δ(G/Y) − Δ(R/Y) − Δ(W/Y) + Δ(C/Y)`.

As contribuições detalham benefícios do RGPS, pessoal, outras despesas obrigatórias e despesas do Executivo sujeitas à programação. Esta última categoria não equivale necessariamente à despesa discricionária. A receita líquida inclui receita administrada pela RFB, incentivos com sinal publicado, arrecadação líquida do RGPS, receitas não administradas e transferências por repartição com sinal negativo. A parcela de conciliação preserva diferenças de metodologia e cobertura entre BCB e RTN.

A decomposição é contábil e não mede multiplicadores. Mudanças de classificação e a composição das bases tributárias podem alterar as contribuições sem uma nova decisão de política. A correção cíclica é aplicada à receita líquida agregada, sem atribuição aos componentes.

## Crédito e BFDI

O BFDI anterior permanece como série experimental. A variação do custo de subsídios creditícios do OSU pode refletir juros, estoque e metodologia, com sobreposição parcial ao orçamento. O peso unitário não identifica uma resposta da demanda. A comparação gráfica usa o BFDI arquivado em sua própria versão do PIB.

O cenário de crédito usa a variação da razão entre novas concessões de crédito de investimento com recursos do BNDES (BCB SGS 20694) e PIB. Multiplica essa variação por hipóteses de adicionalidade e de resposta da demanda. A interpretação supõe parâmetros constantes entre anos. As concessões contratadas diferem dos desembolsos, e a substituição de crédito privado não é observada. O cenário não é somado ao impulso fiscal e não identifica efeito causal sobre o PIB.

## Resultados e limites

- [Série anual](results/revised_impulse/annual.csv) e [gráfico desde 1998](results/revised_impulse/historical_impulse.svg). A primeira variação usa 1997 como base.
- [Composição](results/revised_impulse/composition.svg) e [comparação com o BFDI](results/revised_impulse/legacy_comparison.svg).
- [Janelas móveis sem ajuste cíclico](results/revised_impulse/rolling_unadjusted.csv) até outubro de 2026. A comparação usa duas janelas consecutivas de 12 meses e o PIB acumulado em cada janela.
- [Cenários de crédito](results/revised_impulse/credit_scenarios.csv) e [sensibilidade do ciclo](results/cycle_sensitivity.csv).

Em 2025, o impulso observado foi +0,073 p.p. e o ajustado +0,016 p.p. A receita líquida contribuiu +0,154 p.p., a despesa −0,037 p.p., a conciliação −0,044 p.p. e a correção cíclica −0,056 p.p. A grade de λ entre 400 e 6.400 e ε entre 0,8 e 1,2 produz valores ajustados de +0,005 a +0,116 p.p. A faixa é de hipóteses, sem interpretação probabilística.

Até outubro de 2026, a comparação móvel do BCB aponta −0,044 p.p. A despesa contribui +0,398 p.p., a receita −0,480 p.p. e a conciliação +0,038 p.p. O hiato anual não é aplicado à janela incompleta.

O filtro bilateral utiliza informação futura e tem incerteza nas pontas. A medida inclui receitas extraordinárias e não corrige preços de commodities ou mudanças de composição tributária. Consulte os [indicadores estruturais publicados pela SPE](results/spe_published.csv) para comparação, observando que utilizam outra metodologia e denominador. A pandemia e os precatórios exigem análise específica.

## Reprodução

Na raiz do repositório, execute `OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/revised_impulse.py` e `python -m unittest discover -s fiscal_research/tests -v`.

A composição usa o RTN de outubro de 2026, com fonte e hashes em [manifesto](data/impulse_components/manifest.json). Para arquivar outra extração, use `archive_impulse_components.py` com o diretório produzido por `siga_short_term/scripts/extract_rtn.py`. A nova versão deve corresponder à série de saldo e PIB usada na análise. Os testes interrompem a execução quando os calendários ou as identidades divergem.
