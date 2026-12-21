import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import integrated_impulse as ii


class IntegratedImpulseTests(unittest.TestCase):
    def test_scenarios_and_units(self):
        rows=ii.calculate()
        self.assertEqual((rows[0]["year"],rows[-1]["year"]),(1998,2025))
        params=ii.parameters()
        for r in rows:
            for name,eta in params.items():
                self.assertAlmostEqual(r["aggregate_"+name+"_pp"],
                    r["budget_adjusted_pp"]+eta*r["bndes_total_flow_change_pp"])
        self.assertAlmostEqual(rows[-1]["subsidy_scenario_addon_pp"],.006846374351089053)

    def test_zero_transmission(self):
        params=ii.parameters()
        for r in ii.calculate(0):
            for name in params:
                self.assertEqual(r["aggregate_"+name+"_pp"],r["budget_adjusted_pp"])

    def test_sensitivity_contains_all_macro_specs(self):
        rows=ii.sensitivity(ii.calculate())
        self.assertEqual(len({(r["start"],r["lags"],r["ordering"],r["horizon_quarters"]) for r in rows}),16)
        self.assertTrue(all(r["relative_investment_response"] in (0,.5,1,1.5) for r in rows))


if __name__=="__main__":
    unittest.main()
