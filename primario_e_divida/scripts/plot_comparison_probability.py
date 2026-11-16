#!/usr/bin/env python3
"""Compare three debt exercises and invert the stochastic model for primary balances."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from run_models import ROOT, INPUTS, deterministic, constant_primary, write_csv


def tidy(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#A8B1BB")
    ax.tick_params(labelsize=11, length=0, pad=8)
    ax.grid(axis="y", color="#E3E7EB", linewidth=.7)
    ax.set_axisbelow(True)


def pt(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", type=int, default=2030)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    figures = args.output_dir / "figures" if args.output_dir else ROOT / "figures"
    results = args.output_dir / "results" if args.output_dir else ROOT / "data" / "results"
    figures.mkdir(parents=True, exist_ok=True)
    results.mkdir(parents=True, exist_ok=True)
    meta = json.loads((INPUTS / "metadata.json").read_text())
    a = np.genfromtxt(INPUTS / "assumptions.csv", delimiter=",", names=True)
    shocks = np.loadtxt(INPUTS / "shocks.csv", delimiter=",", skiprows=1)
    years = a["year"].astype(int)
    if args.horizon not in years:
        raise ValueError("Horizon must be within the archived years.")
    t = int(np.flatnonzero(years == args.horizon)[0]) + 1
    d0 = meta["initial_debt_ratio"]
    primary = a["primary_public_sector_ratio"] + (a["additional_revenue_brl_bn"] - a["extra_pressure_brl_bn"]) / a["nominal_gdp_brl_bn"]
    other = a["other_debt_flows_ratio"]
    simple_factor = (1 + a["constant_nominal_cost"]) / (1 + a["nominal_gdp_growth"])
    curve_factor = (1 + a["curve_nominal_cost"]) / (1 + a["nominal_gdp_growth"])
    simple = deterministic(simple_factor, primary, other, d0)[0]
    curve = deterministic(curve_factor, primary, other, d0)[0]
    factors = curve_factor[None, :] * np.exp(shocks)
    paths = np.empty_like(factors)
    prev = np.full(factors.shape[0], d0)
    for k in range(len(years)):
        prev = factors[:, k] * prev - primary[k] + other[k]
        paths[:, k] = prev
    quantiles = np.quantile(paths, [.1, .5, .9], axis=0)
    reference = np.load(INPUTS / "reference_results.npz")
    errors = {name: float(np.max(np.abs(reference[name] - x))) for name, x in
              [("simple", simple), ("curve", curve), ("stochastic_paths", paths), ("quantiles", quantiles)]}
    assert max(errors.values()) < 1e-10, errors

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    x = np.r_[years[0] - 1, years]
    s, c, m = [np.r_[d0, v] * 100 for v in [simple, curve, quantiles[1]]]
    low, high = [np.r_[d0, v] * 100 for v in [quantiles[0], quantiles[2]]]
    fig, ax = plt.subplots(figsize=(11.2, 6.4))
    fig.text(.095, .94, "Dinâmica da dívida nos três exercícios", fontsize=19, weight="bold", color="#19354B")
    fig.text(.095, .895, "Dívida bruta do governo geral (% do PIB) | premissas de 9/11/2026", fontsize=11.5, color="#59636E")
    band = ax.fill_between(x, low, high, color="#E5E1EF", alpha=.78, label="Faixa P10–P90 do estocástico")
    ls = ax.plot(x, s, color="#087E8B", linewidth=2.5, marker="o", markersize=4,
                 label=f"Custo constante — {pt(s[-1])}% em 2036")[0]
    lc = ax.plot(x, c, color="#C66B30", linewidth=2.5, linestyle="--", marker="s", markersize=4,
                 label=f"Curva e vencimentos — {pt(c[-1])}%")[0]
    lm = ax.plot(x, m, color="#554284", linewidth=2.5, linestyle=(0, (5, 2, 1, 2)), marker="D", markersize=4,
                 label=f"Estocástico: mediana — {pt(m[-1])}%")[0]
    ax.annotate("82,5", (x[0], 100*d0), xytext=(8, -18), textcoords="offset points", fontsize=11, color="#19354B")
    ax.set_xlim(x[0] - .1, x[-1] + .15)
    ax.set_xticks(x)
    ax.set_ylim(70, 230)
    ax.set_yticks(np.arange(80, 231, 20))
    ax.legend(handles=[ls, lc, lm, band], loc="upper left", frameon=False, fontsize=10.5, labelspacing=.65)
    tidy(ax)
    fig.subplots_adjust(left=.095, right=.97, bottom=.21, top=.84)
    fig.text(.095, .095, "Mesma trajetória de primário nos três modelos; inclui pressão ilustrativa de R$40 bi em 2027 e exclui ganhos do PLP.", fontsize=9.3, color="#59636E")
    fig.text(.095, .055, "Fonte: planilha original e reprodução em Python. Cenários condicionais; juros e crescimento não reagem ao ajuste fiscal.", fontsize=9.3, color="#59636E")
    fig.savefig(figures / "divida_tres_exercicios.png", dpi=190, facecolor="white")
    plt.close(fig)
    write_csv(results / "debt_comparison.csv", ["year", "constant_cost_pct_gdp", "curve_pct_gdp", "stochastic_median_pct_gdp", "stochastic_p10_pct_gdp", "stochastic_p90_pct_gdp"], zip(x, s, c, m, low, high))

    targets = [.70, .80, d0, .90]
    probabilities = [.5, .8, .9]
    colors = ["#C66B30", "#173F5F", "#7750A0", "#087E8B"]
    required = {target: constant_primary(factors[:, :t], other[:t], d0, target) for target in targets}
    rows, validation = [], []
    for target in targets:
        for probability in probabilities:
            surplus = float(np.quantile(required[target], probability, method="inverted_cdf"))
            terminal = np.full(len(paths), d0)
            for k in range(t):
                terminal = factors[:, k] * terminal - surplus + other[k]
            attained = float(np.mean(terminal <= target + 1e-12))
            assert attained + 1e-12 >= probability
            # Verify the inversion on a grid, independently through debt recursion.
            validation.append({"target": target, "probability": probability, "attained": attained})
            rows.append([args.horizon, target, probability, surplus, attained])
        for surplus in [0, .02, .05, .08, .12]:
            terminal = np.full(len(paths), d0)
            for k in range(t): terminal = factors[:, k] * terminal - surplus + other[k]
            assert abs(np.mean(terminal <= target + 1e-12) - np.mean(required[target] <= surplus + 1e-12)) < 1e-12
    write_csv(results / f"primary_probability_targets_{args.horizon}.csv", ["year", "debt_target_ratio", "target_probability", "constant_primary_surplus_ratio", "attained_probability"], rows)
    grid = np.linspace(0, .125, 501)
    curve_rows = [[p, *[float(np.mean(required[target] <= p)) for target in targets]] for p in grid]
    write_csv(results / f"primary_probability_curve_{args.horizon}.csv", ["constant_primary_surplus_ratio", *[f"prob_debt_le_{target*100:g}_pct_gdp" for target in targets]], curve_rows)

    fig, ax = plt.subplots(figsize=(11.2, 6.7))
    fig.text(.095, .94, f"Quanto primário é necessário para atingir a meta de dívida?", fontsize=17.3, weight="bold", color="#19354B")
    fig.text(.095, .895, f"Probabilidade simulada de dívida/PIB em {args.horizon} igual ou inferior ao nível indicado", fontsize=11.5, color="#59636E")
    for target, color in zip(targets, colors):
        thresholds = np.sort(required[target]) * 100
        xx = np.unique(np.r_[0, thresholds[(thresholds >= 0) & (thresholds <= 12.5)], 12.5])
        yy = np.searchsorted(thresholds, xx, side="right") / len(thresholds) * 100
        label = f"{pt(target*100, 0 if target != d0 else 1)}% do PIB"
        if target == d0: label += " (nível inicial)"
        ax.step(xx, yy, where="post", color=color, linewidth=2.3, label=label)
    ax.axhline(80, color="#8A939B", linestyle=(0, (3, 3)), linewidth=.9)
    p80 = float(np.quantile(required[.8], .8, method="inverted_cdf")) * 100
    ax.scatter([p80], [80], color="#173F5F", s=50, zorder=6, edgecolors="white", linewidths=1)
    ax.vlines(p80, 0, 80, color="#7C8C99", linestyle=(0, (3, 3)), linewidth=.9)
    ax.set_xlim(0, 12.5); ax.set_ylim(0, 100)
    ax.set_xticks([0, 2, 4, 6, p80, 10, 12])
    ax.set_xticklabels(["0", "2", "4", "6", pt(p80, 2), "10", "12"])
    ax.set_yticks(np.arange(0, 101, 20))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, pos: f"{v:.0f}%"))
    ax.set_xlabel(f"Superávit primário constante em {years[0]}–{args.horizon} (% do PIB por ano)", labelpad=12)
    ax.legend(title=f"Meta de dívida em {args.horizon}", loc="upper left", frameon=True, facecolor="white", edgecolor="white", framealpha=1, fontsize=10.2, title_fontsize=10.3)
    tidy(ax)
    fig.subplots_adjust(left=.095, right=.97, bottom=.25, top=.84)
    fig.text(.095, .12, f"O superávit substitui o primário original em {years[0]}–{args.horizon}; a pressão de R$40 bi não é adicionada novamente.", fontsize=9.3, color="#59636E")
    fig.text(.095, .08, "Fonte: 2.000 trajetórias do modelo reduzido. Dívida inicial: 82,5% do PIB. Juros e crescimento exógenos.", fontsize=9.3, color="#59636E")
    fig.text(.095, .04, "Probabilidades condicionais às premissas e aos choques históricos; alcançar a meta final não implica cumpri-la em todos os anos.", fontsize=9.3, color="#59636E")
    fig.savefig(figures / f"primario_probabilidade_divida_{args.horizon}.png", dpi=190, facecolor="white")
    plt.close(fig)
    checks = {"horizon":args.horizon, "simulations":len(paths), "workbook_max_abs_errors":errors, "probability_inversion_checked":True, "threshold_checks":validation}
    (results / f"comparison_probability_validation_{args.horizon}.json").write_text(json.dumps(checks, indent=2)+"\n")
    print(json.dumps({"figures":str(figures), "results":str(results), "thresholds":rows, "max_workbook_error":max(errors.values())}, indent=2))


if __name__ == "__main__":
    main()
