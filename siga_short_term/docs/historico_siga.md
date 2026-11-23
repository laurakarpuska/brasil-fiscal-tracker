# Histórico do Siga Brasil: cobertura e aquisição

**Atualização: 23/11/2026.** Foi adquirida a série mensal Siga/Siafi tratada por Gobetti e Orair (Ipea, TD1485): 96 meses de jan/2002 a dez/2009, 16 componentes e 1.536 valores conferidos. Os [dados e a procedência](../data/siga_ipea_2002_2009/source_manifest.json) sustentam o [primeiro piloto estimado](piloto_ipea.md). A extração direta atual do Siga e a extensão após 2009 permanecem pendentes. A investigação inicial abaixo documenta como chegamos a essa fonte e quais limites continuam abertos.

## Cobertura histórica documentada

- O [Texto para Discussão 1485 do Ipea — Classificação e análise das despesas públicas federais pela ótica macroeconômica (2002–2009)](https://portalantigo.ipea.gov.br/agencia/images/stories/PDFs/TDs/td_1485.pdf) informa que o Siga armazenava dados desde **2001**, mas não disponibilizava aos pesquisadores os pagamentos de restos a pagar daquele ano. O trabalho construiu uma base **mensal de janeiro de 2002 a dezembro de 2009**. Isso torna janeiro de 2002 um candidato conservador para investigar a série de caixa, composta por pagamento do exercício mais RAP pago. A informação descreve o acesso na época do estudo; não demonstra que a lacuna de 2001 persista atualmente.
- Outro [estudo do Ipea sobre execução orçamentária da saúde em 2002–2017](https://repositorio.ipea.gov.br/server/api/core/bitstreams/979c356d-a0b5-4a07-9ab3-70b9c25696a5/content) registra que os dados começam em 2001, mas exclui esse primeiro ano por qualidade insuficiente.
- O [tutorial oficial do Painel Especialista](https://www12.senado.leg.br/orcamento/documentos/precisa-de-ajuda/tutorial-painel-especialista/@@download/file/SIGA-BRASIL_Tutorial_PAINEL-ESPECIALISTA_out2023.pdf) documenta seleção temporal, medidas de execução e exportação para Excel. Sua existência não confirma continuidade mensal, ausência de revisões ou completude de todos os componentes.

**Ainda não confirmados na extração direta atual:** primeiro mês utilizável das receitas, completude de RAP em 2001, continuidade após 2009 e último mês fechado disponível. A janela publicada pelo Ipea de 2002–2009 foi adquirida e inspecionada; isso não confirma cobertura posterior.

O anexo do TD 1485 também documenta exclusões de operações intraorçamentárias e contribuição patronal virtual, além de ajustes pontuais em transferências de 2007–2008 e INSS de 2008–2010. Cobertura longa não garante comparabilidade: conferir quebras e revisões atuais, sem reproduzir automaticamente esses ajustes antigos.

## Acessos investigados e limites observados

O [portal oficial do Siga](https://www12.senado.leg.br/orcamento/sigabrasil) foi consultado documentalmente. O destino atual do acesso livre ao Siga Relatórios foi confirmado pelo link do portal: <https://www8.senado.leg.br/dwweb/autoLogon.html>. A primeira consulta pública não pressupõe credenciais de especialista. Não foi localizada uma API pública documentada para a extração pretendida.

Nesta sessão, requisições diretas do runtime a recursos do Senado retornaram **HTTP 503**. A tentativa de abrir o Painel Especialista no navegador apresentou **`net::ERR_HTTP2_PROTOCOL_ERROR`**, sem chegar à tabela de dados. São resultados destes acessos; não comprovam indisponibilidade geral do serviço.

As pastas oficiais de execução da LOA 2002, [Despesa Fiscal e Seguridade](https://www12.senado.leg.br/orcamento/documentos/loa/2002/execucao/despesa-fiscal-e-seguridade) e [Receita](https://www12.senado.leg.br/orcamento/documentos/loa/2002/execucao/receita), apresentaram a mensagem de que não havia itens. A IFI disponibiliza [Gráficos e Tabelas do RAF 96](https://www12.senado.leg.br/ifi/publicacoes-1/relatorio/2025/janeiro/graficos-e-tabelas-do-raf-96) em XLSX; o download direto também retornou 503. Não inspecionamos suas abas nem sua cobertura.

A busca complementar encontrou exportações preservadas por terceiros, mas apenas recortes setoriais, como MMA em 2010–2021 e saúde em 2018–2022. O [repositório do Tesouro de reprodução de relatórios fiscais](https://github.com/tesouro/relatorios-fiscais-lrf) contém dados do Siga de 2025 agregados sem mês. Esses materiais não fornecem a série mensal total necessária e não foram usados como se fossem nossa coleta atual.

## Exportação mínima para iniciar a regressão

Solicitar **arquivos brutos XLSX ou CSV, com cabeçalhos originais**, no maior intervalo efetivamente disponível. As dimensões abaixo são requisitos conceituais; os nomes da interface devem ser conferidos na exportação.

1. **Despesa:** ano e mês da execução, classificação de resultado primário, valor pago do exercício e RAP pago. Abranger todos os órgãos dos orçamentos fiscal e da seguridade social. Identificar os filtros de despesa primária e preservar categorias desconhecidas para conferência. Trazer 2001 separadamente, se disponível, para validar RAP. Usar o mês do pagamento, não o mês do empenho.
2. **Receita:** ano e mês, natureza da receita, fonte, arrecadação e classificação primária quando disponível; registrar os filtros empregados. Não presumir que toda arrecadação orçamentária é receita primária.

Em ambos, guardar período solicitado, filtros, unidade monetária, data/hora da extração, data de corte e indicação de valores mensais ou acumulados. Separar mês parcial de meses fechados e evitar totais duplicados.

**Apenas a despesa primária mensal já permite testar o primeiro regressor contra as séries do BCB.** A receita pode entrar depois. Antes da estimação, conferir cobertura institucional, sinal, unidades e frequência; não tratar o saldo orçamentário do Siga como equivalente automático ao primário ou nominal do BCB.

## Aquisição efetiva e referências posteriores

O PDF do TD1485 foi obtido no [EconStor](https://www.econstor.eu/bitstream/10419/90943/1/626613914.pdf). O Anexo 2 contém a série inteira em R$ milhões nominais. Foram extraídas as páginas físicas 39–40 e comparadas todas as células com dois leitores independentes; os componentes, o indicador, o script de extração e os hashes estão versionados. Esse conjunto é secundário, já ajustado pelos autores, e o indicador usado no piloto inclui transferências intergovernamentais.

Também foram preservados [seis pontos publicados pela IFI](../data/reference/ifi_siga_vintages_2022/provenance.json), expressamente atribuídos à coleta Siga, em abril, maio, junho, agosto, setembro e novembro de 2022. O corte original não foi localizado: os valores servem como referências e não foram concatenados à amostra Ipea. Não houve preenchimento de julho, outubro ou dezembro.
