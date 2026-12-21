import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parafiscal_aggregate as pa


class ParafiscalAggregateTests(unittest.TestCase):
    def test_published_bridge_closes(self):
        rows, t = pa.audit()
        self.assertEqual(len(rows), 27)
        for r in rows:
            self.assertAlmostEqual(r["published_change_brl_mn"],
                r["method_bridge_brl_mn"] + (r["reported_cme_attribution_brl_mn"] or 0)
                + r["unallocated_after_known_attributions_brl_mn"], places=7)
        self.assertAlmostEqual(t["published_change_brl_mn"], 29150.04631382, places=5)
        self.assertAlmostEqual(t["method_bridge_brl_mn"], -4990.534, places=3)
        self.assertAlmostEqual(t["reported_cme_attribution_brl_mn"], 20100)
        self.assertAlmostEqual(t["unallocated_after_known_attributions_brl_mn"], 14040.58031382, places=5)

    def test_ratio_and_missing_attributions(self):
        rows, t = pa.audit()
        for r in rows:
            self.assertEqual(r["reported_cme_attribution_brl_mn"] is None,
                             r["attribution_status"] == "CME attribution unavailable")
        self.assertAlmostEqual(t["published_change_ratio_pp"],
            t["published_change_pp_gdp"]+t["denominator_effect_pp_gdp"])
        self.assertEqual(sum(r["primary_overlap_status"].startswith("partial") for r in rows), 4)

    def test_scenarios_are_conditional_and_close(self):
        _, t = pa.audit()
        scenarios = pa.scenarios(t)
        self.assertEqual(scenarios[0]["credit_effect_pp"], 0)
        self.assertEqual(scenarios[0]["subsidy_effect_pp"], 0)
        for r in scenarios:
            self.assertAlmostEqual(r["fiscal_equivalent_scenario_pp"],
                r["fiscal_impulse_pp"]+r["credit_effect_pp"]+r["subsidy_effect_pp"])
        self.assertGreater(scenarios[2]["fiscal_equivalent_scenario_pp"],
                           scenarios[1]["fiscal_equivalent_scenario_pp"])


if __name__ == "__main__":
    unittest.main()
