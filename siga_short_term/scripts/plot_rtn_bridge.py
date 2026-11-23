#!/usr/bin/env python3
"""Figura RTN/BCB: saldos observados e RMSE de modelos defasados.

Lê somente as saídas já estimadas; não estima modelos nem modifica as bases.
Requer matplotlib e numpy. Produz PNG e SVG com os mesmos três painéis.
"""
import argparse
import csv
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(__file__).resolve().parents[1]
MODELS = ("persistence", "ar1", "ar1_rtn_balance_lagged")
MODEL_LABELS = ("Persistência", "AR(1)", "AR(1) + primário RTN defasado")
COLORS = {"rtn": "#C75519", "primary": "#126A9C", "nominal": "#237E70",
          "gray": "#8D99A5", "text": "#202C38", "grid": "#DCE2E7"}
MONTHS = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")


def month_label(value):
    stamp = datetime.strptime(value, "%Y-%m")
    return f"{MONTHS[stamp.month - 1]}/{stamp.year}"


def serial(value):
    stamp = datetime.strptime(value, "%Y-%m")
    return stamp.year * 12 + stamp.month - 1


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def finite(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Valor ausente ou não finito na entrada da figura")
    return number


def load_inputs(directory):
    summary = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
    if (summary["unit"] != "percent_gdp_accumulated_12m"
            or summary["balance_sign"] != "surplus_positive"):
        raise ValueError("Unidade ou sinal incompatível com os rótulos da figura")
    sample, holdout = read_csv(directory / "sample.csv"), read_csv(directory / "holdout.csv")
    periods = [row["month"] for row in sample]
    indexes = [serial(month) for month in periods]
    if not indexes or indexes != list(range(indexes[0], indexes[-1] + 1)):
        raise ValueError("A série deve conter meses ordenados, únicos e contínuos")
    if (len(sample), periods[0], periods[-1]) != (
            summary["sample"]["n"], summary["sample"]["first"], summary["sample"]["last"]):
        raise ValueError("Cobertura da amostra diverge do resumo")
    observed = {field: np.asarray([finite(row[field]) for row in sample]) for field in (
        "rtn_balance_12m_pct_gdp", "primary_balance_12m_pct_gdp", "nominal_balance_12m_pct_gdp")}
    validation = summary["holdout"]
    first, last = serial(validation["first"]), serial(validation["last"])
    if validation["months"] != 24 or last - first + 1 != 24:
        raise ValueError("Esta figura exige avaliação em 24 meses consecutivos")
    rmse = {}
    for target in ("primary", "nominal"):
        for model in MODELS:
            rows = [row for row in holdout if row["target"] == target and row["model"] == model]
            if [serial(row["month"]) for row in rows] != list(range(first, last + 1)):
                raise ValueError(f"Meses da avaliação divergem para {target}/{model}")
            if any(row["availability"] != "lagged_revised_forecast" for row in rows):
                raise ValueError("Painel de previsão recebeu um modelo contemporâneo")
            value = math.sqrt(sum((finite(row["actual"]) - finite(row["predicted"])) ** 2 for row in rows) / 24)
            if not math.isclose(value, validation["targets"][target][model]["rmse"], rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError("RMSE do CSV diverge do resumo")
            rmse[target, model] = value
    return summary, periods, observed, rmse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=ROOT / "data/regression_rtn/2026-11-23")
    parser.add_argument("--out-prefix", type=Path, default=ROOT / "figures/rtn_bridge_2026-11-23")
    args = parser.parse_args()
    summary, periods, observed, rmse = load_inputs(args.input_dir)
    dates = [datetime.strptime(month, "%Y-%m") for month in periods]
    holdout = summary["holdout"]
    evaluation_period = f"{month_label(holdout['first'])}–{month_label(holdout['last'])}"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.labelcolor": COLORS["text"], "text.color": COLORS["text"],
                         "xtick.color": COLORS["text"], "ytick.color": COLORS["text"],
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#B8C2CA", "axes.titleweight": "semibold",
                         "svg.hashsalt": "rtn_bridge_2026-11-23", "svg.fonttype": "none"})
    fig = plt.figure(figsize=(14.6, 10.2), facecolor="white")
    grid = fig.add_gridspec(2, 2, left=0.075, right=0.965, top=0.845,
                           bottom=0.20, hspace=0.57, wspace=0.17,
                           height_ratios=(1.20, 1.0))
    axes = [fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1])]
    fig.text(0.075, 0.955, "Governo Central: ponte RTN–BCB", fontsize=21, weight="semibold")
    fig.text(0.075, 0.916, "Saldos em 12 meses e capacidade de previsão com informação defasada", fontsize=13)
    fig.text(0.965, 0.955, "23 NOV 2026", fontsize=10, color="#627282", ha="right")

    ymin = math.floor(min(float(values.min()) for values in observed.values()) / 2) * 2 - 0.7
    ymax = math.ceil(max(float(values.max()) for values in observed.values()) / 2) * 2 + 0.5
    titles = ("A. Resultado primário", "B. Primário RTN e resultado nominal BCB")
    series = (("primary", "Primário BCB"), ("nominal", "Nominal BCB"))
    for ax, title, (target, label) in zip(axes, titles, series):
        ax.set_title(title, loc="left", fontsize=12, pad=16)
        ax.axvspan(datetime.strptime(holdout["first"], "%Y-%m"), dates[-1], color="#E9EDF0", zorder=0)
        ax.axhline(0, color="#7F8D99", linewidth=0.85, linestyle=(0, (3, 3)), zorder=1)
        ax.plot(dates, observed["rtn_balance_12m_pct_gdp"], color=COLORS["rtn"],
                linewidth=1.8, label="Primário RTN", zorder=3)
        ax.plot(dates, observed[f"{target}_balance_12m_pct_gdp"], color=COLORS[target],
                linewidth=1.65, linestyle=(0, (4, 1.5)) if target == "primary" else "-",
                label=label, zorder=4)
        ax.set_ylim(ymin, ymax)
        ax.set_xlim(dates[0], dates[-1])
        ax.set_ylabel("Saldo em 12 meses (% do PIB)")
        ax.yaxis.set_major_locator(MultipleLocator(4))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}".replace("-", "−")))
        ax.xaxis.set_major_locator(mdates.YearLocator(5))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.grid(axis="y", color=COLORS["grid"], linewidth=0.65, zorder=0)
        ax.tick_params(axis="both", labelsize=10, length=3)
        ax.legend(loc="lower left", frameon=False, fontsize=10, handlelength=2.5)

    bars = fig.add_subplot(grid[1, :])
    bars.set_title(f"C. Erro de previsão em 24 meses reservados · {evaluation_period}",
                   loc="left", fontsize=12, pad=47)
    centers, width = np.array([0.0, 1.0]), 0.22
    for offset, model, label, color in zip((-width, 0, width), MODELS, MODEL_LABELS,
                                          (COLORS["gray"], COLORS["primary"], COLORS["rtn"])):
        values = [rmse[target, model] for target in ("primary", "nominal")]
        positions = centers + offset
        bars.barh(positions, values, height=0.18, color=color, label=label)
        for position, value in zip(positions, values):
            bars.text(value + 0.006, position, f"{value:.4f}".replace(".", ","),
                      va="center", fontsize=10, color=COLORS["text"])
    bars.set_yticks(centers, ["Primário\nBCB", "Nominal\nBCB"])
    bars.invert_yaxis()
    bars.set_xlim(0, max(rmse.values()) * 1.24)
    bars.xaxis.set_major_locator(MultipleLocator(0.1))
    bars.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.1f}".replace(".", ",")))
    bars.set_xlabel("RMSE (pontos percentuais do PIB) · menor é melhor", labelpad=10)
    bars.grid(axis="x", color=COLORS["grid"], linewidth=0.65)
    bars.set_axisbelow(True)
    bars.spines["left"].set_visible(False)
    bars.tick_params(axis="y", length=0, pad=10)
    bars.legend(loc="lower left", bbox_to_anchor=(-0.002, 1.025), ncol=3,
                frameon=False, fontsize=10, handlelength=1.4, columnspacing=2.4)

    primary_change = 100 * (rmse["primary", "ar1_rtn_balance_lagged"] / rmse["primary", "persistence"] - 1)
    nominal_change = 100 * (rmse["nominal", "ar1_rtn_balance_lagged"] / rmse["nominal", "persistence"] - 1)
    change = lambda value: f"{value:+.1f}%".replace(".", ",").replace("-", "−")
    fig.text(0.075, 0.107, "AR(1) + RTN defasado versus persistência: "
             f"RMSE {change(primary_change)} no primário e {change(nominal_change)} no nominal.",
             fontsize=11, weight="semibold")
    fig.text(0.075, 0.071, f"Fontes: STN/RTN e BCB/SGS. Amostra: {month_label(periods[0])}–{month_label(periods[-1])}. "
             "Superávit positivo. Faixa cinza: avaliação final.", fontsize=9.3, color="#566675")
    fig.text(0.075, 0.047, "RTN: primário acima da linha. BCB: resultados abaixo da linha. "
             "Previsões de um mês, estimação expansiva; dados históricos revisados.", fontsize=9.3, color="#566675")
    fig.text(0.075, 0.024, "A avaliação não reconstrói os vintages de divulgação. "
             "Os modelos contemporâneos não entram na comparação de previsão do painel C.", fontsize=9.3, color="#566675")

    args.out_prefix.parent.mkdir(parents=True, exist_ok=True)
    digest = {name: hashlib.sha256((args.input_dir / name).read_bytes()).hexdigest()
              for name in ("summary.json", "sample.csv", "holdout.csv")}
    description = "Fontes: Tesouro Nacional/RTN e Banco Central/SGS. " + json.dumps(digest, sort_keys=True)
    fig.savefig(args.out_prefix.with_suffix(".png"), dpi=210,
                metadata={"Title": "Governo Central: ponte RTN–BCB", "Description": description})
    fig.savefig(args.out_prefix.with_suffix(".svg"),
                metadata={"Title": "Governo Central: ponte RTN–BCB", "Description": description, "Date": None})
    plt.close(fig)
    print(json.dumps({"files": [str(args.out_prefix.with_suffix(ext)) for ext in (".png", ".svg")],
                      "sample_months": len(periods), "holdout_months": holdout["months"],
                      "rmse_change_vs_persistence_pct": {"primary": primary_change, "nominal": nominal_change}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
