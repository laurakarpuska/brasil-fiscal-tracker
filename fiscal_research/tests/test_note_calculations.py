import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/finalize_note_calculations.py"
SPEC = importlib.util.spec_from_file_location("note_calculations", SCRIPT)
NOTE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(NOTE)


class NoteCalculationsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = NOTE.calculate()

    def test_observed_and_credit(self):
        self.assertAlmostEqual(self.results["q1"]["observed_2026_oct_rolling_pp"], -0.0441068, places=6)
        q2 = self.results["q2"]
        self.assertLess(q2["partial_structural_2025_pp"], 0)
        self.assertLess(q2["credit_addons_pp"][0], q2["credit_addons_pp"][1])
        self.assertIsNone(q2["structural_2026_2027"])

    def test_debt_grid(self):
        q3 = self.results["q3"]
        self.assertEqual(len(q3["stabilization_grid"]), 18)
        for model in ("constant_cost", "curve"):
            rows = [r for r in q3["stabilization_grid"] if r["model"] == model]
            for r in rows:
                stable = ((1 + r["nominal_cost"]) / (1 + r["nominal_growth"]) - 1) * 82.5
                self.assertAlmostEqual(r["stabilizing_primary_pct"], stable)
            low = min(rows, key=lambda r: r["nominal_cost"] - r["nominal_growth"])
            high = max(rows, key=lambda r: r["nominal_cost"] - r["nominal_growth"])
            self.assertLess(low["stabilizing_primary_pct"], high["stabilizing_primary_pct"])

    def test_budget_and_financing(self):
        q4 = self.results["q4"]
        self.assertAlmostEqual(q4["internal_raw_impulse_pp"],
                               q4["internal_revenue_contribution_pp"] + q4["internal_spending_contribution_pp"])
        bridge = q4["provisional_aggregate_bridge_autografo_minus_internal"]
        self.assertAlmostEqual(sum(bridge[k] for k in ("net_revenue_difference_brl_bn",
                               "spending_difference_brl_bn", "autografo_other_adjustments_brl_bn")), 113.267)
        self.assertAlmostEqual(q4["autografo_minus_internal_brl_bn"], 113.267)
        internal = next(r for r in self.results["q5"]["conditional_financing"] if r["scenario"] == "Internal")
        self.assertAlmostEqual(internal["extra_need_vs_autografo_brl_bn"], 113.267)
        self.assertIsNone(self.results["q5"]["official_primary_anchor"])
        self.assertIsNone(self.results["q5"]["actual_market_issuance_forecast"])


if __name__ == "__main__":
    unittest.main()
