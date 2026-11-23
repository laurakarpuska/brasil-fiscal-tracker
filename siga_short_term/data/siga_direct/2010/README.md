# Siga Brasil 2010: captura direta da interface pública

Consulta executada em **23/11/2026, às 16:23:51 BRT**, no universo
**`LOA2010 - Despesa Execução.unx`**, pelo
[acesso livre do Siga Brasil](https://www8.senado.leg.br/dwweb/autoLogon.html).
Foram capturadas as **116 linhas** exibidas pelo modo Dados, por meio da
representação de acessibilidade da tabela, em quatro posições de rolagem.
Os comandos de download CSV/Excel não produziram um arquivo original exportado.

Esta é uma captura direta dos dados exibidos pelo Siga, com as limitações da
transcrição da interface. A unidade **R$ é inferida pela escala e pelo confronto
com o RTN**; os seis objetos capturados não trazem um metadado explícito de moeda
ou escala. Os números originais exibidos e seus dois dígitos decimais foram
preservados. A interpretação em reais aparece como `brl_inferred` nos CSVs.

Fonte a citar: **SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen)**.

## Consulta e critérios de agregação

Não foram aplicados filtros na consulta. Seus seis objetos, na ordem original,
são `Ano/Mês (2009/12)`, `Status Fechamento Mês`, `Esfera (Cod/Desc)`,
`RP SIAFI (Cod/Desc)`, `Pago` e `RP Pago`. O texto `2009/12` no nome do primeiro
objeto é parte de seu rótulo; os períodos efetivamente observados são de 2010.

O **primário amplo** soma `Pago + RP Pago` nas esferas fiscal (`F`) e seguridade
social (`S`), com RP SIAFI `1`, `2` ou `3`. O grupo financeiro utiliza RP `0`
nas mesmas esferas. Os demais registros permanecem em `unclassified`.
**RP Pago significa pagamento de restos a pagar**, enquanto **RP SIAFI** é a
classificação pelo identificador de resultado primário.

Esse primário amplo mantém a abrangência da classificação orçamentária. Não
foram aplicadas exclusões específicas de transferências por repartição de
receita, operações intraorçamentárias ou outros ajustes da estatística fiscal do RTN.
Ele não é certificado como a despesa primária exata do Governo Central.

## Conferências e totais

As 116 combinações de período, status, esfera e RP são únicas. Há 106 linhas
nos 12 meses, com seis combinações primárias e duas financeiras por mês. As
dez linhas de `2010/00` têm valores zero: foram preservadas no detalhe e
excluídas da série de fluxos mensais.

O status é `MÊS FECHADO` nas 97 linhas de janeiro a novembro e o texto literal
`null` nas nove linhas de dezembro. Dezembro foi mantido e sinalizado; seu
fechamento não foi certificado. Ao ler os CSVs, preserve `null` como texto
(por exemplo, use `csv.DictReader` ou `keep_default_na=False` no pandas).

| Grupo em 2010 | Pago, R$ inferidos | RP Pago, R$ inferidos | Soma, R$ inferidos |
| --- | ---: | ---: | ---: |
| Primário amplo | 738.449.991.774,73 | 58.707.053.291,16 | **797.157.045.065,89** |
| Financeiro | 676.039.612.040,83 | 3.235.148.923,18 | 679.274.760.964,01 |
| Não classificado | 0,00 | 417.565,86 | 417.565,86 |

Os pagamentos não classificados vêm de registros com RP não informado.
Nenhuma célula monetária é negativa. Todas as somas usam `Decimal`, sem
conversão intermediária para ponto flutuante.

## Confronto com o RTN

A referência é a **aba 1.5, Valor Pago**, da
[série histórica RTN de setembro/2026](https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn/2026/9),
[arquivo oficial](https://thot-arquivos.tesouro.gov.br/publicacao-anexo/29566).
São usados os dois totais superiores, despesa e repartição de receita, sem
somar novamente suas subcontas.

O RTN registra R$ 670,798 bilhões de despesa paga e R$ 133,281 bilhões de
repartição paga em 2010, totalizando R$ 804,079 bilhões. O primário amplo
capturado no Siga fica **R$ 6,922 bilhões abaixo**, ou **0,861%**. A razão mensal
Siga/(despesa + repartição do RTN) varia de **0,986265 a 0,998302**.

Essa proximidade sustenta a escala em reais e a necessidade de observar a
repartição ao comparar agregados amplos. Não explica o resíduo nem comprova
equivalência contábil. `siga_rtn_comparison.csv` também mostra a diferença
contra a despesa isolada. Não foi feita concatenação com Ipea ou RTN, nem
atualização da regressão. A base Ipea adquirida termina em 2009.

## Arquivos e reprodução

- `siga_2010_ui_capture.json`: captura recebida, preservada byte a byte.
- `capture_manifest.json`: fonte, objetos, ausência de filtros, horários,
  método, hash e limites da aquisição.
- `siga_rows.csv`: as 116 linhas decodificadas, com valores exibidos e decimais.
- `siga_monthly.csv`: 12 meses, primário amplo, financeiro e não classificado,
  cada grupo com Pago, RP Pago e soma.
- `siga_rtn_comparison.csv`: confronto mensal com os dois agregados RTN.
- `diagnostics.json`: conferências, totais anuais, advertências e hashes.

SHA256 da captura:
`4244f6dbd0617f23ac2035bde713dea10c4c6dcd923600fe737543c1be73b84e`.

Da raiz do repositório, usando apenas a biblioteca padrão do Python:

```bash
python siga_short_term/scripts/process_siga_ui_capture_2010.py \
  --capture siga_short_term/data/siga_direct/2010/siga_2010_ui_capture.json \
  --rtn siga_short_term/data/rtn/2026-09/rtn_value_paid_monthly.csv \
  --out siga_short_term/data/siga_direct/2010
```

O processador é específico desta consulta de 2010. Um universo posterior pode
introduzir outros códigos RP ou classificações e exige revisão do mapeamento.
