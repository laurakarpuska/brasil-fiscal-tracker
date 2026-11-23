# Siga Brasil × BCB: regressão fiscal de curto prazo

**Atualização: 23/11/2026.** Já há uma primeira estimação histórica: recuperamos **96 meses de dados do Siga tratados pelo Ipea, de janeiro/2002 a dezembro/2009**, e rodamos regressões para primário e nominal do Governo Federal + Banco Central. O histórico direto e atualizado do Siga ainda precisa ser adquirido.

**Resultado principal:** na amostra histórica, o indicador de gasto isolado explica parte da variação do primário, mas apresenta erros retrospectivos maiores que a persistência. Acrescentá-lo ao AR(1) melhora um pouco o primário; a persistência continua com menor RMSE. Para o nominal, o indicador acrescenta pouco. Essa conclusão se refere ao indicador e ao período testados, sem medir o valor de um painel Siga atual com receita e despesa.

## 1. Primeira regressão histórica

O indicador `x` é a soma móvel de 12 meses das classes não financeiras 1–5 publicadas por Gobetti e Orair no TD1485 do Ipea, dividida pelo PIB nominal de 12 meses. Ele inclui transferências intergovernamentais e FCDF; **não equivale à despesa primária líquida do RTN nem a um saldo primário**. Os ajustes históricos dos autores foram preservados.

Modelos: `y = α + βx`, `y = α + ρy(-1)` e `y = α + ρy(-1) + βx`, estimados separadamente para primário e nominal. Saldos usam superávit positivo. A amostra comum tem **85 observações, dez/2002–dez/2009**; os 24 meses finais são avaliados com reestimação apenas sobre meses anteriores.

| Modelo | RMSE primário | RMSE nominal |
| --- | ---: | ---: |
| Indicador Siga/Ipea isolado | 0,8042 | 1,3633 |
| AR(1) | 0,2752 | 0,3810 |
| AR(1) + indicador Siga/Ipea | 0,2673 | 0,3822 |
| **Persistência: repetir o último resultado** | **0,2541** | **0,3735** |

RMSE em pontos percentuais do PIB, no período jan/2008–dez/2009. Trata-se de avaliação retrospectiva com dados revisados e indicador contemporâneo conhecido depois dos fatos; não comprova previsão em tempo real. A sensibilidade que inclui a classe residual 7 preserva a conclusão.

Na regressão simples, o coeficiente do indicador é −0,4285 para o primário (R² 0,3692) e −0,1810 para o nominal (R² 0,0201). Com resultado defasado, os coeficientes caem em magnitude para −0,0641 e −0,0390. São associações, sem interpretação causal.

Ver [nota completa do piloto](docs/piloto_ipea.md), [amostra utilizada](data/regression_ipea/2026-11-23/sample.csv), [coeficientes](data/regression_ipea/2026-11-23/coefficients.csv) e [avaliação mês a mês](data/regression_ipea/2026-11-23/holdout.csv).

## 2. Histórico efetivamente adquirido

| Base e unidade | Códigos SGS, quando aplicável | Cobertura efetiva | Meses |
| --- | --- | --- | ---: |
| Governo Federal + BCB: primário / nominal / juros, R$ milhões mensais | 4639 / 4573 / 4606 | fev/1991–set/2026 | 428 |
| Governo Federal + BCB: primário / nominal / juros, 12 meses/% PIB | 5783 / 5717 / 5750 | dez/1991–set/2026 | 418 |
| Consolidado: primário / nominal / juros, R$ milhões mensais | 4649 / 4583 / 4616 | dez/2001–set/2026 | 298 |
| Consolidado: primário / nominal / juros, 12 meses/% PIB | 5793 / 5727 / 5760 | nov/2002–set/2026 | 287 |
| PIB mensal e em 12 meses, R$ milhões | 4380 / 4382 | fev/1990–out/2026 | 441 |
| **Siga/Siafi tratado pelo Ipea, 16 componentes mensais** | TD1485, Anexo 2 | **jan/2002–dez/2009** | **96** |
| Coletas Siga publicadas pela IFI | RAF67/68/69/71 | seis meses esparsos de 2022 | 6 |

Os 14 JSON originais BCB, o [painel](data/bcb/bcb_monthly.csv), a [configuração](config/bcb_series.json) e o [manifesto](data/bcb/manifest.json) foram preservados. O catálogo anuncia jan/1991, mas a API entregou as séries mensais fiscais desde fevereiro; não houve preenchimento. Outubro/2026 contém PIB e mantém os resultados fiscais vazios.

As [1.536 células Ipea](data/siga_ipea_2002_2009/components_monthly.csv) foram extraídas do PDF por dois leitores independentes, com concordância integral. [Procedência, dicionário e ajustes](data/siga_ipea_2002_2009/source_manifest.json) acompanham os dados.

Os [seis pontos IFI/Siga](data/reference/ifi_siga_vintages_2022/monthly_observations.csv) têm proveniência e data da publicação, mas corte original desconhecido. Permanecem como referências para extensão, sem concatenação automática à série Ipea e sem imputação dos meses ausentes.

## 3. Benchmark atual exclusivamente BCB

O AR(1) estimado em jan/1992–set/2026, com 417 pares, produz para **outubro/2026, saldo em 12 meses/% PIB**:

| Alvo | AR(1) | Persistência |
| --- | ---: | ---: |
| Primário | −0,3825 | −0,3900 |
| Nominal | −8,6198 | −8,6600 |

No holdout out/2024–set/2026, RMSE AR(1)/persistência é 0,3329/0,3373 no primário e 0,3693/0,3686 no nominal. É uma referência estatística próxima da persistência; não incorpora execução Siga nem constitui projeção validada com dados em tempo real. [Resultados e limitações](data/benchmark_bcb/2026-11-23/summary.json).

## 4. Reproduzir

Da raiz do repositório, Python 3.10+ e NumPy; cada execução exige diretório novo.

```bash
python -m pip install -r siga_short_term/requirements.txt
python -m unittest discover -s siga_short_term/tests -v

# Reestimar o piloto usando os CSVs versionados.
python siga_short_term/scripts/estimate_ipea_pilot.py --out siga_short_term/data/processed/piloto_ipea_novo

# Sensibilidade: incluir o residual classe 7.
python siga_short_term/scripts/estimate_ipea_pilot.py --include-class7 --out siga_short_term/data/processed/piloto_ipea_classe7_novo

# Benchmark atual.
python siga_short_term/scripts/benchmark_bcb.py --out siga_short_term/data/processed/benchmark_bcb_novo

# Nova coleta BCB, com preservação dos originais.
python siga_short_term/scripts/download_bcb.py --out siga_short_term/data/raw/bcb_nova_coleta
```

Para reproduzir a extração do PDF: instalar Poppler e `requirements-pdf.txt`, obter a edição indicada no manifesto e executar `extract_ipea_td1485.py --pdf caminho/td1485.pdf --out caminho/extração_nova`. O script exige o hash da edição validada e compara todos os valores obtidos por Poppler e pdfplumber.

A [regressão para o futuro agregado primário Siga](scripts/regress_simple.py) continua disponível, conforme o [contrato mensal](config/siga_monthly_contract.json). O piloto Ipea tem esquema próprio para preservar sua classificação distinta.

## 5. Próxima etapa e controles

A [agenda](AGENDA.md) prioriza estender a série após 2009, obter receita e repartição e testar se a informação Siga disponível antes do BCB melhora a referência de persistência. A primeira série documentada do Siga começa em 2001; a completude atual do RAP daquele ano continua por verificar. Ver [investigação histórica](docs/historico_siga.md).

As diferenças antigas de identidade BCB foram mantidas e marcadas; no Governo Central desde jan/2001, nominal = primário + juros passa na tolerância de 0,02 das respectivas unidades. O primário BCB é caixa e os juros são por competência. O nominal não é um saldo orçamentário de juros pagos.

Pesquisa complementar: [ponte RTN por componentes](docs/metodologia.md), [extração direta](docs/extracao.md), [piloto de combustíveis](docs/piloto_combustiveis.md), [catálogo](sources/catalogo.json) e [registro da discussão](../research_log/2026-11-23.md).

**Crédito:** Banco Central do Brasil — SGS; SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen); Gobetti e Orair (Ipea, 2010), responsáveis pela extração, classificação e tratamento da série histórica; IFI/Senado nas referências de 2022.
