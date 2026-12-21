"""Audit 2025 OSU cost changes and construct explicitly conditional demand scenarios."""
import json

import revised_impulse as rev
import build as base

FI = base.FI
OUT = base.HERE / "results/parafiscal_aggregate"
# Appendix C uses abbreviated programme names. Match on stable workbook row.
BRIDGE_ROWS = {"FUNGETUR": 47, "FMM": 62, "FDA": 43, "FDCO": 58,
               "FDNE": 44, "FIES": 40, "Banco da Terra": 46}
# Approximate attributions explicitly reported by MPO, OSU 2025, p. 14.
CME_MN = {63: 12000, 62: 1000, 39: 6000, 48: 1100}
PARTIAL_PRIMARY = {39, 40, 49, 57}
SOURCE = ("https://www.gov.br/planejamento/pt-br/assuntos/avaliacao-de-politicas-publicas/"
          "orcamento-de-subsidios-da-uniao/relatorioosu_2025.pdf/@@display-file/file")


def audit():
    original = base.read(FI / "data/osu_credit_programs_annual.csv")
    lookup = {}
    for r in original:
        year, key = int(r["year"]), int(r["source_tab_row"])
        if year not in (2024, 2025):
            continue
        if r["source_value_status"] != "reported" or not r["reported_value_brl_mn"]:
            raise ValueError("Missing OSU programme value")
        if (year, key) in lookup:
            raise ValueError("Duplicate OSU programme")
        lookup[year, key] = r
    bridge = {}
    for r in base.read(FI / "data/osu_credit_methodology_bridge_programs.csv"):
        if r["year"] == "2024" and r["program"] in BRIDGE_ROWS:
            bridge[BRIDGE_ROWS[r["program"]]] = r
    if set(bridge) != set(BRIDGE_ROWS.values()):
        raise ValueError("Incomplete method bridge")
    y = {int(r["year"]): float(r["gdp_brl_bn"])*1000 for r in base.historical()}
    rows = []
    keys = sorted(k for year,k in lookup if year == 2024)
    if keys != sorted(k for year,k in lookup if year == 2025):
        raise ValueError("Programme coverage differs")
    for key in keys:
        p, c = lookup[2024,key], lookup[2025,key]
        old = float(p["reported_value_brl_mn"])
        current = float(c["reported_value_brl_mn"])
        method = float(bridge[key]["method_change_brl_mn"]) if key in bridge else 0.
        cme = CME_MN.get(key)
        delta = current-old
        # Unreported attribution is unknown. The subtotal removes only the reported CME.
        unallocated = delta-method-(cme if cme is not None else 0.)
        rows.append(dict(program=c["program"], source_tab_row=key,
            published_2024_brl_mn=old, published_2025_brl_mn=current,
            published_change_brl_mn=delta, method_bridge_brl_mn=method,
            reported_cme_attribution_brl_mn=cme,
            unallocated_after_known_attributions_brl_mn=unallocated,
            published_change_pp_gdp=100*delta/y[2025],
            denominator_effect_pp_gdp=100*old*(1/y[2025]-1/y[2024]),
            primary_overlap_status="partial; amount unknown" if key in PARTIAL_PRIMARY
                else "not individually identified",
            attribution_status="MPO approximate CME attribution" if cme is not None
                else "CME attribution unavailable"))
    total = {k:sum(r[k] for r in rows) for k in (
        "published_2024_brl_mn","published_2025_brl_mn","published_change_brl_mn",
        "method_bridge_brl_mn","unallocated_after_known_attributions_brl_mn",
        "published_change_pp_gdp","denominator_effect_pp_gdp")}
    total["reported_cme_attribution_brl_mn"] = sum(CME_MN.values())
    official = next(r for r in base.read(FI/"data/osu_credit_methodology_bridge.csv") if r["year"] == "2024")
    method_official = float(official["new_method_comparable_credit_subsidies_brl_mn"])-float(official["published_credit_subsidies_brl_mn"])
    if abs(total["method_bridge_brl_mn"]-method_official) > .002:
        raise ValueError("Method changes do not reconcile to official bridge")
    if abs(total["published_change_brl_mn"]-total["method_bridge_brl_mn"]-
           total["reported_cme_attribution_brl_mn"]-total["unallocated_after_known_attributions_brl_mn"]) > 1e-6:
        raise ValueError("Attribution does not close")
    total["unallocated_pp_current_gdp"] = 100*total["unallocated_after_known_attributions_brl_mn"]/y[2025]
    total["published_change_ratio_pp"] = total["published_change_pp_gdp"]+total["denominator_effect_pp_gdp"]
    return rows, total


def scenarios(total):
    fiscal = next(r["adjusted_impulse"] for r in rev.annual() if r["year"] == 2025)
    credit = next(r["change_flow_share_pp"] for r in rev.credit_scenarios() if r["year"] == 2025)
    # Fiscal-equivalent units, m_F normalized to one. Parameters are illustrative only.
    assumptions = [
        ("Somente orçamento", 0., 0., 0., 0., 0., 0.),
        ("Crédito sem subsídio adicional", .5, .5, 0., 0., 0., 0.),
        ("Ilustrativo", .5, .5, .5, .5, .5, .5),
        ("Maior transmissão", 1., 1., 1., 1., 0., 0.),
    ]
    rows = []
    for name, alpha, beta, theta, gamma, q, k in assumptions:
        credit_effect = alpha*beta*credit
        subsidy_effect = theta*gamma*(1-q)*(1-k)*total["unallocated_pp_current_gdp"]
        rows.append(dict(scenario=name, year=2025, fiscal_impulse_pp=fiscal,
            credit_flow_change_pp=credit, unallocated_cost_pp=total["unallocated_pp_current_gdp"],
            additionality=alpha, credit_relative_response=beta, policy_share=theta,
            subsidy_relative_response=gamma, budget_overlap_share=q, credit_overlap_share=k,
            credit_effect_pp=credit_effect, subsidy_effect_pp=subsidy_effect,
            fiscal_equivalent_scenario_pp=fiscal+credit_effect+subsidy_effect))
    return rows


def charts(total, scenarios_rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.hashsalt": "parafiscal-aggregate", "font.size": 10})
    fig, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
    values = [total[k]/1000 for k in ("published_change_brl_mn", "method_bridge_brl_mn",
        "reported_cme_attribution_brl_mn", "unallocated_after_known_attributions_brl_mn")]
    labels = ["Variação publicada", "Mudança de método", "CME atribuído pelo MPO*", "Não alocado*"]
    ax.barh(labels, values, color=["#006b75", "#a66044", "#718096", "#d69e42"])
    for i, v in enumerate(values):
        ax.text(v + (.4 if v >= 0 else -.4), i, f"{v:+.1f}", va="center",
                ha="left" if v >= 0 else "right")
    ax.axvline(0, color="#667085", lw=.8)
    ax.set(title="Subsídios creditícios do OSU, 2025 contra 2024", xlabel="R$ bilhões nominais")
    ax.set_xlim(min(values)-5, max(values)+5)
    ax.invert_yaxis()
    fig.supxlabel("* Atribuições parciais e aproximadas. O saldo não alocado não identifica política.", fontsize=8)
    fig.savefig(OUT/"osu_attribution.svg", metadata={"Date": None})
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
    names = [r["scenario"] for r in scenarios_rows]
    left = [0.] * len(names)
    for key, label, color in [("fiscal_impulse_pp", "Orçamento", "#006b75"),
        ("credit_effect_pp", "Crédito", "#718096"), ("subsidy_effect_pp", "Subsídio residual", "#d69e42")]:
        vals = [r[key] for r in scenarios_rows]
        ax.barh(names, vals, left=left, label=label, color=color)
        left = [a+b for a,b in zip(left, vals)]
    ax.set(title="Agregado condicional, 2025", xlabel="p.p. do PIB em equivalente orçamentário")
    ax.invert_yaxis()
    ax.legend(frameon=False, loc="lower right")
    fig.savefig(OUT/"aggregate_scenarios.svg", metadata={"Date": None})
    plt.close(fig)


def main():
    rows, total = audit()
    sc = scenarios(total)
    OUT.mkdir(parents=True, exist_ok=True)
    base.write(OUT/"osu_programme_bridge_2025.csv", rows)
    base.write(OUT/"scenarios_2025.csv", sc)
    (OUT/"audit_2025.json").write_text(json.dumps(dict(source=SOURCE, source_page=14,
        note="CME attributions approximate and partial; unallocated is not an identified policy shock.",
        gdp_vintage="October 2026 fiscal bridge", totals=total), ensure_ascii=False, indent=2)+"\n")
    charts(total, sc)
    print(json.dumps(total, indent=2))
    print(json.dumps(sc, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
