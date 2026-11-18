# Reconciliação preliminar: dívida anual vs tracker mensal (18/11/2026)

## Diagnóstico

A planilha mensal anterior não estava calibrada com o exercício anual reproduzível. A DBGG quase estável em ~84% do PIB decorre de hipóteses de estoque-fluxo, juros e emissões não reconciliadas; **não é projeção-base validada**.

No exercício arquivado, a DBGG de abertura é **82,5% em dez/2026 (IFI, projeção)**, não o dado realizado. O BCB informou **82,95% em setembro de 2026** (R$11.113,8 bilhões), portanto o fechamento de 2026 precisa de ponte outubro–dezembro antes de ser substituído. O cenário original de 2027 contém **pressão ilustrativa adicional de R$40 bilhões** ao déficit primário de 0,7% do PIB; não é política aprovada. Juros nominais anuais 13,04576%, crescimento nominal 6,33858%, ajuste estoque-fluxo nulo.

## Reexecução aritmética — DBGG dez/2027 (% PIB)

| Cenário | DBGG abertura 2027 | Primário 2027 | DBGG final 2027 |
|---|---:|---:|---:|
| Original arquivado, incluindo R$40 bi de pressão | 82,50 | -0,9752 | **88,68** |
| Original sem pressão ilustrativa | 82,50 | -0,7000 | **88,40** |
| Setembro usado como *proxy* para dezembro (não é forecast) | 82,95 | -0,7000 | **88,88** |
| Hipótese ilustrativa de dezembro 83,5% (não validada) | 83,50 | -0,7000 | **89,47** |

Fórmula: `d_2027=(1+0.1304576043)/(1+0.0633857951)*d_2026 - primary_2027`, com `primary_2027` em fração do PIB. Valores arredondados.

## Pontes ainda não reconciliadas

1. **Q4 2026:** reconstruir mensalmente DBGG e DLSP com estoques oficiais do BCB, juros apropriados, emissões/resgates, operações compromissadas/de depósitos, câmbio, outros ajustes e PIB nominal 12 meses. Não extrapolar setembro mecanicamente.
2. **Cobertura:** resultado primário e juros da NFSP são do setor público consolidado; DBGG é governo geral. Os juros nominais da NFSP **não** são os juros apropriados à DBGG. Não usar a mesma linha de juros em ambas as identidades.
3. **Dívida líquida:** usar resultado nominal consolidado e ajustes patrimoniais/ativos; não derivar DLSP diretamente de emissões da DBGG.
4. **2027:** selecionar primário-base sem supor consolidação significativa; separar medidas aprovadas, propostas, pressão adversa e efeitos temporários de caixa. Reconciliar com o cenário macro nominal da equipe.
5. **Histórico:** importar séries mensais verificadas do BCB e calcular fluxos acumulados em 12 meses; estoques são fim de mês, nunca somados.

**Status:** reconciliação *aritmética* do exercício anual concluída; reconciliação *estatística mensal e de cobertura* pendente. Não promover a planilha mensal a forecast validado.

Fontes: [modelo original e metodologia](../primario_e_divida/docs/metodologia.md); [premissas](../primario_e_divida/data/inputs/assumptions.csv); [resultados originais](../primario_e_divida/data/results/annual_results.csv); [BCB setembro de 2026](https://aprendervalor.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/202610_Texto_de_estatisticas_fiscais.pdf).
