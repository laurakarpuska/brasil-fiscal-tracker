# Siga Brasil — projeção fiscal bottom-up

**29/12/2026 — projeção anual bottom-up de receitas 2026–27:** [modelo e metodologia](annual_revenue/README.md) · [resultados](annual_revenue/vintages/2026-12-29/RESULTS.md) · [abertura anual](annual_revenue/vintages/2026-12-29/annual_by_rubric.csv) · [plano mensal](annual_revenue/vintages/2026-12-29/monthly_plan.csv) · [premissas e medidas](annual_revenue/inputs/assumptions.json). Nova rotina arquiva cada RTN e calcula erros contra a vintage congelada; cenário analítico separado do call oficial.

**Atualização 29/12/2026 — dezembro (cenário exploratório, não revisão da projeção):** [metodologia e execução](data/runs/2026-12-29-december-preliminary/README.md) · [42 linhas por rubrica](data/runs/2026-12-29-december-preliminary/december_rubrics.csv) · [ponte com projeção](data/runs/2026-12-29-december-preliminary/aggregate_forecast_bridge.csv) · [sensibilidades](data/runs/2026-12-29-december-preliminary/sensitivity.csv). Cenário CGU–RTN aponta −R$8,55 bi no mês (−R$55,59 bi no ano); receitas parciais até 23/12, despesas CGU com snapshot de 18/12 e combustíveis reportados até 27/12. Não certificado pelo SIGA, incerteza elevada; projeção anual original −R$41,001 bi preservada. **Novembro:** [blast](data/releases/2026-12-29/blast.md) · [RFB oficial por rubrica](data/releases/2026-12-29/rfb_november_rubrics.csv) · [ajustes RFB](data/releases/2026-12-29/rfb_adjusted_receipts.csv) · [destaques RTN provisórios](data/releases/2026-12-29/november_rtn_highlights.csv).

**Atualização 29/12/2026 — novembro:** [RTN divulgado e avaliação preliminar](data/releases/2026-12-29/forecast_evaluation.md) · [dados](data/rtn/2026-12-29/november_release.csv) · [métricas](data/rtn/2026-12-29/metrics.csv). Déficit de R$9,06 bi, em linha com a última projeção de −R$9,5 bi confirmada por Laura (+R$0,44 bi). O benchmark sazonal de 24/11 é uma vintage anterior, não a projeção final. A planilha oficial e a abertura granular aguardam conciliação.

**Modelo principal (v2): granular, 39 rubricas.** [Dicionário](config/rubrics_v1.json) · [referência histórica e teste de 36 meses](data/granular_reference/2026-11-24/README.md) · [contrato de insumos](config/granular_input_contract.md). O motor granular e sua integração com nominal/dívida foram implementados; sem os exports detalhados reais, não há previsão granular certificada. A rotina agregada é benchmark.

**Entrada operacional:** [METHODOLOGY.md](METHODOLOGY.md) · [rodada executável 24/11/2026](data/runs/2026-11-24/README.md). A rotina agregada reproduz outubro em R$51,92 bi e gera cenário sazonal de novembro em −R$15,75 bi; o modelo granular e o intramensal permanecem não certificados.

**Objetivo confirmado em 23/11/2026:** construir uma projeção própria a partir da execução detalhada do Siga Brasil. O primário mensal é a soma de receitas, transferências e despesas conciliadas; depois calculamos o acumulado em 12 meses/% do PIB e a passagem para nominal e dívida.

**Correção de escopo:** a persistência do BCB, as regressões agregadas e as prévias de outras instituições não entregam esse modelo. Os R$ 36,4 bilhões eram a conversão de um benchmark, os R$ 51,9–52,0 bilhões eram prévias externas e os R$ 54,3 bilhões eram uma diferença bruta Siga ainda sem conciliação. Nenhum desses valores constitui, por si só, nossa projeção bottom-up.

## Modelo principal

```text
Receita primária por rubrica
− Transferências por repartição
− Despesa primária por componente
+ Ajustes identificados de caixa e perímetro
= Primário mensal do Governo Central
```

Cada componente deve conter valor observado no Siga, regra de classificação, pagamentos do exercício e RAP quando aplicável, ajuste previsto, fonte e status. Repartição e RAP entram uma vez. A prévia Ipea/Conof fica como comparação externa, sem determinar o resultado do modelo.

A regressão simples tem papel de estimar e avaliar pontes entre execução orçamentária e resultado fiscal, com histórico compatível por componente. A construção do saldo precede a transformação em 12 meses/% do PIB.

[Metodologia por componentes](docs/metodologia.md) · [extração e campos](docs/extracao.md) · [agenda](AGENDA.md).

## Situação da construção

| Etapa | Situação |
| --- | --- |
| Histórico de despesas Siga, total por esfera/EOF | Adquirido desde 2001; primário classificável desde 2010 |
| Receita Siga 2026, total por esfera/indicador primário | Adquirida; outubro disponível e novembro parcial |
| Receita por natureza/rubrica e despesa por ação/classificação RTN | Nova extração em andamento |
| Separação das transferências e exclusões intraorçamentárias | Em conciliação |
| História RTN em valores correntes e critério Valor Pago | Adquirida; apoio ao mapeamento e às pontes |
| Projeção própria bottom-up de outubro | Granular não reproduzível a partir dos arquivos publicados; conciliação agregada executável disponível |
| Nominal e dívida derivados desse primário | Extensões condicionais da conciliação agregada disponíveis |

Unidade Siga inferida e fechamento formal não observado permanecem explícitos. As linhas ainda sem cobertura não são preenchidas com zero ou com previsões externas.

## Dados disponíveis

- [Despesa direta Siga](data/siga_direct/multiyear_2026-11-23/README.md): 311 meses civis, jan/2001–nov/2026; 202 meses passados classificáveis, jan/2010–out/2026.
- [Receita Siga 2026](data/siga_direct/revenue_2026/README.md): bruta, dedução assinada e líquida; a líquida da interface se aproxima da receita total RTN antes da repartição.
- [RTN](data/rtn/2026-09/README.md): 357 meses desde 1997, componentes e conciliação; Valor Pago desde 2008.
- [BCB fiscal/PIB](data/bcb/manifest.json): 14 séries, resultados federais mensais desde 1991 e consolidados desde 2001.
- [Dívida líquida e câmbio](data/bcb_debt/2026-11-23/README.md): seis séries adicionais, originais e metadados.
- [Histórico e limites de cobertura](docs/historico_siga.md), [catálogo](sources/catalogo.json).

## Benchmarks e comparações preservados

Os trabalhos anteriores ficam disponíveis para comparação e diagnóstico, com seus limites de informação e perímetro. Sua validação aritmética não substitui a validação da classificação e das pontes do modelo bottom-up.

| Exercício | Papel |
| --- | --- |
| [Regressão agregada Siga × BCB](docs/piloto_siga_direto.md) | Benchmark; despesa ampla em 12 meses como indicador, sem construção completa do saldo |
| [Ponte RTN → BCB](docs/ponte_rtn.md) | Conciliação entre conceitos fiscais após construir o primário |
| [Nominal agregado e dívida](docs/nominal_divida_liquida.md) | Benchmarks estatísticos e pontes de estoque; não derivados de primário bottom-up próprio |
| [Prévias Ipea/Conof de outubro](docs/previa_primario_outubro.md) | Comparação externa; não são entrada ou meta para calibrar nossa previsão |
| [Piloto Ipea histórico](docs/piloto_ipea.md) | Série tratada de 2002–2009, mantida separada do Siga direto |
| [Benchmark BCB longo](data/benchmark_bcb/2026-11-23/summary.json) | Referência estatística sem execução corrente do orçamento |

## Reprodução dos exercícios já concluídos

Python 3.10+ e NumPy; usar diretórios de saída novos. Os READMEs de cada base documentam os processadores e os hashes.

```bash
python -m pip install -r siga_short_term/requirements.txt
python -m unittest discover -s siga_short_term/tests -v

python siga_short_term/scripts/estimate_siga_direct.py \
  --as-of 2026-11-23 \
  --allow-inferred-brl --allow-unconfirmed-month-close \
  --expected-release-date 2026-11-30 \
  --out /tmp/siga_aggregate_benchmark

python siga_short_term/scripts/estimate_nominal_debt.py \
  --as-of 2026-11-23 --forecast-month 2026-10 \
  --allow-inferred-brl --allow-unconfirmed-month-close \
  --out /tmp/nominal_debt_benchmark
```

Os parâmetros exploratórios reconhecem hipóteses de unidade/fechamento; não certificam metadados ausentes. Os cenários anuais estão nos respectivos módulos do repositório.

**Fontes:** SIGA Brasil — Senado Federal, Consultoria de Orçamentos e Prodasen; Banco Central do Brasil; Secretaria do Tesouro Nacional. [Registro da pesquisa e da correção de escopo](../research_log/2026-11-23.md).
