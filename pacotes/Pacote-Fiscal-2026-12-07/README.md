# Pacote fiscal de 7 de dezembro de 2026 — V0 pré-anúncio

**Status:** snapshot preliminar de imprensa, **não** texto oficial, sem validação de impactos individuais.  
**Data de referência:** 07/12/2026, antes da apresentação oficial marcada para 15h (Brasília).  
**Unidades:** R$ bilhões nominais, quando informados.  
**Princípio:** preservar este snapshot sem retroativamente reescrever a informação disponível antes do anúncio. Versões posteriores em arquivos separados.

## Visão agregada da imprensa

- Bloomberg (03/12): **até R$ 50 bi** em cortes de despesas e **R$ 20 bi** em medidas de receita, total potencial **R$ 70 bi**, sem conciliação item a item.
- Outras reportagens de 07/12 mencionavam **R$ 70–80 bi**; não somar o limite superior com o detalhamento de Bloomberg.
- A referência aos **R$ 35 bi** de investimentos é **hipótese jornalística ainda sem confirmação contábil nesta V0**; não abater mecanicamente do valor bruto nem tratar como investimento extrateto.
- **Não somar valores parciais da tabela ao agregado**: cobertura incompleta, sobreposição provável e alguns valores correspondem a limites/ordens de grandeza.

## Tabela de acompanhamento V0

| ID | Categoria | Medida | Impacto reportado (R$ bi) | Ano de impacto | Fonte |
|---|---|---|---|---|---|
| D01 | Despesa | Gatilho sobre crescimento de despesas | N.D. | 2027–2030 (hipótese; confirmar) | REUTERS |
| D02 | Despesa | Emendas parlamentares | Até 15 | 2027 (indicação de imprensa) | EXAME |
| D03 | Despesa | Custeio administrativo | N.D. | A confirmar | UOL |
| D04 | Despesa | Fundos partidário e eleitoral | N.D. | A confirmar | UOL |
| D05 | Despesa | Previdência: revisão administrativa | N.D. | A confirmar | Sem fonte auditada |
| D06 | Despesa | BPC: revisão administrativa | N.D. | A confirmar | Sem fonte auditada |
| D07 | Despesa | Precatórios | N.D. | 2027? A confirmar | Sem fonte auditada |
| D08 | Despesa | Programas sociais | N.D. | A confirmar | Sem fonte auditada |
| R01 | Receita | CSLL dos bancos | > 5 | 2027 (projeção de imprensa) | FOLHA |
| R02 | Receita | Renda rural de alta renda | > 6 | 2027 (projeção de imprensa) | FOLHA |
| R03 | Receita | CIDE sobre plataformas digitais | > 7 | 2027 (projeção de imprensa) | FOLHA |
| R04 | Receita | Redução de benefícios tributários | N.D. | A confirmar | UOL |
| R05 | Receita | Compensações tributárias | N.D. | A confirmar | UOL |
| E01 | Estrutural | Novas vinculações | N.D. | Até 2030 (restrição) | REUTERS |
| E02 | Estrutural | Pisos de saúde e educação | N.D. | A confirmar | REUTERS |
| E03 | Estrutural | Conselho de governança fiscal | N.D. | A confirmar | UOL |
| I01 | Investimento | Fundo de investimentos | Até 35 | 2027? A confirmar | Sem fonte auditada |

**Importante:** R01 e R03 são limites inferiores *abertos* (>R$ 5 bi e >R$ 7 bi), R02 é cerca de R$ 6 bi. D02 foi mencionado como até R$ 15 bi na tabela preliminar de trabalho, mas não foi confirmado como estimativa individual nas fontes auditadas aqui; na planilha consta como limite e precisa ser validado. A hipótese de R$ 35 bi de investimentos tampouco está validada nesta etapa. N.D. significa **não divulgado / não confirmado**, não zero.

A descrição integral e as notas de cada linha encontram-se em [tabela_v0.csv](tabela_v0.csv).

## Fontes datadas

- **BLOOMBERG**: https://news.bloomberglaw.com/financial-accounting/lulas-team-readies-additional-fiscal-package-worth-12-billion
- **REUTERS**: https://www.bol.uol.com.br/noticias/2026/12/07/pacote-fiscal-limitara-alta-das-despesas-a-menos-de-2-sempre-que-divida-estiver-em-alta-diz-fonte.htm
- **FOLHA**: https://www1.folha.uol.com.br/mercado/2026/12/novo-pacote-fiscal-do-governo-preve-aumento-da-csll-dos-bancos-e-criacao-de-cide-para-bigs-techs.shtml
- **EXAME**: https://exame.com/brasil/pacote-fiscal-de-lula-preve-corte-de-30-em-emendas-e-nova-regra-de-crescimento-de-gastos/
- **UOL**: https://economia.uol.com.br/noticias/redacao/2026/12/07/governo-apresenta-plano-fiscal-com-fundo-de-investimento-e-novos-impostos.amp.htm

**Natureza da evidência:** notícias anteriores ao anúncio são fontes secundárias; matérias atualizadas após a coletiva não devem ser usadas para reescrever retroativamente esta V0. A confirmação ministerial da coletiva não equivale à validação oficial de cada medida.

## Agenda de verificação para V1

1. Arquivar PEC, PL(s), anexos, exposição de motivos, apresentação e nota oficial em snapshot separado.
2. Confirmar redação, incidência, base de cálculo, gatilhos, exceções, vigência, anterioridade tributária e anos efetivos de caixa.
3. Obter estimativas **por medida e por exercício**, bruto versus líquido, com base e premissas claras.
4. Conciliar **R$ 50 bi de despesa + R$ 20 bi de receita** com os itens sem dupla contagem, sobretudo frente ao PLP 299/2026.
5. Determinar o desenho legal-contábil do possível fundo de investimentos, tratamento sob teto/meta e relação com contingenciamento.
6. Preservar V0 e publicar V1 em novo arquivo após a divulgação oficial.

## Regras de versionamento

- V0 é congelada: não substituir por números revelados após a coletiva.
- Uma nova informação deve entrar em V1 com fonte, horário/data, dispositivo legal e diferença contra a V0.
- Distinguir reportagem, comunicação oficial, proposição formal e lei sancionada.
- Não classificar medida anunciada como implementada ou economia realizada.
