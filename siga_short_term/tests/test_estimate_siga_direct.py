"""Synthetic data only: scale, calendar, information sets and explicit qualifications."""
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

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/estimate_siga_direct.py"
SPEC = importlib.util.spec_from_file_location("estimate_siga_direct", SCRIPT)
model = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(model)


def fixture(n=109):
    start = model.month_number("2010-01"); siga, bcb = {}, {}
    columns = ["gc_primary_balance_12m_pct_gdp", "gc_nominal_balance_12m_pct_gdp"]
    for i in range(n):
        m = start + i
        siga[m] = {"cash_brl": Decimal(str(round(100000000 + i * 500000 + 10000000 * np.sin(i / 3), 2))), "coverage": model.PAST}
        y = 2.8 + 0.2 * np.sin(i / 4) - 0.004 * i
        bcb[m] = {columns[0]: y if i < n - 1 else None, columns[1]: y - 4 + 0.1 * np.cos(i / 5) if i < n - 1 else None,
                  "gdp_12m_brl_million": 10000 + 20 * i}
    return siga, bcb, columns


class SigaDirectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def write_csv(self, name, rows):
        path = self.root / name
        with path.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
        return path

    def inputs(self):
        siga, bcb, _ = fixture(); rows = []
        for month, value in siga.items():
            cash = value["cash_brl"]; rap = Decimal("10000000"); financial = Decimal("20000000")
            rows.append({"month": model.month_label(month), "primary_paid_exercise_brl": str(cash - rap),
                         "primary_rap_paid_brl": str(rap), "primary_cash_brl": str(cash), "financial_cash_brl": str(financial),
                         "unknown_cash_brl": "0", "total_cash_brl": str(cash + financial), "primary_source_rows": "2",
                         "unknown_share_of_abs_amount_pct": "0", "classification_available": "true", "coverage": model.PAST, "unit": "BRL_inferred"})
        rows.append(dict(rows[-1], month="2019-02", coverage=model.PARTIAL))
        path = self.write_csv("synthetic_siga.csv", rows)
        bcb_path = self.write_csv("synthetic_bcb.csv", [{"month": model.month_label(m), **r} for m, r in bcb.items()])
        meta = {"source_type": "direct_siga_public_ui_capture", "unit": "BRL_inferred", "primary_eof_codes": sorted(model.PRIMARY_CODES),
                "primary_spheres": ["F", "S"], "data_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "raw_capture_sha256": "0" * 64, "captured_at_utc": "2019-02-15T00:00:00Z"}
        manifest = self.root / "manifest.json"; manifest.write_text(json.dumps(meta))
        return path, manifest, bcb_path

    def args(self, paths, suffix="results"):
        return argparse.Namespace(siga=str(paths[0]), manifest=str(paths[1]), bcb=str(paths[2]), out=str(self.root / suffix),
                                  as_of="2019-02-15", allow_inferred_brl=True, allow_unconfirmed_month_close=True, expected_release_date="2019-02-28")

    def test_brl_to_million_calendar_sum_and_no_resumming_target(self):
        siga, bcb, columns = fixture()
        x = model.rolling_x(siga, bcb); data = model.prepare_sample(x, bcb, columns)
        month = int(data[0, 0]); total = sum(siga[m]["cash_brl"] for m in range(month - 11, month + 1))
        expected = 100 * float(total / Decimal(1000000)) / bcb[month]["gdp_12m_brl_million"]
        self.assertAlmostEqual(data[0, 1], expected)
        self.assertLess(expected, 20)
        self.assertEqual(model.month_label(month), "2011-01")
        self.assertEqual(len(data), 96)
        np.testing.assert_array_equal(data[0, 6:8], [bcb[month][c] for c in columns])
        self.assertEqual(data[0, 2], x[month - 1]["x"])

    def test_gap_invalidates_current_and_lagged_12_month_windows(self):
        siga, bcb, columns = fixture(); missing = min(siga) + 20; del siga[missing]
        data = model.prepare_sample(model.rolling_x(siga, bcb), bcb, columns)
        self.assertEqual(len(data), 83)
        self.assertTrue(set(range(missing, missing + 13)).isdisjoint(set(data[:, 0].astype(int))))

    def test_no_current_future_y_learning_and_common_holdout(self):
        siga, bcb, columns = fixture(); data = model.prepare_sample(model.rolling_x(siga, bcb), bcb, columns)
        original, result = model.holdout_evaluation(data); first = model.month_number(result["first"])
        revised = {m: {k: v + 1000 if m >= first and k in columns and v is not None else v for k, v in r.items()} for m, r in bcb.items()}
        changed, _ = model.holdout_evaluation(model.prepare_sample(model.rolling_x(siga, revised), revised, columns))
        self.assertEqual([r["predicted"] for r in original if r["month"] == result["first"]],
                         [r["predicted"] for r in changed if r["month"] == result["first"]])
        for target in model.TARGETS:
            for name in model.AVAILABILITY:
                rows = [r for r in original if r["target"] == target and r["model"] == name]
                self.assertEqual(len(rows), 24)
                self.assertEqual({r["month"] for r in rows}, {model.month_label(first + i) for i in range(24)})
                self.assertTrue(all(r["train_last"] < r["month"] for r in rows if r["train_last"]))

    def test_explicit_qualifications_required_and_partial_month_excluded(self):
        p = self.inputs()
        for inferred, closing in [(False, False), (True, False), (False, True)]:
            with self.assertRaisesRegex(ValueError, "exige"):
                model.load_siga(p[0], p[1], date(2019, 2, 15), inferred, closing)
        rows, source = model.load_siga(p[0], p[1], date(2019, 2, 15), True, True)
        self.assertNotIn(model.month_number("2019-02"), rows)
        self.assertIn({"month": "2019-02", "reason": "partial_month"}, source["excluded_months"])

    def test_unknown_is_not_primary_and_missing_classification_stays_missing(self):
        p = self.inputs()
        with p[0].open(newline="") as h: rows = list(csv.DictReader(h))
        unknown = dict(rows[0], month="2009-12", classification_available="false", primary_paid_exercise_brl="",
                       primary_rap_paid_brl="", primary_cash_brl="", financial_cash_brl="", primary_source_rows="0",
                       unknown_cash_brl="9000000000", total_cash_brl="9000000000", unknown_share_of_abs_amount_pct="100")
        rows.insert(0, unknown); rows[1]["unknown_cash_brl"] = "123.45"
        rows[1]["total_cash_brl"] = str(Decimal(rows[1]["total_cash_brl"]) + Decimal("123.45"))
        original_cash = Decimal(rows[1]["primary_cash_brl"])
        self.write_csv(p[0].name, rows); meta = json.loads(p[1].read_text()); meta["data_sha256"] = hashlib.sha256(p[0].read_bytes()).hexdigest(); p[1].write_text(json.dumps(meta))
        loaded, _ = model.load_siga(p[0], p[1], date(2019, 2, 15), True, True)
        self.assertNotIn(model.month_number("2009-12"), loaded)
        self.assertEqual(loaded[model.month_number("2010-01")]["cash_brl"], original_cash)

    def test_contemporaneous_nowcast_uses_next_x_but_lagged_forecast_does_not(self):
        siga, bcb, columns = fixture(); x = model.rolling_x(siga, bcb); data = model.prepare_sample(x, bcb, columns)
        betas = {(target, name): np.ones(len(terms)) for target in model.TARGETS for name, terms in model.TERMS.items()}
        original = model.forecasts(data, x, betas, "2019-02-15")
        month = int(data[-1, 0]) + 1; changed_x = {m: dict(v) for m, v in x.items()}; changed_x[month]["x"] += 100
        changed = model.forecasts(data, changed_x, betas, "2019-02-15")
        for a, b in zip(original, changed):
            if a["model"] in ("siga_only", "ar1_siga"):
                self.assertAlmostEqual(b["predicted_balance_12m_pct_gdp"] - a["predicted_balance_12m_pct_gdp"], 100)
            else:
                self.assertEqual(a["predicted_balance_12m_pct_gdp"], b["predicted_balance_12m_pct_gdp"])
        del changed_x[month]
        self.assertEqual(len(model.forecasts(data, changed_x, betas, "2019-02-15")), 6)

    def test_outputs_hashes_and_refusal_to_overwrite(self):
        p = self.inputs(); args = self.args(p); summary = model.run(args)
        self.assertEqual(summary["sample"]["n"], 96)
        self.assertTrue(summary["siga_used"]); self.assertFalse(summary["rtn_used"]); self.assertFalse(summary["ipea_used"])
        self.assertEqual(summary["inputs"]["siga"]["sha256"], hashlib.sha256(p[0].read_bytes()).hexdigest())
        self.assertEqual(summary["implementation_sha256"]["estimate_siga_direct.py"], hashlib.sha256(SCRIPT.read_bytes()).hexdigest())
        self.assertEqual({f.name for f in Path(args.out).iterdir()}, {"summary.json", "coefficients.csv", "sample.csv", "fitted.csv", "holdout.csv", "forecasts.csv"})
        with (Path(args.out) / "forecasts.csv").open(newline="") as h: forecasts = list(csv.DictReader(h))
        self.assertEqual(len(forecasts), 10)
        with self.assertRaisesRegex(ValueError, "não sobrescrever"):
            model.run(args)

    def test_bad_identity_missing_payment_and_duplicate_month_block_output(self):
        for case in ("identity", "missing", "duplicate"):
            p = self.inputs()
            with p[0].open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            if case == "identity":
                rows[0]["primary_cash_brl"] = str(Decimal(rows[0]["primary_cash_brl"]) + 1)
            elif case == "missing":
                rows[0]["primary_paid_exercise_brl"] = ""
            else:
                rows.append(rows[0])
            self.write_csv(p[0].name, rows)
            meta = json.loads(p[1].read_text()); meta["data_sha256"] = hashlib.sha256(p[0].read_bytes()).hexdigest()
            p[1].write_text(json.dumps(meta))
            args = self.args(p)
            with self.subTest(case=case), self.assertRaises(ValueError):
                model.run(args)
            self.assertFalse(Path(args.out).exists())


if __name__ == "__main__":
    unittest.main()
