"""Synthetic fixtures only: tests do not create empirical benchmark outputs."""
import argparse
import csv
import hashlib
import importlib.util
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/benchmark_bcb.py"
SPEC = importlib.util.spec_from_file_location("benchmark_bcb", SCRIPT)
model = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(model)


def synthetic_series(n=100):
    start = model.month_number("2010-01")
    values, previous = {}, -2.0
    for index in range(n):
        previous = 0.2 + 0.85 * previous + 0.1 * np.sin(index)
        values[start + index] = float(previous)
    return values


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def write_panel(self, rows=None):
        if rows is None:
            rows = [{"month": model.month_label(month), model.TARGETS["primary"]["column"]: value,
                     model.TARGETS["nominal"]["column"]: value - 6.0}
                    for month, value in synthetic_series().items()]
        path = self.root / "synthetic_bcb.csv"
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        return path

    def args(self, path, out="synthetic_results", as_of="2020-01-01"):
        return argparse.Namespace(bcb=str(path), out=str(self.root / out), as_of=as_of)

    def test_calendar_lag_does_not_compress_absence_or_replace_it_by_zero(self):
        january = model.month_number("2020-01")
        series = {january: 1.0, january + 1: None, january + 2: 3.0,
                  january + 3: 0.0, january + 4: 5.0}
        data = model.lagged(series)
        np.testing.assert_array_equal(data, [[january + 3, 3.0, 0.0], [january + 4, 0.0, 5.0]])

    def test_current_and_future_outcomes_cannot_change_current_prediction(self):
        series = synthetic_series()
        original, _ = model.expanding_holdout(model.lagged(series))
        first_test = model.month_number(original[0]["month"])
        revised = {month: value + (1000 if month >= first_test else 0) for month, value in series.items()}
        changed, _ = model.expanding_holdout(model.lagged(revised))
        self.assertEqual(original[0]["ar1"], changed[0]["ar1"])
        self.assertEqual(original[0]["persistence"], changed[0]["persistence"])
        self.assertNotEqual(original[0]["actual"], changed[0]["actual"])
        for row in original:
            self.assertLess(row["train_last"], row["month"])
            self.assertEqual(model.month_number(row["lag_month"]), model.month_number(row["month"]) - 1)
            self.assertGreaterEqual(row["train_n"], 60)
        self.assertEqual(original[-1]["train_n"] - original[0]["train_n"], 23)

    def test_holdout_requires_24_contiguous_months_and_60_prior_pairs(self):
        series = synthetic_series()
        series.pop(max(series) - 3)
        with self.assertRaisesRegex(ValueError, "contínuos"):
            model.expanding_holdout(model.lagged(series))
        with self.assertRaisesRegex(ValueError, "60 pares"):
            model.expanding_holdout(model.lagged(synthetic_series(84)))
        rows, _ = model.expanding_holdout(model.lagged(synthetic_series(85)))
        self.assertEqual(rows[0]["train_n"], 60)

    def test_empty_fiscal_cell_stays_missing_and_cutoff_excludes_partial_month(self):
        primary, nominal = (spec["column"] for spec in model.TARGETS.values())
        path = self.write_panel([{"month": "2020-01", primary: "", nominal: "-7"},
                                 {"month": "2020-02", primary: "9", nominal: "8"}])
        panel, source = model.load_panel(path, date(2020, 2, 15))
        self.assertIsNone(panel[model.month_number("2020-01")]["primary"])
        self.assertEqual(len(panel), 1)
        self.assertEqual(source["months_excluded_after_cutoff"], ["2020-02"])

    def test_bad_numeric_duplicate_month_and_wrong_columns_rejected(self):
        primary, nominal = (spec["column"] for spec in model.TARGETS.values())
        row = {"month": "2020-01", primary: "2", nominal: "-6"}
        for changes in ({primary: "NaN"}, {primary: "1,23"}, {"month": "2020-13"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                model.load_panel(self.write_panel([dict(row, **changes)]), date(2020, 2, 1))
        with self.assertRaisesRegex(ValueError, "duplicado"):
            model.load_panel(self.write_panel([row, row]), date(2020, 2, 1))
        with self.assertRaisesRegex(ValueError, "Cabeçalho"):
            model.load_panel(self.write_panel([{"month": "2020-01", "wrong_series": "1"}]), date(2020, 2, 1))

    def test_series_codes_signs_provenance_coverage_and_forecast_horizon(self):
        path = self.write_panel()
        args = self.args(path)
        summary = model.run(args)
        out = Path(args.out)
        self.assertEqual({p.name for p in out.iterdir()}, {"summary.json", "coefficients.csv", "holdout.csv", "forecasts.csv"})
        self.assertEqual(summary["inputs"]["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(summary["implementation_sha256"]["benchmark_bcb.py"], hashlib.sha256(SCRIPT.read_bytes()).hexdigest())
        self.assertEqual(summary["models"]["primary"]["sgs_code"], 5783)
        self.assertEqual(summary["models"]["nominal"]["sgs_code"], 5717)
        self.assertFalse(summary["siga_used"])
        self.assertEqual(summary["balance_sign"], "surplus_positive")
        self.assertEqual(summary["models"]["primary"]["observed"]["n"], 100)
        self.assertEqual(summary["models"]["primary"]["estimation"]["n"], 99)
        self.assertEqual(summary["models"]["primary"]["estimation"]["first"], "2010-02")
        self.assertEqual(summary["models"]["primary"]["holdout"]["ar1"]["n"], 24)
        with (out / "forecasts.csv").open(newline="") as handle:
            forecasts = list(csv.DictReader(handle))
        self.assertEqual(len(forecasts), 4)
        for row in forecasts:
            self.assertEqual(model.month_number(row["month"]) - model.month_number(row["origin_month"]), 1)
            if row["model"] == "persistence":
                latest = synthetic_series()[max(synthetic_series())] - (6 if row["target"] == "nominal" else 0)
                self.assertEqual(float(row["predicted_balance_12m_pct_gdp"]), latest)
        saved = json.loads((out / "summary.json").read_text())
        self.assertEqual(saved["forecast_month"], "2018-05")

    def test_descriptive_r_squared_and_persistence_skill_are_distinct(self):
        rows, scores = model.expanding_holdout(model.lagged(synthetic_series()))
        errors_ar1 = np.asarray([row["actual"] - row["ar1"] for row in rows])
        errors_persistence = np.asarray([row["actual"] - row["persistence"] for row in rows])
        self.assertAlmostEqual(scores["ar1_skill_relative_to_persistence"],
                               1 - float(errors_ar1 @ errors_ar1) / float(errors_persistence @ errors_persistence))
        self.assertIn("r_squared_descriptive", scores["ar1"])

    def test_failed_coverage_or_future_cutoff_creates_no_output(self):
        path = self.write_panel()
        future = self.args(path, as_of="9999-12-31")
        with self.assertRaisesRegex(ValueError, "futuro"):
            model.run(future)
        self.assertFalse(Path(future.out).exists())
        with path.open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        rows[-1][model.TARGETS["nominal"]["column"]] = ""
        args = self.args(self.write_panel(rows))
        with self.assertRaisesRegex(ValueError, "divergem"):
            model.run(args)
        self.assertFalse(Path(args.out).exists())

    def test_existing_output_never_overwritten(self):
        args = self.args(self.write_panel())
        out = Path(args.out)
        out.mkdir()
        marker = out / "existing.txt"
        marker.write_text("keep")
        with self.assertRaisesRegex(ValueError, "não são sobrescritos"):
            model.run(args)
        self.assertEqual(marker.read_text(), "keep")
        self.assertEqual(list(out.iterdir()), [marker])


if __name__ == "__main__":
    unittest.main()
