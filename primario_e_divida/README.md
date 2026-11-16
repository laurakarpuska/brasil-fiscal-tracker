# Primário e dívida: três exercícios reproduzíveis

Esta pasta organiza os exercícios da planilha **Brasil_Fiscal_Divida_Integrado.xlsx, de 9 de novembro de 2026**. O código Python reproduz os resultados arquivados sem alterar a planilha. É uma análise de cenários condicionais, **não uma projeção atualizada da dívida nem uma estimativa do impacto do PLP 299**.

## Resultados de referência

DBGG em % do PIB; dívida inicial de **82,5% em 2026**, projeção da IFI disponível no exercício original.

| Exercício | Hipótese de financiamento | 2027 | 2030 |
| --- | --- | ---: | ---: |
| Custo constante | Custo nominal anual de 13,05% | 88,68 | 110,13 |
| Curva e vencimentos | Custo construído com a curva ANBIMA e a composição da dívida | 88,46 | 111,80 |
| Estocástico reduzido | 2.000 trajetórias; mediana, com faixa P10–P90 entre parênteses | 88,72 (84,77–93,05) | 112,31 (96,32–128,01) |

O cenário original inclui **R$40 bilhões de pressão fiscal ilustrativa em 2027**, sem tratá-los como despesa aprovada. Não incorpora receitas ou economias do PLP 299. A curva tem data de 4 de novembro de 2026; os dados e as premissas não são atualizados durante a execução.

## Como reproduzir

Na pasta `primario_e_divida`:

```bash
python -m pip install -r requirements.txt
python scripts/run_models.py
```

O programa refaz as tabelas e os três gráficos, verifica a identidade da dívida e compara todas as 2.000 trajetórias com os resultados originais. Não precisa de Excel, MATLAB ou acesso à internet.

Para retirar apenas a pressão adicional de R$40 bilhões e preservar os resultados de referência:

```bash
python scripts/run_models.py --without-extra-pressure --output-dir /tmp/divida_sem_pressao
```

Para usar outro primário, forneça um CSV com as colunas `year,primary_surplus_ratio`, por exemplo `2027,0.01` para superávit de 1% do PIB em 2027:

```bash
python scripts/run_models.py --primary-csv /caminho/primario.csv --output-dir /tmp/divida_alternativa
```

O valor informado **substitui o primário final daquele ano**, já após qualquer pressão adicional. Anos não informados preservam o cenário original. Todos os juros, taxas de crescimento e razões fiscais nos CSVs são **frações**: `0.01 = 1%`; valores positivos do primário representam superávit.

## Arquivos

| Pasta ou arquivo | Conteúdo |
| --- | --- |
| [sources/](sources/) | Planilha e código MATLAB originais preservados; [fontes](sources/sources.csv) e [proveniência/hash](sources/provenance.json) |
| [data/inputs/](data/inputs/) | Premissas anuais, histórico 2000–2025, matriz dos sorteios originais e resultados de referência |
| [scripts/run_models.py](scripts/run_models.py) | Reprodução dos três modelos, testes de primário e gráficos |
| [data/results/annual_results.csv](data/results/annual_results.csv) | Dívida anual, quantis e primário que estabiliza a dívida em cada ano |
| [data/results/constant_primary_targets.csv](data/results/constant_primary_targets.csv) | Primário constante necessário para atingir razões dívida/PIB de 82,5%, 80% ou 70% em 2030 e 2036 |
| [data/results/run_summary.json](data/results/run_summary.json) | Cenário executado, hashes dos inputs e verificações numéricas |
| [figures/](figures/) | Leques 2026–2030 e 2026–2036; comparação do primário em 2027 |
| [docs/metodologia.md](docs/metodologia.md) | Equações, calibração, diferenças entre os testes e limitações |

## Como interpretar

- As trajetórias compartilham o mesmo primário e diferem no custo de financiamento. Não há queda endógena dos juros ou mudança no crescimento em resposta ao ajuste fiscal.
- O primário estabilizador de 2027 é **5,20% do PIB** no modelo simples e **4,98%** no modelo de curva. Esses valores dependem das hipóteses de juros e crescimento; não são uma exigência universal de estabilização.
- Os testes de **primário constante são níveis que substituem a trajetória original**, não ajustes incrementais sobre ela. Atingir uma dívida final específica não significa estabilizar a dívida em todos os anos intermediários.
- Os percentis são condicionais ao modelo e à calibração histórica. **Não são probabilidades de default soberano** nem intervalos de confiança de uma previsão oficial.
- A cobertura do primário usa uma aproximação do setor público para a dinâmica da DBGG. A ponte de cobertura não está integralmente calibrada. As projeções da IFI também combinam vintages de junho e outubro de 2026.

### Gráfico curto para a nota

![Cenários condicionais de dívida até 2030](figures/blanchard_reduced_2030.png)

Os R$45,1–56,1 bilhões reportados para o PLP equivalem a aproximadamente **0,31–0,39% do PIB de 2027 utilizado aqui**; R$20 bilhões equivalem a **0,14%**. Esta conversão apenas compara escalas. Não demonstra adicionalidade, permanência ou implementação dos valores, nem os adiciona automaticamente ao primário dos exercícios.

## Comparação dos modelos e probabilidades de atingir a meta de dívida

Dois gráficos complementares, gerados com os mesmos inputs:

1. [Dinâmica da dívida nos três exercícios](figures/divida_tres_exercicios.png): as duas trajetórias determinísticas e a mediana estocástica, com faixa P10–P90, até 2036. Mantém o primário original, incluindo a pressão ilustrativa de R$40 bilhões em 2027.
2. [Primário e probabilidade de atingir a meta em 2030](figures/primario_probabilidade_divida_2030.png): probabilidade simulada de dívida/PIB final até 70%, 80%, 82,5% ou 90%, conforme o superávit anual constante em 2027–2030. Esse superávit **substitui** a trajetória de primário; a pressão adicional não é somada novamente.

```bash
python scripts/plot_comparison_probability.py --horizon 2030
```

O horizonte da segunda figura pode ser alterado com `--horizon 2036`. Os arquivos de probabilidade incluem o horizonte no nome. Para preservar todos os resultados existentes, use também `--output-dir /tmp/graficos_divida_2036`.

Para cada trajetória, o código resolve o superávit que permite alcançar a dívida-alvo. A probabilidade para cada superávit é a proporção dos 2.000 sorteios em que a dívida final fica igual ou abaixo do alvo. Os limites de primário usam a inversa da distribuição empírica (`inverted_cdf`), sem suavização estatística. A recursão da dívida verifica independentemente os resultados.

Exemplo: dívida de até **80% do PIB em 2030**, com pelo menos **80% dos sorteios**, exige superávit constante de aproximadamente **8,28% do PIB por ano** nesta calibração. A exigência depende dos juros e do crescimento assumidos; o modelo não incorpora melhora dessas variáveis em resposta ao ajuste. Atingir o limite final não garante respeitá-lo nos anos intermediários.

Dados: [trajetórias](data/results/debt_comparison.csv), [curvas de probabilidade](data/results/primary_probability_curve_2030.csv), [primários para 50%, 80% e 90%](data/results/primary_probability_targets_2030.csv) e [verificações](data/results/comparison_probability_validation_2030.json).

## Gráficos editáveis em Excel

[Baixar Graficos_Primario_Divida.xlsx](excel/Graficos_Primario_Divida.xlsx).

O arquivo tem **duas abas, com um gráfico nativo por aba** e as séries na mesma planilha, abaixo de cada gráfico:

- `Dinamica_divida`: três trajetórias centrais e limites P10/P90, de 2026 a 2036. As células usam pontos percentuais do PIB (82,5 significa 82,5% do PIB).
- `Primario_probabilidade`: quatro metas de dívida em 2030 e suas coordenadas de primário/probabilidade, preservando os pontos da distribuição empírica. As células usam frações formatadas como porcentagem. Inclui o resumo de primário necessário para probabilidades de 50%, 80% e 90%.

Os gráficos estão vinculados às células. Alterar as séries muda os gráficos, mas **não recalcula os modelos**. O quadro de primários necessários é o resultado arquivado, não uma sensibilidade interativa. As premissas continuam sendo as de 9/11/2026; não foram atualizadas nesta exportação.

O visual mantém cores, escalas e legendas dos PNGs, com duas adaptações: a faixa P10–P90 é delimitada por linhas claras e o gráfico de probabilidade usa dispersão XY com marcadores. Não há imagens coladas no arquivo.

O [construtor](scripts/build_excel_charts.mjs) usa Node e `@oai/artifact-tool` no runtime Codex. Executar com os caminhos absolutos da pasta e do diretório de saída:

```bash
node scripts/build_excel_charts.mjs /caminho/primario_e_divida /caminho/saida
```

[Validação numérica e referências das séries](excel/validation.json): curvas conferidas contra o CSV original, sem diferença; limiares com diferença máxima de arredondamento inferior a 1e-15.
