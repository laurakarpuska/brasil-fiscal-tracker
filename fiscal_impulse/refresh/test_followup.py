import unittest,tempfile,json,math
from pathlib import Path
from followup import rows,near
from run import primary_metrics,CONFIG
HERE=Path(__file__).parent
class FollowupTests(unittest.TestCase):
    def test_anp_beneficiaries_nonoverlap_and_identity(self):
        r=rows(HERE/'source_snapshots/2026-12-29-followup/anp_royalties_2026.xlsx')
        self.assertEqual(len({x[0] for x in r}),12)
        for a in r:
            self.assertAlmostEqual(a[6],sum(a[1:4]))
            self.assertLess(a[6],a[5])
            self.assertLess(abs(a[-1]),.02)
    def test_anp_source_missing_fails(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(FileNotFoundError):rows(Path(t)/'missing.xlsx')
    def test_dividend_structural_vs_demand(self):
        cfg=json.loads(CONFIG.read_text());base=cfg['scenarios']['2026E Own']
        old=primary_metrics(base,cfg)
        changed=primary_metrics({**base,'div':base['div']+10,'divdev':base['divdev']+10},cfg)
        self.assertAlmostEqual(changed['struct']-old['struct'],-10)
        self.assertAlmostEqual(changed['demand']-old['demand'],-10)
        ordinary=primary_metrics({**base,'div':base['div']+10},cfg)
        self.assertAlmostEqual(ordinary['struct'],old['struct'])
        self.assertAlmostEqual(ordinary['demand']-old['demand'],-10)
    def test_carryover_reclassification_not_demand_easing(self):
        cfg=json.loads(CONFIG.read_text());base=cfg['scenarios']['2027E Treasury']
        old=primary_metrics(base,cfg)
        incl=primary_metrics({**base,'extra':base['extra']+21},cfg)
        self.assertAlmostEqual(incl['struct']-old['struct'],21);self.assertAlmostEqual(incl['demand'],old['demand'])
        added=primary_metrics({**base,'extra':base['extra']+21,'expense':base['expense']+21,'primary':base['primary']-21},cfg)
        self.assertAlmostEqual(added['struct'],old['struct']);self.assertAlmostEqual(added['demand']-old['demand'],-21)
if __name__=='__main__':unittest.main(verbosity=2)
