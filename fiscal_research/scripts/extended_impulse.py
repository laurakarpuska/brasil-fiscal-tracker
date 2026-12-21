"""Fiscal bridge and conditional credit scenarios. Missing components remain missing."""
import csv
from pathlib import Path
import math

import build as base
import integrated_impulse as integrated
import parafiscal_aggregate as para

OUT = base.HERE / "results/extended_impulse"


def calculate():
    history = {r["year"]: r for r in base.historical()}
    credit = {r["year"]: r for r in integrated.calculate()}
    spe = {}
    for r in base.read(base.HERE / "results/spe_published.csv"):
        if r["frequency"] == "annual":
            spe[(r["vintage"], int(r["period"]))] = r
    _, audit = para.audit()
    residual = audit["unallocated_pp_current_gdp"]
    footprint = {int(r["year"]): r for r in base.read(base.FI / "data/osu_subsidies_annual.csv")}
    rows = []
    for year, h in sorted(history.items()):
        if h["raw_impulse_pp"] is None:
            continue
        # Use a single SPE vintage for both endpoints of each change.
        vintage = ("SPE 2025 bulletin" if year >= 2024 else "SPE 2024 workbook")
        p, c = spe.get((vintage, year-1)), spe.get((vintage, year))
        nchange = spe_imp = spe_observed = spe_recurring = None
        if p and c:
            nchange = float(c["nonrec_pp_actual_gdp"])-float(p["nonrec_pp_actual_gdp"])
            spe_imp = float(p["structural_pct_potential_gdp"])-float(c["structural_pct_potential_gdp"])
            spe_observed = float(p["observed_pct_actual_gdp"])-float(c["observed_pct_actual_gdp"])
            spe_recurring = float(p["recurring_pct_actual_gdp"])-float(c["recurring_pct_actual_gdp"])
        raw, adjusted = h["raw_impulse_pp"], h["capb_impulse_pp"]
        proxy = None if nchange is None else adjusted+nchange
        cr = credit[year]
        flow = cr["bndes_total_flow_change_pp"]
        credit_add = None if flow is None else .89*flow
        # The OSU residual and these overlap weights are available only for 2025.
        subsidy_add = .5*.5*(1-.5)*(1-.5)*residual if year == 2025 else None
        f = footprint.get(year, {})
        row = dict(year=year, observed_pp=raw, activity_correction_pp=adjusted-raw,
                   activity_adjusted_pp=adjusted, nonrec_correction_pp=nchange,
                   structural_proxy_ex_commodities_pp=proxy, spe_structural_impulse_pct_potential=spe_imp,
                   spe_observed_impulse_pp=spe_observed, spe_recurring_impulse_pp=spe_recurring,
                   spe_vintage=vintage if p and c else "",
                   bndes_flow_change_pp=flow, credit_addon_089_pp=credit_add,
                   budget_plus_credit_pp=None if credit_add is None else adjusted+credit_add,
                   structural_proxy_plus_credit_pp=None if proxy is None or credit_add is None else proxy+credit_add,
                   subsidy_residual_scenario_addon_pp=subsidy_add,
                   structural_proxy_credit_subsidy_scenario_pp=None if proxy is None or credit_add is None or subsidy_add is None else proxy+credit_add+subsidy_add,
                   tax_expenditure_pct_gdp=float(f["tax_expenditures_pct_gdp"]) if f else None,
                   financial_subsidy_pct_gdp=float(f["financial_subsidies_pct_gdp"]) if f else None,
                   credit_subsidy_pct_gdp=float(f["credit_subsidies_pct_gdp"]) if f else None)
        rows.append(row)
    return rows


def plot(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"svg.hashsalt":"extended-impulse", "font.size":10})
    fig, axes = plt.subplots(3, 1, figsize=(12, 11), layout="constrained")
    def line(ax, key, label, color, **kw):
        ax.plot([r["year"] for r in rows],
                [r[key] if r[key] is not None else math.nan for r in rows],
                label=label, color=color, lw=1.7, **kw)
    line(axes[0],"observed_pp","Observado","#8995a5")
    line(axes[0],"activity_adjusted_pp","Ajustado por atividade","#006b75")
    line(axes[0],"structural_proxy_ex_commodities_pp","Proxy sem não recorrentes","#a66044")
    axes[0].set_title("Orçamento | correções sucessivas", loc="left", fontweight="bold")
    line(axes[1],"structural_proxy_ex_commodities_pp","Proxy próprio sem commodities","#a66044")
    line(axes[1],"spe_structural_impulse_pct_potential","SPE estrutural (% do PIB potencial)","#405d91",ls="--")
    axes[1].set_title("Referência estrutural da SPE | denominadores distintos",loc="left",fontweight="bold")
    line(axes[2],"structural_proxy_ex_commodities_pp","Proxy próprio sem commodities","#a66044")
    line(axes[2],"structural_proxy_plus_credit_pp","Proxy + crédito BNDES (cenário 0,89)","#006b75")
    last=rows[-1]
    if last["structural_proxy_credit_subsidy_scenario_pp"] is not None:
        axes[2].scatter([last["year"]],[last["structural_proxy_credit_subsidy_scenario_pp"]],
                        marker="D",color="#303030",zorder=5,label="Mais subsídio residual hipotético (2025)")
    axes[2].set_title("Crédito e subsídio | transmissão condicional",loc="left",fontweight="bold")
    for ax in axes:
        ax.axhline(0,color="#667085",lw=.8)
        ax.grid(axis="y",alpha=.22)
        ax.set_ylabel("p.p. do PIB")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_: f"{x:.2f}".replace(".",",")))
        ax.legend(frameon=False,fontsize=9,loc="best")
    fig.suptitle("Impulso fiscal ampliado | 1998–2025",fontsize=15,fontweight="bold")
    fig.supxlabel("Positivo indica expansão. Séries condicionais, sem identificação causal.\n"
                  "O proxy próprio exclui commodities. O subsídio residual só é calculado em 2025.",fontsize=9)
    fig.savefig(OUT/"extended_impulse.png",dpi=150)
    fig.savefig(OUT/"extended_impulse.svg",metadata={"Date":None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rows=calculate()
    base.write(OUT/"annual_bridge.csv",rows)
    plot(rows)


if __name__ == "__main__":
    main()
