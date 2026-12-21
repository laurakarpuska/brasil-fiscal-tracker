"""Historical fiscal-equivalent scenarios with explicit OSU methodology breaks."""
import build as base
import revised_impulse as rev
import parafiscal_aggregate as pa

OUT = base.HERE / "results/historical_scenarios"


def historical_scenarios():
    fiscal = {r["year"]: r["adjusted_impulse"] for r in rev.annual()}
    raw = {r["year"]: r["raw_impulse"] for r in rev.annual()}
    gdp = {r["year"]: r["gdp_brl_bn"]*1000 for r in base.historical()}
    credit = {r["year"]: r["change_flow_share_pp"] for r in rev.credit_scenarios()}
    published = {int(r["year"]): float(r["credit_subsidies_brl_mn"])
                 for r in base.read(base.FI/"data/osu_subsidies_annual.csv")}
    revised = {int(r["year"]): float(r["new_method_comparable_credit_subsidies_brl_mn"])
               for r in base.read(base.FI/"data/osu_credit_methodology_bridge.csv")}
    _, audit = pa.audit()
    cme_2025 = audit["reported_cme_attribution_brl_mn"]
    rows = []
    for year in sorted(fiscal):
        row = dict(year=year, observed_fiscal_pp=raw[year], budget_only_pp=fiscal[year],
            credit_flow_change_pp=None, subsidy_residual_pp=None,
            with_credit_pp=None, with_credit_and_subsidy_pp=None,
            higher_transmission_pp=None, subsidy_basis="Sem série comparável")
        if year in credit:
            c = credit[year]
            row.update(credit_flow_change_pp=c, with_credit_pp=fiscal[year]+.25*c)
            if year <= 2020 and year-1 in published and year in published:
                delta = published[year]-published[year-1]
                basis = "OSU publicado; CME não separado"
            elif year >= 2021 and year in revised and year-1 in revised:
                delta = revised[year]-revised[year-1]
                basis = "OSU método novo; CME não separado"
                if year == 2025:
                    delta -= cme_2025
                    basis = "OSU método novo; deduz CME atribuído pelo MPO"
            else:
                delta, basis = None, "Sem série comparável"
            if delta is not None:
                u = 100*delta/gdp[year]
                row.update(subsidy_residual_pp=u, subsidy_basis=basis,
                    with_credit_and_subsidy_pp=fiscal[year]+.25*c+.5*.5*.5*.5*u,
                    higher_transmission_pp=fiscal[year]+c+u)
        rows.append(row)
    return rows


def plot(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter, MultipleLocator
    plt.rcParams.update({"svg.hashsalt":"historical-fiscal-scenarios", "font.size":10})
    fig, axes = plt.subplots(3, 1, figsize=(12, 11), layout="constrained",
        gridspec_kw={"height_ratios":[1, 1.05, 1.05]})
    fmt = FuncFormatter(lambda x, _: f"{x:.2f}".replace(".", ","))
    def series(ax, subset, key, label, color, **kw):
        ax.plot([r["year"] for r in subset], [r[key] for r in subset], label=label,
                color=color, lw=1.8, **kw)
    series(axes[0], rows, "observed_fiscal_pp", "Orçamento observado", "#8995a5")
    series(axes[0], rows, "budget_only_pp", "Orçamento ajustado pelo ciclo", "#006b75")
    axes[0].set_title("Histórico orçamentário | 1998–2025", loc="left", fontweight="bold")
    axes[0].legend(frameon=False, ncol=2)
    recent = [r for r in rows if r["year"] >= 2013]
    styles = [("budget_only_pp","Orçamento apenas","#006b75"),
        ("with_credit_pp","Com crédito adicional","#5077b8"),
        ("with_credit_and_subsidy_pp","Com crédito e subsídio","#b16a2c"),
        ("higher_transmission_pp","Maior transmissão","#9b517e")]
    for ax, subset, title in [(axes[1],recent,"Cenários históricos | 2013–2025"),
                              (axes[2],[r for r in recent if r["year"] >= 2022],
                               "Detalhe dos cenários | 2022–2025")]:
        for key, label, color in styles:
            if key in ("with_credit_and_subsidy_pp", "higher_transmission_pp"):
                # Do not connect across the method change or the 2025 CME adjustment.
                first = True
                for lo, hi in [(2013,2020),(2021,2024),(2025,2025)]:
                    part = [r for r in subset if lo <= r["year"] <= hi and r[key] is not None]
                    if part:
                        series(ax, part, key, label if first else "_nolegend_", color, marker="o", ms=3.5)
                        first = False
            else:
                series(ax, subset, key, label, color, marker="o", ms=3)
        ax.set_title(title, loc="left", fontweight="bold")
        ax.legend(frameon=False, ncol=2, fontsize=9)
        ax.set_xticks([r["year"] for r in subset])
    for ax in axes:
        ax.axhline(0, color="#667085", lw=.8)
        ax.grid(axis="y", alpha=.23)
        ax.yaxis.set_major_formatter(fmt)
        ax.set_ylabel("p.p. do PIB")
    fig.suptitle("Impulso fiscal e parafiscal no Brasil", fontsize=16, fontweight="bold")
    fig.supxlabel("Crédito: concessões de investimento com recursos do BNDES. Subsídios: método muda em 2021; em 2025 há ajuste por CME.\n"
                  "Cenários condicionais, sem estimativa causal. Linhas interrompidas nas mudanças de base.", fontsize=9)
    fig.savefig(OUT/"historical_scenarios.svg", metadata={"Date":None})
    fig.savefig(OUT/"historical_scenarios.png", dpi=140)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = historical_scenarios()
    base.write(OUT/"historical_scenarios.csv", rows)
    plot(rows)
    print(f"Generated {len(rows)} annual rows")


if __name__ == "__main__":
    main()
