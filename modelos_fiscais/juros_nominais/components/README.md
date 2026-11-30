# Juros nominais: componentes por indexador e exposição líquida

**Projeção 2027–2028 concluída:** juros nominais de **9,46% e 9,34% do PIB**, respectivamente; DBGG de **88,29% e 93,47%**. Ver [projeção fiscal, premissas e sensibilidades](projection/README.md). A seção abaixo documenta a estimação e seu teste condicional histórico.

## Resultado

A decomposição com estoques líquidos melhora a estimativa condicional dos juros nominais acumulados em 12 meses como proporção do PIB. No período de outubro/2023 a setembro/2026, o RMSE foi **0,650 ponto percentual do PIB**, ante **0,839** ao repetir o valor de 12 meses antes: redução de **22,6%**. Abrir os componentes e usar apenas taxas, sem exposições, não melhorou o desempenho.

| Modelo | RMSE, pp do PIB | MAE, pp do PIB | Estimativa em set/2026, % do PIB |
|---|---:|---:|---:|
| Componentes + estoques líquidos | **0,650** | **0,542** | **9,171** |
| Repetição do valor de 12 meses antes | 0,839 | 0,720 | 7,863 |
| Agregado em variações anuais | 0,887 | 0,741 | 8,068 |
| Agregado em nível | 1,605 | 1,522 | 6,506 |
| Componentes com taxas, sem estoques | 1,922 | 1,849 | 6,086 |

O valor observado em setembro/2026 foi **8,993% do PIB**. O modelo principal superestima o resultado nesse mês em 0,178 pp; ao longo do teste, a superestimação média é 0,337 pp. Os parâmetros são fixos, estimados até setembro/2023. Os regressores do teste usam informações macroeconômicas e exposições realizadas: esta avaliação é **condicional**, não uma previsão de 36 meses produzida em setembro/2023.

![Comparação no teste condicional](results/juros_componentes_validacao.png)

## Variável dependente e perímetro

Para cada componente k:

$$y^k_t=100\frac{\sum_{m=t-11}^{t}J^k_m}{PIB^{12}_t}.$$

O numerador soma os fluxos mensais efetivamente observados. O denominador é o PIB nominal acumulado nos mesmos 12 meses, SGS 4382. O total é reconciliado com os juros nominais do setor público consolidado, SGS 4616, e sua apresentação em 12 meses/PIB, SGS 5760. A variável não é um fluxo mensal multiplicado por 12.

Os estoques são exposições **líquidas da DLSP**, no mesmo perímetro da abertura dos juros, incluindo ativos com sinal negativo. Não são participações da DPF aplicadas ao total de juros do setor público. O grupo publicado como IPCA inclui INPC. Os demais componentes incluem IGP-M, IGP-DI, TR, TJLP/TLP, moeda estrangeira e outros; a rubrica outros contém resultados de swaps, mas o grupo restante não equivale a swaps.

## Regressões principais

Defina D como o estoque líquido ao fim do mês, s como Selic efetiva mensal em fração e p como IPCA mensal em fração. Todas as exposições e fluxos são normalizados pelo mesmo PIB de 12 meses:

$$X^S_t=100\frac{\sum_{m=t-11}^{t}D^S_{m-1}s_m}{PIB^{12}_t},\qquad X^{\pi}_t=100\frac{\sum_{m=t-11}^{t}D^{\pi}_{m-1}p_{m-1}}{PIB^{12}_t}.$$

$$E^k_t=100\frac{\operatorname{media}_{m=t-11}^{t}D^k_{m-1}}{PIB^{12}_t},\qquad C^{pre}_t=\frac{y^{pre}_{t-12}}{E^{pre}_{t-12}}E^{pre}_t.$$

O IPCA defasado em um mês é uma aproximação mensal do calendário de apropriação; não reproduz individualmente as convenções de VNA de cada título. O termo E no componente IPCA estima um carregamento real médio. C no prefixado reaplica o custo implícito observado 12 meses antes à exposição atual: não utiliza os juros contemporâneos para explicar os próprios juros. É uma aproximação de persistência do custo, não uma taxa de emissão observada.

As equações abaixo mostram os coeficientes do **treino, janeiro/2004–setembro/2023**, usados em todas as estimativas do teste:

$$\widehat y^S_t=-0{,}098735+1{,}040300X^S_t.$$

$$\widehat y^{\pi}_t=0{,}099049+0{,}066869E^{\pi}_t+0{,}856372X^{\pi}_t.$$

$$\widehat y^{pre}_t=0{,}583132+0{,}594826C^{pre}_t.$$

$$\widehat y^{resto}_t=-0{,}078860+0{,}496709y^{resto}_{t-12}+0{,}014072\Delta^{12}\log(FX_t)\times100.$$

O câmbio é R$/US$. A estimativa total é a soma das quatro equações, sem uma segunda regressão para ajustar o total. O restante é uma forma reduzida; os indexadores menores permanecem disponíveis separadamente na base, mas não recebem regressões estruturais próprias nesta versão.

## Diagnóstico dos componentes

| Componente | RMSE no teste, pp | Observado set/2026 | Estimado set/2026 | R² ajustado na amostra completa |
|---|---:|---:|---:|---:|
| Selic | 0,085 | 6,571 | 6,469 | 0,988 |
| IPCA/INPC | 0,188 | 1,734 | 1,814 | 0,951 |
| Prefixados | 0,076 | 1,584 | 1,444 | 0,605 |
| Restante | 0,672 | −0,896 | −0,556 | 0,333 |
| **Total** | **0,650** | **8,993** | **9,171** | — |

O maior erro está no restante. Os RMSEs individuais não são somáveis: os erros dos componentes podem se compensar. Os R² são diagnósticos de ajuste na amostra completa, distintos da avaliação fora da amostra. Relações estreitas entre estoque, indexador e juros são esperadas pela própria mecânica de apropriação; não identificam efeitos causais de política fiscal ou monetária.

`results/coefficients_hac.csv` separa `train_beta` de `full_sample_beta`. Os coeficientes estimados com a amostra completa não entram nas previsões do teste. Erros-padrão Newey–West/Bartlett, com 11 e 23 defasagens e correção n/(n−k), são calculados na amostra completa; a sobreposição das janelas de 12 meses motiva essa correção de dependência serial.

## Amostra e comparação

- Dados de estoques e fluxos: dezembro/2001–setembro/2026, 298 meses contínuos.
- Amostra comum de todas as regressões e comparações: janeiro/2004–setembro/2026, 273 observações.
- Treino: janeiro/2004–setembro/2023, 237 observações.
- Teste: outubro/2023–setembro/2026, 36 observações.

O modelo agregado em nível utiliza o total defasado 12 meses, a média móvel de 12 meses da Selic anual, a média móvel de 12 meses da inflação anual e a variação logarítmica anual do câmbio. O agregado em variações explica a diferença anual do total por diferenças anuais da Selic média e da inflação anual, ambas defasadas um mês, e pela variação anual do câmbio também defasada um mês; a previsão em nível adiciona o total observado 12 meses antes.

O comparador por componentes sem estoques usa o próprio componente defasado 12 meses e seu indexador: Selic média para Selic, IPCA anual para IPCA, apenas o próprio componente defasado para prefixados; o restante mantém a mesma especificação do modelo principal. Todas as especificações e o corte do teste foram fixados antes da inspeção dos escores desta estimação.

O teste usa macro e estoques realizados, e as variáveis dependentes defasadas passam a incluir observações do próprio teste depois dos primeiros 12 meses. A base histórica é a versão disponível na coleta, sem reconstrução das informações conhecidas em cada data. Portanto, o ganho de RMSE mede ajuste condicional com parâmetros fora da amostra, não desempenho de uma projeção recursiva em tempo real. Há apenas uma janela de teste, com observações sobrepostas.

## Fontes e conciliação

Fonte principal: [BCB — DLSP e juros por indexador, histórico completo](https://www.bcb.gov.br/content/estatisticas/Documents/Tabelas_especiais/Dlspindexp.xlsx), abas `DividaR$` e `JurosR$`, em R$ milhões. O arquivo original está em `data/raw/Dlspindexp.xlsx`; seu SHA-256 é `b2e63514d84ba98fbd64e8811af4c27e6af6d851d2c29ceb4ca512312603882c`.

| SGS | Conteúdo utilizado |
|---|---|
| 4189 | Selic anual, modelo agregado e comparador sem estoques |
| 13522 | IPCA acumulado em 12 meses |
| 3696 | Câmbio R$/US$ |
| 4382 | PIB nominal acumulado em 12 meses, R$ milhões |
| 4616 | Juros nominais mensais, R$ milhões |
| 5760 | Juros nominais acumulados em 12 meses, % do PIB |
| 433 | IPCA efetivo mensal |
| 4390 | Selic efetiva acumulada no mês |

A API oficial segue o formato `https://api.bcb.gov.br/dados/serie/bcdata.sgs.<codigo>/dados?formato=json`. A Selic e o IPCA mensais são observados diretamente; não são inferidos de uma raiz de indicadores anuais. A coleta e as URLs estão no código e no manifesto.

A soma dos fluxos por indexador coincide com o total, com erro numérico máximo de 4,0e−8 R$ milhões. A divergência máxima em relação ao SGS 4616 é 0,0255 R$ milhão, compatível com pequenas diferenças de arredondamento/versão. A soma das parcelas em 12 meses/PIB coincide com o total a precisão numérica. A diferença absoluta mediana para a apresentação arredondada do SGS 5760 é 0,00237 pp.

Uma reconstrução independente a partir de publicações mensais antigas conferiu a série e os estoques. Há reclassificações históricas entre componentes em diferentes edições; por isso, a estimação utiliza integralmente o histórico da mesma planilha canônica, sem misturar versões. Saldos e juros negativos são preservados.

## Reprodução

Python 3.9 ou superior. Dentro desta pasta:

```sh
python -m pip install -r requirements.txt
python prepare_data.py
python estimate_components.py
python plot_results.py
```

A execução padrão funciona com os dados salvos, sem conexão de rede. `prepare_data.py` reproduz estoques e fluxos a partir do XLSX. Como o pacote inclui os CSVs macroeconômicos e dois dos oito caches brutos do SGS, a execução offline preserva o `macro_monthly.csv` existente. `data/manifest.json` registra os hashes e a cobertura; `data/source_metadata.json` registra a conciliação da coleta original.

Para atualizar todas as fontes oficiais, execute `python prepare_data.py --refresh` antes da estimação. A atualização baixa a planilha e as oito séries mensais, com até quatro downloads simultâneos e timeout de 30 segundos. Uma nova coleta pode revisar o passado e deslocar a janela móvel dos últimos 36 meses; os números deste README descrevem especificamente a base encerrada em setembro/2026.

Saídas: `results/summary.json`, escores, diagnósticos, coeficientes HAC, previsões mensais, ajuste histórico, base analítica e gráfico. O procedimento foi executado, e uma recomputação independente reproduziu o RMSE principal com diferença inferior a 2e−14 pp.

## Projeções futuras

As projeções de 2027/2028 estão concluídas em [projection/](projection/README.md), com Selic e câmbio do Focus de 13/11/2026, PIB e primário preservados do projeto, financiamento líquido endógeno aos juros e regra explícita de exposição. O fechamento da DBGG utiliza uma ponte observada entre juros brutos e líquidos, mantida constante como hipótese. O custo agregado da DPF arquivado permanece apenas como comparação separada.
