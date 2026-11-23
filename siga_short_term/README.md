# Siga Brasil × BCB: regressão fiscal de curto prazo

**Atualização: 23/11/2026.** A primeira etapa é uma regressão simples entre a execução mensal do Siga Brasil e os resultados **primário e nominal do BCB**, usando o maior histórico comparável disponível. O recorte principal é Governo Federal + Banco Central, chamado de `gc` nos arquivos. O setor público consolidado foi baixado como alternativa, com cobertura diferente.

**Dados efetivamente adquiridos:** 14 séries oficiais do BCB, seus JSON originais, um painel mensal e um manifesto com cobertura, hashes e verificações. **Pendente:** a série mensal agregada do Siga. O código da regressão está implementado, mas não há coeficientes empíricos, R² ou previsão produzidos enquanto faltar essa entrada.

## Histórico disponível

Os intervalos abaixo foram medidos nas observações baixadas em 23/11/2026, e não inferidos dos nomes dos arquivos ou do início anunciado nos catálogos.

| Base e unidade | Primário / nominal / juros: códigos SGS | Cobertura efetiva | Meses |
| --- | --- | --- | ---: |
| Governo Federal + BCB, R$ milhões mensais | 4639 / 4573 / 4606 | fev/1991–set/2026 | 428 |
| Governo Federal + BCB, 12 meses em % do PIB | 5783 / 5717 / 5750 | dez/1991–set/2026 | 418 |
| Setor público consolidado, R$ milhões mensais | 4649 / 4583 / 4616 | dez/2001–set/2026 | 298 |
| Setor público consolidado, 12 meses em % do PIB | 5793 / 5727 / 5760 | nov/2002–set/2026 | 287 |
| PIB nominal mensal e acumulado em 12 meses, R$ milhões | 4380 / 4382 | fev/1990–out/2026 | 441 |
| Siga Brasil, fluxo mensal agregado | Extração pendente | 2001 documentado; jan/2002 é candidato para caixa com RAP | — |

O catálogo do BCB anuncia janeiro/1991 para as séries fiscais do Governo Central, mas a resposta recebida começa em fevereiro. Uma consulta adicional do limite inicial confirmou essa ausência. O painel preserva todo o histórico recebido. Outubro/2026 contém PIB e mantém vazios os resultados fiscais ainda ausentes. Não há lacunas internas nas 14 séries individuais.

No Siga, a evidência do Ipea sustenta a existência de dados desde 2001 e o uso de uma base mensal de janeiro/2002 a dezembro/2009; naquele estudo, RAP pago de 2001 não estava disponível. Isso **não confirma** a completude de uma extração atual de 2002–2026. A investigação e as fontes estão em [Histórico do Siga](docs/historico_siga.md).

## Regressão inicial

Estimar separadamente `primário BCB = α + β × indicador Siga + erro` e `nominal BCB = α + β × indicador Siga + erro`.

- **Indicador padrão:** receita primária líquida de repartição menos despesa primária de caixa do Siga. A despesa inclui pago do exercício e RAP pago; exclui transferências de repartição já deduzidas da receita e duplicidades intraorçamentárias.
- **Primeiro teste com menos insumos:** usar apenas a despesa primária de caixa como regressor, com `--regressor primary_expenditure`. Esse modo não exige uma receita ainda ausente e não denomina despesa como saldo fiscal.
- **Especificação padrão:** somas móveis de 12 meses do Siga divididas pelo PIB nominal de 12 meses, comparadas às séries BCB já divulgadas em 12 meses/% do PIB. Nunca acumular novamente o alvo do BCB.
- **Alternativa mensal:** valores em R$ milhões e controles de mês do ano. Evitar interpretar ajuste em níveis nominais como evidência suficiente de capacidade preditiva.

Saldos usam **superávit positivo**; as séries NFSP originais, com déficit positivo, também permanecem no painel. O resultado nominal incorpora juros por competência e não coincide com um saldo orçamentário de caixa. Os juros foram baixados para conferência; não entram como regressor contemporâneo na regressão simples.

O código calcula erros-padrão HAC, ajuste em toda a amostra e avaliação cronológica dos últimos 24 meses quando há histórico suficiente. A avaliação é retrospectiva com dados revisados; não comprova a informação disponível antes da divulgação do BCB. Ver [especificação, limites e comandos](docs/regressao_simples.md).

## Arquivos principais

| Arquivo | Conteúdo |
| --- | --- |
| [Painel BCB](data/bcb/bcb_monthly.csv) | 441 linhas mensais; séries originais e saldos com sinais explícitos |
| [Manifesto BCB](data/bcb/manifest.json) | Origem, datas de coleta, cobertura, ausências, hashes e identidades |
| [Configuração BCB](config/bcb_series.json) | Códigos, unidades, conceitos e URLs oficiais das 14 séries |
| [Coleta BCB](scripts/download_bcb.py) | Download integral reproduzível e preservação dos JSON originais |
| [Regressão](scripts/regress_simple.py) | Dois alvos, duas frequências e escolha entre saldo e despesa |
| [Contrato mensal Siga](config/siga_monthly_contract.json) | Entrada agregada normalizada; não é um parser de exportações nativas |
| [Histórico Siga](docs/historico_siga.md) | Evidência documental e exportação mínima que falta |
| [Situação da estimação](data/regression/status.json) | Impedimento atual, sem resultados simulados |
| [Agenda](AGENDA.md) | Passos necessários para estimar e avaliar |

### Conferências do BCB

A aquisição está completa. A identidade `NFSP nominal = NFSP primária + juros` apresenta diferenças na fonte em 1992/início de 1993, além de resíduos de até R$ 0,04 milhão em nove meses antigos do consolidado. Os valores originais foram preservados e o manifesto registra `identity_status=source_discrepancies_present`. **No Governo Central de janeiro/2001 a setembro/2026, as identidades mensal e de 12 meses passam na tolerância definida de 0,02** nas respectivas unidades. Esse é o intervalo relevante para cruzar com o Siga.

## Executar

Da raiz do repositório, Python 3.10+; aquisição usa biblioteca padrão e regressão usa NumPy.

```bash
python -m pip install -r siga_short_term/requirements.txt
python -m unittest discover -s siga_short_term/tests -v

# Novo snapshot: usar diretório ainda inexistente.
python siga_short_term/scripts/download_bcb.py --out siga_short_term/data/raw/bcb_nova_coleta

# Após obter o arquivo Siga real e normalizá-lo conforme o contrato:
python siga_short_term/scripts/regress_simple.py --siga caminho/siga_mensal.csv --out siga_short_term/data/processed/regressao_saldo

# Primeira regressão possível com apenas a despesa primária:
python siga_short_term/scripts/regress_simple.py --siga caminho/siga_despesa_mensal.csv --regressor primary_expenditure --out siga_short_term/data/processed/regressao_despesa
```

O downloader pode retornar código 1 quando todas as séries foram baixadas, mas alguma identidade falhou. Conferir `acquisition_status` e `identity_checks` no manifesto; não alterar os dados para obter aprovação automática. Os diretórios de saída da coleta e da regressão devem ser novos para preservar versões.

## Pesquisa complementar preservada

O desenho por componentes e a ponte Siga → Tesouro → RTN ficam para uma segunda etapa: [metodologia anterior](docs/metodologia.md), [roteiro detalhado de extração](docs/extracao.md), [piloto de combustíveis](docs/piloto_combustiveis.md), [referência IFI](data/reference/ifi_raf118_combustiveis_2026-11-17.json) e [catálogo de fontes](sources/catalogo.json). A referência da IFI é uma transcrição publicada, não uma extração própria do Siga nem uma série para a regressão agregada.

O [registro da discussão](../research_log/2026-11-23.md) documenta a mudança de prioridade para histórico longo e regressão BCB. Nenhum cenário anterior foi recalibrado e não há coleta agendada.

**Crédito dos dados:** Banco Central do Brasil — SGS; SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen), quando a extração estiver disponível.
