import importlib.util
import math
import unittest
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location("fiscal_build", Path(__file__).resolve().parents[1] / "scripts/build.py")
b = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(b)


class FiscalResearchTests(unittest.TestCase):
    def test_hp_preserves_linear_trend(self):
        x = np.linspace(1, 3, 20)
        np.testing.assert_allclose(b.hp_trend(x, 1600), x, atol=1e-10)
        with self.assertRaises(ValueError):
            b.hp_trend(x, 0)

    def test_historical_accounting_and_perimeter(self):
        rows = b.historical()
        self.assertEqual((rows[0]["year"], rows[-1]["year"]), (1997, 2025))
        for previous, row in zip(rows, rows[1:]):
            self.assertAlmostEqual(previous["rtn_primary_pct"]-row["rtn_primary_pct"],
                row["spending_contribution_pp"]+row["revenue_contribution_pp"], places=9)
            self.assertAlmostEqual(previous["bcb_primary_pct"]-row["bcb_primary_pct"],
                row["raw_impulse_pp"], places=9)
        self.assertIsNone(rows[0]["raw_impulse_pp"])

    def test_structural_proxy_requires_nonrecurring_data(self):
        rows = b.historical()
        self.assertEqual(rows[0]["spe_vintage"], "SPE 2024 workbook")
        boundary = next(r for r in rows if r["year"] == 2023)
        self.assertIsNone(boundary["structural_proxy_impulse_pp"])
        for row in rows[-3:]:
            self.assertAlmostEqual(row["structural_proxy_pct_actual_gdp"],
                row["capb_proxy_pct_actual_gdp"]-row["spe_nonrec_pp_actual_gdp"])
        self.assertIsNone(rows[-3]["structural_proxy_impulse_pp"])

    def test_cycle_assumptions_change_estimates(self):
        a, c = b.historical(400, .8), b.historical(6400, 1.2)
        self.assertNotAlmostEqual(a[-1]["capb_proxy_pct_actual_gdp"], c[-1]["capb_proxy_pct_actual_gdp"])
        self.assertTrue(all(math.isfinite(r["capb_proxy_pct_actual_gdp"]) for r in a+c))

    def test_budget_bridge_and_unknowns(self):
        rows = b.bridge_2027()
        self.assertAlmostEqual(rows[0]["change_primary_brl_bn"], 25.2)
        self.assertIsNone(rows[0]["spending_effect_brl_bn"])
        self.assertAlmostEqual(rows[-1]["change_primary_brl_bn"], -116.467)
        for row in rows:
            self.assertAlmostEqual(sum(row[k] or 0 for k in
                ("revenue_effect_brl_bn","spending_effect_brl_bn","unallocated_effect_brl_bn")),
                row["change_primary_brl_bn"])

    def test_internal_and_risks(self):
        row = b.forecast_impulse()[-1]
        self.assertAlmostEqual(row["raw_impulse_pp"],
            row["expenditure_contribution_pp"]+row["revenue_contribution_pp"])
        risks = b.budget_risks()
        self.assertAlmostEqual(risks[0]["target_primary_brl_bn"], 108.5)
        self.assertAlmostEqual(risks[-1]["margin_vs_lower_band_brl_bn"], -8.11)

    def test_credit_is_separate_and_partial_year_excluded(self):
        rows = b.credit_sensitivity()
        self.assertIn(2025, {r["year"] for r in rows})
        self.assertTrue(all(r["year"] <= 2025 for r in rows))  # GDP vintage ends in 2025
        self.assertTrue(all(r["illustrative_demand_change_pp"] == 0 for r in rows
            if r["assumed_additionality"] == 0))
        self.assertEqual(len(b.measures_inventory()), 55)

    def test_rolling_year_matches_annual_and_quarterly_contributions(self):
        rolling = b.quarterly_rolling()
        annual = {r["year"]: r for r in b.historical()}
        self.assertEqual(rolling[-1]["quarter"], "2026Q3")
        for r in rolling:
            self.assertAlmostEqual(r["rtn_impulse_yoy_pp"],
                r["spending_contribution_pp"]+r["revenue_contribution_pp"])
            year = int(r["quarter"][:4])
            if r["quarter"].endswith("Q4") and year in annual:
                self.assertAlmostEqual(r["bcb_impulse_yoy_pp"], annual[year]["raw_impulse_pp"], places=7)

    def test_forecast_cycle_is_conditional(self):
        rows = b.forecast_cycle_scenarios()
        self.assertEqual(len(rows), 27)
        zero = next(r for r in rows if r["gap_2026_log_pct"] == 0 and r["gap_change_2027_pp"] == 0)
        self.assertAlmostEqual(zero["conditional_capb_impulse_pp"], zero["raw_impulse_pp"])

    def test_spe_vintages_and_workbook_hash(self):
        import hashlib
        import json
        directory = b.HERE / "data/spe_2024"
        manifest = json.loads((directory / "manifest.json").read_text())
        source = directory / "series_historicas_rfe_2025_2024.xlsx"
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), manifest["sha256"])
        rows = b.published_spe()
        annual = [r for r in rows if r["frequency"] == "annual" and r["period"] == "2024"]
        self.assertEqual(len(annual), 2)
        self.assertNotEqual(annual[0]["structural_pct_potential_gdp"], annual[1]["structural_pct_potential_gdp"])
        self.assertEqual(max(r["period"] for r in rows if r["frequency"] == "quarterly"), "2025Q2")


if __name__ == "__main__":
    unittest.main()
