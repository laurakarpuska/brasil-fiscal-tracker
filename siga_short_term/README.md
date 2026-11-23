# Siga Brasil × BCB: regressão fiscal de curto prazo

**Atualização: 23/11/2026.** Temos projeções de outubro para **primário, nominal e dívida líquida**, com bases e modelos reproduzíveis. A amostra comum do Siga tem **189 meses, jan/2011–set/2026**. As histórias originais mais longas continuam disponíveis: despesa Siga desde 2001, classificável desde 2010, RTN desde 1997 e BCB mensal federal desde 1991.

## Projeção atual — outubro de 2026

**Primário: referência corrente de cerca de R$ 52 bilhões de superávit no Governo Central.** A [prévia Ipea de R$ 51,9 bilhões](https://www.ipea.gov.br/cartadeconjuntura/index.php/2026/11/estimativa-preliminar-do-resultado-primario-do-governo-central-em-outubro-de-2026/) e o [estudo Conof de R$ 52,0 bilhões](https://www2.camara.leg.br/orcamento-da-uniao/estudos/2026/ST_16694_2026_Previa_Resultado_Primario_Acumulado_outubro2026.pdf) incorporam execução do mês. A ponte de diferença constante RTN–BCB traduz R$ 51,9 bilhões para aproximadamente **R$ 51,95 bilhões no BCB e −0,2746% do PIB em 12 meses**. A referência anterior de R$ 36,4 bilhões fica como benchmark de persistência. [Comparação, fontes e ponte](docs/previa_primario_outubro.md).

Referência principal de nominal e DLSP: **setor público consolidado**. Nominal é saldo acumulado em 12 meses, com déficit negativo. Dívida é estoque no fim do mês dividido pelo PIB dos últimos 12 meses.

| Indicador consolidado | Setembro observado | Outubro previsto | Modelo |
| --- | ---: | ---: | --- |
| **Nominal, 12 meses/% PIB** | −9,5200 | **−9,4893** | AR(1) + Siga do próprio mês |
| **Dívida líquida, estoque/% PIB** | 70,0000 | **70,2939** | Ponte com nominal previsto, ajuste esperado zero |
| Dívida líquida, referência AR(1) | 70,0000 | 70,2793 | AR(1) da razão dívida/PIB |
| Dívida líquida, sensibilidade ao câmbio | 70,0000 | 69,6215 | Ponte com ajuste estimado pelo câmbio de outubro |

**Referência de trabalho: déficit nominal de 9,49% e DLSP de 70,3% do PIB.** A ponte sem ajuste e o AR(1) tiveram os menores erros recentes da DLSP consolidada. A especificação cambial aponta **69,6%**, mas teve erro maior. Essa diferença é sensibilidade de modelo; a hipótese de ajuste zero é um benchmark, não uma afirmação sobre os ajustes efetivos de outubro.

O RMSE nominal consolidado é **0,3652 p.p.** com Siga, contra 0,3725 da persistência, ganho de 1,94%. Na dívida, os RMSE são **0,4170** para a ponte sem ajuste, **0,4222** para AR(1), **0,4752** para a ponte cambial e **0,5349** para persistência. Todos foram avaliados nos mesmos 24 meses, out/2024–set/2026, com treino crescente estritamente anterior.

Para **Governo Federal + BCB**, o modelo nominal gera **−8,5695%** e a dívida é **61,7131%** na ponte sem ajuste, **61,8837%** no AR(1) e **60,9730%** com ajuste pelo câmbio. Os perímetros ficam identificados em cada saída.

**Sensibilidade à prévia de primário:** usando a persistência de −0,39% como primário-base e mantendo juros, demais setores, PIB e ajustes constantes, a melhora de **0,1154 p.p.** levaria o nominal consolidado a **−9,3740%**, a dívida sem ajuste a **70,1785%** e a dívida com ajuste pelo câmbio a **69,5062%**. São cenários condicionais separados: a regressão nominal original estima o nominal diretamente e não contém um componente explícito de primário. [Resultados da comparação](data/primary_preview_comparison/2026-11-23/summary.json).

[Nota e decomposição completa](docs/nominal_divida_liquida.md) · [previsões](data/forecast_nominal_debt/2026-11-23/forecasts.csv) · [erros históricos](data/forecast_nominal_debt/2026-11-23/holdout.csv) · [dívida/PIB e câmbio adquiridos](data/bcb_debt/2026-11-23/README.md).

A referência utiliza dados revisados e informação contemporânea; ainda precisa de avaliação prospectiva. O bloco de teste já foi examinado em etapas anteriores, sem validação independente de seleção. A nota BCB de 29/10 registra nominal consolidado de −9,51% em setembro; a fotografia SGS usada aqui registra −9,52%. Ambas foram preservadas.

No exercício federal original abaixo, AR(1) + Siga do mês reduz o RMSE nominal em **6,57%** frente à persistência. A inclusão do Siga não melhora o primário no teste recente.

## 1. Modelos federais estimados com Siga direto

O indicador é `x = 100 × soma12m(Pago + RP Pago primários amplos) / PIB12m`. Inclui esferas fiscal e seguridade e códigos EOF primários 1/2/3/6/7/8/9. Os valores Siga são convertidos de reais inferidos para R$ milhões antes da divisão pelo PIB SGS4382. Não houve concatenação com Ipea ou RTN.

Alvos: primário **SGS5783** e nominal **SGS5717**, Governo Federal + Banco Central, já em 12 meses/% do PIB. Invertemos o sinal NFSP para **saldo, superávit positivo**; não acumulamos novamente os alvos. A despesa ampla é indicador de desembolso, não saldo primário nem despesa líquida RTN.

Quatro especificações MQO, mais persistência:

- Siga isolado: `y(t) = α + βx(t)`.
- AR(1): `y(t) = α + ρy(t−1)`.
- AR(1) + Siga do mês: `y(t) = α + ρy(t−1) + βx(t)`.
- AR(1) + Siga defasado: `y(t) = α + ρy(t−1) + βx(t−1)`.
- Persistência: repetir o último resultado observado, `ŷ(t) = y(t−1)`.

Todos usam os mesmos **189 meses**. Coeficientes da amostra completa têm erros-padrão HAC/Bartlett com 11 defasagens. A avaliação usa os últimos **24 meses, out/2024–set/2026**, com janela crescente e reestimação somente em meses anteriores.

### Erro fora da amostra

RMSE em pontos percentuais do PIB; menor é melhor.

| Modelo | Informação Siga | Primário | Nominal |
| --- | --- | ---: | ---: |
| Siga isolado | do mês | 1,3707 | 1,0877 |
| AR(1) | sem Siga | 0,3396 | 0,3677 |
| AR(1) + Siga do mês | do mês | 0,4949 | 0,3444 |
| AR(1) + Siga defasado | mês anterior | 0,3541 | 0,3704 |
| Persistência | sem Siga | 0,3372 | 0,3686 |

No primário, a inclusão do gasto piora o resultado recente: o modelo contemporâneo tem RMSE 0,4949 contra 0,3373 da persistência. No nominal, esse mesmo modelo tem RMSE 0,3444 contra 0,3686, redução de 6,57% no RMSE e 12,72% no erro quadrático médio. O ganho não aparece quando usamos apenas Siga defasado.

Na regressão isolada, R² da amostra completa é 0,9022 no primário e 0,8245 no nominal, mas os erros de teste são grandes. Isso exemplifica por que ajuste histórico, séries sobrepostas e denominador comum não bastam para escolher um modelo de previsão. Os coeficientes são associações, sem interpretação causal.

[Nota completa](docs/piloto_siga_direto.md) · [amostra](data/regression_siga_direct/2026-11-23/sample.csv) · [coeficientes](data/regression_siga_direct/2026-11-23/coefficients.csv) · [erros mês a mês](data/regression_siga_direct/2026-11-23/holdout.csv) · [resumo e hashes](data/regression_siga_direct/2026-11-23/summary.json).

## 2. Primário e nominal federais — outubro de 2026

Saldo **acumulado em 12 meses, % do PIB**, com corte de 23/11/2026. Não são números do fluxo de outubro isolado.

| Modelo | Primário | Nominal |
| --- | ---: | ---: |
| Persistência | -0,3900 | -8,6600 |
| AR(1) | -0,4139 | -8,6511 |
| AR(1) + Siga defasado | -0,4251 | -8,6797 |
| AR(1) + Siga do mês | -0,8273 | -8,5695 |

O modelo Siga isolado também foi preservado nos [resultados completos](data/regression_siga_direct/2026-11-23/forecasts.csv): −2,2890 para primário e −7,3065 para nominal, com desempenho de teste insuficiente para promover essas saídas a estimativa principal.

**Leitura dos modelos estatísticos:** persistência/AR(1) são os benchmarks do primário; −8,5695 do nominal é candidato de nowcast a acompanhar, ao lado da persistência −8,6600. A grande dispersão do primário revela fragilidade da especificação baseada apenas em gasto. A prévia corrente de primário próxima de R$ 52 bilhões, apresentada no início, incorpora evidência externa da execução e tem ponte própria para o BCB; as saídas desta tabela permanecem preservadas para comparação.

A captura Siga e o PIB de outubro já estavam disponíveis nesta coleta. A divulgação fiscal do BCB para outubro está [agendada para 30/11/2026, 11h30](https://www.bcb.gov.br/estatisticas/notas_calendario?modalAberto=Acesso_antecipado_estatisticas). Isso situa este exercício antes da publicação agendada, mas não valida a disponibilidade histórica de cada regressor. A base informa atualização em 19/11; o status formal de fechamento de outubro não foi observado. **Novembro, parcial, está excluído.**

## 3. Histórico efetivamente adquirido

| Base / unidade | Cobertura recebida | Meses |
| --- | --- | ---: |
| BCB GC primário/nominal/juros, R$ milhões mensais — 4639/4573/4606 | fev/1991–set/2026 | 428 |
| BCB GC primário/nominal/juros, 12 meses/% PIB — 5783/5717/5750 | dez/1991–set/2026 | 418 |
| BCB consolidado mensal — 4649/4583/4616 | dez/2001–set/2026 | 298 |
| BCB consolidado 12 meses/% PIB — 5793/5727/5760 | nov/2002–set/2026 | 287 |
| PIB mensal e 12 meses — 4380/4382 | fev/1990–out/2026 | 441 |
| Dívida líquida GF+BCB, R$ milhões — 4468 | fev/1991–set/2026 | 428 |
| Dívida líquida GF+BCB, % PIB — 4503 | jan/2002–set/2026 | 297 |
| DLSP consolidada, R$ milhões e % PIB — 4478/4513 | dez/2001–set/2026 | 298 |
| Dólar compra/venda, fim do mês — 3695/3696 | fev/1953–out/2026 | 885 |
| **Siga direto, despesa bruta** | **jan/2001–nov/2026** | **311** |
| Siga direto, despesa classificável anterior ao mês corrente | jan/2010–out/2026 | 202 |
| Siga direto, receita bruta/dedução/líquida | jan/2026–nov/2026 | 11 |
| **RTN oficial, fluxos mensais** | **jan/1997–set/2026** | **357** |
| RTN, despesa e transferências em Valor Pago | jan/2008–set/2026 | 225 |
| Siga/Siafi tratado pelo Ipea, 16 componentes | jan/2002–dez/2009 | 96 |
| Referências IFI/Siga de 2022 | seis meses esparsos | 6 |

O [painel BCB](data/bcb/bcb_monthly.csv) preserva as 14 séries e seus [originais/hashes](data/bcb/manifest.json). O catálogo mensal anuncia jan/1991, mas a API entregou as séries fiscais desde fevereiro; não houve preenchimento. Outubro contém PIB e mantém resultados fiscais vazios.

O [painel de dívida e câmbio](data/bcb_debt/2026-11-23/README.md) acrescenta seis séries, com originais e metadados. A razão estoque/PIB SGS4382 foi conferida em 595 observações; as diferenças frente aos percentuais oficiais são inferiores a 0,005 p.p. A taxa de compra no fim do período, SGS3695, é o regressor cambial principal. Antes de julho de 1994, a unidade histórica do câmbio não corresponde a reais.

A [despesa Siga](data/siga_direct/multiyear_2026-11-23/README.md) é captura completa das 3.234 linhas da interface pública. Preserva strings originais, valores negativos e períodos especiais, separados dos meses civis. A consulta anual independente de [2010](data/siga_direct/2010/README.md) confere os totais e documenta pequenas diferenças de classificação.

Em 2001–2009 a classificação EOF veio não informada: os agregados primários ficam **vazios, não zero**. A unidade continua **BRL_inferred**, consistente com escala e cruzamentos, mas ainda sem confirmação explícita no metadado dos objetos. Atualização em 19/11/2026 não certifica fechamento mensal. O original preservado é captura da grade; export nativo permanece pendente.

## 4. Receita e ponte RTN

A [receita direta de 2026](data/siga_direct/revenue_2026/README.md) tem 49 linhas com classificação, esfera, bruta, dedução e líquida. Todas as identidades **bruta + dedução assinada = líquida** fecham. Existem deduções positivas; os sinais foram conservados.

A líquida primária Siga aproxima-se da **receita total** RTN, anterior à repartição, com diferenças mensais jan–set entre −R$ 0,778 bi e +R$ 1,730 bi inferidos. Receita líquida na interface não pode ser tomada automaticamente como receita líquida de transferências. Em outubro, a líquida primária capturada é R$ 297,068 bi inferidos. Os 11 meses não entraram na regressão longa.

A extensão [RTN](data/rtn/2026-09/README.md) permitiu estimar uma ponte adicional em **345 meses, jan/1998–set/2026**, com o mesmo tipo de transformação e teste recente. No conjunto de informação defasada, AR(1) + primário RTN reduz o RMSE do primário de 0,3373 para **0,3264**; no nominal, não melhora persistência (0,3719 contra 0,3686).

Quando o RTN do próprio mês é conhecido, o benchmark de manter a diferença entre BCB e RTN é forte: RMSE **0,0309** no primário e **0,2085** no nominal, melhor que as regressões contemporâneas testadas. Isso é uma ponte de medição, não prova de antecedência: RTN e BCB de setembro foram publicados em 29/10.

[Nota RTN](docs/ponte_rtn.md) · [resultados](data/regression_rtn/2026-11-23/summary.json) · [figura](figures/rtn_bridge_2026-11-23.svg).

## 5. Pilotos e benchmarks preservados

O [piloto Ipea](docs/piloto_ipea.md) usa 96 meses tratados pelos autores, 85 observações comuns e teste jan/2008–dez/2009. Persistência apresentou menor RMSE: 0,2541 no primário e 0,3735 no nominal. A classe residual 7 não altera a conclusão. A série inclui tratamentos históricos e não foi unida ao Siga bruto atual.

O [benchmark BCB longo](data/benchmark_bcb/2026-11-23/summary.json) conserva 417 pares desde 1992. Para outubro, AR(1) produz −0,3825 de primário e −8,6198 de nominal. A diferença frente ao AR(1) da tabela recente decorre da janela de estimação; ambos estão identificados. Esse benchmark original é de Governo Federal + BCB. A extensão nominal/dívida estima separadamente o consolidado e o federal.

## 6. Reproduzir

Python 3.10+ e NumPy, a partir da raiz. Usar diretório novo para cada estimação.

```bash
python -m pip install -r siga_short_term/requirements.txt
python -m unittest discover -s siga_short_term/tests -v

python siga_short_term/scripts/compare_october_primary_preview.py \
  --month 2026-10 --as-of 2026-11-23 \
  --out siga_short_term/data/processed/previa_primario_nova

python siga_short_term/scripts/estimate_nominal_debt.py \
  --as-of 2026-11-23 --forecast-month 2026-10 \
  --allow-inferred-brl --allow-unconfirmed-month-close \
  --out siga_short_term/data/processed/nominal_divida_novo

python siga_short_term/scripts/estimate_siga_direct.py \
  --as-of 2026-11-23 \
  --allow-inferred-brl --allow-unconfirmed-month-close \
  --expected-release-date 2026-11-30 \
  --out siga_short_term/data/processed/siga_direto_novo

python siga_short_term/scripts/estimate_rtn_bridge.py \
  --out siga_short_term/data/processed/ponte_rtn_nova

python siga_short_term/scripts/estimate_ipea_pilot.py \
  --out siga_short_term/data/processed/piloto_ipea_novo

python siga_short_term/scripts/benchmark_bcb.py \
  --out siga_short_term/data/processed/benchmark_bcb_novo
```

Os dois parâmetros exploratórios do Siga reconhecem hipóteses da entrada; não transformam unidade inferida ou fechamento ausente em fatos certificados. Os processadores de captura, extratores RTN, dados originais e comandos estão nos READMEs de cada base. O [contrato genérico](config/siga_monthly_contract.json) permanece mais estrito e não foi relaxado para acomodar essa coleta.

## 7. Continuidade

A [agenda](AGENDA.md) prioriza obter a receita histórica nos universos anuais observados desde 2004, conciliar um saldo primário, confirmar unidade/fechamento e preservar versões da base. Para a dívida, a próxima etapa é conferir os ajustes patrimoniais e a exposição cambial que a regressão agregada aproxima. O nominal exige atenção ao componente de juros por competência; juros pagos do orçamento não o substituem.

[Histórico e cobertura](docs/historico_siga.md) · [extração direta](docs/extracao.md) · [especificação genérica](docs/regressao_simples.md) · [catálogo](sources/catalogo.json) · [registro da pesquisa](../research_log/2026-11-23.md).

**Crédito:** Banco Central do Brasil — SGS; SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen); Secretaria do Tesouro Nacional — RTN; Gobetti e Orair (Ipea, 2010) na série tratada; IFI/Senado nas referências adicionais.
