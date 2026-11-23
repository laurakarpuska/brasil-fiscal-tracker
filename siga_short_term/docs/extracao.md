# Extração direta do Siga Brasil

**Consulta realizada em 23/11/2026.** A rota que entregou dados foi o [acesso livre aos Relatórios](https://www8.senado.leg.br/dwweb/autoLogon.html), com consultas novas Web Intelligence em universos **UNX**. Foram adquiridas despesa plurianual, consulta anual de 2010, receita de 2026 e identidade do universo de despesa. O [manifesto](../data/siga_direct/multiyear_2026-11-23/manifest.json) registra campos, filtros e hashes.

## 1. Despesa plurianual

No documento novo, escolher `Universos/Universos_Gabinetes` → **`LOA - Despesa Execução.unx`**, revisão 11 observada. Inserir, sem filtros:

| Objeto nativo | Papel |
| --- | --- |
| `Ano/Mês (2009/12)` | Mês da execução |
| `Esfera (Cod/Desc)` | Fiscal, seguridade e registros não aplicáveis |
| `Resultado EOF (Cod/Desc)` | Classificação de resultado primário atual |
| `Pago` | Pagamento do orçamento corrente |
| `RP Pago` | Pagamento de restos a pagar |

Executar e abrir **Dados**, com o resultado integral. Foram observadas **3.234 linhas e cinco colunas**, além do índice visual; 311 meses civis, jan/2001–nov/2026. Não houve filtro por órgão, poder, ação ou resultado.

Em consulta separada no mesmo universo, escolher `Nome Universo`, `Data Atualização Dados`, `Fonte Dados`, `Objetivo` e `Periodicidade Atualização`. Resultado: LOA - Despesa Execução; 19/11/2026; SIAFI; “Despesas executados desde 2002”; DIÁRIO. Preservar a diferença entre objetivo e cobertura efetiva desde 2001.

**Revisar o mapeamento ao trocar a origem.** O assistente chegou a sugerir status de fechamento → subelemento e RP SIAFI → ID de uso, associações incorretas que foram removidas/corrigidas antes da consulta utilizada.

## 2. Captura e normalização

As tentativas CSV/Excel não entregaram arquivo ao fluxo de download. O original preservado é a **captura integral das células visíveis**, com strings intactas e índice de linha. Não é denominado export nativo.

A grade é virtualizada. Percorrê-la com sobreposição e conferir que os índices exibidos cobrem exatamente 1–3.234; rolagem de página inteira pode pular linhas. A captura final ficou sem lacunas. Preservar somente conteúdo público, sem URLs ou identificadores de sessão.

O [`process_siga_multiyear_ui.py`](../scripts/process_siga_multiyear_ui.py) valida cobertura, chaves, rótulos, períodos e números com Decimal. Produz dados por linha, agregados mensais, cobertura anual, períodos especiais e comparações. Comandos e esquema no [README da base](../data/siga_direct/multiyear_2026-11-23/README.md).

- Conservar negativos e precisão exibida; não substituir revisões por valores absolutos.
- Separar períodos `00`/`13`; não convertê-los em meses civis. As 236 linhas especiais desta captura são zero.
- Primário amplo inclui somente rótulos EOF aprovados em F/S. Em 2001–2009, o agregado primário fica vazio por classificação ausente.
- `RP Pago` é RAP, não identificador primário. Não somar RAP total às parcelas.
- Novembro/2026 é parcial. Meses passados não recebem automaticamente status formal de fechamento.
- Manter `BRL_inferred` até confirmação explícita da unidade. O exercício econométrico reconhece essa hipótese.

## 3. Consulta independente de 2010

`LOA2010 - Despesa Execução.unx` foi consultado com mês, status de fechamento, esfera, RP SIAFI, Pago e RP Pago: 116 linhas preservadas. O status de dezembro veio `null`, não foi convertido em fechado.

Caixa total e financeiro coincidem mensalmente com o universo genérico. Há reclassificação primário/não informado de R$ 110.138,96 inferidos. Ver [conferência de 2010](../data/siga_direct/2010/README.md). Esse cruzamento não prova equivalência perfeita dos campos.

## 4. Receita de 2026

Escolher **`LOA2026 - Receita Execução.unx`**, revisão 3, sem filtros. Objetos: `Data Atualização Dados`, `Esfera (Cod/Desc)`, `ID Primário (Cod/Desc)`, `Receita Arrecadada Bruta`, `Receita Arrecadada Dedução`, `Receita Arrecadada Líquida`, `Mês/Ano (12/2020)`.

Foram adquiridas 49 linhas, janeiro–novembro/2026, atualização 19/11/2026. Validar **bruta + dedução assinada = líquida**; conservar deduções positivas e compensações, inclusive a grande dedução de setembro.

Separar primária, financeira e resíduos. Comparar com receita total e receita líquida de repartição do RTN. A líquida Siga aproxima-se da receita total RTN; não descontar repartição duas vezes. Ver [dados e comparação](../data/siga_direct/revenue_2026/README.md).

O catálogo apresenta universos anuais de Receita Execução de 2004 a 2026. Cada ano ainda deve ser consultado e conferido antes de alegar cobertura histórica. `Receita Elaboração` não substitui arrecadação.

## 5. Próximas consultas e versões

Detalhar ação, órgão/UO, GND, natureza, fonte e identificador de uso para investigar previdência, pessoal, transferências, emendas, precatórios e subsídios. Esses campos orientam uma ponte RTN, mas ainda não constituem um de–para validado. O [piloto de combustíveis](piloto_combustiveis.md) conserva a referência IFI e seu corte de 17/11/2026.

Guardar fluxos mensais separados de autorizado, empenhado/liquidado acumulado e saldo RAP, que são fotografias. Não somar fotografias ou versões do mesmo mês. Em cada coleta registrar horário, atualização, filtros, granularidade, unidade, parcialidade, origem e hash.

O [validador genérico](../scripts/validate_siga_export.py) e o [contrato mensal](../config/siga_monthly_contract.json) continuam disponíveis para entrada normalizada com fechamento confirmado. Os parsers desta captura têm esquema próprio e não inventam metadados para satisfazer o contrato. A [regressão direta](../scripts/estimate_siga_direct.py) explicita as hipóteses da coleta exploratória.
