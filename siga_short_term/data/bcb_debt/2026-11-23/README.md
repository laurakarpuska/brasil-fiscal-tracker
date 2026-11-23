# DLSP e câmbio — coleta 2026-11-23

`monthly.csv` contém valores mensais originais do BCB, sem inverter sinais nem
preencher faltas. Os JSON em `raw/` preservam os bytes recebidos. O manifesto
registra URLs, datas reais de aquisição, SHA-256 e limites observados da história.
Os arquivos em `metadata/` preservam os metadados consultados na mesma coleta.

| SGS | Coluna | Unidade | Primeiro mês | Último mês | Observações |
|---|---|---|---|---|---|
| 4468 | `gc_net_debt_brl_million` | BRL_million | 1991-02 | 2026-09 | 428 |
| 4503 | `gc_net_debt_pct_gdp` | percent_gdp | 2002-01 | 2026-09 | 297 |
| 4478 | `spc_net_debt_brl_million` | BRL_million | 2001-12 | 2026-09 | 298 |
| 4513 | `spc_net_debt_pct_gdp` | percent_gdp | 2001-12 | 2026-09 | 298 |
| 3696 | `usd_brl_sell_eop` | current_currency_units_per_USD | 1953-02 | 2026-10 | 885 |
| 3695 | `usd_brl_buy_eop` | current_currency_units_per_USD | 1953-02 | 2026-10 | 885 |

## Conceito e denominador

A DLSP é o estoque de dívida líquida no fim do mês. Para expressá-la em % do PIB,
divide-se esse estoque pelo PIB corrente acumulado nos últimos 12 meses. Não se
somam 12 estoques mensais. Governo federal + BCB e setor público consolidado são
perímetros distintos; a DLSP não é sinônimo de dívida mobiliária líquida.

Conferimos `100 * estoque / SGS4382` contra os dois percentuais oficiais em todos
os meses comuns. `ratio_checks.json` e o manifesto mostram as diferenças e a
tolerância de 0,005 ponto percentual, compatível com a divulgação em duas casas.
O PIB é uma entrada congelada separada, `data/bcb/bcb_monthly.csv`, identificada
por hash; esta coleta não o altera nem baixa outra versão silenciosamente.

Os estoques mudam pelo resultado nominal e também por ajustes de câmbio,
paridade de moedas externas, reconhecimento de dívidas, privatizações e outros
ajustes patrimoniais. A razão dívida/PIB também muda com o denominador. Uma ponte
baseada apenas no nominal deixa esses ajustes sem explicação.

## Cobertura e câmbio

O consolidado segue o perímetro sem Petrobras e Eletrobras, com exclusões
retroativas a dezembro de 2001, segundo os catálogos BCB. Uma série consolidada
mais antiga com outra cobertura não foi emendada a esta história.

O mês inicial do catálogo pode diferir da primeira observação da API; o
manifesto preserva ambos. Nesta coleta, SGS4503 começa efetivamente em janeiro
de 2002, apesar de o catálogo indicar dezembro de 2001; SGS4468 começa em
fevereiro de 1991, apesar de o catálogo indicar janeiro. Essas faltas não foram
preenchidas. A data `01/MM/AAAA` na API é o rótulo mensal, não uma mudança do
conceito econômico de estoque no fim do mês.

SGS3696 é dólar **venda, fim de período**, confirmado no próprio SGS. SGS3695 é
**compra, fim de período**, e SGS3698 é venda, média do período. Ambos os câmbios
de fim de mês foram preservados; o modelo usa **compra** por convenção do
[manual fiscal BCB](https://www.bcb.gov.br/ftp/infecon/Estatisticasfiscais.pdf),
que converte haveres e obrigações externos pela taxa de compra de fim de período.
O câmbio de venda fica disponível para transparência. A série cambial
original usa unidades monetárias correntes por US$; somente a partir de julho
de 1994 corresponde a R$/US$. O nome de coluna `usd_brl_sell_eop` identifica seu
uso no modelo moderno; não implica que toda a história desde 1953 esteja em
reais. O mesmo cuidado vale para `usd_brl_buy_eop`. Não calcular retornos ingênuos
atravessando reformas monetárias.

## Versão e diferença entre publicações

Esta é a história revisada disponível nas datas de aquisição registradas, não
um painel de versões disponíveis em cada mês histórico. `dataFinal` limita o
mês observado; não reproduz automaticamente a informação que existia naquela
data. Backtests que a usem precisam informar essa limitação.

Para setembro de 2026, o texto BCB divulgado em 29/10/2026 informa déficit
nominal consolidado em 12 meses de **9,51% do PIB**, enquanto o painel SGS5727
congelado neste projeto apresenta **9,52%**. Mantemos os valores de cada fonte.
Não substituímos observações para forçar igualdade. A diferença de publicação
deve ser acompanhada, sem atribuir uma causa não comprovada.

Fontes: [catálogos BCB](https://dadosabertos.bcb.gov.br/),
[nota fiscal de 29/10/2026](https://www.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/202610_Texto_de_estatisticas_fiscais.pdf),
[SGS3696](https://www3.bcb.gov.br/sgspub/consultarvalores/consultarValoresSeries.do?hdOidSeriesSelecionadas=3696&method=consultarGraficoPorId).
As URLs específicas dos quatro estoques/percentuais constam do manifesto.

## Reprodução

A partir da raiz do repositório, para reconstruir os valores a partir dos bytes
congelados, sem nova consulta à API:

```bash
python siga_short_term/scripts/download_bcb_debt.py --as-of 2026-11-23 --from-bundle siga_short_term/data/bcb_debt/2026-11-23 --out /tmp/bcb_debt_rebuild
```

Para uma coleta atualizada, omitir `--from-bundle`, fornecer a nova `--as-of` e
usar uma pasta nova em `--out`. Atualizar explicitamente `--gdp-panel` se outra
versão do PIB for desejada. O script recusa sobrescrever uma coleta existente.
