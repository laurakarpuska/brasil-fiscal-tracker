# RTN — edição de setembro de 2026

Base oficial mensal do **Governo Central**, em **R$ milhões correntes**, extraída do anexo do Resultado do Tesouro Nacional (RTN) de setembro de 2026. A base principal contém **357 meses contínuos, de janeiro de 1997 a setembro de 2026**. Saldo positivo indica superávit. Esta pasta contém dados do Tesouro; não constitui uma extração direta do Siga Brasil e não foi concatenada ao indicador histórico do Ipea.

## Origem e aquisição

- [Página oficial da edição](https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn/2026/9), publicada em **29/10/2026**.
- [Anexo oficial para download](https://thot-arquivos.tesouro.gov.br/publicacao-anexo/29566).
- [Destino oficial do redirecionamento](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56116_1789206/anexos/29566_977289/serie_historica_set26.xlsx).
- Arquivo original: `rtn_serie_historica_set26.xlsx`, **4.329.384 bytes**; adquirido com HTTP 200 em **23/11/2026**, com horário e cabeçalhos preservados em `source_acquisition.json`.
- SHA256 do XLSX: `8eb4abf01278d083b17d3bd4d381173416bd11965394d22afdd63294207aaab4`.

O binário XLSX não está versionado nesta pasta. `source_acquisition.json` descreve a aquisição original; seu campo `path` registra o local de trabalho dessa aquisição, sem ser necessário para reproduzir a extração. Uma nova aquisição deve ter proveniência própria; para reproduzir exatamente esta edição, o arquivo baixado precisa ter o hash acima.

## Arquivos e conceitos

| Arquivo | Conteúdo |
|---|---|
| `rtn_monthly.csv` | 357 meses: receita total, repartição de receita, receita líquida, despesa primária e primário acima da linha. |
| `source_manifest.json` | Contrato, origem, unidade, sinais, hashes e células/linhas da extração principal. |
| `reconciliation_monthly.csv` | Ajustes metodológicos, suas quatro parcelas, discrepância, primário abaixo da linha, juros com sinal e resultado nominal. |
| `rtn_components_monthly.csv` | Oito componentes centrais de receita e despesa, nos mesmos 357 meses. |
| `rtn_validation.json` | Identidades, comparação entre abas, cobertura e diagnóstico da comparação com o BCB. |
| `rtn_bcb_comparison.csv` | Comparação mensal de primário, juros e nominal com o painel SGS do projeto, preservando as diferenças. |
| `rtn_release_context.json` | Datas de publicação do RTN e do BCB e limites para interpretação como antecipação. |
| `rtn_value_paid_monthly.csv` | 225 meses, jan/2008–set/2026: repartição e despesa pelo conceito de valor pago, além das diferenças para pagamento efetivo. |
| `rtn_value_paid_components.csv` | Os mesmos 225 meses com 117 contas monetárias da aba 1.5: totais, subtotais e memorandos. |
| `rtn_value_paid_metadata.json` | Classificação, hierarquia, células, unidade, hash e limites da tabela completa de valor pago. |
| `source_acquisition.json` | Prova de aquisição do XLSX: URLs, resposta HTTP, horário, tamanho e hash. |

### Contrato principal

```text
month
gross_revenue_brl_mn
revenue_sharing_brl_mn
net_revenue_brl_mn
primary_expenditure_brl_mn
primary_balance_above_line_brl_mn
```

`gross_revenue_brl_mn` representa a **receita total do RTN antes da repartição**; não significa receita antes de toda restituição ou ajuste tributário. `primary_expenditure_brl_mn` corresponde à despesa total do RTN, com sua metodologia e ajustes, excluindo juros nominais. A repartição já foi deduzida da receita líquida e não é adicionada novamente à despesa deste contrato.

A aba 1.1 fornece a série principal: datas `B5:MT5` e linhas 6, 29, 38, 39 e 66. Os **1.785 valores monetários principais** coincidem exatamente com suas contrapartidas na aba detalhada 1.2. Todos os 357 meses têm os cinco campos preenchidos, sem lacunas. As notas originais estão preservadas no manifesto, inclusive as que descrevem caixa, pagamento efetivo, Itaipu, subsídios, PIS/Pasep e compensações da LC 194/2022.

### Sinais e conciliação

As identidades abaixo fecham em todos os 357 meses, com tolerância numérica de `0,000001 R$ milhão`:

```text
receita total − repartição = receita líquida
receita líquida − despesa = primário acima da linha
primário acima + ajustes metodológicos + discrepância = primário abaixo
primário abaixo + juros com sinal = nominal
```

Na planilha do Tesouro, juros líquidos são negativos quando representam despesa. O comparador inverte o sinal dos juros positivos do painel BCB para alinhá-los ao RTN; os saldos BCB já usam superávit positivo. A comparação usa SGS 4639 (primário), 4573 (nominal) e 4606 (juros). Diferenças acima de `0,02 R$ milhão` aparecem em oito meses de 1997 para primário e nominal, com máximo próximo a `0,47 R$ milhão`; juros não apresentam violações dessa tolerância. Os números não foram forçados a coincidir. Ajustes, discrepância e resultados abaixo da linha são dados de conciliação e não explicadores contemporâneos dos próprios alvos BCB.

A aba 1.5 apresenta **valor pago**, distinto de pagamento efetivo e de uma exportação bruta do Siga. Seus totais coincidem com o resumo em todos os 225 meses. As 507 células originalmente vazias continuam vazias; zeros e valores negativos publicados também são preservados. Não se devem somar indiscriminadamente as 117 colunas, pois há hierarquias e memorandos. A diferença entre valor pago e pagamento efetivo, isoladamente, não identifica causalmente adiamento de despesas nem mede todo o passivo devido.

## Calendário e vintages

O RTN de setembro de 2026 e a [nota fiscal correspondente do BCB](https://www.bcb.gov.br/content/statistics/fiscalstatistics_prev/202610_Fiscal_statistics_text.pdf) foram publicados em **29/10/2026**. A ordem intradiária não foi verificada. Um modelo contemporâneo usando o RTN completo constitui associação/conciliação, sem demonstrar antecipação do resultado BCB.

Esta é uma fotografia do histórico disponibilizado nesta edição, sujeito a revisões. Não foram reconstruídos os vintages de cada mês passado. Uma validação cronológica sobre o histórico revisado é pseudo-tempo real. Não há valores projetados, meses futuros preenchidos ou aplicação automática das exclusões utilizadas para apurar metas fiscais.

## Reprodução

Os extratores usam somente a biblioteca padrão do Python e preservam os valores numéricos publicados no XML do XLSX com `Decimal`. Não interpolam, não transformam ausências em zero e recusam sobrescrever saídas existentes. Execute a partir da raiz do repositório, usando uma pasta temporária nova:

```bash
RTN_REPRO_DIR="$(mktemp -d)"
curl --fail --location \
  'https://thot-arquivos.tesouro.gov.br/publicacao-anexo/29566' \
  --output "$RTN_REPRO_DIR/rtn_serie_historica_set26.xlsx"

python siga_short_term/scripts/extract_rtn.py \
  --xlsx "$RTN_REPRO_DIR/rtn_serie_historica_set26.xlsx" \
  --provenance siga_short_term/data/rtn/2026-09/source_acquisition.json \
  --bcb siga_short_term/data/bcb/bcb_monthly.csv \
  --out "$RTN_REPRO_DIR/extracted"

python siga_short_term/scripts/extract_rtn_paid.py \
  --xlsx "$RTN_REPRO_DIR/rtn_serie_historica_set26.xlsx" \
  --provenance siga_short_term/data/rtn/2026-09/source_acquisition.json \
  --out "$RTN_REPRO_DIR/extracted"
```

O primeiro extrator verifica o hash do XLSX contra a proveniência antes de produzir os arquivos. `--bcb` é opcional, mas é necessário para reproduzir também o diagnóstico BCB e o manifesto exatamente como arquivados. O painel BCB deve manter o hash registrado no diagnóstico; uma revisão posterior exige uma nova saída. O nome padrão do manifesto é `source_manifest.json`; `--manifest-name rtn_metadata.json` permite o nome utilizado na extração de pesquisa. Os dois nomes produzem o mesmo conteúdo. Os scripts devem permanecer juntos, pois o segundo reutiliza o leitor do primeiro.

Os dois arquivos principais foram congelados antes da estimação:

| Arquivo | SHA256 |
|---|---|
| `rtn_monthly.csv` | `07f0d6bef387fb0251f4d01af33fe802dc4626287512d721fe8a7a4e46dc0fd0` |
| `source_manifest.json` | `5c0464ea109973039e0b090ba014187c5a54e8c1c633a61a81b77e1dc16d9637` |

A extração integrada ao repositório foi executada em diretório temporário: os nove arquivos gerados, incluindo o manifesto e as tabelas de valor pago, reproduziram byte a byte os arquivos arquivados. O XLSX original e os dois arquivos principais já existentes não foram modificados.
