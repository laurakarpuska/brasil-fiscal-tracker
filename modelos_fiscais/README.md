# Modelos de dívida e acompanhamento fiscal — índice de versões

**Atualizado em 18/11/2026.** Este índice distingue o material arquivado, os exercícios de sensibilidade reproduzíveis e a projeção fiscal mensal em construção. **Nenhum cenário condicional é, por si só, a projeção-base de Research.**

## Versões recomendadas

| Uso | Arquivo / pasta | Situação |
|---|---|---|
| **Sensibilidade da dívida — referência reproduzível** | [Primário e dívida](../primario_e_divida/README.md) e [resultados](../primario_e_divida/data/results/) | **Preferida para cenários condicionais**; código, hipóteses e validação disponíveis |
| **Gráficos editáveis em Excel** | [Graficos_Primario_Divida.xlsx](../primario_e_divida/excel/Graficos_Primario_Divida.xlsx) | **Preferida para apresentações**; gráficos vinculados a séries, mas não recalcula modelos |
| **Modelo Excel original de dívida** | [Brasil_Fiscal_Divida_Integrado.xlsx](../primario_e_divida/sources/Brasil_Fiscal_Divida_Integrado.xlsx) | **Arquivo histórico imutável**, vintage 09/11/2026 |
| **Projeção mensal abaixo da linha** | Acompanhamento BCB em desenvolvimento | **Ainda não publicada aqui como projeção validada**; histórico incompleto e ponte entre DLSP/DBGG não reconciliada |

## Critérios para promover uma versão a cenário-base

1. Atualizar histórico mensal de NFSP (primário, juros, nominal), DLSP e DBGG diretamente do BCB, com data de corte e fontes.
2. Exibir **R$ bilhões mensais**, **fluxos acumulados em 12 meses** e **fluxos/estoques em % do PIB**; dívidas são estoques de fim de mês, nunca somas de 12 meses.
3. Conciliar o ponto inicial de dívida com a última divulgação oficial e alinhar crescimento nominal, primário e juros à mesma vintage macroeconômica.
4. Separar juros NFSP (consolidado) de juros incorporados à DBGG; identificar emissões/resgates, operações de liquidez, câmbio e resíduos de estoque-fluxo.
5. Validar identidades de resultado nominal e evolução dos estoques; testar sazonalidade e manejo de caixa no quarto trimestre.
6. Distinguir medidas aprovadas, propostas e cenários; **não contar integralmente o PLP 299/2026 antes de reconciliação e aprovação**.
7. Arquivar input, output, script e README com data, cenário e validações; nunca sobrescrever os originais.

## Convenções e limitações

- Superávit primário é positivo; juros nominais são despesa positiva; resultado nominal = primário − juros.
- A DBGG tem perímetro diferente do resultado primário consolidado; a identidade simplificada da dívida não substitui a reconciliação oficial do BCB.
- Os exercícios arquivados começam com **DBGG 82,5% do PIB em 2026**, referência IFI então utilizada, e incluem **pressão fiscal ilustrativa de R$40 bilhões em 2027**. Isso não é um dado realizado nem nossa hipótese-base definitiva.
- O cenário de custo constante usa **13,05% ao ano**; os exercícios de curva e estocástico possuem outras hipóteses. Não misturar seus resultados sem recalcular.
- A planilha de gráficos é um artefato de apresentação, não um modelo interativo de projeção.

**Próxima entrega técnica:** publicar o tracker mensal apenas depois de preencher o histórico oficial e reconciliar o cenário de dívida com os exercícios existentes.

## Acompanhamento mensal

- [Estrutura e estado da planilha abaixo da linha](monthly/README.md): histórico BCB, três visões, premissas, reconciliação e validações pendentes.
- [Reconciliação aritmética 2026–2027](reconciliacao_2026_2027.md): diferenças de ponto inicial, primário e custo de financiamento.
