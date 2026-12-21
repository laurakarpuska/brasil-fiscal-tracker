import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import conservative_adjustments as ca


class ConservativeAdjustmentsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = ca.calculate()

    def test_bridge(self):
        for r in self.rows:
            self.assertAlmostEqual(r["observed_impulse_pp"] + r["joint_cycle_correction_pp"],
                                   r["joint_adjusted_impulse_pp"])
            if r["nonrec_correction_pp"] is not None:
                self.assertAlmostEqual(r["joint_adjusted_impulse_pp"] + r["nonrec_correction_pp"],
                                       r["partial_structural_impulse_pp"])

    def test_price_scenarios(self):
        rows = [r for r in self.rows if r["year"] == 2025]
        self.assertEqual(len(rows), 9)
        zero = [r for r in rows if r["price_elasticity"] == 0]
        for r in zero:
            self.assertAlmostEqual(r["oil_cycle_balance_pp"], 0.)
        base = next(r for r in rows if r["reference_years"] == 5 and r["price_elasticity"] == 1)
        self.assertAlmostEqual(base["partial_extended_scenario_pp"], -0.570010, places=5)

    def test_guarantees_not_added(self):
        rows = ca.guarantees()
        self.assertAlmostEqual(rows[-1]["net_cash_brl_mn"], 10834.09)
        self.assertTrue(all(r["additive_impulse_pp"] is None for r in rows))
