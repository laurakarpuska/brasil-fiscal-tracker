"""Combine fiscal accounting with explicitly assumed credit transmission scenarios."""
import json
import pandas as pd

import build as base
import plot_historical_scenarios as legacy

ROOT = base.HERE
OUT = ROOT/"results/integrated_impulse"
MACRO = ROOT/"macro_credit/results/cumulative_summary.csv"
LITERATURE = {"literature_046": .46, "literature_089": .89}


def credit_annual():
    raw = json.loads((ROOT/"macro_credit/source/bcb_sgs7415.json").read_text())
    # December values of SGS 7415 are calendar-year totals.
    values = {}
    for r in raw:
        day, month, year = map(int,r["data"].split("/"))
        if month == 12:
            if year in values:
                raise ValueError("Duplicate December")
            values[year] = float(r["valor"])
    return values


def parameters():
    m = pd.read_csv(MACRO)
    selected = m[(m.start=="2002Q1") & (m.lags==2) & (m.horizon_quarters==6)]
    if set(selected.ordering) != {"credit_first","credit_last"}:
        raise ValueError("Missing macro baseline")
    result = LITERATURE.copy()
    for _,r in selected.iterrows():
        result["macro_"+r.ordering] = float(r.cumulative_investment_per_credit)
    return result


def calculate(relative_investment_response=1.):
    hist = {r["year"]:r for r in base.historical()}
    credit = credit_annual()
    legacy_rows = {r["year"]:r for r in legacy.historical_scenarios()}
    params = parameters()
    rows = []
    for year,h in sorted(hist.items()):
        if h["capb_impulse_pp"] is None:
            continue
        fiscal = h["capb_impulse_pp"]
        row = dict(year=year,observed_fiscal_pp=h["raw_impulse_pp"],budget_adjusted_pp=fiscal,
                   bndes_total_flow_change_pp=None,subsidy_scenario_addon_pp=None)
        row.update({f"aggregate_{k}_pp":None for k in params})
        old = legacy_rows[year]
        row.update({f"legacy_{k}":old[k] for k in
            ("with_credit_pp","with_credit_and_subsidy_pp","higher_transmission_pp")})
        if year in credit and year-1 in credit and year-1 in hist:
            previous_gdp = hist[year-1]["gdp_brl_bn"]*1000
            gdp = h["gdp_brl_bn"]*1000
            change = 100*(credit[year]/gdp-credit[year-1]/previous_gdp)
            row["bndes_total_flow_change_pp"] = change
            for key,eta in params.items():
                row[f"aggregate_{key}_pp"] = fiscal + relative_investment_response*eta*change
            # Only 2025 has the published partial CME attribution used in the prior audit.
            # The residual is an illustrative proxy; the following weights are assumptions.
            if year == 2025:
                u = old["subsidy_residual_pp"]
                row["subsidy_scenario_addon_pp"] = .5*.5*(1-.5)*(1-.5)*u
        rows.append(row)
    return rows


def sensitivity(rows):
    m = pd.read_csv(MACRO)
    by_year = {r["year"]:r for r in rows if r["bndes_total_flow_change_pp"] is not None}
    result = []
    for _,p in m.iterrows():
        for ratio in (0.,.5,1.,1.5):
            for year,r in by_year.items():
                result.append(dict(year=year,start=p.start,lags=int(p.lags),ordering=p.ordering,
                    horizon_quarters=int(p.horizon_quarters),
                    investment_per_credit=p.cumulative_investment_per_credit,
                    relative_investment_response=ratio,
                    aggregate_pp=r["budget_adjusted_pp"]+ratio*p.cumulative_investment_per_credit*r["bndes_total_flow_change_pp"]))
    return result


def plot(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"svg.hashsalt":"integrated-fiscal-impulse","font.size":10})
    fig,axes=plt.subplots(3,1,figsize=(12,11),layout="constrained")
    years=[r["year"] for r in rows]
    def line(ax, rs, key, label, color, **kw):
        ax.plot([r["year"] for r in rs],[r[key] for r in rs],label=label,color=color,lw=1.8,**kw)
    line(axes[0],rows,"observed_fiscal_pp","Orçamento observado","#8995a5")
    line(axes[0],rows,"budget_adjusted_pp","Orçamento ajustado pelo ciclo","#006b75")
    axes[0].set_title("Orçamento | 1998–2025",loc="left",fontweight="bold")
    recent=[r for r in rows if r["bndes_total_flow_change_pp"] is not None]
    styles=[("literature_046","Literatura 0,46","#527bb6"),
            ("literature_089","Literatura 0,89","#a66044"),
            ("macro_credit_last","Piloto macro 0,75","#8d569a"),
            ("macro_credit_first","Piloto macro 1,09","#d39b37")]
    line(axes[1],recent,"budget_adjusted_pp","Somente orçamento","#006b75",ls="--")
    for key,label,color in styles:
        line(axes[1],recent,f"aggregate_{key}_pp",label,color)
        axes[2].plot([r["year"] for r in recent],
            [r[f"aggregate_{key}_pp"]-r["budget_adjusted_pp"] for r in recent],
            label=label,color=color,lw=1.8)
    r=next(r for r in recent if r["year"]==2025)
    axes[1].scatter([2025],[r["aggregate_literature_089_pp"]+r["subsidy_scenario_addon_pp"]],
                    marker="D",color="#303030",s=36,zorder=5,label="0,89 + subsídio hipotético (2025)")
    axes[2].scatter([2025],[r["subsidy_scenario_addon_pp"]],marker="D",color="#303030",s=30,
                    label="Subsídio residual isolado (2025)")
    axes[1].set_title("Agregados condicionais | 1998–2025",loc="left",fontweight="bold")
    axes[2].set_title("Acréscimo do crédito sobre o orçamento | 1998–2025",loc="left",fontweight="bold")
    for ax in axes:
        ax.axhline(0,color="#667085",lw=.8)
        ax.grid(axis="y",alpha=.22)
        ax.set_ylabel("p.p. do PIB")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:.2f}".replace(".",",")))
        ax.legend(frameon=False,ncol=2,fontsize=9,loc="best")
    fig.suptitle("Impulso fiscal e cenários de crédito",fontsize=16,fontweight="bold")
    fig.supxlabel("Crédito total do Sistema BNDES. Transmissão investimento/orçamento = 1,00 por hipótese.\n"
                  "Cenários ilustrativos em equivalente orçamentário, sem identificação causal.",fontsize=9)
    fig.savefig(OUT/"integrated_impulse.png",dpi=140)
    fig.savefig(OUT/"integrated_impulse.svg",metadata={"Date":None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rows=calculate()
    base.write(OUT/"annual_scenarios.csv",rows)
    base.write(OUT/"macro_sensitivity.csv",sensitivity(rows))
    (OUT/"parameters.json").write_text(json.dumps(parameters(),indent=2)+"\n")
    plot(rows)


if __name__=="__main__":
    main()
