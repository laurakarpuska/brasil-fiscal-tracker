import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import revised_impulse as rev


class RevisedImpulseTests(unittest.TestCase):
    def test_all_periods_close(self):
        for row in rev.annual():
            components = sum(v for k, v in row.items()
                             if k.startswith(("exp_", "rev_")) or k == "reconciliation")
            self.assertAlmostEqual(components, row["raw_impulse"], places=7)
            self.assertAlmostEqual(components+row["cycle_adjustment"], row["adjusted_impulse"], places=7)

    def test_rolling_matches_existing_and_has_no_cycle_estimate(self):
        old = {r["month"]: r for r in rev.base.recent_monthly()}
        for row in rev.rolling():
            self.assertAlmostEqual(row["raw_impulse"], old[row["month"]]["bcb_impulse_yoy_pp"], places=7)
            self.assertIsNone(row["adjusted_impulse"])

    def test_signs_and_wedge(self):
        p = {f"exp_{k}": 1 for k in rev.EXP} | {f"rev_{k}": 1 for k in rev.REV}
        p.update(bcb=1, wedge=0)
        r = p.copy()
        r.update(exp_personnel=2, bcb=0)
        result = rev.decompose(p, r, 0.2, 0.1)
        self.assertAlmostEqual(result["raw_impulse"], 1)
        self.assertAlmostEqual(result["adjusted_impulse"], 0.9)
        with self.assertRaises(ValueError):
            rev.decompose(p, r, 0.2, None)

    def test_credit_is_separate_and_zero_when_no_additionality(self):
        rows = rev.credit_scenarios()
        self.assertTrue(rows)
        for row in rows:
            if not row["assumed_additionality"] or not row["assumed_demand_coefficient"]:
                self.assertEqual(row["illustrative_demand_change_pp"], 0)
            self.assertAlmostEqual(row["illustrative_demand_change_pp"],
                row["change_flow_share_pp"]*row["assumed_additionality"]*row["assumed_demand_coefficient"])


if __name__ == "__main__":
    unittest.main()
