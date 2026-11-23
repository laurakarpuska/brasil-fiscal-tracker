# Projeção fiscal de curto prazo com o Siga Brasil

**Prioridade revista em 23/11/2026:** começar pelo maior histórico mensal disponível e por regressões simples Siga × primário/nominal BCB, conforme [regressao_simples.md](regressao_simples.md). Este documento preserva o desenho por componentes/RTN para uma etapa posterior; não limita o histórico a 2023–2026.

**Estado atual:** a [regressão com Siga direto](piloto_siga_direto.md), a [ponte agregada RTN](ponte_rtn.md) e a [projeção de nominal e dívida líquida](nominal_divida_liquida.md) já foram estimadas. O desenho abaixo é a extensão futura por componentes; suas condições de validação não se referem à existência dos pilotos já executados. A nota nominal/dívida define separadamente os fluxos em 12 meses e o estoque de dívida/PIB, com resultados federais e consolidados.

## 1. Alvo e identidade do modelo

O alvo é o **resultado primário mensal do Governo Central, acima da linha, no conceito do Resultado do Tesouro Nacional (RTN)**. A projeção será construída em reais nominais, com apresentação em R$ bilhões e superávit positivo. Os horizontes são o mês corrente `m`, os dois meses seguintes e o fechamento do ano. Para esta especificação por componentes, a conciliação ainda está em construção; não existe uma projeção operacional validada por rubrica.

O modelo parte da identidade:

\[
PB_t=R_t^{\mathrm{primária\ bruta}}-T_t^{\mathrm{repartição}}-G_t^{\mathrm{primária}}.
\]

“Receita bruta” significa receita primária antes das transferências por repartição, com as deduções de arrecadação compatíveis com o RTN. Não significa usar indiscriminadamente a arrecadação bruta divulgada pela Receita Federal. As transferências aparecem uma única vez, separadas da despesa primária. A primeira entrega deve mostrar quanto cada bloco contribui para a previsão e para sua revisão.

O alvo não é o primário do setor público consolidado nem o resultado nominal. A passagem ao resultado abaixo da linha, à verificação da meta legal ou à dinâmica da dívida exige etapas próprias. A classificação das despesas sujeitas ao limite da LC 200 também responde a outra pergunta.

## 2. Frequência, horizontes e informação disponível

Projetar fluxos mensais permite incorporar o calendário de arrecadação e pagamentos. A partir desses fluxos, calculam-se o acumulado no ano e a soma móvel de 12 meses. O fechamento anual combina meses realizados com meses projetados, sem reestimar o realizado para acomodar uma meta anual.

Percentuais do PIB só serão apresentados quando houver denominador nominal compatível com o período: PIB anual para o resultado anual e PIB nominal acumulado em 12 meses para o resultado de 12 meses. Cada denominador deve indicar fonte, versão e eventual projeção. A preferência por somas móveis de 12 meses em outro exercício, como uma regressão de juros, não impede este nowcast mensal.

Cada previsão terá uma data de corte `v`. Serão distinguidos: data da extração, atualização informada pela fonte, última data dos registros e competência coberta. Um arquivo baixado hoje pode conter dados apenas até um mês anterior. A comparação entre fontes deve respeitar essa diferença.

## 3. Componentes e perímetro

A receita começa com três blocos: administrada pela RFB, arrecadação líquida do RGPS e não administrada. Dentro desta última, eventos como dividendos e concessões devem ser identificados separadamente. Repartição de receitas terá bloco próprio.

A despesa começa com pessoal, benefícios previdenciários, BPC, abono e seguro-desemprego, demais obrigatórias e despesas do Executivo sujeitas à programação financeira. Bolsa Família, emendas e outras aberturas relevantes poderão ser acompanhadas dentro desses blocos. Os componentes usados na soma precisam ser mutuamente exclusivos.

Precatórios serão também uma marcação transversal de calendário, preservando sua rubrica contábil. No RTN, pagamentos judiciais de previdência, pessoal e BPC integram suas respectivas despesas; a linha de sentenças e precatórios de custeio e capital não contém todos esses pagamentos. Somar uma série transversal de precatórios ao total já classificado geraria dupla contagem. [1]

O mapeamento do Siga delimitará os Orçamentos Fiscal e da Seguridade Social (OFSS), com regras versionadas por exercício. O indicador de resultado primário (RP) ajuda a classificação, mas não basta sozinho. O MTO 2026 distingue RP financeiro, obrigatórias, discricionárias, PAC, emendas e programações do Orçamento de Investimento. RAP de exercícios anteriores precisam preservar a classificação pertinente à sua origem; códigos históricos não devem desaparecer porque não constam da LOA corrente. [2]

As regras guardarão os atributos necessários para reproduzir a classificação: exercício, órgão/UO, ação, programa, GND, RP, fonte e demais campos efetivamente disponíveis. Nomes de cabeçalhos e combinações de códigos só serão implementados após inspeção dos arquivos. Exclusões da meta ou do limite de gastos serão flags separados, sem retirar essas despesas do primário cheio.

## 4. Ponte entre Siga e RTN

O indicador básico de pagamento do Siga reúne **pago do exercício mais RAP processados pagos e RAP não processados pagos**, sempre no mês do pagamento. Se a medida exportada já inclui RAP, os componentes não serão somados novamente. Empenho e liquidação não substituem pagamento.

A conciliação terá duas etapas. Primeiro, o Siga será comparado à base **Despesas e Transferências Totais da União**, do Tesouro, no critério valor pago. Essa base oferece histórico desde 2008 e classificação RTN junto dos atributos contábeis. Depois, os totais serão comparados ao RTN no critério pagamento efetivo. [3]

O RTN registra o saque da Conta Única, enquanto o valor pago acompanha a emissão da ordem bancária. Uma defasagem D+1 pode deslocar valores entre meses. Há também componentes extra-SIAFI, incluindo informações de fundos constitucionais, FIES e fabricação de moeda. O tratamento de pessoal exclui a contribuição patronal ao RPPS. [1]

Para cada componente, a ponte será escrita como:

\[
G^{RTN}_{k,t}=P^{Siga}_{k,t}+J^{\mathrm{calendário}}_{k,t}+J^{\mathrm{cobertura}}_{k,t}+J^{\mathrm{outros}}_{k,t}+u_{k,t}.
\]

Os ajustes identificados terão fonte e regra explícitas. `u` é a diferença ainda não explicada. Antes de acrescentar qualquer ajuste, será verificado se ele já está incorporado na base intermediária do Tesouro. A diferença Siga–RTN não será confundida com os ajustes metodológicos publicados para conciliar RTN e BCB. [1]

## 5. Benchmark sazonal por componente

O benchmark inicial será o mesmo mês do ano anterior. A primeira extensão, para componentes positivos e recorrentes, ajustará esse valor pelo crescimento interanual recentemente observado:

\[
\widehat Y^{B}_{k,t\mid v}=Y^{(v)}_{k,t-12}\,g_{k,v},
\qquad
g_{k,v}=\operatorname{mediana}_{s\in\mathcal J_{k,v}}
\left(\frac{Y^{(v)}_{k,s}}{Y^{(v)}_{k,s-12}}\right).
\]

O conjunto `J` conterá inicialmente as três competências mais recentes com ambos os valores divulgados até `v`. O tamanho dessa janela é uma escolha inicial a ser confrontada com alternativas. Nenhum crescimento de mês ainda não divulgado poderá entrar na previsão. A notação de versão indica a informação disponível na data de corte.

Componentes com zeros, valores negativos ou mudanças de definição exigirão versão aditiva ou regra específica. Eventos extraordinários e antecipações identificadas serão retirados da base recorrente e recolocados no calendário projetado, com registro do ajuste. Receitas não recorrentes não serão tratadas como crescimento permanente.

## 6. Incorporação da informação intramensal

O ganho potencial do Siga será medido pela informação sobre pagamentos já observados:

\[
\widehat G^{RTN}_{k,t\mid v}=P^{\mathrm{observado}}_{k,t\mid v}
+\widehat P^{\mathrm{restante}}_{k,t\mid v}
+\widehat J^{\mathrm{ponte}}_{k,t\mid v}.
\]

O restante do mês será estimado por componente, considerando calendário de folha, benefícios, feriados, arrecadação e eventos conhecidos. **Não será usada uma extrapolação automática por dias transcorridos divididos por 30.** Um pagamento concentrado no início ou no fim do mês torna essa regra inadequada.

A análise intramensal só começa quando houver snapshots arquivados ou data de documento cuja relação com o pagamento tenha sido validada. Uma série histórica por data de transação, extraída hoje e sujeita a revisões, não equivale ao que estava disponível em cada data passada. A disponibilidade de histórico diário e de versões históricas ainda precisa ser confirmada.

## 7. Validação e incerteza

O desempenho será avaliado com origem móvel: em cada corte, estimar apenas com divulgações disponíveis naquele momento e comparar a previsão ao resultado posteriormente publicado. O modelo com Siga terá de melhorar os benchmarks, por componente e no agregado. Serão acompanhados erro absoluto médio, raiz do erro quadrático médio e viés, separando horizontes e posições dentro do mês.

Se só houver históricos revisados, o teste será identificado como **pseudo-tempo-real**. O arquivo de previsões prospectivas permitirá posteriormente medir desempenho com vintages efetivos. Alterações de especificação serão registradas, preservando uma amostra final para avaliação fora da calibração.

Intervalos de previsão serão construídos com erros fora da amostra de horizontes comparáveis. A incerteza do total precisa preservar a dependência entre receitas, transferências e despesas; não será obtida supondo independência automaticamente. Cobertura incompleta ou componente não mapeado será sinalizado como ausente, nunca convertido silenciosamente em zero.

## 8. Diagnóstico de gestão de caixa

Empenhos, liquidações, pagamentos e RAP podem ajudar a identificar mudanças de ritmo. A diferença entre liquidado e pago só será calculada com **mesmo perímetro, mesma competência de referência e mesmo exercício**, com RAP separados. Essa diferença não representa, por si só, todo o passivo vencido ou exigível do governo.

Menor pagamento acompanhado de execução anterior elevada pode justificar investigação de adiamento. Não demonstra causalmente contenção deliberada, falta de caixa ou economia permanente. Calendário, revisão contábil, mudança de composição e processamento bancário são explicações alternativas a verificar. O diagnóstico deverá distinguir redução da despesa, mudança de data de pagamento e transferência de execução entre exercícios.

## 9. Etapa atual e critério para a primeira projeção

O trabalho atual é a investigação das fontes. Antes do primeiro número, será necessário obter uma extração corrente do Siga, verificar seus campos e cobertura, carregar a série RTN e reconciliar componentes históricos. Pelo menos 24 meses serão examinados; uma janela maior, preferencialmente de 36 a 60 meses comparáveis, ajudará a avaliar sazonalidade e mudanças de calendário.

A primeira projeção deverá apresentar data de corte, realizado disponível, previsão por componente, ponte de conciliação, eventos incorporados e limitações observadas. As decisões anuais já existentes no projeto serão referências de comparação, sem impor artificialmente ao nowcast um fechamento predeterminado.

## Fontes oficiais

1. [Tesouro Nacional — Manual do Boletim RTN, 2026](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/28153_894487/Manual%20Externo%20RTN%20VF.pdf).
2. [SOF — Manual Técnico de Orçamento 2026](https://www.gov.br/planejamento/pt-br/assuntos/orcamento/repositorio-de-arquivos-legislacao-eleitoral/mto2026.pdf/@@display-file/file), classificação por indicador de resultado primário.
3. [Tesouro Transparente — Despesas e Transferências Totais da União, critério valor pago](https://www.tesourotransparente.gov.br/ckan/dataset/despesas-e-transferencias-totais).
4. [Tesouro Transparente — Série histórica do RTN](https://www.tesourotransparente.gov.br/ckan/dataset/resultado-do-tesouro-nacional) e [documentação da API de séries temporais](https://apiapex.tesouro.gov.br/aria/v1/series-temporais/docs).
5. [Senado Federal — Siga Brasil](https://www12.senado.leg.br/orcamento/sigabrasil). Atribuição dos dados: SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen).
6. [Tesouro Nacional — Nota Técnica LC 200 nº 1637, de 28/10/2026](https://www.tesourotransparente.gov.br/ckan/dataset/8675a0a4-31c5-4593-a24d-fb8e17376eca/resource/50c898ad-75fb-4f53-a12e-c2775d36dfbd/download/sei65406423notatecnica1637.pdf). Referência auxiliar de filtros do limite de gastos; não substitui o perímetro do primário cheio.

Consulta às fontes: 23/11/2026. O desenho de modelagem e validação acima é uma proposta deste projeto, ainda não estimada.
