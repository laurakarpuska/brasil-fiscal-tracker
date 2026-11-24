# Rotas alternativas de aquisição — 24/11/2026

Diagnóstico: o runtime local retornou falha DNS inclusive para api.github.com e www.gov.br, além dos hosts Tesouro, Senado e CGU. A pesquisa web conseguiu acessar os catálogos oficiais, mas não os binários; não confundir descoberta de endereço com download. A tentativa via ambiente alternativo GitHub Actions é separada da modelagem.

## Fontes
- STN: [classificação de despesa 2026](https://www.tesourotransparente.gov.br/ckan/dataset/despesas-e-transferencias-totais/resource/a3e4e64b-3378-4d9c-9ee2-f70e69614e53); arquivo setembro/2026, atualização 29/10, tamanho catalogado 24,5 MiB, histórico 2008+.
- CGU: [execução mensal consolidada](https://portaldatransparencia.gov.br/download-de-dados/despesas-execucao), atualização diária segundo [catálogo](https://portaldatransparencia.gov.br/download-de-dados/). Caminhos diretos de outubro e novembro identificados em [arquivo de terceiro](https://www.transparenciapolitica.com.br/documentos?fonte=cgu_dados_abertos); devem ser conferidos na fonte oficial. 
- CGU: [receitas](https://portaldatransparencia.gov.br/download-de-dados/receitas), atualização diária. Endpoint anual candidato no config, não confirmado; se retornar HTML/erro, baixar pela página e importar localmente.
- CGU: [documentos diários](https://portaldatransparencia.gov.br/download-de-dados/despesas); arquivos de pagamento e empenhos impactados podem fornecer perfil intramensal, mas não incluídos neste probe. Antes, confirmar escopo e eliminar duplicação, e restringir tratamento a agregados orçamentários.
- SIOP: [dados abertos](https://orcamento.dados.gov.br/siopdoc/doku.php/acesso_publico:dados_abertos); classificação e execução anual como controle, não assumir que fornece fluxos mensais/RAP.
- SIGA: [acesso público](https://www8.senado.leg.br/dwweb/autoLogon.html). [Portal oficial](https://www12.senado.leg.br/orcamento/sigabrasil) informa que acesso especialista usa a mesma base e permite salvar consultas. Não automatizar autenticação ou tentar contornar controles de acesso.

## Executar de qualquer ambiente com acesso
`python3 siga_short_term/scripts/acquire_fiscal_sources.py --config siga_short_term/config/acquisition_probe_2026-11-24.json --out /tmp/fiscal-new-vintage`

Selecionar com --only ID (repetível). Alternativa para arquivos baixados no navegador:
`python3 siga_short_term/scripts/acquire_fiscal_sources.py --config siga_short_term/config/acquisition_probe_2026-11-24.json --only stn_paid_2026_09 --local stn_paid_2026_09=/path/to/limite-gastos-lc200set26.xlsx --out /tmp/fiscal-local-vintage`

A ferramenta não precisa de pacotes externos, não usa chaves ou tokens para as fontes e não altera forecast. Verifica HTTPS/redirecionamentos para hosts oficiais, limites de tamanho, formato ZIP/XLSX, SHA256, origem, horário e esquema (nomes das folhas/cabeçalhos). Se o servidor negar acesso, registra erro sem tentar burlar. Um download bem-sucedido é apenas aquisição, não certificação de classificação ou cobertura. Não inferir que a data de atualização coincide com a competência completa. Preservar o original e manifest; para novembro registrar o corte real, não a data nominal do arquivo.

O workflow GitHub Actions foi projetado para executar a mesma rotina fora do ambiente local, com permissão somente leitura e artefatos por 30 dias. Não há commit automático de dados nem agendamento permanente. A execução pode ser iniciada manualmente na aba Actions; a publicação da configuração não prova que a execução terminou nem que as fontes responderam. Após download, copiar originais e manifesto para armazenamento durável e conciliar com SIGA antes de integrar ao modelo.

## Resultado confirmado do primeiro probe
Execução [45403745950](https://github.com/laurakarpuska/brasil-fiscal-tracker/actions/runs/45403745950): quatro HTTP 200, hashes conferidos novamente localmente; STN classificação falhou com Errno 104. Artefato 14925185259 com validade até 24/12/2026. CGU despesas outubro 69.828 linhas, novembro 62.471; receita 150.847 registros, DATA LANÇAMENTO até 19/11; 3.720 valores realizados negativos. CGU receita anual resolveu para https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/2026_Receitas.zip. Dicionários oficiais: https://portaldatransparencia.gov.br/dicionario-de-dados/execucao-despesa e https://portaldatransparencia.gov.br/dicionario-de-dados/execucao-receita. As despesas não trazem EOF nem origem de RAP/fonte; não usar GND como substituto do primário. RTN 1.2: 357 meses de 14 rubricas, subtotais fecham. A tarefa de arquivamento permanente dos quatro originais foi separada em workflow específico com verificação dos hashes e sem sobrescrita.
