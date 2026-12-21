import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import macro_credit as mc


class MacroCreditTests(unittest.TestCase):
    def test_year_reset(self):
        s = pd.Series([10., 18., 4., 9.], index=pd.to_datetime(
            ["2024-11-01","2024-12-01","2025-01-01","2025-02-01"]))
        np.testing.assert_allclose(mc.deaccumulate_year_to_date(s), [8.,4.,5.])
        with self.assertRaises(ValueError):
            mc.deaccumulate_year_to_date(s.iloc[[0,2]])

    def test_panel_and_credit_total(self):
        p = mc.read_panel()
        self.assertEqual((p.index[0],p.index[-1]), ("2002Q1","2026Q2"))
        self.assertAlmostEqual(p.loc["2025Q1":"2025Q4","credit_nominal_mn"].sum(),169696.)
        self.assertFalse(p.isna().any().any())

    def test_recursive_identification(self):
        p = mc.read_panel().loc["2002Q1":]
        y = p[mc.COLS].to_numpy()
        q = np.array([int(s[-1]) for s in p.index])
        b, _, cov = mc.fit(y,q,2)
        first = mc.irf(b,cov,mc.COLS,2,4)
        last = mc.irf(b,cov,["rate_change","gdp_growth","investment_growth","credit_growth"],2,4)
        self.assertAlmostEqual(first[0,0],1.)
        self.assertAlmostEqual(last[0,0],1.)
        self.assertAlmostEqual(last[0,1],0.)
        self.assertTrue(np.isfinite(first).all())


if __name__ == "__main__":
    unittest.main()
