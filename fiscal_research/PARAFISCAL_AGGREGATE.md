# Subsídios creditícios e agregado fiscal

## O que entra

O impulso orçamentário ajustado pelo ciclo permanece a referência. Crédito e subsídio entram como canais adicionais condicionais. O agregado abaixo é expresso em equivalente de impulso orçamentário, com a resposta do orçamento normalizada a um. Não é uma estimativa causal do PIB.

## Auditoria de 2025

O [OSU 2025, p. 14](https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/orcamento-de-subsidios-da-uniao/relatorioosu_2025.pdf/@@display-file/file) atribui aproximadamente R$ 12 bi ao CME no FAT, R$ 6 bi nos fundos constitucionais, R$ 1 bi no FMM e R$ 1,1 bi no FGE. Essas atribuições cobrem apenas parte dos programas. A ponte metodológica do Apêndice C compara 2024 publicado e 2024 recalculado.

| Variação nominal, R$ bi | Valor |
|---|---:|
| OSU publicado, 2025 menos 2024 | +29,15 |
| Mudança de método no comparador de 2024 | −4,99 |
| CME atribuído pelo MPO, aproximadamente | +20,10,00 |
| Saldo após atribuições conhecidas | +14,04 |

A soma das três parcelas reconcilia a variação publicada. O saldo contém efeitos de carteira, câmbio, perdas, taxas não atribuídas e possíveis decisões de política. As atribuições são aproximadas e não identificam um choque de política. A decomposição usa valores nominais e a variação dos dois níveis relativos ao PIB inclui também o efeito do denominador. A [ponte por programa](results/parafiscal_aggregate/osu_programme_bridge_2025.csv) preserva valores negativos e deixa atribuições de CME ausentes quando desconhecidas.

FIES, Pronaf, Proex e fundos constitucionais têm componentes com impacto primário segundo o OSU. A fração sobreposta não está identificada. O custo do OSU e o principal registrado como empréstimo líquido têm conceitos distintos. Precisamos de conciliação por operação e período antes de deduzir qualquer valor observado.

## Agregado em cenários

\[
I^{eq}_t = I^F_t + 100\alpha \beta \Delta(L/Y)_t
 + 100\theta\gamma(1-q)(1-k) U_t/Y_t.
\]

O fluxo L é a concessão contratada de investimento de PJ com recursos do BNDES, SGS 20694. A adicionalidade α desconta substituição de crédito privado e β é a resposta relativa ao crédito adicional. U é a variação nominal do OSU após as atribuições conhecidas de método e CME. O parâmetro θ representa a fração hipotética desse saldo atribuível a uma mudança de política. γ traduz sua transmissão relativa à do impulso orçamentário. q desconta a sobreposição com o orçamento e k desconta, entre os efeitos restantes, a parcela já capturada no crédito.

Todos os termos monetários são expressos em pontos percentuais do PIB. Os parâmetros são hipóteses de cenário. A aplicação de frações ao saldo líquido é uma simplificação que pode ocultar movimentos compensatórios entre programas. Nenhum parâmetro foi estimado. Os cenários não formam um intervalo de confiança ou limites econômicos. O custo de oportunidade pode ter efeitos reais por outros canais, mesmo quando sua variação não reflete uma decisão de política.

| Cenário 2025 | Orçamento | Crédito | Subsídio residual | Agregado |
|---|---:|---:|---:|---:|
| Somente orçamento | 0,02 | 0,00 | 0,00 | 0,02 |
| Crédito sem subsídio adicional | 0,02 | 0,04 | 0,00 | 0,06 |
| Ilustrativo | 0,02 | 0,04 | 0,01 | 0,07 |
| Maior transmissão | 0,02 | 0,17 | 0,11 | 0,29 |

Os totais usam valores antes do arredondamento.

No cenário ilustrativo, α=β=θ=γ=q=k=0,5. O cenário de maior transmissão assume todos os coeficientes de transmissão iguais a um e as sobreposições iguais a zero. Esses valores servem para mostrar a dependência das hipóteses.

## Próxima etapa empírica

1. Obter taxas contratuais, saldos, prazos e desembolsos por programa. Recalcular o custo com a taxa de referência fixa e separar mudanças nas condições dos contratos das mudanças de carteira.
2. Vincular a execução primária aos programas e identificar os efeitos de preço sobre tomadores existentes. Separar esses efeitos da resposta de novos empréstimos.
3. Estimar adicionalidade com crédito total dos tomadores e contrafactuais para crédito privado. Ampliar a cobertura além do recorte BNDES da SGS 20694.
4. Estimar respostas por horizonte, com identificação de choques e reação monetária. Recalibrar o agregado com incerteza conjunta.

## Reprodução

Na raiz do repositório, execute `OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/parafiscal_aggregate.py` e `python -m unittest discover -s fiscal_research/tests -v`.

[Gráfico da auditoria](results/parafiscal_aggregate/osu_attribution.svg) · [Gráfico dos cenários](results/parafiscal_aggregate/aggregate_scenarios.svg) · [Parâmetros e resultados](results/parafiscal_aggregate/scenarios_2025.csv).
