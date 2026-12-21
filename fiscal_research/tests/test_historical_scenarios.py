import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import plot_historical_scenarios as hist


class HistoricalScenarioTests(unittest.TestCase):
    def test_coverage_and_2025_reconciles(self):
        rows = {r["year"]: r for r in hist.historical_scenarios()}
        self.assertEqual(min(rows), 1998)
        self.assertIsNone(rows[2012]["with_credit_pp"])
        self.assertIsNotNone(rows[2013]["with_credit_pp"])
        _, total = hist.pa.audit()
        scenarios = hist.pa.scenarios(total)
        for key, scenario in zip(("budget_only_pp", "with_credit_pp",
            "with_credit_and_subsidy_pp", "higher_transmission_pp"), scenarios):
            self.assertAlmostEqual(rows[2025][key], scenario["fiscal_equivalent_scenario_pp"], places=8)

    def test_methodology_is_marked(self):
        rows = {r["year"]: r for r in hist.historical_scenarios()}
        self.assertIn("publicado", rows[2020]["subsidy_basis"])
        self.assertIn("método novo", rows[2021]["subsidy_basis"])
        self.assertIn("CME atribuído", rows[2025]["subsidy_basis"])


if __name__ == "__main__":
    unittest.main()
