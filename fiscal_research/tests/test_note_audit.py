import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import note_audit as na


class NoteAuditTests(unittest.TestCase):
    def test_baseline_closes(self):
        rows=na.sensitivity()
        self.assertEqual(len(rows),18)
        b=next(r for r in rows if r["endpoint"]=="2025Q4" and r["penalty"]==1600 and r["revenue_elasticity"]==1)
        self.assertAlmostEqual(b["activity_adjusted_impulse_pp"],0.016432298744932,places=9)
        self.assertAlmostEqual(b["partial_structural_impulse_pp"],-0.745089,places=5)

    def test_structural_sign_is_conditional(self):
        rows=na.sensitivity()
        self.assertTrue(all(r["partial_structural_impulse_pp"]<0 for r in rows))
        self.assertTrue(any(r["activity_correction_pp"]>0 for r in rows))
        self.assertTrue(any(r["activity_correction_pp"]<0 for r in rows))
