import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/close_fiscal_note.py"
spec = importlib.util.spec_from_file_location("close_fiscal_note", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = module.calculate()

    def test_structural_decomposition(self):
        for row in self.result["structural"]["central_conditional"]:
            self.assertAlmostEqual(row["cycle_only_impulse_pp"],
                                   row["observed_impulse_pp"] + row["activity_correction_pp"])
            self.assertAlmostEqual(row["partial_structural_impulse_pp"],
                                   row["cycle_only_impulse_pp"] + row["oil_correction_pp"]
                                   + row["nonrec_correction_pp"])

    def test_scenario_ranges(self):
        structural = self.result["structural"]
        for row in structural["central_conditional"]:
            low, high = structural["scenario_range"][str(row["year"])]
            self.assertLessEqual(low, row["partial_structural_impulse_pp"])
            self.assertGreaterEqual(high, row["partial_structural_impulse_pp"])

    def test_budget_bridge(self):
        b = self.result["budget"]
        self.assertAlmostEqual(sum(b["autografo_minus_ploa"].values())
                               + sum(b["ploa_minus_internal"].values()), b["total_primary_gap"])
        self.assertAlmostEqual(sum(b["spending_changes_autografo_minus_ploa"].values())
                               + b["spending_rounding"], 9.6)

    def test_paf_and_conditional_scenarios(self):
        p = self.result["paf"]
        self.assertIsNone(p["explicit_primary"])
        rows = {r["scenario"]: r for r in p["scenarios"]}
        self.assertAlmostEqual(rows["internal_November"]["net_need_if_paf_primary_equals_ploa"]
                               - rows["autografo"]["net_need_if_paf_primary_equals_ploa"], 113.267)
        self.assertAlmostEqual(rows["PLOA"]["net_need_if_paf_primary_equals_ploa"], 2171.2)


if __name__ == "__main__":
    unittest.main()
