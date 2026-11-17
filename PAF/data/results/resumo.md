# Conciliação de financiamento: PAF 2026 e PLOA 2027

Data de corte: 2026-11-17. Valores em R$ bilhões.

## 2026 — ponte oficial do PAF

| Componente | R$ bi |
|---|---:|
| Serviço total da dívida | 1.722,1 |
| Honras de garantias | 6,5 |
| Outras despesas orçamentárias | 336,0 |
| Recursos sem emissão, a deduzir | 386,7 |
| Necessidade líquida publicada e reproduzida | 1.677,9 |

Fonte: [S01](../../sources/README.md). A ponte fecha sem acrescentar déficit primário separado. Os subtotais de vencimentos e serviço apresentam resíduos de arredondamento de +0,1 e −0,1; usa-se o serviço total publicado.

O PAF parte do estoque inicial: não é execução observada nem uma previsão já conciliada de todos os fluxos de emissões e recompras do ano. Uma eventual sobreposição na conta de aproximadamente 19% do PIB precisa ser verificada contra sua fonte; não foi estabelecida como erro.

## 2027 — subtotal orçamentário conhecido

| Componente | R$ bi |
|---|---:|
| Amortização (GND6) | 2.658,8 |
| Juros e encargos (GND2) | 826,2 |
| Serviço orçamentário | 3.485,0 |

Fonte: [S02](../../sources/README.md). O subtotal reúne dotações propostas, não uma necessidade de emissão em mercado. Inclui principal da carteira do BCB e atualização monetária; estes componentes não podem ser tratados duas vezes.

## Primário — cenários alternativos

Positivo = superávit; negativo = déficit. Cada percentual usa o PIB do próprio cenário.

| Cenário | Primário, R$ bi | % do PIB |
|---|---:|---:|
| IFI_2026 | -60,3000 | -0,44 |
| RARDP_2026_pre | -80,9368 | -0,59 |
| RARDP_2026_apos | -67,2914 | -0,49 |
| PLOA_2027 | 18,6000 | 0,13 |
| IFI_2027 | -86,1000 | -0,59 |

O resultado RARDP após contingenciamento é cálculo condicionado à entrega da contenção. PLOA e IFI são alternativas: o déficit IFI não se soma ao primário do PLOA.

## Pendências para fechar 2027

Fórmula: serviço em caixa − primário + demais usos financeiros − receitas financeiras sem emissão + variação desejada do colchão.

- Principal da carteira do BCB rolado sem caixa: não apurado.
- Ajustes entre dotações propostas e pagamentos efetivos: não apurado.
- Demais usos financeiros: não apurado.
- Receitas financeiras do ano sem emissão: não apurado.
- Variação desejada do colchão de liquidez: não apurado.
- Base temporal ainda não conciliada: verificar pagamentos intra-ano, inclusive os gerados pelas emissões e recompras.

**Necessidade de financiamento e emissão de 2027 permanecem pendentes enquanto faltarem dados ou a conciliação temporal.** Células vazias nos CSV significam valor ausente; não equivalem a zero. Receitas financeiras excluem receitas já incluídas no primário e uso do colchão; juros pagos ao BCB permanecem no serviço em caixa.

Resultados reproduzíveis com `python3 PAF/scripts/conciliar.py`; verificações em [validacao.json](validacao.json). Fontes e limites na [metodologia](../../metodologia.md).
