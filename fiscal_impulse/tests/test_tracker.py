"""Unit and integration checks for the fiscal impulse tracker."""
from __future__ import annotations

import csv
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from fiscal_impulse.scripts import build_tracker as tracker  # noqa: E402


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class FiscalImpulseTrackerTests(unittest.TestCase):
    def test_headline_reproduction_and_accounting_identities(self):
        result = tracker.reproduce_headline()
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["observations"], 346)
        self.assertEqual(result["first_month"], "1997-12")
        self.assertEqual(result["last_month"], "2026-09")
        self.assertLess(result["max_abs_error_pp_or_ratio"], result["tolerance"])
        self.assertLess(result["max_accounting_identity_error_brl_mn"], 1e-6)

    def test_osu_published_and_harmonized_credit_data(self):
        osu = {int(row["year"]): row for row in read_csv(tracker.OSU_FILE)}
        bridge = {int(row["year"]): row for row in read_csv(tracker.OSU_CREDIT_BRIDGE_FILE)}
        self.assertAlmostEqual(float(bridge[2024]["published_credit_subsidies_brl_mn"]), 50497.633, places=3)
        self.assertAlmostEqual(float(bridge[2024]["new_method_comparable_credit_subsidies_brl_mn"]), 45507.099, places=3)
        self.assertAlmostEqual(float(bridge[2025]["new_method_comparable_credit_subsidies_brl_mn"]), float(osu[2025]["credit_subsidies_brl_mn"]), places=5)
        for year, row in osu.items():
            self.assertAlmostEqual(
                float(row["support_footprint_pct_gdp"]),
                sum(float(row[k]) for k in ("financial_subsidies_pct_gdp", "credit_subsidies_pct_gdp", "tax_expenditures_pct_gdp")),
                places=7,
            )

    def test_bfdi_sign_formula_and_method_break(self):
        annual = {row["year"]: row for row in tracker.build_annual_bfdi()}
        self.assertIsNone(annual[2020]["bfdi_broad_support_impulse_pp"])
        self.assertIsNotNone(annual[2020]["budgetary_impulse_pp_actual_gdp"])
        self.assertAlmostEqual(
            annual[2025]["bfdi_broad_support_impulse_pp"],
            annual[2025]["budgetary_impulse_pp_actual_gdp"] + annual[2025]["parafiscal_credit_support_change_pp_gdp"],
            places=8,
        )
        self.assertGreater(annual[2025]["bfdi_broad_support_impulse_pp"], 0)
        self.assertNotAlmostEqual(
            annual[2025]["bfdi_broad_support_impulse_pp"],
            annual[2025]["bfdi_broad_support_impulse_pp_published"],
            places=4,
        )

    def test_credit_weight_sensitivity_is_arithmetic_not_estimated(self):
        annual = tracker.build_annual_bfdi()
        sensitivity = tracker.build_bfdi_sensitivity(annual)
        rows_2025 = {row["credit_weight_lambda"]: row for row in sensitivity if row["year"] == 2025}
        self.assertEqual(sorted(rows_2025), [0.0, 0.5, 1.0, 1.5])
        self.assertAlmostEqual(rows_2025[1.0]["broad_support_index_pp"], next(r["bfdi_broad_support_impulse_pp"] for r in annual if r["year"] == 2025), places=8)
        self.assertLess(rows_2025[0.0]["broad_support_index_pp"], rows_2025[1.5]["broad_support_index_pp"])

    def test_bcb_2011_legacy_table_is_preserved_at_published_precision(self):
        rows = {int(row["year"]): row for row in read_csv(tracker.BCB_LEGACY_FILE)}
        self.assertEqual(set(rows), set(range(2001, 2012)))
        self.assertEqual(float(rows[2009]["imf_method_pp_gdp"]), 1.7)
        self.assertEqual(float(rows[2009]["oecd_method_pp_gdp"]), 2.0)
        self.assertEqual(float(rows[2011]["dutch_method_pp_gdp"]), -0.8)
        self.assertIn("Conditional", rows[2011]["status"])

    def test_spe_ieg_vintages_and_rolling_series_are_not_spliced(self):
        annual = read_csv(tracker.SPE_IEG_ANNUAL_FILE)
        old = [row for row in annual if row["source_vintage"] == "IEG bulletin Dec 2025"]
        updated = [row for row in annual if row["source_vintage"].startswith("Balanço macrofiscal")]
        rolling = read_csv(tracker.SPE_IEG_ROLLING_FILE)
        self.assertEqual((int(old[0]["year"]), int(old[-1]["year"])), (2002, 2024))
        self.assertAlmostEqual(float(next(r for r in old if r["year"] == "2024")["impulse_pp_gdp"]), 1.1)
        self.assertAlmostEqual(float(next(r for r in updated if r["year"] == "2024")["impulse_pp_gdp"]), 1.2)
        projection = next(r for r in updated if r["year"] == "2026")
        self.assertEqual(projection["status"], "LOA-based projection")
        self.assertEqual(len(rolling), 12)
        self.assertEqual(rolling[0]["quarter"], "2023Q1")
        self.assertEqual(rolling[-1]["quarter"], "2025Q4")

    def test_projection_scenarios_preserve_missing_comparison(self):
        scenarios = {row["scenario_id"]: row for row in tracker.build_projection_scenarios()}
        self.assertIsNone(scenarios["PLOA_2027"]["raw_balance_change_impulse_pp"])
        self.assertEqual(scenarios["RARDP_2026_apos"]["status"], "conditional calculation")
        self.assertEqual(scenarios["IFI_2027"]["reference_scenario_id"], "IFI_2026")

    def test_econometric_robustness_grid_is_complete(self):
        panel = tracker.build_quarterly_panel()
        rows = tracker.regression_suite(panel)
        self.assertEqual(len(rows), 24)
        self.assertEqual({row["fiscal_impulse_lag_quarters"] for row in rows}, {1, 2, 4})
        for row in rows:
            for key in ("beta_impulse", "hac_se_lag4", "p_value", "ci95_low", "ci95_high"):
                self.assertTrue(math.isfinite(row[key]), (row, key))

    def test_expanding_oos_excludes_target_outcome_from_its_own_fit(self):
        panel = tracker.build_quarterly_panel()
        summary_a, forecasts_a = tracker.expanding_oos(panel, "RTN above-the-line", min_train=40)
        self.assertEqual(summary_a["first_origin_training_n"], 40)
        first = forecasts_a[0]
        self.assertLess(first["train_last_quarter"], first["quarter"])
        self.assertLess(first["fiscal_source_quarter"], first["quarter"])
        perturbed = [dict(row) for row in panel]
        target = next(row for row in perturbed if row["quarter"] == first["quarter"])
        target["real_gdp_growth_qoq_log_pct"] += 25
        _, forecasts_b = tracker.expanding_oos(perturbed, "RTN above-the-line", min_train=40)
        self.assertAlmostEqual(first["ar1_plus_fiscal"], forecasts_b[0]["ar1_plus_fiscal"], places=12)


if __name__ == "__main__":
    unittest.main()
