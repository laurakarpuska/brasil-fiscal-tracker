"""Annual stacked fiscal contributions and separately reported quasi-fiscal costs."""
import math

import pandas as pd

import build as base
import extended_impulse as extended
import conservative_adjustments as conservative

OUT = base.HERE / "results/historical_bars"

PARTS = [
    ("spending_pp", "Despesas primárias", "#367a9b"),
    ("revenue_pp", "Receitas líquidas", "#72a6bf"),
    ("reconciliation_pp", "Conciliação BCB–RTN", "#a3a6ad"),
    ("activity_pp", "Ajuste de atividade", "#26877d"),
    ("nonrec_pp", "Não recorrentes", "#c18a39"),
    ("oil_pp", "Petróleo selecionado", "#a66044"),
    ("credit_pp", "Crédito BNDES · cenário", "#835a9e"),
]
CORE_PARTS = [p for p in PARTS if p[0] != "oil_pp"]


def calculate():
    fiscal = pd.read_csv(base.HERE/"results/revised_impulse/annual.csv").set_index("year")
    bridge = {r["year"]:r for r in extended.calculate()}
    oil = {r["year"]:r for r in conservative.calculate()
           if r["reference_years"] == 5 and r["price_elasticity"] == 1}
    rows = []
    for year, f in fiscal.iterrows():
        e = bridge[int(year)]
        o = oil.get(int(year))
        spending = sum(f["exp_"+k] for k in ("rgps_benefits","personnel","other_mandatory","executive_programmable"))
        revenue = sum(f["rev_"+k] for k in ("rfb","tax_incentives","rgps_collection","non_rfb","transfers"))
        raw = spending+revenue+f["reconciliation"]
        if abs(raw-e["observed_pp"]) > 1e-7:
            raise ValueError(f"Fiscal bridge does not close in {year}")
        nonrec, credit = e["nonrec_correction_pp"], e["credit_addon_089_pp"]
        core = None if nonrec is None or credit is None else raw+e["activity_correction_pp"]+nonrec+credit
        oil_add = None if o is None else o["increment_vs_activity_only_pp"]
        expanded = None if core is None or oil_add is None else core+oil_add
        subsidy = e["subsidy_residual_scenario_addon_pp"]
        rows.append(dict(year=int(year),spending_pp=spending,revenue_pp=revenue,
            reconciliation_pp=float(f["reconciliation"]),observed_pp=raw,
            activity_pp=e["activity_correction_pp"],nonrec_pp=nonrec,credit_pp=credit,
            oil_pp=oil_add,core_total_pp=core,expanded_total_pp=expanded,
            subsidy_scenario_2025_pp=subsidy,
            expanded_with_subsidy_2025_pp=None if expanded is None or subsidy is None else expanded+subsidy,
            spe_structural_pct_potential=e["spe_structural_impulse_pct_potential"],spe_vintage=e["spe_vintage"]))
    return rows


def footprint():
    conservative.verify_sources()
    manifest = __import__("json").loads((conservative.DATA/"manifest.json").read_text())
    import hashlib
    if hashlib.sha256((conservative.DATA/"rmgh_2020_12.pdf").read_bytes()).hexdigest() != manifest["guarantees_2020"]["sha256"]:
        raise ValueError("RMGH 2020 hash mismatch")
    osu = pd.read_csv(base.FI/"data/osu_subsidies_annual.csv").set_index("year")
    g = pd.read_csv(conservative.DATA/"guarantees_historical.csv").set_index("year")
    gdp = {r["year"]:r["gdp_brl_bn"]*1000 for r in base.historical()}
    rows=[]
    for year in sorted(set(osu.index)|set(g.index)):
        o=osu.loc[year] if year in osu.index else None
        r=g.loc[year] if year in g.index else None
        rows.append(dict(year=int(year),
            tax_expenditure_pct_gdp=None if o is None else o.tax_expenditures_pct_gdp,
            financial_subsidy_pct_gdp=None if o is None else o.financial_subsidies_pct_gdp,
            credit_subsidy_pct_gdp=None if o is None else o.credit_subsidies_pct_gdp,
            guarantees_paid_brl_mn=None if r is None else r.paid_brl_mn,
            guarantees_recovered_brl_mn=None if r is None else r.recovered_brl_mn,
            guarantees_net_cash_pct_gdp=None if r is None else 100*(r.paid_brl_mn-r.recovered_brl_mn)/gdp[year]))
    return rows


def make_bars(rows, name, title, parts, total):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"svg.hashsalt":"historical-bars","font.size":10})
    fig,ax=plt.subplots(figsize=(16,7))
    fig.subplots_adjust(left=.065,right=.985,top=.91,bottom=.25)
    x=list(range(len(rows)))
    pos=[0.]*len(rows);neg=[0.]*len(rows)
    for key,label,color in parts:
        vals=[r[key] for r in rows]
        if any(v is None or not math.isfinite(v) for v in vals):
            raise ValueError(f"Missing values in plotted component {key}")
        bottom=[p if v>=0 else n for p,n,v in zip(pos,neg,vals)]
        ax.bar(x,vals,bottom=bottom,color=color,label=label,width=.76)
        pos=[p+max(v,0) for p,v in zip(pos,vals)]
        neg=[n+min(v,0) for n,v in zip(neg,vals)]
    ax.scatter(x,[r[total] for r in rows],marker="D",s=23,color="#20252b",
               label="Soma dos componentes",zorder=5)
    if any(key == "oil_pp" for key, _, _ in parts):
        for i, r in enumerate(rows):
            if r["expanded_with_subsidy_2025_pp"] is not None:
                ax.scatter([i], [r["expanded_with_subsidy_2025_pp"]], marker="*", s=85,
                           color="#ce503a", label="Mais subsídio residual hipotético (2025)", zorder=6)
    ax.axhline(0,color="#424b56",lw=.9)
    ax.set_xticks(x,[str(r["year"]) for r in rows],rotation=45 if len(rows)>15 else 0)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:.2f}".replace(".",",")))
    ax.set(title=title,ylabel="p.p. do PIB efetivo")
    ax.grid(axis="y",alpha=.2);ax.set_axisbelow(True)
    handles,labels=ax.get_legend_handles_labels()
    fig.legend(handles,labels,loc="lower center",bbox_to_anchor=(.5,.065),ncol=4,frameon=False)
    fig.text(.5,.018,"Positivo indica expansão. Crédito em cenário, com transmissão assumida. Barras mostram contribuições com sinais separados.",ha="center",fontsize=9)
    fig.savefig(OUT/(name+".png"),dpi=140)
    fig.savefig(OUT/(name+".svg"),metadata={"Date":None})
    plt.close(fig)


def footprint_plot(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,1,figsize=(12,8),layout="constrained")
    o=[r for r in rows if r["tax_expenditure_pct_gdp"] is not None]
    years=[r["year"] for r in o]
    for offset,key,label,color in [(-.25,"tax_expenditure_pct_gdp","Gastos tributários","#367a9b"),
                      (0,"financial_subsidy_pct_gdp","Subsídios financeiros","#26877d"),
                      (.25,"credit_subsidy_pct_gdp","Subsídios creditícios","#c18a39")]:
        axes[0].bar([y+offset for y in years],[r[key] for r in o],width=.24,label=label,color=color)
    axes[0].set_xticks(years[::2])
    axes[0].set(title="OSU | custos anuais publicados",ylabel="% do PIB")
    axes[0].axvline(2025,ls=":",color="gray",label="Revisão metodológica do crédito")
    axes[0].legend(frameon=False,ncol=2)
    g=[r for r in rows if r["guarantees_net_cash_pct_gdp"] is not None]
    axes[1].bar([r["year"] for r in g],[r["guarantees_net_cash_pct_gdp"] for r in g],color="#26877d")
    axes[1].set(title="Garantias da União | pagamentos menos recuperações",ylabel="% do PIB",
                xticks=[r["year"] for r in g])
    for ax in axes:
        ax.grid(axis="y",alpha=.2);ax.set_axisbelow(True)
    fig.supxlabel("Custos e fluxos de caixa para monitoramento. Os valores não são parcelas adicionais do impulso.",fontsize=9)
    fig.savefig(OUT/"quasi_fiscal_footprint.png",dpi=140)
    fig.savefig(OUT/"quasi_fiscal_footprint.svg",metadata={"Date":None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    rows=calculate()
    base.write(OUT/"annual_components.csv",rows)
    footprint_rows=footprint()
    base.write(OUT/"quasi_fiscal_footprint.csv",footprint_rows)
    core=[r for r in rows if r["core_total_pp"] is not None]
    oil=[r for r in rows if r["expanded_total_pp"] is not None]
    recent=[r for r in oil if r["year"]>=2022]
    make_bars(core,"core_1998_2025","Orçamento e crédito BNDES | 1998–2025",CORE_PARTS,"core_total_pp")
    make_bars(oil,"expanded_2010_2025","Orçamento, petróleo e crédito BNDES | 2010–2025",PARTS,"expanded_total_pp")
    make_bars(recent,"recent_2022_2025","Composição ampliada | 2022–2025",PARTS,"expanded_total_pp")
    footprint_plot(footprint_rows)


if __name__=="__main__":
    main()
