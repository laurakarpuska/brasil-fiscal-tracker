# Histórico do Siga Brasil: cobertura e aquisição

**Atualização: 23/11/2026.** A extração direta funcionou pelo [acesso livre aos Relatórios](https://www8.senado.leg.br/dwweb/autoLogon.html). Foram capturadas todas as **3.234 linhas** da consulta plurianual de despesa: **311 meses civis, jan/2001–nov/2026**, além de períodos especiais. A classificação primária é utilizável desde **2010**. Os dados de 2001–2009 foram preservados sem atribuir uma classificação ausente.

Ver [consulta plurianual](../data/siga_direct/multiyear_2026-11-23/README.md), [verificação de 2010](../data/siga_direct/2010/README.md), [receita de 2026](../data/siga_direct/revenue_2026/README.md) e [reprodução da consulta](extracao.md).

## Histórico efetivamente adquirido

| Camada | Cobertura | Uso |
| --- | --- | --- |
| Despesa bruta plurianual | jan/2001–nov/2026, 311 meses | Preserva Pago, RAP, EOF e esfera |
| Despesa com classificação primária | jan/2010–nov/2026, 203 meses | Indicador amplo; novembro parcial |
| Meses passados classificáveis | jan/2010–out/2026, 202 meses | Candidatos exploratórios, sem fechamento formal observado |
| Amostra comum da regressão | jan/2011–set/2026, 189 meses | Soma de 12 meses, defasagens e alvo BCB disponível |
| Receita direta | jan/2026–nov/2026, 11 meses | Início da ponte contábil; não fornece regressão longa |
| Siga/Siafi tratado pelo Ipea | jan/2002–dez/2009, 96 meses | Piloto independente, sem concatenação |
| RTN oficial | jan/1997–set/2026, 357 meses | Ponte adicional; fonte distinta do Siga |

O universo `LOA - Despesa Execução.unx`, revisão 11, foi consultado sem filtro de ano, com mês, esfera, Resultado EOF, Pago e RP Pago. A identidade do universo informa **SIAFI**, atualização em **19/11/2026** e frequência **DIÁRIO**. O objetivo diz literalmente “Despesas executados desde 2002”, embora os registros comecem em 2001. A discrepância foi preservada.

Todos os índices 1–3.234 foram conferidos. O original é uma captura integral das strings visíveis da grade; não é export nativo CSV/XLSX. Os eventos de download não entregaram arquivo nesta sessão. O parser Decimal conserva negativos, valida chaves e separa 236 registros especiais `00`/`13`, todos com medidas zero nessa captura.

## Classificação e comparabilidade

O indicador soma `Pago + RP Pago` nas esferas fiscal e seguridade, códigos EOF primários observados 1, 2, 3, 6, 7, 8 e 9. Código 0 fica financeiro; não informado/não aplicável fica separado. **RP Pago é restos a pagar**, enquanto Resultado EOF é classificação de resultado.

Em 2001–2009, existem valores, mas a classificação é não informada. As colunas primárias normalizadas ficam vazias. Desde 2010 a fração não classificada é muito pequena e continua medida por valores absolutos, para não esconder compensações entre sinais.

A consulta anual independente de 2010 gerou 116 linhas. Caixa total e financeiro coincidem exatamente com o universo genérico em cada mês. O primário EOF é R$ 110.138,96 inferidos menor, com igual aumento de não informado em três meses. Logo, `RP SIAFI` anual e `Resultado EOF` plurianual não foram declarados campos perfeitamente equivalentes. A [FAQ do SIOP](https://www1.siop.planejamento.gov.br/siopdoc/doku.php/faq:alteracoes-orcamentarias) distingue RP da lei original e RP atual/Resultado EOF.

A unidade permanece **BRL_inferred**: escala e comparações são consistentes com reais correntes, mas o metadado explícito dos objetos desta consulta ainda não foi observado. Atualização da base não equivale a certificação de fechamento mensal.

## Receita

O catálogo mostrou universos anuais de **Receita Execução** de 2004 a 2026. Não foi encontrado genérico equivalente ao da despesa; `Receita Elaboração` é orçamento, não execução. A existência desses universos não confirma todos os meses ou sua qualidade.

A consulta de 2026 retornou 49 linhas, 11 meses e atualização de 19/11/2026. A identidade é **bruta + dedução assinada = líquida**; há deduções positivas. A líquida primária Siga aproxima-se da receita total RTN, anterior à repartição. Ela não pode ser tratada automaticamente como receita líquida fiscal para calcular saldo.

## Fontes históricas separadas

O [TD1485 de Gobetti e Orair](https://portalantigo.ipea.gov.br/agencia/images/stories/PDFs/TDs/td_1485.pdf) registra Siga desde 2001, mas sem RAP pago daquele ano no acesso dos autores. Seu Anexo 2, adquirido integralmente, tem 96 meses de 2002–2009. Essa observação histórica não prova que a restrição persista; os números atuais de 2001 também não certificam completude.

Os autores trataram operações intraorçamentárias e ajustaram transferências/INSS, incluindo realocação de jan/2010 para dez/2009. O [piloto Ipea](piloto_ipea.md) tem esquema próprio. Seis pontos IFI/Siga de 2022 também ficam separados, com corte original desconhecido.

Planilhas IFI RAF96, RAF97, série estrutural e filtros de 2018 foram obtidas e inspecionadas. A série estrutural contém agregados de 12 meses, não fluxos mensais intercambiáveis. Os filtros corroboram Pago + RP Pago, mas não fornecem nova série mensal total. Ver [inspeção e hashes](../data/reference/ifi_candidates_2026-11-23/README.md).

## Tentativas anteriores

HTTP 503 e erro HTTP/2 foram observados nas primeiras rotas. São tentativas anteriores, não diagnóstico corrente de indisponibilidade. O BusinessObjects público funcionou posteriormente com consultas novas em UNX; um relatório antigo em UNV falhou por universo não encontrado.

O [registro de acesso](../sources/access_status_2026-11-23.json) preserva os erros e os sucessos posteriores. A [agenda](../AGENDA.md) prioriza receita histórica, conciliação do saldo, unidade/fechamento e versões futuras.
