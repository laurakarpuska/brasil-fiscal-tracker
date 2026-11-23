"""Synthetic fixtures only; validate calendar, information sets, and accounting."""
import argparse
import csv
import hashlib
import importlib.util
import json
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/estimate_rtn_bridge.py"
SPEC = importlib.util.spec_from_file_location("estimate_rtn_bridge", SCRIPT)
model = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(model)


def fixture(n=96):
    start = model.month_number("2002-01")
    columns = ["gc_primary_balance_12m_pct_gdp", "gc_nominal_balance_12m_pct_gdp"]
    rtn, bcb = {}, {}
    for index in range(n):
        month = start + index
        gross = Decimal(str(round(200 + index + 10 * np.sin(index / 3), 2)))
        sharing = Decimal(str(round(30 + 5 * np.cos(index / 5), 2)))
        expense = Decimal(str(round(140 + index / 2 + 10 * np.sin(index / 7), 2)))
        values = (gross, sharing, gross - sharing, expense, gross - sharing - expense)
        rtn[month] = dict(zip(model.RTN_FIELDS[1:], map(float, values)))
        primary = 2.8 + 0.2 * np.sin(index / 4) - 0.004 * index
        bcb[month] = {columns[0]: primary, columns[1]: primary - 4 + 0.1 * np.cos(index / 5),
                      "gdp_12m_brl_million": 10000 + 20 * index}
    return rtn, bcb, columns


class RtnBridgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def write_csv(self, name, rows):
        path = self.root / name
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        return path

    def inputs(self):
        rtn, bcb, _ = fixture()
        path = self.write_csv("synthetic_rtn.csv", [{"month": model.month_label(month), **row} for month, row in rtn.items()])
        bcb_path = self.write_csv("synthetic_bcb.csv", [{"month": model.month_label(month), **row} for month, row in bcb.items()])
        manifest = dict(model.EXPECTED_METADATA, columns=list(model.RTN_FIELDS),
                        observation_start="2002-01", observation_end="2009-12", row_count=96,
                        data_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), identity_tolerance_brl_mn=0.000001,
                        source_url="https://example.invalid/synthetic_fixture", source_sha256="0" * 64,
                        retrieved_at_utc="2020-01-01T00:00:00+00:00")
        manifest_path = self.root / "synthetic_manifest.json"
        manifest_path.write_text(json.dumps(manifest))
        return path, manifest_path, bcb_path

    def args(self, paths, suffix="results"):
        return argparse.Namespace(rtn=str(paths[0]), manifest=str(paths[1]), bcb=str(paths[2]),
                                  out=str(self.root / suffix), as_of="2020-01-01")

    def test_common_calendar_sample_and_lagged_gdp(self):
        rtn, bcb, columns = fixture()
        data = model.prepare_sample(rtn, bcb, columns)
        self.assertEqual(len(data), 84)
        self.assertEqual(model.month_label(int(data[0, 0])), "2003-01")
        month = int(data[0, 0])
        balance = model.RTN_FIELDS[5]
        current = 100 * sum(rtn[m][balance] for m in range(month - 11, month + 1)) / bcb[month]["gdp_12m_brl_million"]
        previous = 100 * sum(rtn[m][balance] for m in range(month - 12, month)) / bcb[month - 1]["gdp_12m_brl_million"]
        self.assertAlmostEqual(data[0, 3], current)
        self.assertAlmostEqual(data[0, 4], previous)
        np.testing.assert_array_equal(data[0, 7:9], [bcb[month][column] for column in columns])
        np.testing.assert_array_equal(data[0, 9:11], [bcb[month - 1][column] for column in columns])

    def test_missing_calendar_month_is_not_compressed(self):
        rtn, bcb, columns = fixture()
        missing = min(rtn) + 20
        del rtn[missing]
        data = model.prepare_sample(rtn, bcb, columns)
        self.assertEqual(len(data), 71)
        self.assertTrue(set(range(missing, missing + 13)).isdisjoint(set(data[:, 0].astype(int))))
        bcb[missing + 15][columns[0]] = None
        data = model.prepare_sample(rtn, bcb, columns)
        self.assertNotIn(missing + 15, data[:, 0])
        self.assertNotIn(missing + 16, data[:, 0])

    def test_recovers_known_dynamic_coefficients_from_raw_monthly_flows(self):
        rtn, bcb, columns = fixture()
        known = ((0.3, 0.7, 0.08, -0.10), (-0.4, 0.5, 0.04, -0.06))
        # Generate y independently from monthly cash flows and GDP, before using
        # the model's sample builder or design matrix.
        for month in range(min(rtn) + 11, max(rtn) + 1):
            gdp = bcb[month]["gdp_12m_brl_million"]
            revenue = 100 * sum(rtn[m]["net_revenue_brl_mn"] for m in range(month - 11, month + 1)) / gdp
            expenditure = 100 * sum(rtn[m]["primary_expenditure_brl_mn"] for m in range(month - 11, month + 1)) / gdp
            for column, (intercept, rho, beta_r, beta_g) in zip(columns, known):
                bcb[month][column] = intercept + rho * bcb[month - 1][column] + beta_r * revenue + beta_g * expenditure
        data = model.prepare_sample(rtn, bcb, columns)
        for offset, expected in enumerate(known):
            recovered, _, residuals = model.ols(model.design(data, offset, "ar1_rtn_components"),
                                               data[:, 7 + offset], data[:, 0], 11)
            np.testing.assert_allclose(recovered, expected, rtol=1e-9, atol=1e-9)
            self.assertLess(float(np.max(np.abs(residuals))), 1e-10)

    def test_holdout_same_months_and_no_current_or_future_y_learning(self):
        rtn, bcb, columns = fixture()
        data = model.prepare_sample(rtn, bcb, columns)
        original, score = model.holdout_evaluation(data)
        cutoff = model.month_number(score["first"])
        changed_bcb = {month: {key: value + (1000 if month >= cutoff and key in columns else 0)
                               for key, value in row.items()} for month, row in bcb.items()}
        changed, _ = model.holdout_evaluation(model.prepare_sample(rtn, changed_bcb, columns))
        first = [row for row in original if row["month"] == score["first"]]
        revised = [row for row in changed if row["month"] == score["first"]]
        self.assertEqual([row["predicted"] for row in first], [row["predicted"] for row in revised])
        self.assertNotEqual(first[0]["actual"], revised[0]["actual"])
        expected = {model.month_label(cutoff + index) for index in range(24)}
        for target in model.TARGETS:
            for name in model.AVAILABILITY:
                rows = [row for row in original if row["target"] == target and row["model"] == name]
                self.assertEqual({row["month"] for row in rows}, expected)
                if name in model.MODEL_TERMS:
                    self.assertEqual((rows[0]["train_n"], rows[-1]["train_n"]), (60, 83))
                    self.assertTrue(all(row["train_last"] < row["month"] for row in rows))

    def test_gap_persistence_preserves_constant_accounting_difference(self):
        data = model.prepare_sample(*fixture())
        for offset, gap in enumerate((0.2, -4.5)):
            data[:, 7 + offset] = data[:, 3] + gap
            data[:, 9 + offset] = data[:, 4] + gap
            np.testing.assert_allclose(model.benchmark_prediction(data, offset, "bridge_gap_persistence"), data[:, 7 + offset])
        # The exact constant-gap fixture deliberately makes y_lag and S_lag collinear.
        _, results = model.holdout_evaluation(model.prepare_sample(*fixture()))
        self.assertEqual(results["targets"]["primary"]["ar1_rtn_balance"]["comparison_benchmark"], "bridge_gap_persistence")
        self.assertEqual(results["targets"]["primary"]["ar1"]["comparison_benchmark"], "persistence")

    def test_future_gdp_does_not_enter_next_month_forecast(self):
        rtn, bcb, columns = fixture()
        data = model.prepare_sample(rtn, bcb, columns)
        betas = {(target, name): np.asarray([0.0, 1.0] + ([2.0] if name == "ar1_rtn_balance_lagged" else []))
                 for target in model.TARGETS for name in ("ar1", "ar1_rtn_balance_lagged")}
        forecasts = model.next_month_forecasts(data, betas, "2020-01-01")
        future = max(bcb) + 1
        bcb[future] = {columns[0]: None, columns[1]: None, "gdp_12m_brl_million": 999999999999}
        revised = model.next_month_forecasts(model.prepare_sample(rtn, bcb, columns), betas, "2020-01-01")
        self.assertEqual(forecasts, revised)
        self.assertEqual({row["model"] for row in forecasts}, {"ar1", "ar1_rtn_balance_lagged", "persistence"})
        self.assertTrue(all(row["month"] == "2010-01" and row["availability"] == model.LAGGED for row in forecasts))
        for row in forecasts:
            if row["model"] == "ar1_rtn_balance_lagged":
                self.assertEqual(row["rtn_balance_lag1_used"], data[-1, 3])

    def test_wrong_perimeter_hash_and_tolerance_are_rejected(self):
        paths = self.inputs()
        metadata = json.loads(paths[1].read_text())
        for change in ({"scope": "consolidated_public_sector"}, {"unit": "BRL_billion"},
                       {"accounting_basis": "below_the_line"}, {"data_sha256": "0" * 64},
                       {"identity_tolerance_brl_mn": 1}):
            paths[1].write_text(json.dumps(dict(metadata, **change)))
            with self.subTest(change=change), self.assertRaises(ValueError):
                model.run(self.args(paths))
            self.assertFalse(Path(self.args(paths).out).exists())

    def test_failed_identity_missing_cell_and_gap_rejected_with_matching_hash(self):
        for case in ("identity", "missing", "gap"):
            paths = self.inputs()
            with paths[0].open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            if case == "identity":
                rows[0][model.RTN_FIELDS[5]] = str(float(rows[0][model.RTN_FIELDS[5]]) + 0.01)
            elif case == "missing":
                rows[0][model.RTN_FIELDS[3]] = ""
            else:
                rows.pop(10)
            self.write_csv(paths[0].name, rows)
            metadata = json.loads(paths[1].read_text())
            metadata.update(data_sha256=hashlib.sha256(paths[0].read_bytes()).hexdigest(), row_count=len(rows))
            paths[1].write_text(json.dumps(metadata))
            with self.subTest(case=case), self.assertRaises(ValueError):
                model.run(self.args(paths))
            self.assertFalse(Path(self.args(paths).out).exists())

    def test_provenance_outputs_and_limited_forecast_models(self):
        paths = self.inputs()
        args = self.args(paths)
        summary = model.run(args)
        self.assertEqual(summary["sample"]["n"], 84)
        self.assertFalse(summary["siga_used"])
        self.assertEqual(summary["inputs"]["rtn"]["sha256"], hashlib.sha256(paths[0].read_bytes()).hexdigest())
        self.assertEqual(summary["inputs"]["rtn"]["manifest_sha256"], hashlib.sha256(paths[1].read_bytes()).hexdigest())
        self.assertEqual(summary["inputs"]["bcb"]["sha256"], hashlib.sha256(paths[2].read_bytes()).hexdigest())
        self.assertEqual(summary["implementation_sha256"]["estimate_rtn_bridge.py"], hashlib.sha256(SCRIPT.read_bytes()).hexdigest())
        self.assertEqual({p.name for p in Path(args.out).iterdir()},
                         {"summary.json", "coefficients.csv", "sample.csv", "fitted.csv", "holdout.csv", "forecasts.csv"})
        with (Path(args.out) / "forecasts.csv").open(newline="") as handle:
            forecasts = list(csv.DictReader(handle))
        self.assertEqual(len(forecasts), 6)
        with (Path(args.out) / "coefficients.csv").open(newline="") as handle:
            coefficients = list(csv.DictReader(handle))
        for target in model.TARGETS:
            self.assertEqual({row["term"] for row in coefficients if row["target"] == target and row["model"] == "ar1_rtn_components"},
                             {"intercept", "target_lag1", "rtn_net_revenue", "rtn_primary_expenditure"})
        with self.assertRaisesRegex(ValueError, "não são sobrescritos"):
            model.run(args)


if __name__ == "__main__":
    unittest.main()
