import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import historical_bars as hb


class HistoricalBarsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = hb.calculate()

    def test_coverage(self):
        self.assertEqual([r["year"] for r in self.rows], list(range(1998, 2026)))
        self.assertEqual([r["year"] for r in self.rows if r["expanded_total_pp"] is not None],
                         list(range(2010, 2026)))
        self.assertEqual([r["year"] for r in self.rows if r["subsidy_scenario_2025_pp"] is not None], [2025])

    def test_closure(self):
        for r in self.rows:
            self.assertAlmostEqual(r["spending_pp"]+r["revenue_pp"]+r["reconciliation_pp"], r["observed_pp"])
            self.assertAlmostEqual(r["observed_pp"]+r["activity_pp"]+r["nonrec_pp"]+r["credit_pp"],
                                   r["core_total_pp"])
            if r["oil_pp"] is not None:
                self.assertAlmostEqual(r["core_total_pp"]+r["oil_pp"], r["expanded_total_pp"])
        self.assertAlmostEqual(self.rows[-1]["expanded_with_subsidy_2025_pp"], -.570010, places=5)

    def test_footprint_is_separate(self):
        f=hb.footprint()
        self.assertEqual([r["year"] for r in f if r["guarantees_net_cash_pct_gdp"] is not None],
                         list(range(2016, 2026)))
        self.assertEqual([r["year"] for r in f if r["tax_expenditure_pct_gdp"] is not None],
                         list(range(2003, 2026)))
