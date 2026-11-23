# Agenda: histórico longo e regressão simples

Atualizada em 23/11/2026 por orientação da usuária. A primeira entrega empírica passa a ser a relação entre Siga e resultados primário/nominal do BCB. A antiga janela 2023–2026 e o piloto por ações não limitam a amostra.

## Concluído

- 14 séries oficiais BCB baixadas, incluindo primário, nominal, juros e PIB; maior histórico disponível nos códigos selecionados preservado.
- Governo Central mensal: fev/1991–set/2026, 428 observações. Consolidado no perímetro atual: dez/2001–set/2026, 298 observações.
- JSON originais, painel CSV, hashes, sinais, faltantes e verificações contábeis registrados.
- Regressões simples implementadas para dois alvos e para saldo ou despesa Siga; ausência de dados não gera coeficientes.
- Cobertura histórica do Siga investigada: 2001 documentado, início em jan/2002 candidato para caixa incluindo RAP. Extração atual não validada.

## O que falta para a primeira estimação

| Ordem | Entrega | Critério de conclusão |
| --- | --- | --- |
| 1 | Export bruto mensal Siga, maior período disponível | Ano/mês da execução, classificação primária, pago e RAP pago; todos os órgãos fiscal/seguridade, filtros e unidade documentados; 2001 conferido separadamente |
| 2 | Série agregada de despesa primária | Fluxos mensais, RAP incluído uma única vez, sem receitas/despesas financeiras ou duplicidades; faltantes mantidos como faltantes |
| 3 | Primeira regressão com despesa | Dois alvos GC, período comum efetivamente observado, coeficientes e avaliação cronológica produzidos pelo script |
| 4 | Receita primária e transferências de repartição | Maior histórico mensal; deduções e cobertura reconciliadas; transferências não deduzidas duas vezes |
| 5 | Regressão com saldo primário Siga | Receita líquida menos despesa, mesma unidade e sinal, comparação com primeira especificação |
| 6 | Capacidade de antecipação | Registrar cortes e datas de divulgação para distinguir dado contemporâneo revisado de indicador disponível em tempo real |

A execução pode começar pela despesa. Não é necessário aguardar a abertura completa por componentes, uma planilha RTN ou a solução da receita para estimar esse primeiro modelo.

## Conferências que determinam a amostra

Usar a interseção efetivamente observada entre Siga e BCB. Não encadear universos incompatíveis só para aumentar o número de anos; não tratar os primeiros onze meses de uma janela móvel como dados completos; não transformar ausência em zero. Conferir quebras históricas e critérios de pagamento, sobretudo quando diferem da data de registro orçamentário.

No consolidado, a cobertura atual foi recalculada pelo BCB desde dezembro/2001 para excluir Petrobras/Eletrobras. O Siga da União não cobre estados e municípios: o Governo Central é o alvo principal, e o consolidado seria um exercício separado com interpretação própria.

## Depois da regressão inicial

Investigar calendário de pagamentos, eventos extraordinários e rubricas; testar atualização com execução parcial; ampliar a conciliação com RTN. O [desenho por componentes](docs/metodologia.md) e o [piloto](docs/piloto_combustiveis.md) seguem como pesquisa complementar.

**Estado atual:** BCB adquirido; Siga agregado pendente; regressão empírica não estimada. Ver [manifesto](data/bcb/manifest.json) e [situação da estimação](data/regression/status.json).
