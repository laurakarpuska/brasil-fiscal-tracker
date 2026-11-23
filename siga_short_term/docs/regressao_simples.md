# Regressão simples: Siga Brasil e resultados do BCB

Decisão de 23/11/2026: obter o maior histórico mensal comparável e começar por regressões simples. Esta página descreve a especificação para o agregado primário Siga normalizado, cuja extração atual ainda falta. **Já foi estimado um [piloto histórico](piloto_ipea.md) com 96 meses Siga tratados pelo Ipea**, usando indicador de gasto não financeiro e esquema próprio. Esse indicador não é uma exportação direta do primário Siga. Há também um benchmark atual exclusivamente BCB.

## 1. Variáveis e perímetro

O alvo principal é **Governo Federal + Banco Central**, que inclui Tesouro e Previdência Social. Não somar novamente INSS a esse agregado. O setor público consolidado foi preservado como alternativa de dados; a execução federal do Siga não abrange a execução própria dos estados e municípios.

As séries BCB são resultados abaixo da linha. Os códigos e URLs de cada série estão em [bcb_series.json](../config/bcb_series.json); os períodos efetivamente recebidos estão no [manifesto](../data/bcb/manifest.json).

| Conceito GC | Fluxo mensal, R$ milhões | Acumulado em 12 meses, % do PIB |
| --- | ---: | ---: |
| NFSP primária | 4639 | 5783 |
| NFSP nominal | 4573 | 5717 |
| Juros nominais | 4606 | 5750 |

O painel guarda a convenção NFSP original, com déficit positivo, e cria colunas de saldo com sinal invertido: `saldo = −NFSP`. Assim, `saldo_nominal = saldo_primário − juros`, ressalvadas as diferenças da fonte registradas no manifesto. O BCB apura primário pelo caixa e juros por competência; o nominal não deve ser reconstruído simplesmente subtraindo juros pagos na execução orçamentária do Siga. Fonte: [conceitos BCB](https://dadosabertos.bcb.gov.br/dataset/4639-nfsp-sem-desvalorizacao-cambial---fluxo-mensal-corrente---resultado-primario---total---governo).

## 2. Indicador do Siga

O modo padrão `primary_balance` recebe um agregado mensal preparado explicitamente:

`saldo_primário_Siga = receita_primária_líquida_de_repartição − despesa_primária_de_caixa`.

Na despesa, incluir pago do orçamento corrente + RAP pago e excluir transferências de repartição já deduzidas da receita. Eliminar duplicidades intraorçamentárias; não considerar amortizações ou receitas financeiras como primárias. A classificação e sua estabilidade por exercício precisam ser verificadas na exportação. A receita deve distinguir arrecadação, deduções, restituições e transferências, preservando uma ponte verificável para o agregado.

Para começar assim que uma exportação de despesa estiver disponível, `--regressor primary_expenditure` utiliza apenas **despesa primária de caixa**, em valor positivo de desembolso. Esse modo dispensa a coluna de receita. Não é uma medida de resultado primário e pode ter menor poder explicativo quando a variação do saldo decorre de arrecadação.

O [contrato mensal](../config/siga_monthly_contract.json) exige mês, cobertura fechada, corte dos dados e proveniência. Ele descreve a entrada interna já normalizada. O script não lê universalmente o XLSX nativo, não classifica receitas/despesas e não certifica um de–para contábil. Conservar o export bruto antes de qualquer adaptação; não criar valores demonstrativos no diretório de dados reais.

## 3. Duas regressões

Para cada alvo `k ∈ {primário, nominal}`:

`y_BCB,k,t = α_k + β_k × x_Siga,t + ε_k,t`.

O padrão `rolling12_pct_gdp` constrói `x_Siga,t = 100 × soma dos últimos 12 fluxos mensais / PIB nominal de 12 meses`. Usa o denominador SGS 4382, em R$ milhões. Exige doze meses consecutivos observados. Os alvos são as séries BCB já expressas em 12 meses/% do PIB; não são acumulados novamente.

Se o Siga começar efetivamente em janeiro/2002, o primeiro indicador completo de 12 meses será dezembro/2002. Esse início é uma consequência do cálculo, não uma afirmação de que a base já foi extraída.

O modo `monthly_brl_mn` usa fluxos mensais em R$ milhões e inclui intercepto mais onze indicadores de mês do ano. Ele preserva variações mensais que a soma de 12 meses suaviza, mas níveis nominais ao longo de décadas podem refletir inflação, crescimento e quebras. Avaliar estabilidade e comportamento dos resíduos antes de dar interpretação econômica aos coeficientes.

Não incluir juros BCB contemporâneos como explicação do nominal neste exercício: eles integram contabilmente o resultado e, sem comprovar antecipação de divulgação, não oferecem informação antecipada independente. A regressão nominal com Siga é um teste simples de associação; é plausível que fatores financeiros expliquem grande parte do resíduo.

## 4. Estimação e avaliação

MQO com NumPy. Erros-padrão HAC/Bartlett, com 11 defasagens no padrão de 12 meses, consideram a dependência serial associada à sobreposição. A alternativa mensal usa HC1, robusto à heterocedasticidade, sem correção de autocorrelação; sua inferência é exploratória e exige revisão dos resíduos. Preservar a distância de calendário quando há lacunas. A correção não resolve não estacionariedade, mudanças de regime nem quebra de comparabilidade.

O script ajusta a amostra completa e, quando há pelo menos 84 meses elegíveis e treinamento suficiente, avalia cronologicamente os últimos 24 meses, reestimando apenas com meses anteriores. Compara com persistência do alvo do mês anterior, quando observada. Arquivos de saída registram amostra, coeficientes, ajuste e avaliação.

São exercícios com **histórico revisado baixado agora**. Usar o Siga do próprio mês pressupõe conhecer esse indicador naquele momento. Sem versões antigas, datas de publicação e cortes intramensais, o resultado é retrospectivo e não mede um nowcast operacional. R² alto em séries sobrepostas ou com denominador comum não comprova capacidade de antecipação. Examinar também o desempenho mensal, erros fora da amostra e eventuais quebras.

## 5. Comandos

Da raiz do repositório:

```bash
python -m pip install -r siga_short_term/requirements.txt

# Padrão: saldo Siga, 12 meses/% do PIB, Governo Central.
python siga_short_term/scripts/regress_simple.py --siga caminho/siga_mensal.csv --out siga_short_term/data/processed/saldo_12m

# Primeiro teste possível com a série de despesa.
python siga_short_term/scripts/regress_simple.py --siga caminho/siga_despesa_mensal.csv --regressor primary_expenditure --out siga_short_term/data/processed/despesa_12m

# Fluxos mensais e sazonalidade.
python siga_short_term/scripts/regress_simple.py --siga caminho/siga_mensal.csv --mode monthly_brl_mn --out siga_short_term/data/processed/saldo_mensal
```

Não reutilizar diretório de saída. O arquivo BCB padrão é o painel versionado; `--bcb` permite selecionar uma coleta posterior. Ausência do Siga ou entrada inválida encerra o comando sem produzir coeficientes.

## 6. Dados, controle e próxima ação

A coleta BCB preserva 14 respostas originais e seus hashes; não interpola, não preenche zeros e não corrige diferenças de identidade da fonte. Foram encontrados desvios antigos, mas as identidades do Governo Central passam na tolerância adotada em todo o intervalo de janeiro/2001 a setembro/2026.

Falta um export mensal Siga abrangendo todos os órgãos dos orçamentos fiscal e da seguridade social, no maior intervalo disponível. A [investigação histórica](historico_siga.md) detalha o pedido mínimo e os limites de 2001. Receber primeiro a despesa já permite rodar a opção correspondente; receita e transferências permitem depois a especificação de saldo.
