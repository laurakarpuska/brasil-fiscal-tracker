# Iniciativas fiscais de 2023 a 2026

Corte em 30 de dezembro de 2026. [Base completa](initiatives.csv) · [Contagens](cohorts.csv) · [Ponte com 10 Questions](bridge.csv) · [Dezembro por medida](inputs/december_initiatives.csv) · [Critérios do pacote](december.md) · [Nota e planilha](../../../fiscal_impulse/refresh/house_reconciliation/2026-12-30/publish/)

## O que mudou

O cadastro de 16 de novembro e o anúncio do Ministério da Fazenda de 7 de dezembro formam a amostra. Cada iniciativa corresponde a um mecanismo econômico, mesmo quando a execução depende de mais de um instrumento. O cadastro é seletivo e a abertura de dezembro é mais extensa. Comparar o número de medidas de um ano para o outro exige considerar essa diferença de cobertura. A participação de uma categoria mede frequência. Não representa impacto fiscal, probabilidade de implementação ou um terceiro indicador de impulso.

| Ano do anúncio | Anúncios | Aprovação no Congresso | Adoção total ou parcial | Mudança direta | Contenção | Expansão |
|---|---:|---:|---:|---:|---:|---:|
| 2023 | 13 | 10 | 13 | 0 | 0 | 0 |
| 2024 | 13 | 10 | 12 | 4 | 3 | 1 |
| 2025 | 16 | 7 | 12 | 0 | 0 | 0 |
| 2026 | 35 | 25 | 29 | 1 | 0 | 1 |
| **Amostra** | **77** | **52** | **66** | **5** | **3** | **2** |
| Dos quais, pacote de dezembro | 23 | 20 | 20 | 0 | 0 | 0 |

### Como ler a base

- Filtre `announced = 1` antes de somar qualquer coluna para a Figura 4. O arquivo tem 80 linhas, das quais D24 a D26 estão disponíveis apenas para consulta. A PEC da Transição, de 2022, continua no cadastro de origem como M001.
- `approved_by_congress` indica que a medida ou parte material dela passou pelo Congresso. Um zero inclui casos em que essa via não se aplica. Use `status` e `legal_reference` para distinguir os motivos.
- `adopted` inclui sanção ou promulgação, assim como atos de competência própria, restituição de alíquota ao fim de uma desoneração temporária, determinação judicial e bloqueio efetivado. Uma MP caduca sem base autônoma fica fora da adoção, mesmo quando operou por alguns meses. M011 se apoia na decisão do STF e na quitação dos atrasados. M043 tem resolução própria da Gecex. M027 não tem ato autônomo comprovado para a totalidade do anúncio. Classificar uma adoção exige comprovar o mecanismo, sem presumir toda a economia anunciada.
- As duas colunas se sobrepõem. Das 52 aprovadas pelo Congresso, 51 completaram a etapa de adoção até o corte. O [PLN 2/2026, M044](https://www.congressonacional.leg.br/pt_BR/propostas-legislativas/propostas-aguardando-sancao) aguardava sanção. Outras 15 tiveram adoção por outras vias, totalizando 66.
- `direct` requer uma regra já operante que mude diretamente o parâmetro de pagamento, reajuste ou elegibilidade substantiva de despesa federal obrigatória recorrente. O sentido de `direction` compara com a regra anterior, mantendo os demais fatores constantes. Uma regra de contenção pode se traduzir em aumento nominal menor. Uma mudança de nível permanente não implica indexação automática.
- Uma hipótese de economia em 2027, uma nova exigência de verificação e um limite agregado condicionado à dívida ficam separados de uma mudança desses parâmetros. A contagem não mede economia realizada. As colunas `effect_from` e `act_date` são seletivas. A data do ato nas linhas D é a de sanção ou promulgação.
- A direção é uma avaliação econômica do instrumento. As novas regras de dedução do BPC (M022) são o caso mais sensível. Excluí-las reduziria o número de medidas de contenção de três para duas. A inclusão das visitas domiciliares do Bolsa Família (M023) em um critério de acesso mais amplo levaria a quatro. O critério publicado não soma a fiscalização à elegibilidade.

### Quais mudaram as obrigatórias

| ID | Instrumento | Mudança e sentido |
|---|---|---|
| M020 | Lei 15.077, art. 4º | Faixa de ganho real do salário mínimo de 2025 a 2030. O teto limita o crescimento de benefícios vinculados quando acionado. O piso também pode incidir. |
| M021 | EC 135, art. 239 | Atualização do limite de renda do abono salarial pelo INPC, com piso de 1,5 salário mínimo. Contenção relativa à regra anterior com crescimento real do mínimo. |
| M022 | Lei 15.077, art. 6º | Restringe deduções no cálculo da renda familiar para o BPC. Preserva o limiar de renda legal. A EC 143 reforça a regra e não a duplica. |
| M048 | MP 1.286 e Lei 15.141 | Acordos salariais elevaram as tabelas federais em etapas. Mudança de nível. |
| M049 | Decreto 13.120 | Recomposição do Bolsa Família a partir de outubro de 2026. Mudança de nível, com desembolso também condicionado ao número de beneficiários. |

Os cinco casos pertencem à amostra selecionada. As duas altas e as três contenções não se compensam aritmeticamente. As fontes específicas, o dispositivo e a justificativa de cada decisão estão em [initiatives.csv](initiatives.csv) e na aba Evidence.

## Reconciliação

A fonte editorial é a aba Measure data de fiscal_expectations_exhibits.xlsx, reproduzida em [ten_questions.csv](inputs/ten_questions.csv). As 54 linhas originais têm 13, 12, 14 e 15 registros nos quatro anos. M048 migra de 2026 para 2024, ano dos acordos e da MP. M054 e M055 migram para 2025, ano das propostas e das LCs 221 e 223. A série antes da incorporação de dezembro passa a 13, 13, 16 e 12. Os 23 novos anúncios elevam 2026 a 35. A prorrogação do imposto de exportação do petróleo atualiza M043. Os quatro mecanismos da LC 239 permanecem em M050–M053.

O [cadastro original](inputs/medidas.csv) e a [classificação anterior](inputs/classification_v1.csv) foram preservados. Os campos de situação dessas cópias pertencem à época do levantamento inicial. O estado atualizado vem de [history.csv](inputs/history.csv), [recent.csv](inputs/recent.csv) e [december_initiatives.csv](inputs/december_initiatives.csv). Os dois valores anuais por canal da IFI vêm da [Tabela 6, p. 27](https://www12.senado.leg.br/ifi/pdf/raf119_dez2026.pdf#page=27) e constam de [ifi.csv](inputs/ifi.csv). A [rotina de publicação](../../../fiscal_impulse/refresh/house_reconciliation/2026-12-30/README.md) reproduz a base e a nota.
