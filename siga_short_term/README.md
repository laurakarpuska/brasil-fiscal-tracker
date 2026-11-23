# Siga Brasil × BCB: regressão fiscal de curto prazo

**Atualização: 23/11/2026.** A base direta do Siga foi adquirida e as regressões recentes foram executadas. Capturamos **311 meses de despesa, jan/2001–nov/2026**; a classificação primária é utilizável desde **2010**. A amostra comum dos modelos tem **189 meses, jan/2011–set/2026**. Há também **357 meses do RTN desde 1997**, além do BCB mensal desde 1991 e dos pilotos anteriores preservados.

**Resultado principal:** no teste recente, a persistência continua melhor para o **primário**. Para o **nominal**, AR(1) + Siga do próprio mês reduz o RMSE em **6,57%** frente à persistência. É ganho retrospectivo com dados revisados e informação contemporânea; ainda não demonstra antecipação em tempo real.

## 1. Modelos estimados com Siga direto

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

## 2. Exercício para outubro de 2026

Saldo **acumulado em 12 meses, % do PIB**, com corte de 23/11/2026. Não são números do fluxo de outubro isolado.

| Modelo | Primário | Nominal |
| --- | ---: | ---: |
| Persistência | -0,3900 | -8,6600 |
| AR(1) | -0,4139 | -8,6511 |
| AR(1) + Siga defasado | -0,4251 | -8,6797 |
| AR(1) + Siga do mês | -0,8273 | -8,5695 |

O modelo Siga isolado também foi preservado nos [resultados completos](data/regression_siga_direct/2026-11-23/forecasts.csv): −2,2890 para primário e −7,3065 para nominal, com desempenho de teste insuficiente para promover essas saídas a estimativa principal.

**Leitura de pesquisa:** manter persistência/AR(1) como referências do primário; tratar −8,5695 do nominal como candidato de nowcast a acompanhar, ao lado da persistência −8,6600. A grande dispersão do primário revela fragilidade da especificação baseada apenas em gasto. Não se deve selecionar automaticamente uma previsão porque ela usa mais dados.

A captura Siga e o PIB de outubro já estavam disponíveis nesta coleta. A divulgação fiscal do BCB para outubro está [agendada para 30/11/2026, 11h30](https://www.bcb.gov.br/estatisticas/notas_calendario?modalAberto=Acesso_antecipado_estatisticas). Isso situa este exercício antes da publicação agendada, mas não valida a disponibilidade histórica de cada regressor. A base informa atualização em 19/11; o status formal de fechamento de outubro não foi observado. **Novembro, parcial, está excluído.**

## 3. Histórico efetivamente adquirido

| Base / unidade | Cobertura recebida | Meses |
| --- | --- | ---: |
| BCB GC primário/nominal/juros, R$ milhões mensais — 4639/4573/4606 | fev/1991–set/2026 | 428 |
| BCB GC primário/nominal/juros, 12 meses/% PIB — 5783/5717/5750 | dez/1991–set/2026 | 418 |
| BCB consolidado mensal — 4649/4583/4616 | dez/2001–set/2026 | 298 |
| BCB consolidado 12 meses/% PIB — 5793/5727/5760 | nov/2002–set/2026 | 287 |
| PIB mensal e 12 meses — 4380/4382 | fev/1990–out/2026 | 441 |
| **Siga direto, despesa bruta** | **jan/2001–nov/2026** | **311** |
| Siga direto, despesa classificável anterior ao mês corrente | jan/2010–out/2026 | 202 |
| Siga direto, receita bruta/dedução/líquida | jan/2026–nov/2026 | 11 |
| **RTN oficial, fluxos mensais** | **jan/1997–set/2026** | **357** |
| RTN, despesa e transferências em Valor Pago | jan/2008–set/2026 | 225 |
| Siga/Siafi tratado pelo Ipea, 16 componentes | jan/2002–dez/2009 | 96 |
| Referências IFI/Siga de 2022 | seis meses esparsos | 6 |

O [painel BCB](data/bcb/bcb_monthly.csv) preserva as 14 séries e seus [originais/hashes](data/bcb/manifest.json). O catálogo mensal anuncia jan/1991, mas a API entregou as séries fiscais desde fevereiro; não houve preenchimento. Outubro contém PIB e mantém resultados fiscais vazios.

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

O [benchmark BCB longo](data/benchmark_bcb/2026-11-23/summary.json) conserva 417 pares desde 1992. Para outubro, AR(1) produz −0,3825 de primário e −8,6198 de nominal. A diferença frente ao AR(1) da tabela recente decorre da janela de estimação; ambos estão identificados. As séries fiscais consolidadas ficam disponíveis, mas o alvo deste módulo é Governo Federal + BCB.

## 6. Reproduzir

Python 3.10+ e NumPy, a partir da raiz. Usar diretório novo para cada estimação.

```bash
python -m pip install -r siga_short_term/requirements.txt
python -m unittest discover -s siga_short_term/tests -v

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

A [agenda](AGENDA.md) prioriza obter a receita histórica nos universos anuais observados desde 2004, conciliar um saldo primário, confirmar unidade/fechamento e começar a preservar versões da base. O nominal exige atenção ao componente de juros por competência; juros pagos do orçamento não o substituem.

[Histórico e cobertura](docs/historico_siga.md) · [extração direta](docs/extracao.md) · [especificação genérica](docs/regressao_simples.md) · [catálogo](sources/catalogo.json) · [registro da pesquisa](../research_log/2026-11-23.md).

**Crédito:** Banco Central do Brasil — SGS; SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen); Secretaria do Tesouro Nacional — RTN; Gobetti e Orair (Ipea, 2010) na série tratada; IFI/Senado nas referências adicionais.
