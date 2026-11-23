# Planilhas IFI inspecionadas em 23/11/2026

Quatro arquivos oficiais foram efetivamente baixados e lidos. **Nenhum fornece
a extensão mensal de despesas e receitas do Siga de 2010 em diante.** Esta pasta
preserva a proveniência e a inspeção. Os XLSX não foram incluídos no repositório.
O `manifest.json` registra URLs, instante de coleta, tamanho, SHA256, abas,
cobertura e a decisão de uso de cada arquivo.

## Fontes e conteúdo

| Nome local esperado | Fonte oficial | Conteúdo verificado |
| --- | --- | --- |
| `raf96_graficos_tabelas.xlsx` | [RAF 96 — janeiro/2025](https://www12.senado.leg.br/ifi/excel-graficos-e-tabelas/raf96_jan2025_graficos_tabelas.xlsx) | Tabelas fiscais anuais de 2022–2024 com fontes STN, BCB e Siga. Os gráficos mensais longos de resultados primário e nominal são do BCB. |
| `raf97_graficos_tabelas.xlsx` | [RAF 97 — fevereiro/2025](https://www12.senado.leg.br/ifi/excel-graficos-e-tabelas/raf97_fev2025_graficos_tabelas.xlsx) | Indicadores macroeconômicos, projeções e dívida; sem a série mensal Siga procurada. |
| `ifi_resultado_fiscal_estrutural.xlsx` | [Resultado fiscal estrutural](https://www12.senado.leg.br/ifi/dados/arquivos/resultado-fiscal-estrutural/@@download/file/resultado_fiscal_estrutural.xlsx) | 343 datas mensais, dez/1997–jun/2026, para resultados convencional e recorrente; sem receita, despesa, Pago ou RAP Pago separados. |
| `ifi_filtros_orcamentarios.xlsx` | [Filtros orçamentários](https://www12.senado.leg.br/ifi/dados/arquivos/filtros-orcamentarios/@@download/file/Filtros%20or%C3%A7ament%C3%A1rios.xlsx) | Mapeamento metodológico de 04/12/2018, sem série numérica histórica. |

A [página de dados da IFI](https://www12.senado.leg.br/ifi/dados/) registra a
atualização da série estrutural em 20/08/2026. A planilha não explicita a unidade.
O [RAF 90](https://www12.senado.leg.br/ifi/pdf/raf90_jul2024.pdf/@@download/file/RAF90_JUL2024.pdf)
descreve os indicadores convencional e recorrente em 12 meses e proporção do PIB,
com fontes STN, Siga e Tesouro Gerencial. Datas mensais não tornam esses indicadores
fluxos mensais brutos do Siga.

## SHA256 dos arquivos adquiridos

```text
b8ed2c0888c4d17d5094b58cd0c1ec43565ad9bc16195e62077c076a997222be  raf96_graficos_tabelas.xlsx
622764aba9ab47e4d55cabe8746b9dbdebeec2e7c034601fedacafe409d409fa  raf97_graficos_tabelas.xlsx
db3d76a12f00e0241b97a9845c6394518d81fea22d7aa3599ba58ae1c8286ede  ifi_resultado_fiscal_estrutural.xlsx
76bbf798ab853b7694f01dc0fc74f23db36e5e001cedd14347c178326e4a87c6  ifi_filtros_orcamentarios.xlsx
```

## Nota útil dos filtros de 2018

A nota em `Filtros!A130` identifica receita como **“receita arrecadada líquida”**
e despesa como **“valores pagos - pago” + “restos a pagar - RP pago”**. Essas são
denominações históricas confirmadas no arquivo, úteis para conferir a consulta.
`RP pago` designa pagamentos de restos a pagar; não é o identificador de
resultado primário usado para classificar a despesa.

As notas em `A129` e `A131` esclarecem que os filtros são construídos pela IFI,
podem diferir dos critérios do Executivo e usam outras informações para itens
indisponíveis ou não identificados. Os códigos de 2018 precisam ser revistos
antes de aplicação a classificações posteriores.

## Reproduzir a inspeção

Requer Python 3 e `openpyxl`. Forneça os quatro binários, com os nomes locais da
tabela, em um diretório externo. A partir da raiz do repositório:

```bash
python siga_short_term/data/reference/ifi_candidates_2026-11-23/inspect_ifi_candidates.py \
  --input-dir /caminho/para/xlsx \
  --output /caminho/para/inspecao_ifi.json
```

O script lê sem alterar os XLSX, confere hashes e abas e extrai a cobertura da
série estrutural e os nomes históricos das medidas. Arquivo ausente ou alterado
produz código de saída 1. Ele não importa esses candidatos na regressão.

As respostas HTTP503 e páginas de verificação de segurança registradas no
manifesto descrevem tentativas desta sessão, sem afirmar indisponibilidade geral.
