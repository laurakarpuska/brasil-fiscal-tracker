import copy
import csv
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import estimate_nominal_debt as model


def bridge_example():
    return {"gdp_brl_million": 1200.0, "gdp_lag1_brl_million": 1000.0,
            "stock_lag1_brl_million": 600.0, "debt_lag1": 60.0,
            "known_previous11_nominal_balance_brl_million": -110.0,
            "fx_buy_eop": 5.2, "fx_buy_eop_lag1": 5.0, "fx_dlog": math.log(5.2/5.0)}


def synthetic_inputs():
    """Independent fiscal path with two sectors and a known future feature row."""
    origin = model.month_number("2010-01")
    bcb, debt, x = {}, {}, {}
    for j in range(-12, 101):
        month, gdp = origin+j, 10000.0+25*j
        fx = 4.5*math.exp(0.002*j+0.025*math.sin(0.71*j))
        bcb[month] = {"gdp_12m_brl_million": gdp}
        debt[month] = {"usd_brl_buy_eop": fx}
        for scope, base, phase in (("gc", 5500, 0.0), ("spc", 7000, 0.8)):
            nominal = -4.0 + 0.003*j + 0.3*math.sin(j*0.31+phase)
            flow = -gdp/300 + 3*math.cos(j*0.27+phase)
            stock = base + 22*j + 15*math.sin(j*0.51+phase)
            for unit, value in (("12m_pct_gdp", nominal), ("brl_million", flow)):
                bcb[month][f"{scope}_nominal_balance_{unit}"] = value if j < 100 else None
                bcb[month][f"{scope}_nfsp_nominal_{unit}"] = -value if j < 100 else None
            debt[month][f"{scope}_net_debt_brl_million"] = stock if j < 100 else None
            debt[month][f"{scope}_net_debt_pct_gdp"] = 100*stock/gdp if j < 100 else None
        if j >= -1:
            x[month] = {"x": 20+0.4*math.cos(j*0.37)}
    return origin, bcb, debt, x


class NominalDebtTests(unittest.TestCase):
    def test_bridge_converts_twelve_month_flow_and_uses_stock_once(self):
        out = model.bridge(bridge_example(), -12, 3)
        # Target12m=-144; preceding11=-110; monthly deficit=34.
        self.assertAlmostEqual(out["predicted_nominal_deficit_monthly_brl_million"], 34)
        self.assertAlmostEqual(out["predicted_adjustment_brl_million"], 36)
        self.assertAlmostEqual(out["predicted_stock_brl_million"], 670)
        self.assertAlmostEqual(out["predicted_debt_pct_gdp"], 100*670/1200)
        r = bridge_example(); r["stock_lag1_brl_million"] += 12
        changed = model.bridge(r, -12, 3)
        self.assertAlmostEqual(changed["predicted_stock_brl_million"]-out["predicted_stock_brl_million"], 12)

    def test_surplus_reduces_stock_and_decomposition_closes(self):
        row = bridge_example(); row["known_previous11_nominal_balance_brl_million"] = 10
        out = model.bridge(row, 2, 0)
        self.assertAlmostEqual(out["predicted_nominal_balance_monthly_brl_million"], 14)
        self.assertAlmostEqual(out["predicted_stock_brl_million"], 586)
        parts = out["prior_debt_ratio_official_pct"] + sum(out[k] for k in
                ("rounding_gap_vs_prior_official_pp", "gdp_denominator_contribution_pp",
                 "nominal_deficit_contribution_pp", "adjustment_contribution_pp"))
        self.assertAlmostEqual(parts, out["predicted_debt_pct_gdp"])

    def test_currency_scale_invariance(self):
        row = bridge_example(); original = model.bridge(row, -12, 3)
        for key in ("gdp_brl_million", "gdp_lag1_brl_million", "stock_lag1_brl_million",
                    "known_previous11_nominal_balance_brl_million"):
            row[key] *= 1000
        scaled = model.bridge(row, -12, 3)
        self.assertAlmostEqual(scaled["predicted_debt_pct_gdp"], original["predicted_debt_pct_gdp"])
        self.assertAlmostEqual(scaled["predicted_stock_brl_million"], original["predicted_stock_brl_million"]*1000)

    def test_calendar_gap_is_not_replaced_by_preceding_row(self):
        origin, bcb, debt, x = synthetic_inputs()
        bcb[origin+50]["gc_nominal_balance_brl_million"] = None
        with self.assertRaisesRegex(ValueError, "onze fluxos"):
            model.input_row(origin+55, "gc", bcb, debt, x)
        del x[origin+54]
        with self.assertRaisesRegex(ValueError, "defasagem"):
            model.input_row(origin+55, "spc", bcb, debt, x)

    def test_sector_features_and_stock_remain_separate(self):
        origin, bcb, debt, x = synthetic_inputs()
        gc = model.input_row(origin+80, "gc", bcb, debt, x)
        spc = model.input_row(origin+80, "spc", bcb, debt, x)
        self.assertEqual(gc["stock_lag1_brl_million"], debt[origin+79]["gc_net_debt_brl_million"])
        self.assertEqual(spc["stock_lag1_brl_million"], debt[origin+79]["spc_net_debt_brl_million"])
        self.assertNotEqual(gc["known_previous11_nominal_balance_brl_million"], spc["known_previous11_nominal_balance_brl_million"])
        self.assertNotEqual(model.bridge(gc, -4, 0)["predicted_debt_pct_gdp"], model.bridge(spc, -4, 0)["predicted_debt_pct_gdp"])

    def test_common_sample_and_forecast_ignore_current_outcomes(self):
        origin, bcb, debt, x = synthetic_inputs()
        sample, _ = model.prepare_sample(bcb, debt, x)
        self.assertEqual([r["month"] for r in sample["gc"]], [r["month"] for r in sample["spc"]])
        self.assertEqual(len(sample["gc"]), 100)
        future = model.input_row(origin+100, "gc", bcb, debt, x, observed=False)
        bcb[origin+100]["gc_nominal_balance_12m_pct_gdp"] = 999
        debt[origin+100]["gc_net_debt_brl_million"] = 1e9
        debt[origin+100]["gc_net_debt_pct_gdp"] = 9999
        self.assertEqual(future, model.input_row(origin+100, "gc", bcb, debt, x, observed=False))

    def test_holdout_never_trains_on_current_or_future_outcomes(self):
        origin, bcb, debt, x = synthetic_inputs()
        changed_bcb, changed_debt = copy.deepcopy(bcb), copy.deepcopy(debt)
        shock_month = origin+76  # First of24held-out months in100-observation sample.
        for k in range(shock_month, origin+100):
            for scope in model.SCOPES:
                changed_bcb[k][f"{scope}_nominal_balance_12m_pct_gdp"] += 2
                changed_debt[k][f"{scope}_net_debt_brl_million"] += 100
                changed_debt[k][f"{scope}_net_debt_pct_gdp"] += 1
        results = []
        with tempfile.TemporaryDirectory() as tmp:
            for i, (b, d) in enumerate(((bcb, debt), (changed_bcb, changed_debt))):
                out = Path(tmp)/str(i)
                args = SimpleNamespace(out=str(out), as_of="2026-11-23", forecast_month=None)
                with patch.object(model, "load_inputs", return_value=(b, d, x, {})):
                    model.run(args)
                with (out/"holdout.csv").open() as handle:
                    rows = list(csv.DictReader(handle))
                first = [r for r in rows if r["month"] == model.month_label(shock_month)]
                self.assertEqual(len(first), 20)
                self.assertTrue(all(r["train_last"] < r["month"] and int(r["train_n"]) == 76 for r in first))
                results.append({(r["scope"],r["target"],r["model"]):float(r["predicted_pct_gdp"]) for r in first})
        for key in results[0]:
            self.assertAlmostEqual(results[0][key], results[1][key], places=11)

    def test_manifest_rejects_swapped_debt_perimeter(self):
        with tempfile.TemporaryDirectory() as tmp:
            meta = {"panel":{"sha256":"same"},"series":[
                {"column":"usd_brl_buy_eop","code":3695},
                {"column":"gc_net_debt_brl_million","code":4478}, # Consolidatedstock wrongly labelledGC.
                {"column":"gc_net_debt_pct_gdp","code":4503},
                {"column":"spc_net_debt_brl_million","code":4478},
                {"column":"spc_net_debt_pct_gdp","code":4513}]}
            path=Path(tmp)/"manifest.json";path.write_text(json.dumps(meta))
            args=SimpleNamespace(as_of="2026-11-23",bcb="bcb",debt="debt",debt_manifest=str(path))
            with patch.object(model,"read_panel",side_effect=[({},{}),({}, {"sha256":"same"})]):
                with self.assertRaisesRegex(ValueError,"perímetros"):
                    model.load_inputs(args)


if __name__ == "__main__":
    unittest.main()
