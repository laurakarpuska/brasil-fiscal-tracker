# Ponte RTN–BCB: modelos de curto prazo e limites da informação disponível

**Data da estimação: 23/11/2026. Última observação fiscal utilizada: setembro/2026.**

O modelo que acrescenta o saldo do Tesouro do mês anterior ao AR(1) reduz o RMSE do resultado primário em **3,22%** frente à persistência, nos últimos 24 meses da amostra. O ganho é pequeno e foi medido com dados revisados. Para o resultado nominal, a persistência conserva o menor RMSE entre os modelos que usam somente informação anterior ao alvo. A boa aderência das regressões contemporâneas do primário reflete principalmente a proximidade contábil entre o resultado do Tesouro e o resultado do Banco Central; não demonstra capacidade de antecipar a publicação fiscal.

Esta etapa utiliza **dados oficiais do Tesouro Nacional e do Banco Central, sem observações do Siga Brasil**. Os resultados, os coeficientes e os hashes desta nota estão em [summary.json](../data/regression_rtn/2026-11-23/summary.json), [coefficients.csv](../data/regression_rtn/2026-11-23/coefficients.csv) e [holdout.csv](../data/regression_rtn/2026-11-23/holdout.csv).

## 1. Modelos: o que cada especificação procura acrescentar

Estima-se cada modelo separadamente para dois alvos: o saldo primário e o saldo nominal do Governo Central publicados pelo BCB, ambos **acumulados em 12 meses, em percentual do PIB e com superávit positivo**. A notação é:

- $y_t$: alvo BCB primário ou nominal no mês $t$;
- $R_t$: receita líquida RTN acumulada em 12 meses, como percentual do PIB;
- $D_t$: despesa primária RTN na mesma transformação;
- $S_t=R_t-D_t$: saldo primário RTN acima da linha, também em 12 meses/%PIB.

Os cinco modelos estimados por mínimos quadrados ordinários têm intercepto. Os dois benchmarks não estimam parâmetros.

| Identificador no código | Equação | Pergunta examinada | Informação exigida |
|---|---|---|---|
| `rtn_balance_only` | $y_t=a+bS_t$ | Quanto a ponte contábil simples explica do alvo? | Saldo RTN do próprio mês |
| `ar1` | $y_t=a+\rho y_{t-1}$ | Qual o desempenho da persistência estimada? | Alvo BCB anterior |
| `ar1_rtn_balance` | $y_t=a+\rho y_{t-1}+bS_t$ | O saldo contemporâneo acrescenta informação ao AR(1)? | Alvo anterior e saldo RTN do próprio mês |
| `ar1_rtn_components` | $y_t=a+\rho y_{t-1}+b_RR_t+b_DD_t$ | Separar receita e despesa melhora a ponte, sem impor coeficientes opostos? | Alvo anterior e componentes RTN do próprio mês |
| `ar1_rtn_balance_lagged` | $y_t=a+\rho y_{t-1}+bS_{t-1}$ | O saldo RTN já observado melhora a projeção seguinte? | Alvo BCB e saldo RTN anteriores |
| `persistence` | $\widehat y_t=y_{t-1}$ | Referência sem estimação para a informação defasada | Alvo BCB anterior |
| `bridge_gap_persistence` | $\widehat y_t=y_{t-1}+(S_t-S_{t-1})$ | Referência sem estimação para quem já dispõe do RTN do próprio mês | Alvo anterior e saldos RTN atual e anterior |

O último benchmark equivale a $S_t+(y_{t-1}-S_{t-1})$: atualiza o saldo RTN e conserva a diferença anterior entre BCB e Tesouro. Para o primário, essa diferença reúne ajustes e discrepâncias entre as apurações. Para o nominal, inclui também o efeito dos juros. É uma referência contemporânea mais exigente que comparar toda regressão com a persistência de $y$.

## 2. Dois conjuntos de informação, uma amostra comum

### Ponte contemporânea revisada

Os modelos `rtn_balance_only`, `ar1_rtn_balance`, `ar1_rtn_components` e o benchmark `bridge_gap_persistence` recebem `availability=contemporaneous_revised_bridge`. Eles usam $S_t$, ou seus componentes, já realizados no próprio mês do alvo. A comparação principal de seus erros é com o benchmark da diferença BCB–RTN.

O RTN de setembro/2026 foi publicado em **29/10/2026**, mesma data da nota de estatísticas fiscais do BCB referente a setembro.[^rtnset][^bcbnota] A coincidência das datas não demonstra acesso antecedente ao alvo. Esta base não reconstrói horários de divulgação nem versões históricas dos números. A elevada aderência contemporânea é, portanto, evidência de uma ponte entre apurações após sua divulgação, não de antecipação do resultado fiscal.

### Projeção defasada com dados revisados

`ar1`, `ar1_rtn_balance_lagged` e `persistence` recebem `availability=lagged_revised_forecast`. A equação usa somente valores de meses anteriores ao alvo. Na avaliação, porém, esses valores são os números revisados presentes nos arquivos coletados em 23/11/2026. O rótulo identifica a especificação; **não certifica um teste em tempo real**.

Uma execução operacional deve aguardar a disponibilidade de todos os dados do mês anterior. Sem um arquivo das versões que eram conhecidas em cada data, não se pode afirmar que os mesmos erros seriam obtidos em produção. Em especial, a defasagem de $S$ inclui também a defasagem de seu denominador: $S_{t-1}$ utiliza o PIB de 12 meses terminado em $t-1$, sem aproveitar o PIB de $t$.

## 3. Fonte, perímetro e identidades

O RTN é a estatística da STN **acima da linha**, construída a partir de receitas e despesas. O perímetro é Governo Central: Tesouro Nacional, Previdência Social e Banco Central. Os alvos BCB são apurados **abaixo da linha**; as duas metodologias são complementares e podem apresentar ajustes e discrepâncias.[^rtnmetodo]

A extração usa a edição de setembro/2026 da [planilha histórica oficial](https://thot-arquivos.tesouro.gov.br/publicacao-anexo/29566), aba `1.1`, em R$ milhões correntes. O [source_manifest.json](../data/rtn/2026-09/source_manifest.json) registra a origem, o hash do XLSX, as células, a unidade, o perímetro, o momento de coleta e as notas da publicação. O CSV mensal tem exatamente seis campos:

| Campo | Conteúdo | Linha da aba 1.1 |
|---|---|---:|
| `month` | Mês de referência, `YYYY-MM` | 5 |
| `gross_revenue_brl_mn` | Receita total | 6 |
| `revenue_sharing_brl_mn` | Transferências por repartição de receita | 29 |
| `net_revenue_brl_mn` | Receita líquida de repartição | 38 |
| `primary_expenditure_brl_mn` | Despesa total primária do RTN | 39 |
| `primary_balance_above_line_brl_mn` | Resultado primário acima da linha | 66 |

Para cada mês, o programa exige:

$$
\text{Receita líquida}=\text{Receita total}-\text{Repartição},
$$

$$
\text{Saldo primário RTN}=\text{Receita líquida}-\text{Despesa primária}.
$$

As identidades passaram nos 357 meses. Os maiores resíduos absolutos foram, respectivamente, **$4{,}864\times10^{-9}$** e **$9\times10^{-12}$ R$ milhão**, abaixo da tolerância numérica de $10^{-6}$ R$ milhão, equivalente a R$ 1. Essa tolerância preserva a precisão das células do XLSX, em vez de arredondar os dados pela aparência da planilha. Na extração de origem, os 1.785 valores dos cinco agregados também foram conferidos entre as abas `1.1` e `1.2`; as posições das células das duas abas estão registradas no manifesto.

As identidades acima não impõem igualdade entre o saldo RTN e o saldo BCB. A própria planilha registra uma reconciliação com ajustes metodológicos e discrepância estatística. Entre as diferenças metodológicas descritas nas notas estão tratamentos de caixa e competência, recursos de PIS/Pasep e compensações da LC 194/2022. Essas informações foram preservadas no manifesto; a regressão não as força a zero nem as utiliza como regressores contemporâneos adicionais.

### Pagamento efetivo, Valor Pago e Siga Brasil

As notas do RTN definem a receita pelo ingresso efetivo na Conta Única e a despesa pelo critério de **pagamento efetivo**, associado ao saque nessa conta. O Tesouro mantém também uma família distinta de **Despesas e Transferências Totais pelo critério Valor Pago**, identificada separadamente em sua documentação.[^rtnmetodo][^seriestn] Essa família não é o CSV usado neste exercício.

Uma consulta do Siga com `Pago` e `RP Pago` constitui outro insumo. Sua utilização exige conferir classificação primária, restos a pagar, transferências, intraorçamentárias, calendário e corte de extração. Não se presume equivalência automática entre a soma desses campos, o agregado de Valor Pago do Tesouro e o pagamento efetivo do RTN. A ponte deste documento é **RTN–BCB**; ela oferece referências contábeis e estatísticas para uma futura extração Siga, sem substituir a identidade dessa fonte.

## 4. Transformação, duas amostras históricas e desenho de validação

Os valores mensais RTN são transformados por:

$$
R_t=100\frac{\sum_{j=0}^{11}\text{Receita líquida}_{t-j}}{PIB^{12m}_t},\qquad
D_t=100\frac{\sum_{j=0}^{11}\text{Despesa}_{t-j}}{PIB^{12m}_t},\qquad
S_t=R_t-D_t.
$$

O denominador é o PIB nominal acumulado em 12 meses, **SGS 4382**. Os alvos são as séries **5783**, primário, e **5717**, nominal, do Governo Federal e Banco Central; os códigos, conceitos e URLs estão na [configuração das séries BCB](../config/bcb_series.json). O arquivo BCB preserva a convenção original de NFSP, déficit positivo, e fornece colunas de saldo com sinal invertido. Os modelos usam essas colunas de saldo, com superávit positivo. Como os alvos já estão em 12 meses/%PIB, eles **não são somados novamente**.

| Etapa | Cobertura | Quantidade |
|---|---|---:|
| Fluxos mensais RTN | jan/1997–set/2026 | 357 |
| Janelas completas RTN de 12 meses | dez/1997–set/2026 | 346 |
| Amostra comum, incluindo $S_{t-1}$ | jan/1998–set/2026 | 345 |
| Holdout comum | out/2024–set/2026 | 24 |
| Treino crescente no holdout | 321 observações na primeira origem; 344 na última | 24 estimações por modelo e alvo |

Todas as defasagens são por calendário. Ausência de um mês não aproxima dois meses distantes e não vira zero. Os modelos compartilham exatamente as mesmas 345 observações; não se concede uma amostra maior ao AR(1) nesta comparação.

Em cada origem do holdout, os coeficientes são reestimados apenas com observações anteriores ao mês avaliado. O alvo corrente ou futuro não entra no treinamento. O uso de $R_t$, $D_t$ ou $S_t$ é permitido somente nos modelos expressamente classificados como pontes contemporâneas.

Os erros padrão dos coeficientes da amostra integral usam **HAC de Bartlett, 11 defasagens mensais**, com correção $n/(n-p)$. Isso considera dependência temporal na estimação da covariância, mas não elimina revisões, quebras de regime, sobreposição das janelas ou a pequena quantidade de informação independente em 24 meses de avaliação. Não foram produzidos intervalos de previsão, probabilidades ou testes de superioridade preditiva.

### Diferença para o benchmark BCB anterior

O [benchmark exclusivamente BCB](../data/benchmark_bcb/2026-11-23/summary.json) anterior estimava AR(1) sobre **417 pares mensais, de jan/1992 a set/2026**, a partir de 418 observações fiscais iniciadas em dez/1991. A ponte atual reestima o AR(1) na amostra comum de **345 pares, iniciada em jan/1998**.

Assim, os coeficientes e as projeções AR(1) desta nota diferem dos resultados anteriores **por mudança da amostra de estimação**. Os arquivos anteriores não foram revisados nem substituídos. Ambos os exercícios utilizam o mesmo hash do CSV BCB e o mesmo período de holdout.

## 5. Resultados de validação: RMSE e MAE

Os erros estão em **pontos percentuais do PIB**, para o saldo acumulado em 12 meses. RMSE dá maior peso a erros grandes; MAE mede o erro absoluto médio.

### Informação anterior ao alvo

| Modelo | RMSE primário | MAE primário | RMSE nominal | MAE nominal |
|---|---:|---:|---:|---:|
| Persistência | 0,337250 | 0,187083 | **0,368584** | 0,254583 |
| AR(1) | 0,333838 | 0,185188 | 0,369399 | 0,257970 |
| AR(1) + saldo RTN defasado | **0,326406** | **0,179153** | 0,371909 | **0,254064** |

Para o primário, acrescentar $S_{t-1}$ reduz o RMSE de 0,337250 para 0,326406 p.p., uma melhora relativa de **3,22%**. A redução correspondente do erro quadrático médio é **6,33%**. São medidas diferentes; 6,33% não é a queda do RMSE. Para o nominal, a pequena redução do MAE vem acompanhada de RMSE maior que o da persistência. Este recorte não sustenta uma conclusão de ganho consistente no nominal.

### Informação contemporânea

| Modelo ou benchmark | RMSE primário | MAE primário | RMSE nominal | MAE nominal |
|---|---:|---:|---:|---:|
| Saldo RTN somente | 0,053250 | 0,036885 | 2,682580 | 2,655275 |
| AR(1) + saldo RTN | 0,046425 | 0,033730 | 0,413013 | 0,345665 |
| AR(1) + receita líquida + despesa | 0,054077 | 0,043101 | 0,413538 | 0,346416 |
| **Conservação da diferença BCB–RTN** | **0,030868** | **0,021378** | **0,208534** | **0,170385** |

O benchmark contábil contemporâneo supera as três regressões contemporâneas nos dois alvos. Portanto, a forte redução do erro primário quando se fornece o RTN do próprio mês não deve ser atribuída automaticamente à regressão: uma atualização contábil sem estimação teve desempenho melhor.

O resumo calcula o ganho relativo como $1-SSE_{modelo}/SSE_{referência}$. A referência é persistência para modelos defasados e conservação da diferença BCB–RTN para modelos contemporâneos. Valor positivo favorece o modelo. O R² também está disponível no resumo, definido contra a média dos alvos da respectiva amostra e identificado como descritivo; não é usado como substituto da comparação de previsão.

## 6. Coeficientes: proximidade contábil e persistência

Na especificação com receita e despesa separadas, os coeficientes integrais são:

| Alvo | Intercepto | $\rho$ | $b_R$ | EP HAC11 de $b_R$ | $b_D$ | EP HAC11 de $b_D$ |
|---|---:|---:|---:|---:|---:|---:|
| Primário | −0,574809 | 0,095040 | +0,941605 | 0,038007 | −0,908490 | 0,035533 |
| Nominal | −0,307726 | 0,919845 | +0,091107 | 0,058668 | −0,095695 | 0,057548 |

Os coeficientes do primário próximos de $+1$ para receita e $-1$ para despesa são compatíveis com a relação contábil entre os agregados. Para o nominal, a maior parte da persistência permanece no próprio alvo; receitas e despesas primárias não descrevem sozinhas a dinâmica dos juros. Essas associações não têm interpretação causal: além da ligação contábil, as variáveis compartilham denominador e janelas sobrepostas.

No modelo defasado, os coeficientes relevantes são:

| Alvo | Intercepto | $\rho$ | EP HAC11 de $\rho$ | $b$ de $S_{t-1}$ | EP HAC11 de $b$ |
|---|---:|---:|---:|---:|---:|
| Primário | +0,006873 | 0,720050 | 0,152953 | +0,272714 | 0,165144 |
| Nominal | −0,005675 | 1,002123 | 0,033014 | −0,013282 | 0,059781 |

Não foi imposta restrição de estabilidade a $\rho$. O exercício produz somente um passo; não estende recursivamente esses parâmetros para trajetórias anuais. O ajuste integral elevado também não garante bom desempenho recente: o modelo nominal baseado somente em $S_t$ tem R² integral de 0,826120, mas RMSE de 2,682580 p.p. no holdout.

## 7. Projeções para outubro/2026

As projeções foram calculadas em **23/11/2026**, a partir de observações fiscais até setembro. O alvo é o **saldo acumulado em 12 meses encerrados em outubro**, e não o fluxo fiscal isolado de outubro. Como outubro já havia terminado na data do cálculo, estas saídas não devem ser apresentadas como previsões produzidas antes do início ou do encerramento daquele mês.

| Modelo | Saldo primário, %PIB | Saldo nominal, %PIB |
|---|---:|---:|
| Persistência | −0,390000 | −8,660000 |
| AR(1), amostra comum de 345 meses | −0,383172 | −8,643492 |
| AR(1) + saldo RTN defasado | −0,378939 | −8,678945 |

O saldo RTN usado como regressor defasado é o de setembro: **−0,384988858% do PIB**. O modelo não precisa de receita, despesa ou PIB de outubro. As pontes contemporâneas e o benchmark da diferença não geram projeção de outubro, pois precisariam do saldo RTN daquele mês. As seis linhas estão em [forecasts.csv](../data/regression_rtn/2026-11-23/forecasts.csv), com `real_time_validated=False`.

Para referência, o AR(1) exclusivamente BCB estimado desde jan/1992 havia produzido −0,382519% do PIB para o primário e −8,619796% para o nominal. A diferença para a tabela acima decorre da amostra comum mais curta usada nesta ponte, conforme a seção 4.

## 8. Reprodução e controles

Ambiente utilizado: **Python 3.12.14 e NumPy 2.3.5**. A estimação utiliza NumPy e biblioteca padrão, reutilizando as funções de regressão e calendário de `regress_simple.py`.

Executar a partir da raiz do repositório, escolhendo um diretório de saída ainda inexistente:

```bash
python siga_short_term/scripts/estimate_rtn_bridge.py \
  --rtn siga_short_term/data/rtn/2026-09/rtn_monthly.csv \
  --manifest siga_short_term/data/rtn/2026-09/source_manifest.json \
  --bcb siga_short_term/data/bcb/bcb_monthly.csv \
  --as-of 2026-11-23 \
  --out siga_short_term/data/regression_rtn/2026-11-23_repro
```

`--out` é obrigatório e não permite sobrescrita. A pasta `_repro` é um exemplo; uma nova repetição exige outro nome. O script verifica schema, perímetro, hash, cobertura e identidades antes de criar a saída. Os arquivos produzidos são `summary.json`, `coefficients.csv`, `sample.csv`, `fitted.csv`, `holdout.csv` e `forecasts.csv`. A amostra contém 345 linhas; o holdout contém 336 linhas, correspondentes a 24 meses × 2 alvos × 7 modelos/benchmarks.

Os **nove testes focados passaram**. Eles cobrem calendário, PIB defasado, ausência de aprendizado com o alvo corrente/futuro, mesmos meses entre modelos, benchmark contábil, perímetro, hashes, identidades e restrição dos modelos autorizados a produzir projeções. Um teste independente gera os alvos a partir de fluxos mensais e parâmetros dinâmicos conhecidos; a estimação recupera intercepto, persistência e coeficientes de receita e despesa com tolerância de $10^{-9}$.

```bash
python -m unittest discover \
  -s siga_short_term/tests \
  -p 'test_estimate_rtn_bridge.py' -v
```

### Hashes SHA-256 da execução documentada

| Objeto | SHA-256 |
|---|---|
| XLSX RTN setembro/2026 | `8eb4abf01278d083b17d3bd4d381173416bd11965394d22afdd63294207aaab4` |
| `data/rtn/2026-09/rtn_monthly.csv` | `07f0d6bef387fb0251f4d01af33fe802dc4626287512d721fe8a7a4e46dc0fd0` |
| `data/rtn/2026-09/source_manifest.json` | `5c0464ea109973039e0b090ba014187c5a54e8c1c633a61a81b77e1dc16d9637` |
| `data/bcb/bcb_monthly.csv` | `22585ae346b6b2d7951258baa9df772a74e9d0f3b2a20c76b60536c7aa76c304` |
| `scripts/estimate_rtn_bridge.py` | `1f151bb086caed7f023375ef38bf187a6f5d0253d42809bc144d7a02405dad1c` |
| `scripts/regress_simple.py` | `665683bd1e0c246bea3fff2004edf6156c89f8530c9285ec543f97b0050a3c72` |

A obtenção de novas versões do RTN, do BCB ou do código pode modificar os resultados. A reprodução desta execução deve conservar os bytes identificados acima. Esta etapa não altera os resultados anteriores, não incorpora dados Siga e não modifica premissas anuais.

## Fontes

[^rtnset]: Tesouro Nacional, [Boletim Resultado do Tesouro Nacional — setembro/2026](https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn/2026/9), publicado em 29/10/2026. [Anexo oficial da série histórica](https://thot-arquivos.tesouro.gov.br/publicacao-anexo/29566). Origem e células preservadas em `data/rtn/2026-09/source_manifest.json`.

[^rtnmetodo]: Tesouro Nacional, [Resultado do Tesouro Nacional: metodologia, abrangência e acesso às séries](https://www.gov.br/tesouronacional/pt-br/estatisticas-fiscais-e-planejamento/resultado-do-tesouro-nacional-rtn). As notas específicas de pagamento efetivo estão nas abas 1.1 e 1.2 da planilha de setembro/2026 e foram preservadas no manifesto local.

[^bcbnota]: Banco Central do Brasil, [Estatísticas fiscais](https://www.bcb.gov.br/estatisticas/estatisticasfiscais), nota para a imprensa de 29/10/2026, referente a setembro. [Histórico oficial de 2026](https://www.bcb.gov.br/estatisticas/historicofiscais?ano=2026) e [PDF da nota de 29/10/2026](https://aprendervalor.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/202610_Texto_de_estatisticas_fiscais.pdf).

[^seriestn]: Tesouro Nacional, [catálogo das Séries Temporais do Tesouro Nacional](https://www.tesourotransparente.gov.br/ckan/dataset/seriestemporaisdotesouronacional), com famílias distintas para o resultado fiscal mensal e para despesas e transferências pelo critério Valor Pago.
