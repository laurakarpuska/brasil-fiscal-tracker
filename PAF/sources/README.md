# Fontes oficiais — financiamento do Tesouro

Registro de fontes consultadas em **17/11/2026**. O arquivo [fontes.csv](fontes.csv) contém os identificadores estáveis, links, localização das informações e limitações de cada fonte.

## Catálogo

| ID | Documento | Localização relevante | Uso |
| --- | --- | --- | --- |
| S01 | [Plano Anual de Financiamento 2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/53716_1714806/PAF_2026.pdf) | pp. 7–8 | Necessidade líquida de financiamento e seus componentes; conceito próprio do PAF. |
| S02 | [Informativo PLOA 2027](https://legis.senado.gov.br/sdleg-getter/documento/download/f98c7c03-dc54-4ba9-a6e3-69d3c4fb0c00?disposition=inline&ts=1793979117504) | pp. 1–3 e 5 | PIB, resultado primário e dotações de juros e amortização. |
| S03 | [RARDP — 4º bimestre de 2026](https://www.gov.br/planejamento/pt-br/assuntos/orcamento/relatorios-de-avaliacao-fiscal/2026/relatorio_4__bimestre_2026.pdf/@@display-file/file) | p. 11, tabela 1; p. 14, tabela 2 | Primário projetado, contingenciamento anunciado e PIB nominal do Executivo. |
| S04 | [Projeções da IFI — RAF 117](https://www12.senado.leg.br/ifi) | Bloco de projeções, edição de outubro de 2026 | Cenário independente para primário e PIB de 2026–27. |
| S05 | [PLOA 2026 — Informações Complementares, volume III](https://www.gov.br/planejamento/pt-br/assuntos/orcamento/orcamentos-anuais/2026/ploa/03_ics_ploa_2026_volume_iii.pdf/@@display-file/file) | pp. 49–50 do PDF | Decomposição entre principal, atualização monetária e juros; separação BCB/mercado. |
| S06 | [PLOA 2027 — Informações Complementares, volume III](https://www.gov.br/planejamento/pt-br/assuntos/orcamento/orcamentos-anuais/2027/ploa-2027/volume_3.pdf/@@display-file/file) | pp. 88–94 do PDF | Estoques e cadastro dos títulos/contratos; não contém abertura equivalente de serviço de caixa. |
| S07 | [BGU e Relatórios Especiais](https://www.gov.br/tesouronacional/pt-br/paginas-complementares/bgu-e-relatorios-especiais) | Seções Relatórios Especiais e RAD/PAF | Rotina de publicação do PAF em janeiro; não é anúncio de data do PAF 2027. |

## Critérios de registro

- `source_id` identifica a fonte, não uma série econômica. Uma fonte pode apoiar várias séries, com perímetros distintos.
- `data_publicacao` usa a precisão conhecida: `AAAA-MM-DD`, `AAAA-MM` ou campo vazio. A coluna de precisão esclarece quando a data se refere à edição ou à publicação do arquivo no portal.
- `data_atualizacao` registra alteração da página quando identificada; não substitui a data de referência dos números.
- `data_acesso` registra a consulta. Para páginas dinâmicas, como S04, a edição identificada deve acompanhar os valores extraídos.
- As páginas de S05 e S06 são posições no PDF, contadas a partir de 1.
- O CSV usa UTF-8 com BOM e ponto e vírgula como separador. Campos `local_file` estão vazios: os documentos originais são referenciados pelos links oficiais.

## Regras para conciliar os números

1. **PAF e orçamento têm conceitos distintos.** S01 deduz recursos destinados à dívida e incorpora outras operações; S02 e S05 são referências orçamentárias. Não substituir um conceito pelo outro sem explicitar os ajustes.
2. **Vencimentos do PAF já incluem juros.** Não acrescentar novamente a despesa de juros ao total de vencimentos.
3. **Atualização monetária entra uma única vez.** Em S05, principal sem atualização + juros nominais equivale a principal com atualização + juros reais e encargos. Misturar principal atualizado e juros nominais gera dupla contagem.
4. **Separar mercado e BCB.** O serviço referente à carteira do Banco Central não deve ser tratado automaticamente como necessidade de captação em mercado.
5. **Usar primário integral.** Exclusões para apuração da meta não eliminam desembolsos. Identificar também se a projeção é anterior ou posterior ao contingenciamento anunciado.
6. **Preservar a data de referência e o denominador.** Combinar serviço da dívida de um PLOA antigo com primário ou PIB atualizado é um cálculo de referências diferentes, não uma projeção oficial integrada.
7. **2027 permanece incompleto no recorte de mercado.** S06 não traz a tabela de principal/atualização/juros disponível em S05. Os totais de S02 não suprem essa ausência. S07 informa a rotina de janeiro; a busca em 17/11/2026 não localizou o PAF 2027.
