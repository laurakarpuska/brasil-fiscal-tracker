# Primário de outubro de 2026: referência corrente próxima de R$ 52 bilhões

**Atualização: 23/11/2026, após a comparação sugerida pela usuária.** A referência corrente passa a ser **superávit primário do Governo Central próximo de R$ 52 bilhões em outubro**, apoiada em prévias que incorporam a execução do mês. Os R$ 36,4 bilhões apresentados anteriormente eram a conversão de um benchmark de persistência do BCB e não incorporavam essas estimativas de receita e despesa.

O ponto do **Ipea é R$ 51,9 bilhões**, no conceito acima da linha do Tesouro. A ponte já utilizada neste projeto, mantendo constante a diferença entre BCB e RTN em pontos percentuais do PIB, traduz essa prévia para aproximadamente **R$ 51,95 bilhões no conceito BCB**, ou **−0,2746% do PIB no primário acumulado em 12 meses**. São previsões condicionais à prévia, ainda não resultados publicados.

## 1. Evidência encontrada

| Referência | Outubro, R$ bilhões | Conceito e data |
| --- | ---: | --- |
| Ipea, estimativa preliminar | **+51,9** | Governo Central acima da linha, execução Siafi; página de 17/11 e PDF divulgado em 18/11/2026 |
| Estudo dos consultores da Conof/Câmara | **+52,0** | Prévia de Governo Central, Tesouro Gerencial extraído em 10/11/2026 |
| Diferença bruta capturada no Siga | +54,2903 | Receita primária líquida da interface menos despesa primária ampla; conceitos ainda precisam de conciliação |
| Benchmark anterior de persistência BCB | +36,4189 | Fluxo mensal implícito ao manter primário BCB de 12 meses em −0,39% do PIB |

Fontes: [página Ipea](https://www.ipea.gov.br/cartadeconjuntura/index.php/2026/11/estimativa-preliminar-do-resultado-primario-do-governo-central-em-outubro-de-2026/), [nota completa Ipea](https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/11/261117_cc_72_nota_2_siafi.pdf), [estudo Conof/Câmara](https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/ST_16694_2026_Previa_Resultado_Primario_Acumulado_outubro2026.pdf) e [originais preservados](../data/reference/october_primary_previews_2026-11-23/README.md).

A nota Ipea registra receita total de R$ 297,1 bilhões, repartição de R$ 44,1 bilhões, receita líquida de R$ 252,9 bilhões e despesa de R$ 201,1 bilhões. O resultado publicado é R$ 51,9 bilhões; os valores apresentados com uma casa decimal têm diferenças de arredondamento. O estudo da Câmara converge no resultado mensal, mas informa diferenças de perímetro nos acumulados. Por isso, a convergência mensal não autoriza fundir as duas séries históricas.

O Ipea apresenta seus acumulados a preços constantes de outubro de 2026. Para a ponte com SGS e PIB corrente, usamos **somente a prévia do fluxo de outubro**, cuja referência de preços é o próprio mês. Os onze meses anteriores vêm da série RTN em valores correntes já congelada no projeto. O acumulado real de doze meses do PDF não foi dividido por PIB nominal.

## 2. Por que a referência de R$ 36 bilhões era insuficiente

O benchmark repetia o primário BCB de setembro: `y(out) = −0,39% do PIB`. Com o PIB de outubro e os onze fluxos mensais já observados:

\[
PB_{out}^{persistência}=(-0{,}39/100)\,PIB_{12m,out}-\sum_{nov/25}^{set/26}PB_m.
\]

Como os onze meses somam **−R$ 88,922120 bilhões**, o resultado mensal implícito era **+R$ 36,418931 bilhões**. Essa conta reproduz a razão de 12 meses, mas não estima separadamente a arrecadação ou o gasto de outubro. O bom desempenho relativo da persistência contra uma regressão apenas com despesa não a torna suficiente quando uma prévia completa do mês já está disponível.

A referência de R$ 52 bilhões tem informação adicional da execução. Ela passa a ocupar a posição de **prévia corrente**, enquanto R$ 36,4 bilhões permanece identificado como benchmark estatístico. As regressões originais ficam preservadas para avaliação posterior.

## 3. O que a captura Siga mostra

A receita primária líquida capturada na interface é cerca de **R$ 297,068 bilhões** e a despesa ampla, **R$ 242,777 bilhões**, gerando diferença bruta de **R$ 54,290 bilhões**. A receita da interface se aproxima da receita total do RTN antes da repartição; a despesa ampla inclui transferências. Não se deve deduzir novamente toda a repartição sem antes conciliar seu tratamento na despesa.

Nos nove meses de janeiro a setembro, essa diferença bruta excede o primário RTN acima da linha em aproximadamente **R$ 1,8–4,8 bilhões**, com média de R$ 2,7 bilhões. Isso situa R$ 50–52 bilhões na ordem de grandeza da captura, mas nove meses de diferenças contábeis não validam uma correção econométrica estável. A média não foi promovida a coeficiente de previsão. A referência de R$ 51,9 bilhões vem da prévia identificada do Ipea.

Os detalhes e as diferenças mensais são reproduzidos em [primary_preview_comparison](../data/primary_preview_comparison/2026-11-23/summary.json). Unidade inferida, fechamento Siga não observado e necessidade de conciliar caixa, repartição e perímetro continuam explícitos.

## 4. Ponte RTN → BCB em 12 meses/% PIB

Usamos o benchmark de diferença constante em pontos percentuais do PIB, já descrito na [nota RTN](ponte_rtn.md):

\[
\widehat y^{BCB}_{out}=y^{BCB}_{set}+
\left(100\frac{PB^{RTN}_{12m,out}}{PIB_{12m,out}}-100\frac{PB^{RTN}_{12m,set}}{PIB_{12m,set}}\right).
\]

O RTN de setembro, acumulado em doze meses, é **−0,3849889% do PIB** e o BCB publicado é **−0,3900000%**. Portanto a diferença BCB−RTN mantida na ponte é **−0,0050111 p.p.**

Com o fluxo RTN de outubro previsto em R$ 51,9 bilhões:

| Etapa | Resultado |
| --- | ---: |
| Soma RTN dos onze meses anteriores, valores correntes | −R$ 88,198341 bilhões |
| RTN de outubro, prévia Ipea | +R$ 51,900000 bilhões |
| Primário RTN em 12 meses / PIB de outubro | −0,2696284% |
| Diferença BCB−RTN mantida | −0,0050111 p.p. |
| **Primário BCB previsto, 12 meses/% PIB** | **−0,2746396%** |
| **Primário BCB mensal implícito** | **+R$ 51,949161 bilhões** |

As casas adicionais permitem auditar a aritmética, mas a prévia externa é arredondada em R$ 0,1 bilhão e a razão BCB de partida em 0,01 p.p. A comunicação econômica adequada é **cerca de R$ 52 bilhões e primário de aproximadamente −0,275% do PIB em 12 meses**. A precisão aritmética da ponte não representa precisão da previsão.

## 5. Implicação condicional para nominal e dívida

Os modelos nominais AR(1) + Siga estimam diretamente o saldo nominal; eles **não contêm uma projeção explícita do primário**. Assim, a nova prévia não identifica automaticamente uma revisão do nominal. Podemos calcular uma sensibilidade transparente, tomando como primário-base a persistência de −0,39% e mantendo constantes juros, PIB, ajustes patrimoniais e resultados dos demais setores.

Nessa hipótese, o primário BCB melhora **R$ 15,530230 bilhões**, ou **0,1153604 p.p. do PIB**, frente ao benchmark. O nominal melhora no mesmo montante e a dívida cai pelo mesmo valor relativamente à ponte original:

| Indicador consolidado | Modelo estatístico original | Cenário condicional à prévia Ipea e juros fixos |
| --- | ---: | ---: |
| Saldo nominal, 12 meses/% PIB | −9,4893 | **−9,3740** |
| DLSP, estoque/% PIB, ponte sem ajuste | 70,2939 | **70,1785** |
| DLSP, estoque/% PIB, ponte com ajuste pelo câmbio | 69,6215 | **69,5062** |

No perímetro federal, o mesmo cenário produz nominal de **−8,4541%**, dívida de **61,5978%** na ponte sem ajuste e **60,8576%** com ajuste pelo câmbio.

Esses são **cenários condicionais**, sem nova estimação ou teste de desempenho. A identificação do nominal exige uma projeção de juros compatível com o novo primário, e a DLSP também depende dos ajustes de estoque. As previsões originais e suas métricas permanecem em [forecast_nominal_debt](../data/forecast_nominal_debt/2026-11-23/summary.json); a sensibilidade fica em arquivo separado.

**Decisão de acompanhamento:** usar cerca de **R$ 52 bilhões** como prévia corrente do primário de outubro; acompanhar sua tradução aproximada de **−0,275% do PIB em 12 meses** no conceito BCB; manter nominal e dívida com identificação explícita de modelo e de cenário condicional.

## 6. Reprodução

Com as fotografias de entrada preservadas, a partir da raiz do repositório:

```bash
python siga_short_term/scripts/compare_october_primary_preview.py \
  --month 2026-10 --as-of 2026-11-23 \
  --out /tmp/primary_preview_reproduction
```

Usar diretório novo. O script verifica os hashes dos originais externos e mantém o status de prévia. Produz dez comparações mensais Siga/RTN, três entradas para a ponte RTN–BCB (R$ 50,0, 51,9 e 52,0 bilhões) e oito sensibilidades em dois perímetros, incluindo separadamente a hipótese de R$ 50 bilhões diretamente no conceito BCB. Os dados oficiais e as regressões congeladas não são sobrescritos.
