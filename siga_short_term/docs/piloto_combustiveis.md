# Piloto: subvenções a combustíveis

## Pergunta

Quanto os pagamentos já registrados ajudam a antecipar a despesa mensal, e quanto do saldo ainda pode chegar ao caixa nos meses seguintes?

O piloto usa as ações `00QU`, `00Y4`, `00Y3`, `00YN` e `00YO`. A referência é o [RAF 118 da IFI](https://www12.senado.leg.br/ifi/pdf/raf118_nov2026.pdf/), publicado em 19/11/2026, tabela 5, página 28. **A IFI informa extração do Siga em 17/11/2026. Nós transcrevemos os valores publicados; ainda não os reproduzimos em extração própria.**

| Medida publicada | R$ bilhões |
| --- | ---: |
| Autorizado líquido de cancelamentos | 31,96 |
| Pago até 17/11/2026 | 20,50 |
| Autorizado ainda não pago | 11,46 |

A tabela original por MP de crédito e ação está preservada em [JSON](../data/reference/ifi_raf118_combustiveis_2026-11-17.json). A soma das linhas e a identidade autorizado = pago + disponível são verificadas por [script](../scripts/check_reference.py).

## Conferência externa

O relatório informa pagamentos de R$ 15,5 bilhões em janeiro–setembro, frente a R$ 15,4 bilhões no RTN; outubro teve R$ 3,1 bilhões e novembro, até dia 17, R$ 1,9 bilhão (pp. 30–31). São referências arredondadas de fontes distintas. A diferença inicial é um objeto de conciliação, não um fator de correção já estimado.

O cruzamento descrito pela IFI usa arquivos de despesas da CGU, UG 323031, elemento 45 e ordens bancárias líquidas de cancelamentos por rejeição bancária. Isso orienta uma futura verificação por documento.

## Uso analítico proposto

Primeiro, reproduzir o acumulado por ação no mesmo corte, se o sistema permitir reconstruí-lo, ou documentar os pagamentos posteriores até o novo corte. Em seguida, obter fluxos mensais e associar pagamentos aos períodos de referência. A posição de 17/11 não deve ser comparada diretamente com um acumulado atualizado sem uma ponte temporal.

O saldo de R$ 11,46 bilhões é **autorização ainda não paga**. Ele não informa, por si só, quanto já venceu, quanto foi liquidado ou quanto será pago até dezembro. Para estimar obrigação devida, é necessário combinar registros de apuração e habilitação, regras aplicáveis e, quando preciso, volumes elegíveis. A parcela eventualmente devida sem dotação sequer está abrangida por esse saldo.

A previsão do mês será pagamento observado mais uma estimativa documentada do restante, considerando eventos de autorização e calendário. Uma operação grande em um dia pode concentrar o mês; multiplicar o pagamento parcial pelo inverso da fração de dias transcorridos não é um benchmark adequado.

## O que esta referência valida

Ela valida a transcrição e a aritmética do ponto de partida. A reprodução por extração própria, a classificação fiscal, os arquivos CGU e a conciliação RTN seguem pendentes. A referência não valida um modelo de previsão ou uma hipótese causal de postergação deliberada.
