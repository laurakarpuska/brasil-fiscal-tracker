"""Fixtures sintéticas isoladas: nenhum dado de teste é resultado empírico."""
import argparse
import contextlib
import csv
import importlib.util
import io
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/regress_simple.py"
SPEC = importlib.util.spec_from_file_location("regress_simple", SCRIPT)
model = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(model)


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def siga_row(month="2021-01"):
    return {"month": month, model.REVENUE: "100", model.EXPENDITURE: "120",
            "coverage": "closed", "data_through": "2021-01-31",
            "source_url": "https://www12.senado.leg.br/orcamento/sigabrasil",
            "retrieved_at": "2021-02-01T12:00:00+00:00"}


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def load(self, rows, regressor="primary_balance"):
        path = self.root / "synthetic_siga.csv"
        write_rows(path, rows)
        return model.load_siga(path, date(2021, 2, 2), regressor)

    def test_surplus_sign_and_expenditure_variant(self):
        row = siga_row()
        self.assertEqual(next(iter(self.load([row]).values()))["x"], -20)
        del row[model.REVENUE]
        self.assertEqual(next(iter(self.load([row], "primary_expenditure").values()))["x"], 120)
        with self.assertRaises(ValueError):
            self.load([row])

    def test_missing_value_duplicate_and_partial_month_block(self):
        for change in ({model.REVENUE: ""}, {model.EXPENDITURE: "NaN"}, {"coverage": "partial"},
                       {"data_through": "2021-01-30"}, {"source_url": ""},
                       {"retrieved_at": "2021-02-01T12:00:00"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.load([dict(siga_row(), **change)])
        with self.assertRaisesRegex(ValueError, "duplicado"):
            self.load([siga_row(), siga_row()])

    def test_future_information_blocks_siga(self):
        with self.assertRaisesRegex(ValueError, "futura"):
            self.load([dict(siga_row(), retrieved_at="2021-02-03T12:00:00+00:00")])
        with self.assertRaises(ValueError):
            self.load([dict(siga_row(), month="2021-02", data_through="2021-02-28")])

    def test_rolling_sum_uses_calendar_and_does_not_resum_targets(self):
        start = model.month_number("2020-01")
        siga = {start + i: {"x": i + 1} for i in range(24)}
        columns = ["primary", "nominal"]
        bcb = {start + i: {"primary": 3.25, "nominal": -4.0, "gdp_12m_brl_million": 1000} for i in range(24)}
        data = model.prepare(siga, bcb, columns, "rolling12_pct_gdp")
        self.assertEqual(len(data), 13)
        self.assertAlmostEqual(data[0, 1], 7.8)
        np.testing.assert_array_equal(data[0, 2:], [3.25, -4.0])
        del siga[start + 5]
        data = model.prepare(siga, bcb, columns, "rolling12_pct_gdp")
        self.assertEqual(int(data[0, 0]), start + 17)
        self.assertEqual(len(data), 7)

    def test_bcb_future_rows_excluded_and_empty_not_zero(self):
        path = self.root / "synthetic_bcb.csv"
        columns = [f"gc_{target}_balance_brl_million" for target in model.TARGETS]
        write_rows(path, [{"month": "2021-01", columns[0]: "", columns[1]: "-2"},
                          {"month": "2021-02", columns[0]: "9", columns[1]: "8"}])
        bcb, _ = model.load_bcb(path, date(2021, 2, 2), "monthly_brl_mn")
        self.assertEqual(len(bcb), 1)
        self.assertIsNone(next(iter(bcb.values()))[columns[0]])

    def test_known_beta_and_calendar_hac(self):
        x = np.arange(1, 61, dtype=float)
        matrix = np.column_stack((np.ones(len(x)), x))
        beta, _, _ = model.ols(matrix, 2 + 3 * x, np.arange(60), 11)
        np.testing.assert_allclose(beta, [2, 3], rtol=1e-11, atol=1e-11)
        # Every observation 12 months apart: no pair belongs to HAC lags 1..11.
        noisy = 2 + 3 * x + np.sin(x)
        _, se0, _ = model.ols(matrix, noisy, np.arange(60) * 12, 0)
        _, se11, _ = model.ols(matrix, noisy, np.arange(60) * 12, 11)
        np.testing.assert_allclose(se0, se11)

    def synthetic_panel(self):
        start = model.month_number("2010-01")
        x = np.arange(96, dtype=float) / 100 + np.sin(np.arange(96))
        data = np.column_stack((start + np.arange(96), x, 2 + 3 * x, -5 + x))
        bcb = {int(row[0]): {"primary": row[2], "nominal": row[3]} for row in data}
        return data, bcb, ["primary", "nominal"]

    def test_rolling_origin_never_trains_on_current_or_future_y(self):
        data, bcb, columns = self.synthetic_panel()
        matrix, _ = model.design(data, "rolling12_pct_gdp", "primary_balance")
        original, result = model.rolling_holdout(data, matrix, bcb, columns)
        self.assertEqual(result["months"], 24)
        changed = data.copy()
        changed[-24:, 2:] += 1000000
        revised, _ = model.rolling_holdout(changed, matrix, bcb, columns)
        self.assertEqual(original[0]["predicted"], revised[0]["predicted"])
        self.assertEqual(original[1]["predicted"], revised[1]["predicted"])
        for row in original:
            self.assertLess(row["train_end"], row["month"])
            previous = model.month_number(row["month"]) - 1
            self.assertEqual(row["persistence"], bcb[previous][row["target"]])

    def test_holdout_does_not_compress_calendar_gaps(self):
        data, bcb, columns = self.synthetic_panel()
        data = np.delete(data, -2, axis=0)
        matrix, _ = model.design(data, "rolling12_pct_gdp", "primary_balance")
        rows, result = model.rolling_holdout(data, matrix, bcb, columns)
        self.assertEqual(rows, [])
        self.assertEqual(result["status"], "unavailable")

    def test_missing_siga_never_creates_outputs(self):
        output = self.root / "must_not_exist"
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as missing_argument:
            model.main(["--out", str(output)])
        self.assertEqual(missing_argument.exception.code, 2)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as missing_file:
            model.main(["--siga", str(self.root / "absent.csv"), "--out", str(output)])
        self.assertEqual(missing_file.exception.code, 1)
        self.assertFalse(output.exists())

    def test_monthly_dummies_and_outputs_only_in_temporary_test_directory(self):
        data, _, _ = self.synthetic_panel()
        matrix, terms = model.design(data, "monthly_brl_mn", "primary_balance")
        self.assertEqual(matrix.shape[1], 13)
        self.assertNotIn("month_01", terms)
        siga, bcb = [], []
        for row in data:
            label = model.month_label(int(row[0]))
            siga.append(dict(siga_row(label), data_through=model.month_end(int(row[0])).isoformat(),
                             **{model.REVENUE: str(120 + row[1])}))
            bcb.append({"month": label, "gc_primary_balance_brl_million": row[2], "gc_nominal_balance_brl_million": row[3]})
        siga_path, bcb_path = self.root / "synthetic_siga.csv", self.root / "synthetic_bcb.csv"
        write_rows(siga_path, siga)
        write_rows(bcb_path, bcb)
        out = self.root / "synthetic_test_only"
        summary = model.run(argparse.Namespace(siga=str(siga_path), bcb=str(bcb_path), out=str(out),
                                              as_of="2021-02-02", mode="monthly_brl_mn", regressor="primary_balance"))
        self.assertEqual(summary["sample"]["n"], 96)
        self.assertEqual({p.name for p in out.iterdir()}, {"summary.json", "coefficients.csv", "fitted.csv", "holdout.csv"})
        self.assertEqual(json.loads((out / "summary.json").read_text())["balance_sign"], "surplus_positive")
        self.assertLess(summary["validation"]["models"]["primary"]["ols"]["rmse"], 1e-10)


if __name__ == "__main__":
    unittest.main()
