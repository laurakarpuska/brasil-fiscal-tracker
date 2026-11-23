# Extração do Siga Brasil para o acompanhamento de curto prazo

**Prioridade revista em 23/11/2026:** a primeira coleta agora deve cobrir o maior histórico mensal agregado, sem restringir a 2023–2026 nem exigir o piloto por ações antes da regressão. Ver [histórico e exportação mínima](historico_siga.md) e o [contrato mensal agregado](../config/siga_monthly_contract.json). As consultas abaixo ficam como roteiro complementar por componentes.

**Investigação em 23/11/2026.** Este roteiro está pronto para a primeira coleta; nenhuma tabela de execução foi baixada diretamente do Siga nesta etapa. Os identificadores S01–S12 remetem a [sources/catalogo.json](../sources/catalogo.json).

## Acesso e limite observado

Entrar pelo [portal Siga](https://www12.senado.leg.br/orcamento/sigabrasil) e escolher o Painel Especialista ou, em Relatórios, o acesso livre. Segundo o Senado, público e especialista consultam a mesma base; o segundo permite salvar consultas para reabrir. Não há indicação de que credenciais sejam necessárias para consultar e exportar pelo acesso livre [S01].

O [link do Painel Especialista](https://www9.senado.leg.br/QvAJAXZfc/opendoc.htm?anonymous=true&document=Senado/SigaBrasilPainelEspecialista.qvw&host=QVS@www9a) foi seguido a partir da página oficial Fiscalize [S02–S03]. A documentação confirma exportação Excel no painel e CSV/Excel nos Relatórios [S04–S05]. Não foi confirmada uma API pública de extração. O endereço atual do [acesso livre BusinessObjects](https://www8.senado.leg.br/dwweb/autoLogon.html) foi confirmado pelo link do portal em 23/11/2026. A tentativa de abri-lo nesta sessão também encontrou erro HTTP/2 no navegador e HTTP 503 no runtime, sem obter a tabela.

**Limite desta sessão:** a tentativa HTTP no runtime recebeu 503; o navegador encontrou `net::ERR_HTTP2_PROTOCOL_ERROR` ao abrir o QlikView. São resultados deste ambiente e não demonstram indisponibilidade geral do serviço. A leitura documental funcionou. Também não foi confirmada a data de atualização da base ao vivo.

Os manuais são anteriores à atualização BusinessObjects de 27/07/2026 e à migração UNV–UNX de novembro de 2024 [S06–S07]. Os campos abaixo são **nomes conceituais**: o cabeçalho e a fórmula nativos precisam ser registrados na primeira exportação. O tutorial documenta ano/mês de execução e ano do empenho como dimensões diferentes [S04].

## Consulta 1: piloto estreito em 2026

1. Limpar seleções; entrar no universo de despesas Fiscal/Seguridade. Fixar ano de execução **2026** e valores nominais em reais. Guardar a data de atualização exibida para esse universo.
2. Selecionar as ações **00QU, 00Y4, 00Y3, 00YN e 00YO**, preservando seus códigos e descrições. São as ações de subvenções identificadas na tabela 5 do RAF/IFI de novembro [S09].
3. Construir tabela por **ano e mês de execução**, ação, órgão/UO, identificador primário, GND, fonte, esfera e identificador de uso. Não substituir mês de pagamento por mês/ano do empenho original.
4. Exportar separadamente pagamento do orçamento corrente e pagamento de restos a pagar. Solicitar também a soma do painel para conferência, sem somá-la novamente às parcelas. Separar empenho e liquidação, quando disponíveis na mesma granularidade.
5. Verificar a semântica temporal: comparar um mês isolado, janeiro até esse mês e o total do ano. Somente denominar o arquivo mensal quando os valores forem fluxos daquele mês; posições acumuladas precisam de tratamento separado.
6. Conferir o piloto com a referência da IFI: **R$ 20,50 bilhões pagos até 17/11/2026**, autorizado líquido de **R$ 31,96 bilhões**. A referência é transcrição oficial de extração feita pela IFI, não coleta própria. Uma exportação posterior pode incorporar novos pagamentos e revisões; não forçar igualdade sem alinhar corte e perímetro [S09].

Como verificação adicional, a IFI usa arquivos diários da CGU, UG 323031, elemento 45, apenas ordens bancárias e desconto de cancelamentos por rejeição bancária [S09–S10]. Favorecidos e empenhos podem apresentar diferenças; a documentação informa agregação de folha/INSS [S08].

## Consulta 2: painel mensal de 2023–2026

Após validar o piloto, remover o filtro de ações e coletar **2023, 2024, 2025 e 2026**, um ano por arquivo; separar o mês aberto. Conservar inicialmente todos os identificadores primários para inspecionar sua classificação vigente. Não definir despesa primária apenas por GND e não presumir códigos invariantes entre anos.

| Componente a identificar | Campos conceituais necessários | Uso inicial |
|---|---|---|
| Previdência e BPC | UO, ação, natureza, mês de execução | Calendário e massa de benefícios |
| Pessoal | GND, órgão/UO, natureza, mês | Folha e décimo terceiro |
| Transferências de renda | Ação, UO, natureza | Calendário de pagamento |
| Discricionárias e emendas | Identificador primário, ação, GND | Ritmo de execução e RAP |
| Precatórios e outras sentenças | Ação, natureza, órgão/UO | Pagamentos concentrados |
| Subsídios e subvenções | Ação, natureza, UG quando disponível | Eventos de caixa |
| Receita | Natureza, classificação primária, deduções, mês | Ponte para receita líquida |
| Transferências constitucionais | Natureza/ação e destinatário institucional | Evitar dupla contagem |

Essa matriz orienta a investigação; **não é um de–para Siga–RTN validado**. Não preencher códigos de rubricas por aproximação textual. Na receita, separar receitas financeiras, intraorçamentárias, restituições e deduções. Os totais da LOA incluem fluxos fora do primário [S11]. O catálogo “Orçamento do Senado” cobre a própria instituição, não toda a União [S12].

## Consulta 3: posição e versões da base

Extrair autorizado, empenhado/liquidado acumulados e saldo de RAP como **fotografia na data de corte**. Guardar fluxos e posições em arquivos distintos; autorizado menos pago não equivale a obrigação vencida. Não somar fotografias mensais nem versões diferentes da mesma observação.

Registrar em cada coleta: horário da extração com fuso, atualização do universo, corte coberto, filtros, granularidade, unidade, condição parcial/fechada, nome da consulta, cabeçalhos originais e hash do arquivo. Preservar o arquivo bruto. Downloads históricos atuais não recriam a informação disponível em datas passadas; as versões devem começar a ser arquivadas agora.

## Normalização e controle

O [contrato v0](../config/export_contract.json) recebe **CSV previamente normalizado de despesas**, com quatro medidas: pago do exercício, RAP pago, empenhado e liquidado. `periodicidade` distingue mensal de acumulado no ano. O [validador](../scripts/validate_siga_export.py) não lê automaticamente o layout nativo do Siga, não classifica primário e não produz projeção. Receita e autorizado/saldo de RAP precisam de contratos próprios antes de ingestão.

Preservar o identificador de resultado primário como `rp_codigo`; usar `rap` para restos a pagar. Evitar totais/subtotais duplicados, somas de RAP total com suas parcelas e zeros imputados a campos ausentes. A soma pago corrente + RAP é um indicador de caixa orçamentário; a ponte para o RTN ainda exige conciliação por componente.
