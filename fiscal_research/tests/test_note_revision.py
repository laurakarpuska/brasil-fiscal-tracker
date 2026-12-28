import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/audit_note_revision.py"
spec = importlib.util.spec_from_file_location("audit_note_revision", SCRIPT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class RevisionTests(unittest.TestCase):
    def test_debt_and_chart(self):
        result = audit.calculate()
        self.assertEqual(result["historical_bridges_checked"], 3)
        low, high = result["stabilizing_primary_pct_gdp"]
        self.assertAlmostEqual(low, 5.0728870848)
        self.assertAlmostEqual(high, 5.2982012769)
        self.assertAlmostEqual(result["gap_to_projected_primary_pp"][0], low + 0.6)
        self.assertAlmostEqual(result["sensitivity_range_pct_gdp"][1], 6.9433554274)


if __name__ == "__main__":
    unittest.main()
