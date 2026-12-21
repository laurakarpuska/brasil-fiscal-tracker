import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import extended_impulse as ei


class ExtendedImpulseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = ei.calculate()

    def test_bridge_closes(self):
        for r in self.rows:
            self.assertAlmostEqual(r["observed_pp"] + r["activity_correction_pp"], r["activity_adjusted_pp"])
            if r["nonrec_correction_pp"] is not None:
                self.assertAlmostEqual(r["activity_adjusted_pp"] + r["nonrec_correction_pp"],
                                       r["structural_proxy_ex_commodities_pp"])
            if r["credit_addon_089_pp"] is not None:
                self.assertAlmostEqual(.89*r["bndes_flow_change_pp"], r["credit_addon_089_pp"])

    def test_missing_quasi_and_subsidy_not_imputed(self):
        self.assertTrue(all(r["subsidy_residual_scenario_addon_pp"] is None for r in self.rows[:-1]))
        last = self.rows[-1]
        self.assertEqual(last["year"], 2025)
        self.assertAlmostEqual(last["spe_structural_impulse_pct_potential"], -1.15)
        self.assertAlmostEqual(last["structural_proxy_credit_subsidy_scenario_pp"],
                               last["structural_proxy_ex_commodities_pp"] + last["credit_addon_089_pp"]
                               + last["subsidy_residual_scenario_addon_pp"])
