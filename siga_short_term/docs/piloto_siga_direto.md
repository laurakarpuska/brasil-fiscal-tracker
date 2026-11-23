# Piloto de projeção com Siga Brasil direto

**Corte: 23 de novembro de 2026.** Este piloto estima os saldos primário e nominal do Governo Central, acumulados em 12 meses e expressos em percentual do PIB, a partir de pagamentos observados diretamente no Siga Brasil. Usa quatro regressões simples e uma referência de persistência. O indicador do Siga é a soma de **Pago + RP Pago**, nas esferas Fiscal e Seguridade, classificada como despesa primária orçamentária ampla pelo Resultado EOF.

O resultado principal é distinto para cada alvo. **Para o primário, nenhum modelo estimado supera a persistência no erro dos últimos 24 meses.** Para o nominal, AR(1) com Siga contemporâneo reduz o RMSE em **6,57%** frente à persistência. Esse ganho é retrospectivo, com dados revisados e informação contemporânea adicional; ainda não comprova desempenho em tempo real. O modelo com Siga defasado não supera a persistência em nenhum dos dois alvos. Os números, coeficientes e previsões individuais estão nos [resultados desta rodada](../data/regression_siga_direct/2026-11-23/summary.json).

## 1. Variáveis e modelos

Para cada mês civil, define-se o fluxo orçamentário:

$$
C_t=\sum_{\substack{\text{esfera}\in\{F,S\}\\\text{EOF}\in\{1,2,3,6,7,8,9\}}}
\bigl(\operatorname{Pago}_t+\operatorname{RP\ Pago}_t\bigr).
$$

O regressor é:

$$
x_t=100\frac{\displaystyle\sum_{j=0}^{11}C_{t-j}/10^6}
{\operatorname{PIB}^{12m}_t}.
$$

O divisor de um milhão converte o Siga, tratado exploratoriamente como reais, para a unidade da série **SGS 4382**, PIB nominal acumulado em 12 meses em R$ milhões. A soma exige os 12 meses civis consecutivos. Ausências não se tornam zero, e uma lacuna não é transposta pela posição da linha na tabela.

Os alvos são as séries fiscais do BCB para Governo Federal e Banco Central, utilizadas como Governo Central: **SGS 5783**, resultado primário, e **SGS 5717**, resultado nominal. Ambas já vêm em percentual do PIB acumulado em 12 meses; **não são novamente somadas**. A convenção nativa de necessidade de financiamento, déficit positivo, é invertida para apresentar **saldo com superávit positivo**. Assim, um resultado projetado de −0,4 representa déficit de 0,4% do PIB no acumulado, não uma despesa nem o saldo isolado do mês. A configuração e as fontes das séries estão em [bcb_series.json](../config/bcb_series.json) e no [manifesto BCB](../data/bcb/manifest.json).

Cada modelo é estimado separadamente para primário e nominal:

| Modelo no código | Equação | Informação de Siga utilizada |
|---|---|---|
| `siga_only` | $y_t=\alpha+\beta x_t+\varepsilon_t$ | Indicador do próprio mês |
| `ar1` | $y_t=\alpha+\rho y_{t-1}+\varepsilon_t$ | Nenhuma |
| `ar1_siga` | $y_t=\alpha+\rho y_{t-1}+\beta x_t+\varepsilon_t$ | Indicador do próprio mês |
| `ar1_siga_lagged` | $y_t=\alpha+\rho y_{t-1}+\beta x_{t-1}+\varepsilon_t$ | Indicador do mês anterior |
| `persistence` | $\widehat y_t=y_{t-1}$ | Nenhuma; sem estimação |

Os dois modelos com $x_t$ recebem a etiqueta `contemporaneous_revised_nowcast`. Os demais recebem `lagged_revised_forecast`. As etiquetas descrevem o conjunto de regressores: não certificam que cada observação histórica estava disponível, com aquele valor, na data de uma previsão original.

O ajuste é por mínimos quadrados ordinários, com intercepto. Os erros padrão dos coeficientes usam **HAC de Bartlett com 11 defasagens** e correção $n/(n-p)$, compartilhando a implementação de [regress_simple.py](../scripts/regress_simple.py). As defasagens respeitam o calendário. Não foram acrescentados seleção automática de variáveis, ajuste de hiperparâmetros, intervalos de previsão ou probabilidades.

## 2. O que foi efetivamente extraído do Siga

A fonte é o universo público **LOA - Despesa Execução.unx, revisão 11**, acessado no [Siga Brasil do Senado](https://www8.senado.leg.br/dwweb/autoLogon.html). A consulta não tinha filtros e continha mês, esfera, Resultado EOF, Pago e RP Pago. Foram lidas **3.234 linhas da grade pública**, preservando suas strings e a ordem original. Os eventos de download não entregaram um arquivo: o original conservado é a captura da grade, **não um CSV ou Excel nativo exportado pelo sistema**. O [manifesto de aquisição](../data/siga_direct/multiyear_2026-11-23/manifest.json) registra essa diferença.

Os metadados do próprio universo informam **fonte SIAFI, periodicidade diária e atualização em 19/11/2026**. A captura ocorreu em 23/11/2026. A data de atualização da base não certifica o fechamento de cada mês nem a completude de todos os registros; a consulta genérica não trouxe o objeto Status Fechamento. A escala monetária tem apoio na comparação independente de 2010 e no RTN, mas o metadado explícito da unidade do objeto não foi obtido. Por isso, a unidade permanece **`BRL_inferred`**, e a base de preços correntes também permanece inferida.

O uso exploratório dessas duas limitações foi autorizado e precisa ser solicitado explicitamente ao script por `--allow-inferred-brl` e `--allow-unconfirmed-month-close`. Esses parâmetros não transformam uma inferência em metadado oficial.

### Classificação e cobertura

O agregado principal seleciona esferas **F/S** e categorias EOF **1, 2, 3, 6, 7, 8 e 9**, preservando os rótulos efetivamente encontrados. A categoria 0 é financeira; categorias não informadas, não aplicáveis ou fora do perímetro permanecem separadas. **RP Pago** significa restos a pagar pagos; não se confunde com o identificador de resultado primário.

A [FAQ oficial do SIOP, pergunta 3](https://www1.siop.planejamento.gov.br/siopdoc/doku.php/faq%3Aalteracoes-orcamentarias) distingue o RP original da lei do RP atual no SIAFI, denominado Resultado EOF. O [tutorial oficial de despesas do Prisma Fiscal](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/relatorios-do-prisma-fiscal/tutoriais/tutorial-despesas-contigenciaveis.pdf), página 14, documenta o objeto EOF no Siga. Os códigos também são descritos pela [CGU](https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/relatorio-de-emendas/emendas-de-bancada-de-comissoes-e-individuais); a [lista de verificação do PLOA 2026, item 26](https://www1.siop.planejamento.gov.br/siopdoc/lib/exe/fetch.php/ploa%3Aquantitativo%3Alista_de_verificacao_do_quantitativo_ploa-2026.pdf) emprega o conjunto primário com esferas 10/20. Essas referências orientam o perímetro, sem pressupor que todos os códigos tenham a mesma presença legal em todos os exercícios. A captura preserva categorias históricas e pagamentos de restos a pagar.

| Trecho observado | Tratamento |
|---|---|
| Janeiro/2001 a dezembro/2009 | EOF não informado; primário ausente e excluído da estimação |
| Janeiro/2010 a outubro/2026 | 202 meses consecutivos com classificação primária observada; elegíveis para o indicador exploratório |
| Novembro/2026 | Mês corrente parcial; excluído |
| Períodos especiais `/00` e `/13` | 236 linhas, todas com valores zero nesta captura; preservadas separadamente, sem remapeamento a meses civis |

O CSV consolidado contém 311 meses civis. As 17 linhas com pelo menos um pagamento negativo são preservadas. Há valores não classificados em alguns meses de 2010 em diante; eles **não são atribuídos ao primário**. A maior participação mensal não classificada, calculada com valores absolutos de Pago e RP Pago para evitar cancelamentos, é 0,000304743282%. Ver [diagnósticos](../data/siga_direct/multiyear_2026-11-23/diagnostics.json) e [cobertura anual](../data/siga_direct/multiyear_2026-11-23/yearly_coverage.csv).

A consulta genérica também não substitui silenciosamente a captura anual anterior. Em 2010, o total geral e o financeiro coincidem mês a mês com aquela captura, mas R$ 110.138,96 de restos a pagar passam do primário para não informado no universo genérico. A diferença está documentada em [comparison_2010.csv](../data/siga_direct/multiyear_2026-11-23/comparison_2010.csv). Ela reforça a necessidade de distinguir EOF atual e o objeto RP da outra consulta.

### Perímetro econômico

O indicador é **despesa primária orçamentária ampla observada no Siga**, incluindo parcelas cujo tratamento fiscal não foi reconciliado, como repartição de receitas. Não representa receita líquida menos despesa, nem reproduz automaticamente a despesa primária do Resultado do Tesouro Nacional. O RTN distingue Valor Pago de ajustes para pagamento efetivo; trocar uma medida pela outra exige conciliação explícita. A regressão aqui não faz essa conciliação.

Receitas do Siga não entram neste exercício. Os pilotos anteriores de [RTN](ponte_rtn.md) e [Ipea](piloto_ipea.md) permanecem separados, sem emendar suas observações ao Siga direto. Os coeficientes descrevem associações entre agregados com denominador comum e janelas sobrepostas; não identificam efeitos causais dos gastos sobre o saldo.

## 3. Amostra comum e avaliação cronológica

Os 12 primeiros fluxos de 2010 produzem o primeiro $x_t$ em dezembro/2010. A exigência de $x_{t-1}$, aplicada igualmente a todos os modelos, desloca o início da amostra para **janeiro/2011**. Os alvos fiscais do BCB observados vão até **setembro/2026**. O resultado é uma amostra comum de **189 meses consecutivos, janeiro/2011 a setembro/2026**, para os dois alvos e todos os modelos.

O ajuste completo usa essas 189 observações. A avaliação separada usa os **24 últimos meses, outubro/2024 a setembro/2026**, sem escolher meses diferentes para modelos que necessitam menos regressores. Para cada mês avaliado $t$, a regressão é reestimada com todas as linhas da amostra comum anteriores a $t$: são **165 observações no primeiro treino e 188 no último**. Nenhum alvo de $t$ ou de meses posteriores entra no treino. O mínimo implementado de 60 observações anteriores é satisfeito.

Esse desenho é uma avaliação **retrospectiva, ou pseudo fora da amostra**, com a versão dos dados capturada nesta rodada. Não há reconstrução das versões publicadas em cada data histórica. Nos modelos contemporâneos, $x_t$ é fornecido para estimar $y_t$, o que lhes dá informação adicional em relação à persistência. O regressor defasado usa tanto o numerador como o PIB do mês anterior; não divide o fluxo defasado pelo PIB futuro.

### Erro nos 24 meses reservados

Todos os erros são em **pontos percentuais do PIB**. RMSE é a raiz do erro quadrático médio; MAE é o erro absoluto médio. Valores menores representam melhor desempenho na mesma amostra.

| Modelo | Primário: RMSE | Primário: MAE | Nominal: RMSE | Nominal: MAE |
|---|---:|---:|---:|---:|
| Siga contemporâneo | 1,370730 | 1,347211 | 1,087715 | 1,074717 |
| AR(1) | 0,339624 | 0,192006 | 0,367670 | 0,256329 |
| AR(1) + Siga contemporâneo | 0,494922 | 0,430818 | **0,344354** | **0,252487** |
| AR(1) + Siga defasado | 0,354137 | 0,206319 | 0,370401 | 0,256195 |
| Persistência | **0,337250** | **0,187083** | 0,368584 | 0,254583 |

Fonte: [summary.json](../data/regression_siga_direct/2026-11-23/summary.json) e [240 projeções individuais do holdout](../data/regression_siga_direct/2026-11-23/holdout.csv).

O Siga isolado ajusta bem alguns movimentos de longo prazo, mas seus erros recentes são grandes. Para o primário, acrescentar o Siga contemporâneo ao AR(1) também piora o erro frente à persistência. Portanto, o piloto não sustenta promover essa especificação a projeção principal do primário.

No nominal, AR(1) com Siga contemporâneo reduz o RMSE de 0,368584 para 0,344354, ganho de **6,57%**. O ganho em erro quadrático, $1-\mathrm{SSE}_{modelo}/\mathrm{SSE}_{persistência}$, é **12,72%**; trata-se de outra métrica, não da redução percentual do RMSE. A comparação não isola antecipação, pois o modelo recebe o Siga do mês corrente. A versão defasada tem RMSE 0,370401, ligeiramente superior ao da persistência.

O arquivo de resumo inclui ainda um $R^2$ descritivo, calculado contra a média dos próprios alvos no holdout. Ele não é apresentado como ganho fora da amostra relativo à persistência. Os 24 alvos acumulados em 12 meses compartilham grande parte de seus fluxos; não são 24 observações economicamente independentes. HAC11 não elimina essa limitação nem corrige revisões históricas.

### Coeficientes do ajuste completo

| Alvo | Modelo | Intercepto | $\rho$ | $\beta$ Siga | Erro padrão HAC11 de $\beta$ | $R^2$ do ajuste |
|---|---|---:|---:|---:|---:|---:|
| Primário | Siga contemporâneo | 27,886485 | — | −1,281115 | 0,057335 | 0,902199 |
| Primário | AR(1) | −0,031018 | 0,981635 | — | — | 0,970499 |
| Primário | AR(1) + Siga contemporâneo | 6,337989 | 0,779837 | −0,291295 | 0,138503 | 0,976129 |
| Primário | AR(1) + Siga defasado | 0,138471 | 0,976165 | −0,007762 | 0,059550 | 0,970502 |
| Nominal | Siga contemporâneo | 25,842214 | — | −1,407344 | 0,174569 | 0,824521 |
| Nominal | AR(1) | −0,140860 | 0,982704 | — | — | 0,974205 |
| Nominal | AR(1) + Siga contemporâneo | 2,353172 | 0,907028 | −0,130243 | 0,109761 | 0,975489 |
| Nominal | AR(1) + Siga defasado | −1,036268 | 1,010106 | 0,046854 | 0,104279 | 0,974365 |

Fonte: [coefficients.csv](../data/regression_siga_direct/2026-11-23/coefficients.csv) e resumo do ajuste. O arquivo de coeficientes preserva os erros padrão de todos os termos. Um $R^2$ elevado dentro da amostra não substitui a avaliação cronológica: o Siga isolado tem $R^2$ de 0,902 no primário e, mesmo assim, o pior RMSE recente.

## 4. Outubro/2026: projeções disponíveis no corte

No corte de **23/11/2026**, a [nota fiscal vigente do BCB](https://www.bcb.gov.br/estatisticas/estatisticasfiscais?lead=false-WECONT), publicada em 29/10, refere-se a setembro. O [calendário oficial](https://www.bcb.gov.br/estatisticas/notas_calendario?modalAberto=Acesso_antecipado_estatisticas) agenda a referência **outubro/2026 para 30/11/2026**. Portanto, os números abaixo antecedem a divulgação agendada. Outubro já terminou no calendário, mas seu fechamento no Siga não foi certificado pela consulta.

O último saldo observado, de setembro, é −0,39% do PIB no primário e −8,66% no nominal. O Siga de outubro e a série de PIB4382 de outubro estão presentes na base adquirida. Isso permite gerar agora os modelos contemporâneos, sem supor que essa disponibilidade tenha existido em todas as datas do exercício histórico.

| Modelo | Primário projetado | Nominal projetado | Informação utilizada |
|---|---:|---:|---|
| Siga contemporâneo | −2,289037 | −7,306497 | Siga e PIB de outubro |
| AR(1) | −0,413855 | −8,651076 | Saldo fiscal de setembro |
| AR(1) + Siga contemporâneo | −0,827348 | −8,569458 | Saldo de setembro; Siga e PIB de outubro |
| AR(1) + Siga defasado | −0,425137 | −8,679683 | Saldo, Siga e PIB de setembro |
| Persistência | −0,390000 | −8,660000 | Saldo fiscal de setembro |

Unidade: **saldo acumulado em 12 meses, em % do PIB**, superávit positivo. Fonte: [forecasts.csv](../data/regression_siga_direct/2026-11-23/forecasts.csv). Nenhum modelo utiliza um alvo fiscal de outubro. O script não usa novembro parcial.

O indicador Siga passa de **23,564731% do PIB em setembro** para **23,554101% em outubro**. Em outubro, o numerador acumulado é R$ **3.170.936,954906 milhões** e o PIB4382 é R$ **13.462.356,1 milhões**. O fluxo primário amplo de outubro é R$ **242.777.250.075,50**, composto de Pago de R$ 240.158.963.018,81 e RP Pago de R$ 2.618.287.056,69. Esses valores constam no [CSV mensal de origem](../data/siga_direct/multiyear_2026-11-23/monthly.csv).

A dispersão entre as projeções do primário, junto ao erro histórico, recomenda conservar a persistência como referência deste piloto. O resultado contemporâneo nominal é uma estimativa candidata a acompanhar na publicação, com as qualificações de unidade e fechamento mantidas. A rodada não altera premissas anuais nem produz intervalo de confiança ou probabilidades de metas fiscais.

Os AR(1) desta nota foram reestimados na amostra comum de 189 meses. Seus valores diferem do [benchmark BCB anterior](../data/benchmark_bcb/2026-11-23/summary.json), com 417 observações desde janeiro/1992, e da [ponte RTN](../data/regression_rtn/2026-11-23/summary.json), com 345 desde janeiro/1998. Essa diferença decorre das amostras, e não de uma substituição dos resultados anteriores.

## 5. Reprodução, arquivos e auditoria

O script dedicado é [estimate_siga_direct.py](../scripts/estimate_siga_direct.py). A partir da raiz do repositório, a reprodução usa Python com NumPy e um **diretório de saída novo**:

```bash
python siga_short_term/scripts/estimate_siga_direct.py \
  --siga siga_short_term/data/siga_direct/multiyear_2026-11-23/monthly.csv \
  --manifest siga_short_term/data/siga_direct/multiyear_2026-11-23/manifest.json \
  --bcb siga_short_term/data/bcb/bcb_monthly.csv \
  --allow-inferred-brl \
  --allow-unconfirmed-month-close \
  --as-of 2026-11-23 \
  --expected-release-date 2026-11-30 \
  --out siga_short_term/data/regression_siga_direct/reproducao_2026-11-23
```

O destino é recusado se já existir. O script valida o hash de entrada, o perímetro, as identidades monetárias, a existência dos valores, a cronologia e as autorizações exploratórias antes de produzir o resultado. Não baixa dados, preenche lacunas ou substitui arquivos de estimativas anteriores.

| Arquivo da rodada | Conteúdo |
|---|---|
| [summary.json](../data/regression_siga_direct/2026-11-23/summary.json) | Método, amostra, proveniência, hashes, limitações e métricas |
| [coefficients.csv](../data/regression_siga_direct/2026-11-23/coefficients.csv) | 20 termos estimados, com erros padrão HAC11 |
| [sample.csv](../data/regression_siga_direct/2026-11-23/sample.csv) | 189 meses comuns, numerador, denominador, alvos e defasagens |
| [fitted.csv](../data/regression_siga_direct/2026-11-23/fitted.csv) | 1.890 observações de ajuste e resíduos, incluindo persistência |
| [holdout.csv](../data/regression_siga_direct/2026-11-23/holdout.csv) | 240 projeções, erros e datas de treinamento |
| [forecasts.csv](../data/regression_siga_direct/2026-11-23/forecasts.csv) | Dez projeções para outubro e os regressores efetivamente utilizados |

Hashes SHA-256 fixados na geração:

| Insumo ou implementação | SHA-256 |
|---|---|
| Siga `monthly.csv` | `a1b47326923f95e1101fbdc765c894ed1796660871755784ccc573e449200fbe` |
| Siga `manifest.json` | `de120cdbf9c66d707033fbfbed00a8ec2a46bf0cb3b12a553a964b1ec73c2e59` |
| Captura original Siga | `41e844a31a13c822af5670c54c5b44cef25326d8bbbe9891ad71ed234eadf6f5` |
| BCB `bcb_monthly.csv` | `22585ae346b6b2d7951258baa9df772a74e9d0f3b2a20c76b60536c7aa76c304` |
| `estimate_siga_direct.py` | `cf95591ecaff7556751a890c59b564bcbf58536b3cf7508b72d41c59643f56db` |
| `regress_simple.py` | `665683bd1e0c246bea3fff2004edf6156c89f8530c9285ec543f97b0050a3c72` |

Os [oito testes específicos](../tests/test_estimate_siga_direct.py) verificam escala, calendário, ausência de preenchimento, informação estritamente anterior no treino, amostra comum, bloqueio de identidades inválidas, autorização explícita e diferença entre uso contemporâneo e defasado. **A suíte completa passou com 68 testes nesta rodada.** Uma auditoria separada refez os regressores a partir da captura original, os alvos e o denominador a partir dos JSONs originais SGS e as estimações por decomposição QR: as 240 projeções do holdout coincidiram, com diferença numérica máxima de 6,49 × 10⁻¹⁴. Também conferiu coeficientes, previsões finais, hashes e exclusão de novembro. Essa auditoria valida a implementação e a linhagem da rodada; as limitações de perímetro, revisão e informação disponível em cada data histórica continuam explícitas.
