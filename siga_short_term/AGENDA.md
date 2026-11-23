# Agenda: histórico longo e regressão simples

Atualizada em 23/11/2026 após a primeira estimação. Os resultados completos estão no [piloto Ipea](docs/piloto_ipea.md).

## Concluído

- 14 séries BCB adquiridas, com histórico fiscal mensal GC desde fev/1991 e 12 meses/%PIB desde dez/1991.
- 96 meses Siga/Siafi tratados pelo Ipea, jan/2002–dez/2009, extraídos do TD1485; 1.536 células verificadas por dois leitores e inspeção visual.
- Três modelos estimados para cada alvo: indicador isolado, AR(1) e AR(1) + indicador; 85 observações comuns.
- Comparação com persistência nos 24 meses de jan/2008–dez/2009. Persistência apresentou menor RMSE nos dois alvos.
- Sensibilidade com inclusão da classe residual 7: conclusão preservada.
- Benchmark BCB atual estimado; referência de um passo para out/2026 produzida, identificada como exclusivamente BCB.
- Seis observações IFI/Siga de 2022 documentadas como publicações históricas com corte original desconhecido, fora da amostra de estimação.

## Próximas entregas

| Prioridade | Entrega | Condição de conclusão |
| --- | --- | --- |
| 1 | Estender o histórico Siga depois de 2009 | Arquivos mensais efetivos, origem, filtros, unidade e compatibilidade de conceitos documentados |
| 2 | Conferir 2001 e possíveis anos anteriores à amostra | Disponibilidade de RAP e qualidade verificadas; nenhuma inclusão por pressuposição |
| 3 | Receita primária e repartição | História mensal comparável para calcular saldo sem dupla dedução de transferências |
| 4 | Conciliar indicador de despesa com classificação fiscal | Separar FCDF de repartição e identificar exclusões; não tratar classes Ipea como RP/RTN exato |
| 5 | Medir informação antecipada | Datas de divulgação, cortes intramensais e snapshots que mostrem o que era conhecido antes do BCB |
| 6 | Reestimar em período recente | Mesma amostra para todos os modelos, persistência como referência e avaliação cronológica |

A despesa isolada foi suficiente para executar o primeiro teste; seu desempenho indica que a extensão com receita e melhor alinhamento de conceitos é relevante. Um R² alto em modelos com resultado defasado não estabelece ganho do Siga.

## Critérios de continuidade

Preservar o maior histórico recebido de cada fonte, mas estimar somente sobre observações compatíveis. Manter a base Ipea tratada separada da futura extração bruta e das coletas IFI de 2022. Não concatenar os recortes sem uma ponte de conceito, unidade e calendário.

Os tratamentos publicados pelo Ipea, incluindo a reatribuição de INSS de jan/2010 para dez/2009, impedem interpretar a base como um painel de informação disponível em tempo real. A amostra antiga não serve para projetar diretamente o presente.

O Governo Central é o alvo principal. O consolidado BCB também está armazenado, mas envolve governos e entidades fora da execução federal do Siga.

## Caminhos de aquisição investigados

O painel e o acesso público aos relatórios não entregaram os dados nesta sessão. Novas rotas de planilhas IFI/Tesouro e do catálogo Senado também tiveram erros de acesso; esses resultados não comprovam indisponibilidade geral. O avanço efetivo veio da série mensal completa publicada no Anexo 2 do TD1485.

A [investigação histórica](docs/historico_siga.md) conserva os caminhos e a exportação mínima necessária. A [situação da estimação](data/regression/status.json) distingue piloto concluído, benchmark atual e pendência da base Siga corrente.
