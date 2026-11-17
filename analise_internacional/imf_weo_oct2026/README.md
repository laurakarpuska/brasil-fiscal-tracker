# Dívida bruta: Brasil e economias emergentes — WEO outubro de 2026

Base técnica para comparação internacional. Não contém notas autorais nem apresentações.

## Arquivos

- [Excel original](data/raw/WEOOct2026all.xlsx): arquivo integral fornecido pela usuária, preservado sem alterações; SHA-256 registrado no manifesto.
- [Painel tratado, 2010–2030](data/processed/em_debt_panel_2010_2030.csv): 151 países, 3.111 observações país-ano.
- [Estatísticas anuais](data/processed/em_debt_summary_2010_2030.csv): mediana, quartis, número de observações e Brasil.
- [Distribuição de 2027](data/processed/em_debt_distribution_2027.csv): 144 economias com projeção disponível.
- [Metadados por país](data/processed/country_metadata.csv): último ano efetivo e notas metodológicas do arquivo.
- [Validação](data/processed/validation.json), [fontes](sources/manifest.json) e [script de reprodução](scripts/build.py).

## Gráficos

![Brasil e distribuição dos emergentes](figures/brazil_vs_em_debt_2010_2030.png)

![Distribuição em 2027](figures/em_debt_distribution_2027.png)

Versões vetoriais: [trajetória](figures/brazil_vs_em_debt_2010_2030.svg) e [distribuição](figures/em_debt_distribution_2027.svg).

## Método

Fonte única: **IMF World Economic Outlook, October 2026**, indicador **GGXWDG_NGDP** (dívida bruta do governo geral / PIB). O universo é o grupo **G200 — Emerging Market and Developing Economies**, conforme a aba `Country Group Composition` dessa edição: 154 membros, 151 com dados no intervalo, 144 em 2027.

A classificação dos países é fixa na edição de outubro de 2026; a quantidade de observações varia conforme disponibilidade. Mediana e quartis são **não ponderados**; cada país tem o mesmo peso e o Brasil integra a amostra. Quartis usam interpolação linear. Não há imputação, winsorização, exclusão de outliers nem filtro por rating. Isso não é a dívida agregada ponderada pelo PIB dos emergentes e não é uma comparação entre ratings iguais.

A dívida do Brasil é apresentada no conceito do FMI, sem emendar a série com a DBGG do BCB. O último ano de dado efetivo varia por país: consultar `country_metadata.csv`; uma linha vertical no gráfico é apenas referência visual, não um corte histórico/projetado universal.

O painel reconstruído é validado pelo SHA-256 do CSV já entregue na conversa. Conferências: Brasil em 2027 = 99,291% do PIB; mediana = 52,664%; 93,06% das observações de 2027 ficam abaixo do Brasil. São projeções dessa edição, não resultados realizados.

## Reprodução

```bash
python -m pip install -r requirements.txt
python scripts/build.py
```

Se o original não estiver disponível localmente, `python scripts/build.py --download-if-missing` tenta a fonte oficial e um espelho público. **Só aceita arquivo com checksum idêntico ao Excel anexado pela usuária.** O espelho não constitui fonte analítica independente.

Estas figuras substituem as aproximações e misturas de vintages usadas nos pilotos anteriores. A ampliação futura por rating e a comparação de juros devem permanecer em módulos separados, com fonte, denominador e data próprios.
