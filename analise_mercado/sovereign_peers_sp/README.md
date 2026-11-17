# S&P — dívida e custo de juros dos soberanos

**Piloto exploratório; acesso em 17/11/2026. Não é uma base consolidada atualizada nem um benchmark pronto para publicação.** Nove países, previsões para a coluna **2027**, relatórios de datas diferentes. O Brasil usa uma tabela publicada em **05/06/2025**; a África do Sul, em **14/11/2025**. Os demais relatórios são de 2026. Os ratings são os publicados em cada relatório, não uma classificação sincronizada em 17/11/2026.

![Piloto: dívida e juros/PIB](figures/debt_interest_gdp_2027_pilot.svg)

## Arquivos

| Caminho | Conteúdo |
|---|---|
| `data/raw/sp_2027_inputs.csv` | Três razões fiscais e rating transcritos de cada tabela S&P, com data e URL |
| `data/processed/sovereign_fiscal_2027.csv` | Base calculada, classificação de cor, idade da fonte e ressalvas |
| `data/processed/validation.json` | Duplicatas, campos obrigatórios, fontes defasadas e fórmula |
| `sources/README.md` | Proveniência, acesso e limites de cobertura |
| `scripts/build.py` | Valida os dados e calcula juros/PIB |
| `scripts/plot.py` | Reproduz PNG e SVG, sem seleção silenciosa de outliers |
| `figures/` | Gráfico técnico; nenhuma nota autoral ou apresentação |

## Eixos e definições

**X:** `Debt/GDP`, no bloco *Fiscal indicators (general government %)* da S&P; dívida bruta, não `Net debt/GDP`. **Y:** despesa com juros/PIB, derivada de duas razões da mesma tabela:

`interest_gdp_pct = interest_revenue_pct * revenue_gdp_pct / 100`

Todas as entradas estão em pontos percentuais. Não se usa a diferença entre saldo primário e nominal, nem se combinam dados do FMI, BCB ou de outra agência. Os inputs de uma casa decimal limitam a precisão econômica; quatro casas no CSV servem apenas à reprodutibilidade.

**Cor:** família do rating soberano de longo prazo em moeda estrangeira. O notch completo aparece no rótulo e na base. Ratings locais não são misturados com externos. Marcadores vazados sinalizam relatórios de 2025. Brasil também recebe contorno adicional.

## Como interpretar

Juros/PIB mede a escala macroeconômica do serviço de juros. Juros/receita, preservado no CSV, mede a pressão sobre a capacidade arrecadatória. Não são intercambiáveis. O gráfico não estima probabilidade de default, rating adequado, causalidade ou dívida-alvo. Não há regressão nem mediana de pares: a amostra foi determinada pela disponibilidade das tabelas, não representa o universo da agência.

## Limitações antes de publicação

1. Obter uma única edição consolidada do *Sovereign Risk Indicators*. A edição recente não ficou acessível nesta extração.
2. Atualizar o Brasil: a tabela numérica de 2026 não foi obtida; os números usados são uma previsão antiga para 2027, não uma avaliação atual do Brasil.
3. Fixar uma data comum de ratings e verificar alterações posteriores aos relatórios.
4. Conferir cobertura, convenções de exercício fiscal e ajustes nacionais. `2027` significa a coluna da S&P; exercícios fiscais não foram calendarizados. Ativos financeiros, moeda e maturidade da dívida não aparecem nos eixos.
5. Não substituir dívida ou juros do Brasil por séries domésticas sem reconciliar as definições de todos os países.

## Reprodução

Python 3.10 ou superior:

```bash
pip install -r requirements.txt
python scripts/build.py
python scripts/plot.py
```

CSV de entrada: transcrição manual dos valores publicamente recuperados nas tabelas da S&P. Nenhuma revisão futura é automatizada. Conservar data, URL e valor anterior ao atualizar a base; validar os cabeçalhos anuais e o rating externo de longo prazo.
