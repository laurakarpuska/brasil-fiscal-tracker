# Brasil — acompanhamento fiscal

Repositório de acompanhamento das medidas fiscais, de sua proposta à execução.

## Comece aqui

- [**Brazil’s Fiscal Outlook: A Near-Neutral Impulse and a Wide Fiscal Gap**](fiscal_impulse/refresh/house_reconciliation/2026-12-30/publish/) · [Premissas aprovadas](fiscal_impulse/refresh/house_reconciliation/2026-12-29/policy.json) · [Última atualização do RTN](fiscal_refresh/state.json) · [Projeções mensais e pontes de revisão](fiscal_refresh/sources/house/).

- [**Public Sector & Debt Tracker — BCB**](public_sector/README.md): histórico oficial, primário/juros/nominal, DBGG/DLSP, vintages, testes e gatilho próprio de Estatísticas Fiscais.

- [**Atualização integrada a cada RTN**](fiscal_refresh/README.md): dois trackers Excel, histórico de vintages, testes, cobertura de fontes e publicação conjunta.

- [**Federal Revenue Monitor**](federal_revenue/README.md): Receita Federal, chart pack de divulgação e nowcast; especificação inicial, automação pendente.

- [**Brazil Fiscal Impulse Monitor**](fiscal_impulse/README.md): tracker mensal em Excel, Python de atualização, decomposição do esforço estrutural e suporte à demanda; pesquisa histórica preservada.

- [**Siga Brasil — projeção fiscal bottom-up**](siga_short_term/README.md): construção do primário pela execução detalhada de receitas, transferências e despesas; passagem posterior para nominal e dívida. Históricos Siga/RTN/BCB e benchmarks agregados preservados, com seu papel de comparação explícito.

- [**Receitas e despesas do governo central — histórico desde 1997 e PLOA × IFI 2027**](governo_central/README.md): comparação por rubrica, fontes oficiais e plano de harmonização da série longa.

- [**Modelos fiscais — versões recomendadas e critérios de validação**](modelos_fiscais/README.md): distingue exercícios arquivados, sensibilidades reproduzíveis e tracker mensal ainda não validado.

- [Brasil versus emergentes — FMI/WEO outubro de 2026](analise_internacional/imf_weo_oct2026/README.md): Excel original, painel de dívida/PIB, dois gráficos em PNG/SVG, metodologia e reprodução; 151 países no painel, 144 com projeção para 2027. Universo EMDE, sem filtro de rating.
- [PAF e necessidades de financiamento 2026–2027](PAF/README.md): fontes oficiais, cálculos e pendências da conciliação; o total de mercado de 2027 ainda está em construção.
- [Exercícios de primário e dinâmica da dívida](primario_e_divida/README.md): três modelos, planilha original, premissas, fontes, scripts e gráficos reproduzíveis.
- [Síntese atualizada do PLP 299/2026](tracker/pacotes/P20.md): quatro mecanismos, valores e incertezas.
- [Metodologia](tracker/metodologia.md): status documental, estimativas e regras de não duplicação.

## PLP 299/2026

Data de corte: **16/11/2026**. Texto-base aprovado no Senado; destaques pendentes.

- [Acompanhamento em Markdown](pacotes/PLP-299-2026/PLP_299_2026_acompanhamento.md)
- [Planilha Excel](pacotes/PLP-299-2026/PLP_299_2026_acompanhamento.xlsx)

A planilha tem um resumo vinculado às abas de cada medida, um quadro de destaques e fontes. As abas por medida preservam proposta, alterações, próximos passos, estimativas e histórico. Resultado observado permanece em branco até existir evidência de execução.

## Atualização

1. Conferir resultado e redação aprovada nas fontes oficiais.
2. Acrescentar evento ao histórico da medida e atualizar situação corrente.
3. Reconciliar estimativas, sem confundir receita, adiamento, teto de pagamento e financiamento.
4. Atualizar Excel e Markdown no mesmo commit sempre que possível.

As tabelas não devem ser somadas entre si. Aprovação do texto-base não equivale a lei nem a economia realizada. Não há atualização automática agendada.

## Tracker 2023–2026

- [**Iniciativas fiscais atualizadas em 30/12/2026**](tracker/structural_adjustment/2026-12-30/README.md) · [Base por iniciativa](tracker/structural_adjustment/2026-12-30/initiatives.csv) · [Pacote de dezembro](tracker/structural_adjustment/2026-12-30/december.md) · [Figura 4 e fontes em Excel](fiscal_impulse/refresh/house_reconciliation/2026-12-30/publish/Brazil_Fiscal_Outlook_Charts.xlsx)

### Acervo original de novembro

- [Planilha consolidada, com resumo e 55 abas individuais](tracker/tracker_fiscal_2023_2026.xlsx)
- [Índice navegável de pacotes e medidas](tracker/index.md)
- [Base editável: pacotes](tracker/pacotes.csv), [medidas](tracker/medidas.csv) e [histórico](tracker/historico.csv)
- [Critérios, limitações e pendências](tracker/metodologia.md)

Estrutura: **pacote → medida → alteração política**. São 21 episódios (incluindo PEC da Transição como contexto), 55 medidas e 60 abas no workbook. **A versão inicial é um esqueleto preenchido com a classificação e as etapas identificadas**, não uma auditoria exaustiva de todas as tramitações ou dos impactos realizados. Campos sem estimativa verificável permanecem pendentes. Fontes-base: [Excel e pesquisa de Vinicius](https://github.com/vgm236/lula-fiscal-packages). Os dados originais e análises existentes do PLP 299 foram mantidos.
