"""Reproduce the debt sensitivity and check the historical figure bridge."""
import argparse
import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "fiscal_research"
INPUT = ROOT / "data/note_revision_inputs_20261228.json"
OUTPUT = ROOT / "results/note_revision_checks_20261228.json"


def calculate():
    d = json.loads(INPUT.read_text(encoding="utf-8"))
    with (REPO / "primario_e_divida/data/inputs/assumptions.csv").open(encoding="utf-8") as f:
        model = next(r for r in csv.DictReader(f) if r["year"] == "2027")
    debt = d["opening_debt_ratio"]
    growth = float(model["nominal_gdp_growth"])
    costs = [float(model[k]) for k in ("curve_nominal_cost", "constant_nominal_cost")]

    def stabilizer(cost, growth):
        return ((1 + cost) / (1 + growth) - 1) * debt + d["other_debt_flows_ratio"]

    central = [stabilizer(c, growth) for c in costs]
    grid = [stabilizer(c + dc, growth + dg)
            for c in costs
            for dc in (-d["cost_shift"], 0, d["cost_shift"])
            for dg in (-d["growth_shift"], 0, d["growth_shift"])]
    rows = json.loads((ROOT / "data/impulse_chart_2023_2025.json").read_text(encoding="utf-8"))
    for r in rows:
        if abs(sum(r[k] for k in ("observed", "activity", "oil", "nonrec")) - r["total"]) > 1e-8:
            raise ValueError("Historical impulse bridge does not close")
    return {"stabilizing_primary_pct_gdp": [100 * v for v in central],
            "gap_to_projected_primary_pp": [100 * (v - d["consolidated_primary_ratio"]) for v in central],
            "sensitivity_range_pct_gdp": [100 * min(grid), 100 * max(grid)],
            "historical_bridges_checked": len(rows)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = json.dumps(calculate(), indent=2, allow_nan=False) + "\n"
    if args.check:
        if OUTPUT.read_text(encoding="utf-8") != result:
            raise SystemExit("Archived revision checks differ")
    else:
        OUTPUT.write_text(result, encoding="utf-8")
