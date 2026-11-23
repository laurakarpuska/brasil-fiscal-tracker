"""Synthetic fixtures only; no published Ipea observation is manufactured."""
import argparse
import csv
import hashlib
import importlib.util
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/estimate_ipea_pilot.py"
SPEC = importlib.util.spec_from_file_location("estimate_ipea_pilot", SCRIPT)
model = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(model)


def fixture(n=96):
    start = model.month_number("2002-01")
    columns = ["gc_primary_balance_12m_pct_gdp", "gc_nominal_balance_12m_pct_gdp"]
    aggregates, bcb = {}, {}
    for index in range(n):
        month = start + index
        aggregates[month] = {"x": round(100 + index / 2 + 10 * np.sin(index / 3), 2)}
        primary = 2.8 + 0.2 * np.sin(index / 4) - 0.004 * index
        bcb[month] = {columns[0]: primary, columns[1]: primary - 4 + 0.1 * np.cos(index / 5),
                      "gdp_12m_brl_million": 10000 + 20 * index}
    return aggregates, bcb, columns


class IpeaPilotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def write(self, filename, rows):
        path = self.root / filename
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        return path

    def aggregate_rows(self):
        aggregates, _, _ = fixture()
        rows = []
        for month, row in aggregates.items():
            base, residual, financial = Decimal(str(row["x"])), Decimal("2.50"), Decimal("300.00")
            rows.append({"month": model.month_label(month), model.BASE: str(base), model.RESIDUAL: str(residual),
                         model.COMBINED: str(base + residual), model.FINANCIAL: str(financial),
                         model.TOTAL: str(base + residual + financial)})
        return rows

    def inputs(self):
        aggregate_path = self.write("synthetic_aggregates.csv", self.aggregate_rows())
        _, bcb, _ = fixture()
        bcb_path = self.write("synthetic_bcb.csv", [{"month": model.month_label(month), **row} for month, row in bcb.items()])
        return aggregate_path, bcb_path

    def args(self, aggregates, bcb, suffix="results", include_class7=False, as_of="2020-01-01"):
        return argparse.Namespace(aggregates=str(aggregates), bcb=str(bcb), out=str(self.root / suffix),
                                  include_class7=include_class7, as_of=as_of)

    def test_96_flows_produce_85_windows_without_resumming_bcb_targets(self):
        aggregates, bcb, columns = fixture()
        data = model.prepare_sample(aggregates, bcb, columns)
        self.assertEqual(len(data), 85)
        self.assertEqual(model.month_label(int(data[0, 0])), "2002-12")
        self.assertEqual(model.month_label(int(data[-1, 0])), "2009-12")
        first = int(data[0, 0])
        expected_x = 100 * sum(aggregates[month]["x"] for month in range(first - 11, first + 1)) / bcb[first]["gdp_12m_brl_million"]
        self.assertAlmostEqual(data[0, 1], expected_x)
        np.testing.assert_array_equal(data[0, 3:5], [bcb[first][column] for column in columns])
        np.testing.assert_array_equal(data[0, 5:7], [bcb[first - 1][column] for column in columns])

    def test_missing_source_month_invalidates_exactly_its_12_calendar_windows(self):
        aggregates, bcb, columns = fixture()
        missing = min(aggregates) + 20
        del aggregates[missing]
        data = model.prepare_sample(aggregates, bcb, columns)
        months = set(data[:, 0].astype(int))
        self.assertEqual(len(data), 73)
        self.assertTrue(set(range(missing, missing + 12)).isdisjoint(months))
        self.assertIn(missing - 1, months)
        self.assertIn(missing + 12, months)

    def test_target_and_lag_absence_remove_months_from_every_model(self):
        aggregates, bcb, columns = fixture()
        missing = min(aggregates) + 40
        bcb[missing][columns[0]] = None
        data = model.prepare_sample(aggregates, bcb, columns)
        self.assertEqual(len(data), 83)
        self.assertNotIn(missing, data[:, 0])
        self.assertNotIn(missing + 1, data[:, 0])
        for target in range(2):
            for name in model.MODELS:
                self.assertEqual(len(model.design(data, target, name)[0]), len(data))

    def test_holdout_has_identical_months_and_no_current_or_future_y_learning(self):
        aggregates, bcb, columns = fixture()
        data = model.prepare_sample(aggregates, bcb, columns)
        original, scores = model.expanding_holdout(data)
        cutoff = model.month_number("2008-01")
        changed_bcb = {month: {key: value + (1000 if month >= cutoff and key in columns else 0)
                               for key, value in row.items()} for month, row in bcb.items()}
        changed, _ = model.expanding_holdout(model.prepare_sample(aggregates, changed_bcb, columns))
        first_original = [row for row in original if row["month"] == "2008-01"]
        first_changed = [row for row in changed if row["month"] == "2008-01"]
        self.assertEqual([row["predicted"] for row in first_original], [row["predicted"] for row in first_changed])
        self.assertNotEqual(first_original[0]["actual"], first_changed[0]["actual"])
        self.assertEqual(scores["first"], "2008-01")
        self.assertEqual(scores["last"], "2009-12")
        expected_months = {model.month_label(cutoff + i) for i in range(24)}
        for target in model.TARGETS:
            for name in (*model.MODELS, "persistence"):
                rows = [row for row in original if row["target"] == target and row["model"] == name]
                self.assertEqual({row["month"] for row in rows}, expected_months)
                if name != "persistence":
                    self.assertEqual(rows[0]["train_n"], 61)
                    self.assertEqual(rows[-1]["train_n"], 84)
                    self.assertTrue(all(row["train_last"] < row["month"] for row in rows))

    def test_holdout_does_not_compress_a_gap(self):
        data = model.prepare_sample(*fixture())
        with self.assertRaisesRegex(ValueError, "contínuos"):
            model.expanding_holdout(np.delete(data, -3, axis=0))
        with self.assertRaisesRegex(ValueError, "60 observações"):
            model.expanding_holdout(data[2:])

    def test_class7_is_optional_and_class6_never_enters_regressor(self):
        rows = self.aggregate_rows()
        path = self.write("aggregates.csv", rows)
        base, _ = model.load_aggregates(path, date(2020, 1, 1))
        sensitivity, _ = model.load_aggregates(path, date(2020, 1, 1), True)
        for month in base:
            self.assertAlmostEqual(sensitivity[month]["x"] - base[month]["x"], 2.5)
        rows[0][model.FINANCIAL] = str(Decimal(rows[0][model.FINANCIAL]) + 1000)
        rows[0][model.TOTAL] = str(Decimal(rows[0][model.TOTAL]) + 1000)
        changed, _ = model.load_aggregates(self.write("aggregates.csv", rows), date(2020, 1, 1))
        self.assertEqual(base, changed)

    def test_bad_identity_missing_number_and_duplicate_month_rejected(self):
        rows = self.aggregate_rows()
        for changes in ({model.BASE: ""}, {model.BASE: "1,23"}, {model.COMBINED: "999"}, {model.TOTAL: "NaN"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                path = self.write("bad.csv", [dict(rows[0], **changes)])
                model.load_aggregates(path, date(2020, 1, 1))
        with self.assertRaisesRegex(ValueError, "duplicado"):
            model.load_aggregates(self.write("bad.csv", [rows[0], rows[0]]), date(2020, 1, 1))

    def test_outputs_hashes_and_no_current_forecast(self):
        aggregate_path, bcb_path = self.inputs()
        args = self.args(aggregate_path, bcb_path)
        summary = model.run(args)
        self.assertEqual(summary["sample"]["n"], 85)
        self.assertTrue(summary["sample"]["same_observations_for_all_models"])
        self.assertFalse(summary["current_forecasts_produced"])
        self.assertFalse(summary["regressor"]["is_exact_primary_expenditure"])
        self.assertFalse(summary["regressor"]["financial_class6_included"])
        self.assertEqual(summary["inputs"]["ipea_aggregates"]["sha256"], hashlib.sha256(aggregate_path.read_bytes()).hexdigest())
        self.assertEqual(summary["inputs"]["bcb"]["sha256"], hashlib.sha256(bcb_path.read_bytes()).hexdigest())
        self.assertEqual(summary["implementation_sha256"]["estimate_ipea_pilot.py"], hashlib.sha256(SCRIPT.read_bytes()).hexdigest())
        self.assertEqual({path.name for path in Path(args.out).iterdir()},
                         {"summary.json", "coefficients.csv", "sample.csv", "fitted.csv", "holdout.csv"})
        sensitivity = model.run(self.args(aggregate_path, bcb_path, "sensitivity", True))
        self.assertEqual(sensitivity["regressor"]["column"], model.COMBINED)
        self.assertEqual(sensitivity["sample"], summary["sample"])
        with self.assertRaisesRegex(ValueError, "não são sobrescritos"):
            model.run(args)

    def test_invalid_cutoff_creates_no_output(self):
        args = self.args(*self.inputs(), as_of="9999-12-31")
        with self.assertRaisesRegex(ValueError, "futuro"):
            model.run(args)
        self.assertFalse(Path(args.out).exists())


if __name__ == "__main__":
    unittest.main()
