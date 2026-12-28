# Revision notes for the five-question fiscal draft

The draft now begins with the observed 2023–25 balance and impulse, builds the activity and temporary-item adjustments, then turns to the latest 2026 evidence. The 2027 forecast and structural scenario appear in Question 4. Question 2 separates the credit response from an estimated GDP effect. Question 3 uses the Year Ahead opening debt ratio for a sensitivity exercise. Question 5 keeps the PAF’s published financing bridge separate from the conditional primary scenarios.

The [November Ipea estimate](https://www.ipea.gov.br/cartadeconjuntura/index.php/2026/12/estimativa-preliminar-do-resultado-primario-do-governo-central-em-novembro-de-2026/) is preliminary and above the line. Its January–November figures are in November 2026 prices. The [full table](https://www.ipea.gov.br/cartadeconjuntura/wp-content/uploads/2026/12/Nota-Vis%C3%A3o-Geral-Final-III.pdf) is table 4.1. It does not replace the October BCB rolling-year observation.

The [Treasury release](https://www.gov.br/fazenda/pt-br/assuntos/noticias/2026/outubro/governo-central-registra-superavit-de-r-4-839-bilhoes-em-setembro-mostra-o-tesouro-nacional) reports BRL 12.8bn in returned payments. The [CNJ decision](https://www.cnj.jus.br/corregedoria-nacional-determina-cancelamento-de-precatorios-emitidos-pelo-trf1/) and [subsequent decision](https://www.cnj.jus.br/corregedoria-amplia-medida-sobre-precatorios-do-trf-1-e-determina-devolucao-de-r-18-bilhao/) concern issuance before final judgment in the execution phase. These decisions do not establish that all underlying claims ceased to exist. No estimate of the BCB treatment is asserted.

Figure 1 uses the five-year Brent reference and unit price elasticity from the [archived oil sensitivity table](results/conservative_adjustments/oil_sensitivity.csv). Its activity and oil contributions are additive adjustments to the observed impulse. The oil contribution is incremental to the activity adjustment. The nonrecurring classification uses the SPE’s 2025 bulletin. The figure shows annual observations through 2025. The 2026 observations use different windows and are described separately.

The debt sensitivity uses the 84% opening ratio and −0.6% consolidated primary in the [Year Ahead baseline](../siga_short_term/data/annual_forecasts/2026-11-30/bcb_survey.md). Costs and nominal growth come from the 2027 row of the archived [debt inputs](../primario_e_divida/data/inputs/assumptions.csv). The calculation treats the consolidated primary as a proxy for the debt perimeter and sets other debt flows to zero. It does not reproduce the Year Ahead debt path.

Run the following commands from the repository root to verify the outputs.

    python fiscal_research/scripts/plot_note_decomposition.py --check
    python fiscal_research/scripts/audit_note_revision.py --check
    python -m unittest discover -s fiscal_research/tests -p 'test*note*.py' -v
