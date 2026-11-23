# Receita Siga Brasil 2026 — captura pública direta

Foram preservadas **49 de 49 linhas** da consulta pública ao universo **`LOA2026 - Receita Execução.unx`**, revisão 3, na pasta `Universos/Universos_Gabinetes`, **sem filtros**. A consulta foi executada em **23/11/2026 às 16:43:08, America/Sao_Paulo**, e a captura foi concluída às **19:44:32.667 UTC**. Todas as linhas exibem **Data Atualização Dados = 19/11/2026**.

Fonte: [acesso livre do Siga Brasil](https://www8.senado.leg.br/dwweb/autoLogon.html). Atribuição: **SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen)**.

A aquisição leu as strings visíveis da tabela de dados pela representação de acessibilidade da interface. Não é um CSV/XLSX originalmente exportado pelo sistema. O JSON recebido foi copiado **byte a byte**, sem reescrever seus números ou metadados. A unidade **reais nominais permanece inferida**, registrada como `BRL_inferred` e `nominal_inferred`: não foi capturado um metadado explícito de moeda/escala para os objetos monetários.

## Objetos, classificação e cobertura

A consulta tem sete objetos: `Data Atualização Dados`, `Esfera (Cod/Desc)`, `ID Primário (Cod/Desc)`, `Receita Arrecadada Bruta`, `Receita Arrecadada Dedução`, `Receita Arrecadada Líquida` e `Mês/Ano (12/2020)`. O campo `source_row` é a numeração adicionada à captura, não um oitavo objeto da consulta. O texto `12/2020` é parte do nome do objeto; os meses efetivamente observados são **janeiro a novembro de 2026**.

| Grupo | Critério | Linhas |
|---|---|---:|
| Receita primária | Esferas fiscal `F` e seguridade `S`, com ID `P - RECEITA PRIMÁRIA` | 22 |
| Receita financeira | Mesmas esferas, com ID `F - RECEITA FINANCEIRA` | 22 |
| Não classificado | Todos os demais registros | 5 |

Cada mês tem uma linha primária e uma financeira em cada uma das duas esferas. Os cinco registros não classificados têm todas as medidas iguais a zero: dois registros de janeiro com ID `2 - PRIMARIO DISCRICIONARIO` e três registros de agosto, setembro e novembro com esfera não informada e ID não aplicável. O código `2` não foi reinterpretado automaticamente como `P`.

**Novembro é parcial**, pois a atualização de 19/11 antecede o fim do mês. Janeiro a outubro são meses anteriores à data de atualização, mas a consulta não contém o objeto de status de fechamento: seu fechamento contábil não está certificado. O CSV registra `past_month_closure_unverified` para esses meses e `partial_at_data_update` para novembro. A data de atualização da base não é interpretada como confirmação da data final de cada transação. Não houve extrapolação por dias do mês.

## Validação e preservação dos valores

Nas **49 linhas**, a identidade abaixo fecha exatamente com aritmética `Decimal`, sem tolerância de arredondamento:

```text
Receita Arrecadada Bruta + Receita Arrecadada Dedução
    = Receita Arrecadada Líquida
```

Há **147 células monetárias**, sem ausências: 15 zeros e 39 valores negativos foram preservados. Há também **cinco deduções positivas**, nas linhas 26, 28, 36, 46 e 47. O processador não troca seus sinais nem substitui valores negativos por zero. No grupo primário da seguridade em agosto, por exemplo, a dedução é **+R$ 2,860 bilhões inferidos**.

Outro registro relevante é a linha 20, receita primária da esfera fiscal em setembro: bruta de **R$ 1.140,648 bilhões**, dedução de **−R$ 1.000,214 bilhões** e líquida de **R$ 140,434 bilhões**, sempre sob a unidade inferida. A compensação entre valores grandes foi mantida. A captura não explica sua origem; não foi atribuída a restituição, transferência, estorno ou operação específica sem detalhamento adicional.

As combinações mês/esfera/ID são únicas. A identidade também foi validada após a agregação mensal. Se uma entrada futura tiver célula ausente, o processador conserva a ausência; não a considera zero. Um grupo sem linhas observadas produz valores em branco, com contagem de linhas igual a zero. Isso explica os campos vazios do grupo não classificado nos meses em que ele não aparece.

## Confronto separado com o RTN

A comparação usa a **aba 1.1 nominal mensal**, Governo Central, da [edição do RTN de setembro de 2026](https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn/2026/9), adquirida do [anexo oficial](https://thot-arquivos.tesouro.gov.br/publicacao-anexo/29566). O hash e o perímetro do CSV RTN são conferidos contra seu manifesto. O RTN está em R$ milhões; o Siga é dividido por 1.000.000 **condicionalmente à interpretação em reais**.

| Mês de 2026 | Líquida primária Siga | Receita total RTN, antes da repartição | Receita líquida RTN, após repartição | Siga menos total RTN |
|---|---:|---:|---:|---:|
| Janeiro | 323,819 | 322,089 | 272,666 | +1,730 |
| Fevereiro | 219,065 | 219,030 | 157,667 | +0,035 |
| Março | 235,315 | 235,026 | 196,319 | +0,289 |
| Abril | 278,714 | 279,491 | 235,544 | −0,778 |
| Maio | 255,965 | 256,223 | 197,967 | −0,258 |
| Junho | 251,611 | 251,924 | 195,388 | −0,313 |
| Julho | 275,793 | 275,884 | 226,485 | −0,091 |
| Agosto | 241,650 | 241,961 | 187,960 | −0,311 |
| Setembro | 256,170 | 255,661 | 204,947 | +0,509 |

Valores da tabela em **R$ bilhões**; a unidade do Siga e das diferenças é inferida. O arquivo CSV conserva a precisão, sem os arredondamentos de apresentação.

A receita primária líquida do Siga acompanha de perto a **receita total do RTN antes da repartição** nesta amostra: no acumulado janeiro–setembro, os totais são R$ 2.338,101 bilhões e R$ 2.337,289 bilhões, respectivamente, diferença de aproximadamente R$ 0,812 bilhão. Essa proximidade sustenta uma hipótese de comparabilidade e escala; não demonstra igualdade de perímetro ou explica os resíduos.

**Dedução do Siga não foi identificada como repartição de receita do RTN.** São objetos distintos. Em janeiro, a dedução primária agregada do Siga é −R$ 6,950 bilhões inferidos, enquanto a repartição do RTN é R$ 49,422 bilhões. Tratar a líquida do Siga como receita já líquida de repartição geraria uma leitura fiscal incorreta. Os componentes da dedução não foram capturados, e a origem dos resíduos não foi estabelecida.

Outubro tem receita primária líquida de **R$ 297,068 bilhões inferidos**. Novembro, parcial, registra **R$ 35,938 bilhões inferidos**. Esses dois meses permanecem no CSV de comparação com `rtn_available=False` e campos RTN vazios: o arquivo RTN utilizado termina em setembro. Não se substituiu o RTN ausente por zero nem se ampliou artificialmente sua cobertura.

## Limites de uso

Esta entrega é um insumo de investigação. Não foi produzida receita líquida de repartição certificada, saldo fiscal, combinação contábil com despesa Siga/RTN, regressão ou previsão. Tampouco foram aplicadas exclusões intraorçamentárias ou ajustes necessários para assegurar equivalência com a estatística fiscal do Governo Central. Os 11 meses, incluindo novembro parcial, não formam uma janela anual completa. Trata-se de uma fotografia da base atualizada, não dos vintages disponíveis nas datas de divulgação de cada mês passado.

## Arquivos e reprodução

- `siga_revenue_2026_ui_capture.json`: JSON recebido, byte-idêntico.
- `rows.csv`: 49 linhas normalizadas, com strings monetárias originais, classificação, valores e conferência da identidade.
- `monthly.csv`: 11 meses; primário, financeiro, não classificado e total observado; bruta, dedução assinada e líquida.
- `rtn_comparison.csv`: diagnóstico de perímetro, diferenças e razões frente à receita total e à receita líquida do RTN.
- `diagnostics.json`: contagens, cobertura, sinais, ausências e validações.
- `manifest.json`: proveniência, horários, unidade inferida, critérios, limites, hashes e versão do processador.

SHA256 do JSON original:

```text
9d6fa8ccf2cee74bf9fe36b81dfca237c6dd7dd636b2d96cb1e0d896761048de
```

Da raiz do repositório, usando apenas a biblioteca padrão do Python e uma pasta de saída nova:

```bash
python siga_short_term/scripts/process_siga_revenue_ui.py \
  --capture siga_short_term/data/siga_direct/revenue_2026/siga_revenue_2026_ui_capture.json \
  --rtn siga_short_term/data/rtn/2026-09/rtn_monthly.csv \
  --out /tmp/siga_revenue_2026_reproduction
```

O processador verifica o hash do RTN pelo `source_manifest.json` vizinho; `--rtn-manifest` permite indicar esse arquivo explicitamente. Ele recusa sobrescrever saídas já existentes. A reprodução a partir do JSON arquivado foi conferida byte a byte para os seis arquivos de dados/metadados gerados.
