# Fiscal note bridge audit

## September 2026 court-ordered payments

The Treasury’s September release identifies R$12.8bn returned as non-administered revenue following judicial cancellations. The fifth-bimester report refers to approximately R$13.6bn of extraordinary restitution in September. The latter is a report-level estimate and the figures have yet to be reconciled to an identical cash perimeter. CNJ decisions identify premature issuance before final judgment of the execution phase. Amounts ordered back by the courts cannot be treated as additional cash receipts without evidence of return.

- [Treasury September release](https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/outubro/governo-central-registra-superavit-de-r-4-839-bilhoes-em-setembro-mostra-o-tesouro-nacional)
- [Fifth-bimester report, item 55](https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/thot/arquivos/publicacoes/56297_1778523/Relatorio_5__bimestre_2026.pdf#page=23)
- [CNJ initial decision](https://www.cnj.jus.br/corregedoria-nacional-determina-cancelamento-de-precatorios-emitidos-pelo-trf1/) and [subsequent decision](https://www.cnj.jus.br/corregedoria-amplia-medida-sobre-precatorios-do-trf-1-e-determina-devolucao-de-r-18-bilhao/)

The observed BCB rolling impulse through October is −0.0441pp. Removing R$12.8bn from the latest window alone adds 0.0946pp, giving +0.0505pp. Using R$13.6bn gives +0.0564pp. These are event-only sensitivities. They assume the same amount enters the BCB balance, no corresponding receipt in the comparison window and an unchanged GDP denominator. The RTN and BCB aggregate series alone do not establish the event’s exact BCB treatment. Check SPE classifications before removing it again in a structural bridge.

## 2027

The common starting balance is −R$41.001bn in the November internal vintage. The common 2027 nominal GDP denominator is R$14,533.4bn. The congressional integral balance is +R$43.8bn, compared with +R$108.5bn for target compliance after R$64.7bn of exclusions. The difference from the November internal forecast is R$116.467bn. It remains unallocated pending the approved annexes and a refreshed forecast.

The PLOA-to-Congress bridge is +R$18.6bn + R$31.5bn in net revenue revision − R$6.3bn in spending and other changes = +R$43.8bn. The residual is unallocated. Exclusions remain financing needs.

The November baseline is dated and should be revisited. The [December BCB monetary policy report](https://www.bcb.gov.br/content/ri/relatorioinflacao/202612/rpm202612p.pdf) reports a fifth-bimester government 2026 deficit forecast of R$77bn, including contingency. It has a different source and vintage from the internal baseline. No substitution has been made.

## Reproduction

From the repository root run `python fiscal_research/scripts/bridge_audit.py`. The script reads the archived monthly BCB data and internal baseline and checks the arithmetic. It does not estimate a full structural impulse for 2026 or 2027.
