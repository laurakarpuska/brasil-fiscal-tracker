# Brazil Fiscal Chartbook — versão autônoma

Dados efetivos do Tesouro Nacional (RTN) e Banco Central (SGS), sem GitHub, credenciais, macros, Excel instalado ou conexão com planilhas externas. Python 3.12 recomendado. O Excel inicial é o vintage de novembro de 2026, com fontes oficiais e fórmulas abertas.

## 1. Instalação (uma vez)

Extraia o ZIP em uma pasta local com autorização de escrita. Em PowerShell, Terminal ou prompt corporativo, entre na pasta **Brazil_Fiscal_Chartbook**. No Windows:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Em macOS/Linux:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Se usar repositório interno de pacotes, peça ao TI para disponibilizar os pacotes de requirements.txt. Não é preciso sincronizar com GitHub. Os Python abaixo precisam apenas de acesso HTTPS ao Tesouro e BCB. Use o executável da venv nas instruções seguintes (ou o Python corporativo aprovado). Não desative TLS para contornar proxy.

## 2. Atualização mensal — um comando

Feche o Excel antes de atualizar. No Windows:

```powershell
.\.venv\Scripts\python.exe refresh.py
```

Ou, com ambiente Python ativado:

```sh
python refresh.py
```

O comando busca a última série histórica oficial do RTN (tabelas 1.2 e 1.2-A) e as 13 séries SGS do BCB; verifica independentemente as duas datas, reclassifica, recalcula, valida, atualiza todos os gráficos e grava o Excel. Se não houve mudança nos dados ou no código, não regrava o Excel.

Para disparar separadamente no dia de cada divulgação:

```sh
python refresh.py --source rtn
python refresh.py --source bcb
```

É possível agendar o mesmo comando no Windows Task Scheduler (diretório inicial = pasta extraída), cron ou automação interna. Use a sequência de publicação, sem rodadas simultâneas. Nenhum processo de Git precisa rodar. O Python calcula o mês candidato pela data local; para selecionar referência específica do RTN, use `--rtn-period YYYY-MM`. Os cutoffs reais ficam em latest/state.json e latest/last_check.json.

## 3. Resultado

- **latest/Brazil_Fiscal_Chartbook.xlsx**: 28 abas, dados RTN/BCB brutos, classificação e fórmulas Excel, histórico mensal, rolling 12 meses nominal e real, crescimento, % PIB, anual, pesos e contribuições de receita, dez gráficos nativos.
- **latest/figures/**: gráficos PNG (publicação), SVG (vetorial), e CSV (dados dos gráficos).
- **latest/RTN_raw.xlsx**, **latest/BCB_raw.json**, **latest/debt_factors.csv**, **latest/state.json**: fonte e hash do vintage atual. BCB_press.pdf, quando disponível, é o PDF que documenta a decomposição.
- **vintages/**: backups validados separados por mês, hashes das fontes e código; não apagar se precisar reproduzir releases anteriores.
- **latest/last_check.json**: resultado da consulta mais recente, mesmo se não foi necessário regerar a planilha.

A classificação de receita soma sete grupos mutuamente exclusivos: pesos = receita nominal rolling 12m / receita bruta nominal rolling 12m; contribuição real = variação por grupo / receita bruta real dos 12 meses anteriores. Rolling YoY = soma real dos últimos 12 / soma real dos 12 anteriores - 1. Cofins está dentro de consumo; sua participação e a cobertura das quatro categorias são memos. O imposto temporário de exportação de petróleo não é isolado artificialmente no histórico. Mandatory/discretionary seguem o RTN, não o arcabouço.

Consolidado BCB é abaixo da linha; RTN é governo central acima da linha. Não são intercambiáveis. A planilha é **somente de realizados** e não contém nem altera house forecasts, tracker estrutural ou SIGA. Não recalibra fatores de dívida nem pagamentos atípicos sem fonte; event_registry.csv centraliza fatos identificados e candidatos em revisão. O gráfico de fatores DBGG usa a nota do BCB quando a extração confirma o mês e todos os fatores necessários. Se o formato mudar, confira o PDF, edite debt_factors.csv e valide; demais gráficos continuam com o corte identificado. Se editar linha já existente, revise também latest/debt_factors.csv (vintage publicado tem precedência). Alterações metodológicas precisam ser feitas nos Python/CSV e não apenas diretamente em um Excel gerado.

## 4. Checagens e contingência

```sh
python validate_chartbook.py latest/Brazil_Fiscal_Chartbook.xlsx
python test_standalone.py
python refresh.py --offline --force
```

Reprodução inicial sem internet: `python refresh.py --offline --force --asof 2026-12-30` (somente para a cópia original de novembro; não retroceda um arquivo já atualizado). `--output pasta_teste --archive vintages_teste` permite testar sem alterar latest. Para arquivos oficiais baixados manualmente:

```sh
python refresh.py --offline --rtn-file "C:/dados/seriehistorica.xlsx" --bcb-json "C:/dados/BCB_raw.json" --press-pdf "C:/dados/nota_bcb.pdf"
```

BCB_raw.json é um objeto indexado pelos 13 códigos SGS (ver mapping no Python), cada valor é uma lista de observações oficiais data/valor. Pode fornecer apenas uma das fontes; a outra usa última cópia validada. O PDF é opcional. Não use arquivo preliminar, SIGA ou série de terceiros nesse fluxo.

Retorno 0 = dados consultados conforme opção e validação OK; 2 = consulta live falhou para uma fonte (cache identificado, não é dado novo); 3 = gráfico de decomposição não está no mesmo mês do SGS; outros códigos = erro (não publique como sucesso). Leia avisos e state/last_check. A atualização valida o layout e identidades em uma pasta temporária antes de publicar. Se houver mudança de layout, revise mapping_registry.json e código, sem simplesmente ignorar o teste. Se Excel estiver aberto, feche e repita. Se houver latest.lock após uma interrupção, só remova depois de confirmar que não há processo ativo; se latest.previous existir, examine antes de continuar.

## 5. Arquivos Python

- refresh.py: único entrypoint de operação; HTTP, fontes independentes, validação, publicação e arquivo histórico.
- update_fiscal_chartbook.py: mapeamentos RTN/SGS e geração de fórmulas/Excel.
- render_charts.py: renderização PNG/SVG e CSV.
- validate_chartbook.py: reconstrução independente de pesos e contribuições, identidades e inspeção do arquivo.
- test_standalone.py: testes de integridade/fontes em memória, sem efeitos sobre latest.

Fontes: https://www.tesourotransparente.gov.br/ e https://www.bcb.gov.br/estatisticas/estatisticasfiscais (API https://api.bcb.gov.br/). Fonte de cada vintage registrada no manifesto e Excel.

### Expenditure one-offs and chart data

All editable charts have their own shared **Chart data** sheet. **One-off ledger** is the event-level review log, **Structural crosswalk** is a dated snapshot of observed structural and demand inputs and outputs of the house structural workbook, and **One-off monthly** shows the original RTN observation, same-month official real/nominal ratio, approved nominal deduction, real deduction and rolling growth formula. The adjusted series excludes only identified discretionary events, never all temporary spending. No forecasts are modified. Before adding an event, verify its actual month, amount, classification and primary cash/accounting perimeter; add an event ID with verified evidence, source and chartbook_treatment=include in event_registry.csv (monthly RTN row 145 only). Unverified candidates remain review; YTD memos cannot be deducted. The same registry is used in the GitHub reconciliation, but the ZIP does not recalculate structural forecasts or demand impulse. After structural workbook updates, export the observed crosswalk with expenditure_oneoffs.py STRUCTURAL.xlsx structural_expense_reference.csv --through YYYY-MM and rerun refresh.py --force; do not treat unreviewed months as exhaustive. The bundled reference is the November 2026 vintage.
