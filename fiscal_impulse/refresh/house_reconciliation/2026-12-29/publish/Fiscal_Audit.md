# Brasil | Auditoria da nota fiscal de 29 de dezembro de 2026

**Resultado da validação** — A projeção condicional passou nos controles de publicação e na reprodução integral. A decisão se refere ao cenário de pesquisa. A divulgação do resultado anual de 2026 ainda está pendente.

## Resultado e impulso

Saldos em % do PIB e impulsos em pontos percentuais do PIB. O sinal positivo indica expansão. O impulso corresponde ao saldo do ano anterior menos o do ano corrente no mesmo cenário. Os saldos são do governo central, antes das exclusões da meta. A medida de demanda incorpora os desembolsos adicionais do BNDES.

| Cenário | Primário | Estrutural | Impulso estrutural | Equivalente à demanda | Impulso à demanda |
|---|---:|---:|---:|---:|---:|
| 2025A | -0,4579 | -0,5570 | -0,6394 | -1,0914 | -0,2152 |
| 2026E Own | -0,4000 | -0,3680 | -0,1890 | -1,2788 | +0,1873 |
| 2027E Own | -0,5000 | -0,4965 | +0,1285 | -1,0347 | -0,2441 |
| 2026E Treasury | -0,5650 | -0,4423 | -0,1147 | -1,4589 | +0,3675 |
| 2027E Treasury | +0,0546 | -0,2193 | -0,2230 | -0,6306 | -0,8283 |

As oito referências numéricas coincidem a quatro casas. A maior diferença absoluta nas 222 células comparadas com as duas tabelas aprovadas foi 2.3e-09 p.p. A diferença resulta da precisão anterior ao arredondamento dos arquivos do release.

## Da projeção por rubrica à previsão da casa

| R$ bilhões | 2026 | 2027 |
|---|---:|---:|
| PIB nominal | 13.667,1 | 14.533,4 |
| Primário do modelo desagregado | −39,865194 | −47,296630 |
| Receita tributária recorrente menor | −7,803206 | −13,370370 |
| Previdência maior | −6,000000 | −10,000000 |
| BPC maior | −1,000000 | −2,000000 |
| Receita líquida final | 2.596,582978 | 2.720,266988 |
| Despesa final | 2.651,251378 | 2.792,933988 |
| Primário final | −54,668400 | −72,667000 |

A deterioração estrutural de 2027 decorre da queda de 0.01804 p.p. da receita recorrente e do aumento de 0.11044 p.p. da despesa recorrente, em bases comparáveis. O modelo desagregado explica 0.06223 p.p. A variação da calibração entre os dois anos explica 0.06625 p.p., dos quais 0.03490 vêm dos tributos, 0.02491 da Previdência e 0.00644 do BPC. A calibração representa uma hipótese da casa. A queda dos gastos extraordinários melhora o resultado observado e sai do cálculo estrutural dos dois anos.

- O modelo integrado foi reproduzido a partir do RTN original de novembro. As 1.944 linhas mensais e as 162 anuais coincidiram em todas as casas publicadas. As 891 observações de janeiro a novembro não receberam ajustes. Só dezembro foi alterado em 2026. Em 2027, os benefícios seguem o perfil mensal ordinário do modelo, excluídas as sentenças judiciais. O BPC não recebe décimo terceiro.
- O modelo atribui elasticidade unitária à base própria de cada tributo. A distribuição usa 14 tributos identificados e seus perfis de caixa. Os efeitos de medidas específicas saem dos pesos. Mantivemos transferências, rubricas mistas, receitas não tributárias, CIDE, RGPS arrecadado e demais compensações. A transição do PIS/Cofins para CBS e IS segue o perfil projetado. O arquivo weights.csv mostra as bases e os pesos.
- O ciclo econômico preserva as exposições anuais anteriores à calibração, de R$ 2.604,465360 bi e R$ 2.685,057523 bi. A segunda já descontava a reclassificação de R$ 34 bi na base congelada. Essa referência serve apenas ao ajuste cíclico. Para comparar as receitas e despesas da nota retiramos de ambas as rubricas R$ 31,5 bi na casa e R$ 34 bi no Tesouro, sem efeito no primário. A correção de petróleo usa a parcela selecionada de royalties da ANP, líquida do efeito da atividade. O imposto temporário de exportação é separado.
- Em 2026, R$ 54,275146 bi de dividendos menos a referência de R$ 47,272686 bi resultam em R$ 7,002460 bi excluídos do estrutural. Todos os dividendos saem da demanda, inclusive R$ 45,8 bi em 2027. Os R$ 11 bi líquidos da IFI entram uma vez no estrutural. Os R$ 22 bi brutos da Receita servem à limpeza da base de projeção corporativa de 2027, sem soma ao ajuste da IFI. Precatórios cancelados usam R$ 13,6 bi no estrutural e R$ 12,8 bi no caixa. A normalização de R$ 8,54 bi em 2027 só afeta o estrutural.
- A referência anual aprovada implica R$ 226,061039 bi do BNDES em 2026 e R$ 226,064690 bi em 2027. O acumulado observado até setembro foi preservado. O quarto trimestre distribui o restante pelo perfil original. O cenário condicional anterior estimava R$ 226,068341 bi para 2026. A diferença de R$ 0,007302 bi corresponde a cerca de 0,000025 p.p. no impulso. O coeficiente é 0,46.
- A série histórica de primário utiliza o BCB e a medida de demanda retoma o caixa do RTN. A ponte estatística é de −R$ 2,440638 bi em 2024 e +R$ 3,007199 bi em 2025. No Tesouro, os níveis publicados de 2027 implicam R$ 9 bi e o relatório informa R$ 8 bi. A diferença de −R$ 1 bi foi explicitada. A previsão da casa fecha sem rubrica de ajuste. O modelo de origem carrega −R$ 1 mil de arredondamento da despesa de dezembro. A diferença para as âncoras publicadas é inferior a R$ 321 em cada ano.
- No gráfico mensal, novembro usa o caixa do RTN em 12 meses e o PIB nominal acumulado do BCB. As classificações e os ajustes de novembro são condicionais. O PIB projetado segue o número de dias. O cálculo em 12 meses reaplica a fórmula com as médias de hiato e Brent da janela. Para tornar os fluxos mensais aditivos, a decomposição mensal dentro do ano aplica a taxa média anual à base de cada mês.

## Testes e reprodução

- As 25 verificações unitárias da revisão, as cinco da atualização integrada, os testes dos modelos de arrecadação e despesa e as 1.162 conferências dos produtos anteriores passaram. Os arquivos de execução estão em evidence. Os três testes de atualização futura também passaram, inclusive um fechamento anual e uma revisão sintética de R$ 1 bi no mês seguinte.
- A verificação independente cobriu identidades contábeis, soma de rubricas sem itens de memória, pesos, sinais, dupla contagem, comparações entre cenários, decomposições de 2025 a 2027 e reconciliação de dezembro com a janela de 12 meses.
- Foram conferidos 9545 valores nos arquivos Excel, 71563 fórmulas contadas no tracker, 295 pontos dos gráficos do painel e 406 observações no HTML. A pasta de gráficos contém quatro gráficos nativos e cinco tabelas. O teste de elevar o RGPS de 2027 em R$ 1 bi aumentou ambos os impulsos em 0,006881 p.p., sem efeito em 2026. A reversão restaurou os níveis originais.
- As 30 alterações indevidas foram bloqueadas. O relatório JSON lista cada erro injetado e o motivo da rejeição. Duas execuções independentes geraram os mesmos bytes em todos os 17 produtos verificados, inclusive as duas planilhas e o HTML. As somas de verificação constam do relatório JSON.
- A dívida bruta do governo geral segue as tabelas 26 e 28 do RPF, enquanto o superávit estabilizador do governo central usa a tabela 32. O máximo do cenário de referência é de 92,1% do PIB em 2031. Em 2036 são 88% no cenário de referência e 96% no inicial. A despesa discricionária do Executivo em 2030 é de 1,5% do PIB. A ilustração consolidada de 4,0% tem perímetro distinto. Os vencimentos mensais arredondados somam R$ 0,1 bi a menos que o total do PAF.
- A necessidade adicional de financiamento é de R$ 113,267 bi frente ao orçamento aprovado e de R$ 91,267 bi frente ao plano, usando como aproximação o primário do projeto original. A exposição nominal à Selic sobe R$ 411,4 bi nos pontos médios das faixas. O arquivo debt_notes.md detalha os universos, as tabelas e as fontes.

## Divulgações pendentes e limites da evidência

A auditoria original foi preservada. Dos 395 controles, 388 passaram, quatro dependiam de divulgações e três registraram divergências. A exigência de identificar individualmente todos os dividendos de dezembro continua sem atendimento para um fechamento realizado. O cenário de pesquisa usa a classificação por referência aprovada. Não se atribuiu a nenhuma empresa o resíduo dos lançamentos agrupados.

- O resultado abaixo da linha do BCB estava disponível até outubro. Os dois controles de novembro do BCB e do RTN dependiam da mesma divulgação. O RTN acima da linha está confirmado até novembro.
- Os desembolsos detalhados do BNDES e o agregado por porte coincidiram até setembro. A série auxiliar de crédito do BCB parava em junho. Outubro em diante utiliza estimativas. A quarta pendência é o fechamento anual dos dividendos, com execução preliminar até 23 de dezembro.
- A diferença de R$ 12,008 bi entre a razão divulgada pela SPE para 2024 e sua lista de eventos continua registrada como ressalva de uma referência externa. Nenhum resíduo foi adicionado ao modelo.
- A hipótese de subsídios a combustíveis prevê R$ 55,25 bi pagos em 2026 e R$ 10,65 bi em 2027. O relatório do Tesouro não identifica o pagamento de autorizações anteriores. A projeção de caixa da casa permanece condicionada à execução de dezembro.

O manifesto identifica as fontes, as tentativas de coleta anteriores, os arquivos de entrada, os respectivos hashes e as versões do GitHub. Consulte as séries numéricas em annual.csv, changes.csv, calibration_effects.csv e monthly_scenarios.csv. O código e os arquivos de entrada permitem reproduzir os resultados sem nova consulta a dados públicos.
