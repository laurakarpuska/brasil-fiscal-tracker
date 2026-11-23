# Primeira estimação: indicador Siga/Ipea e resultados BCB

**Piloto histórico preservado.** A rodada posterior com captura direta e período recente está em [piloto_siga_direto.md](piloto_siga_direto.md); a [página principal](../README.md) compara as etapas. Os resultados e limites abaixo se referem à série tratada pelos autores em 2002–2009.


**Data: 23/11/2026.** O piloto foi estimado com dados reais publicados no Anexo 2 do TD1485 do Ipea. O resultado central é que o indicador de gasto não financeiro, isoladamente, apresenta desempenho retrospectivo inferior à persistência nos dois alvos. Sua inclusão no AR(1) melhora modestamente o primário, mas ainda não supera a referência de repetir o resultado anterior.

## Dados e variável explicativa

Fonte: Sérgio Wulff Gobetti e Rodrigo Octávio Orair, *Classificação e análise das despesas públicas federais pela ótica macroeconômica (2002–2009)*, Ipea, Texto para Discussão 1485, abril de 2010. [Edição adquirida](https://www.econstor.eu/bitstream/10419/90943/1/626613914.pdf); [fonte Ipea](https://portalantigo.ipea.gov.br/agencia/images/stories/PDFs/TDs/td_1485.pdf).

O Anexo 1 descreve a extração Siga/Siafi e os tratamentos. O Anexo 2, páginas impressas 36–37 (físicas 39–40 da edição adquirida), contém 96 fluxos mensais de jan/2002 a dez/2009, com 16 componentes em R$ milhões correntes. O [manifesto](../data/siga_ipea_2002_2009/source_manifest.json) preserva autoria, URLs, hash do PDF, data da aquisição, dicionário, agregação e ajustes.

A extração com Poppler e pdfplumber produziu valores idênticos nas 1.536 células. As páginas foram inspecionadas visualmente. Não houve preenchimento ou interpolação; inclusive o valor negativo publicado de −R$ 3,47 milhões em outras despesas de capital em abr/2006 foi preservado. Os agregados foram calculados com precisão decimal.

Definimos `G_t` como a soma dos 12 componentes das classes 1–5: consumo, capital fixo, transferências a famílias, a instituições privadas e intergovernamentais. A classe 6 financeira fica excluída; o residual classe 7 fica separado.

**Este G não é despesa primária líquida do RTN nem saldo fiscal.** Inclui transferências legais/constitucionais e FCDF. A categoria publicada não permite separar exatamente a repartição de receitas, portanto não subtraímos toda a categoria para tentar reproduzir um conceito fiscal diferente.

Os autores já excluíram intraorçamentárias e contribuição patronal virtual, redistribuíram temporalmente transferências de 2007–2008 e ajustaram INSS em 2008–2010. Em particular, R$ 11.940,45 milhões contabilizados em jan/2010 foram atribuídos a dez/2009. Esses tratamentos foram preservados uma única vez. A série é uma extração histórica tratada e publicada em 2010; não reconstitui a informação disponível em cada mês.

## Modelos

Para cada alvo `k = primário, nominal`:

1. **Regressão simples:** `y[k,t] = α[k] + β[k] × x[t] + erro[k,t]`.
2. **Referência AR(1):** `y[k,t] = α[k] + ρ[k] × y[k,t−1] + erro[k,t]`.
3. **Extensão com Siga:** `y[k,t] = α[k] + ρ[k] × y[k,t−1] + β[k] × x[t] + erro[k,t]`.

Na avaliação, incluímos a persistência `previsão[t] = y[t−1]`, sem coeficientes estimados.

`x[t] = 100 × soma(G[t−11], ..., G[t]) / PIB nominal de 12 meses[t]`.

O denominador é SGS4382, em R$ milhões. Os alvos são SGS5783 e SGS5717 com sinal invertido para superávit positivo, já em 12 meses/% do PIB. Não os acumulamos novamente.

Todos os modelos usam as mesmas **85 observações de dez/2002 a dez/2009**. O alvo defasado é do mês civil anterior. MQO com erros-padrão HAC/Bartlett de 11 meses na estimação integral. A correção considera dependência serial; não elimina tendências, denominador comum, revisões ou quebras.

## Resultados da estimação integral

| Alvo | Modelo | Coeficiente do indicador | Erro-padrão HAC11 | R² |
| --- | --- | ---: | ---: | ---: |
| Primário | Indicador isolado | −0,4285 | 0,2082 | 0,3692 |
| Primário | AR(1) + indicador | −0,0641 | 0,0359 | 0,9179 |
| Nominal | Indicador isolado | −0,1810 | 0,2721 | 0,0201 |
| Nominal | AR(1) + indicador | −0,0390 | 0,0635 | 0,8988 |

Na regressão simples do primário, um ponto percentual maior de gasto/PIB está associado a 0,4285 p.p. menor de saldo primário/PIB nesta amostra. Essa associação não identifica um efeito causal. Quando o resultado defasado entra, a magnitude do coeficiente do indicador diminui bastante.

O R² elevado dos modelos com defasagem reflete em grande parte a persistência dos saldos em 12 meses. É inadequado tratar esse ajuste como prova do ganho de informação do Siga.

## Avaliação cronológica

Período avaliado: **jan/2008–dez/2009**, 24 meses. Em cada mês, reestimamos usando somente alvos de meses anteriores; o treinamento cresce de 61 para 84 observações. O indicador contemporâneo é usado em sua versão publicada/revisada, por isso a avaliação é retrospectiva e não um teste operacional em tempo real.

| Modelo | RMSE primário | MAE primário | RMSE nominal | MAE nominal |
| --- | ---: | ---: | ---: | ---: |
| Indicador isolado | 0,8042 | 0,6472 | 1,3633 | 1,2121 |
| AR(1) | 0,2752 | 0,2139 | 0,3810 | 0,3298 |
| AR(1) + indicador | 0,2673 | 0,2125 | 0,3822 | 0,3279 |
| **Persistência** | **0,2541** | **0,1992** | **0,3735** | **0,3129** |

Unidade dos erros: pontos percentuais do PIB. Todos os modelos são avaliados contra os mesmos alvos e meses.

A extensão com Siga reduz o RMSE do primário em aproximadamente 2,9% em relação ao AR(1). Ainda assim, seu RMSE permanece maior que o da persistência. No nominal, a extensão aumenta ligeiramente o RMSE do AR(1).

A inclusão da classe residual 7 altera pouco os resultados: no AR(1) + indicador, RMSE de 0,2675 para primário e 0,3822 para nominal. A persistência continua melhor nos dois alvos. Não houve seleção automática de especificação nem tentativa de preencher anos ausentes para melhorar o ajuste.

## Alcance da conclusão

O exercício mostra que **esse indicador agregado de gasto, nesse período, não sustenta sozinho a adoção de uma previsão superior à persistência**. Não permite concluir que toda informação Siga seja pouco útil: faltam receita, conciliação de repartição, classificação primária e a disponibilidade intramensal que motivou o projeto.

O primário depende conjuntamente de receita e despesa. O nominal também incorpora juros por competência, que não estão representados pelo regressor. A amostra termina em 2009 e inclui ajustes de calendário dos autores; não usamos esses coeficientes para projetar 2026.

## Arquivos e reprodução

- [Componentes mensais](../data/siga_ipea_2002_2009/components_monthly.csv) e [agregados](../data/siga_ipea_2002_2009/aggregates_monthly.csv).
- [Conferência da extração](../data/siga_ipea_2002_2009/extraction_checks.json).
- [Amostra final](../data/regression_ipea/2026-11-23/sample.csv), [coeficientes](../data/regression_ipea/2026-11-23/coefficients.csv), [ajuste](../data/regression_ipea/2026-11-23/fitted.csv), [avaliação](../data/regression_ipea/2026-11-23/holdout.csv) e [resumo](../data/regression_ipea/2026-11-23/summary.json).
- [Sensibilidade com classe 7](../data/regression_ipea/2026-11-23_with_class7/summary.json).

```bash
python siga_short_term/scripts/estimate_ipea_pilot.py --out siga_short_term/data/processed/ipea_nova_execucao
python siga_short_term/scripts/estimate_ipea_pilot.py --include-class7 --out siga_short_term/data/processed/ipea_classe7_nova_execucao
```

O script lê o esquema Ipea próprio e registra hashes dos CSVs e da implementação. Não transforma esse agregado em uma exportação Siga normalizada de primário.

## Referência atual BCB

Separadamente, [benchmark_bcb.py](../scripts/benchmark_bcb.py) estima AR(1) nos 417 pares de jan/1992–set/2026 e produz uma referência de um passo para out/2026: primário −0,3825% do PIB e nominal −8,6198%, ambos em 12 meses. A persistência daria −0,3900% e −8,6600%.

No holdout out/2024–set/2026, RMSE AR(1)/persistência é 0,3329/0,3373 no primário e 0,3693/0,3686 no nominal. Esse exercício usa exclusivamente o BCB e dados revisados. Serve como referência a superar; não incorpora o Siga nem substitui um cenário fiscal fundamentado em arrecadação, execução e juros.
