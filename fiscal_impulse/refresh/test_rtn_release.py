import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from rtn_release import ingest,validate,verified,target_for
HERE=Path(__file__).parent
NOV=HERE/'source_snapshots/2026-12-29-rtn-nov/rtn.xlsx'
OCT=HERE/'source_snapshots/2026-12-29/rtn.xlsx'
class RTNReleaseTests(unittest.TestCase):
    def test_target_rollover(self):
        self.assertEqual(target_for('2027-01-01'),'2026-12')
    def test_stale_file_rejected(self):
        with self.assertRaisesRegex(ValueError,'covers 2026-10'):validate(OCT,'2026-11')
    def test_current_cash_identities(self):
        r,x=validate(NOV,'2026-11')
        self.assertAlmostEqual(r['E']['2026-11']-r['AW']['2026-11'],r['AX']['2026-11'])
        self.assertAlmostEqual(r['AP']['2026-11'],2533.51194256)
        self.assertNotIn('2026-11',r['BA'])
        self.assertTrue(all(v<1e-5 for v in x.values()))
    def test_missing_no_stale(self):
        with tempfile.TemporaryDirectory() as t:
            dest=Path(t)/'release'
            with patch('rtn_release.discover',return_value=[]):
                with self.assertRaises(ValueError):ingest(dest,'2026-11')
            self.assertEqual(json.loads((dest/'manifest.json').read_text())['status'],'FAILED')
            self.assertFalse((dest/'rtn.xlsx').exists())
    def test_replay_and_repeat(self):
        with tempfile.TemporaryDirectory() as t:
            a,b=Path(t)/'a',Path(t)/'b'
            x=ingest(a,'2026-11',NOV,previous=OCT);y=ingest(b,'2026-11',NOV,previous=OCT)
            self.assertEqual(x,y)
            self.assertEqual((a/'detail.csv').read_bytes(),(b/'detail.csv').read_bytes())
            self.assertEqual((a/'revisions.csv').read_bytes(),(b/'revisions.csv').read_bytes())
            self.assertIn('2026-09',(a/'revisions.csv').read_text())
            verified(a,'2026-11')
            with self.assertRaises(FileExistsError):ingest(a,'2026-11',NOV)
    def test_accounting_failure(self):
        # Inject a corrupted net revenue series into the same validation path.
        from run import rtn
        r=rtn(NOV);r['E']['2026-11']+=1
        with patch('rtn_release.rtn',return_value=r):
            with self.assertRaisesRegex(ValueError,'identity residual'):validate(NOV,'2026-11')
    def test_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); (p/'rtn.xlsx').write_bytes(b'corrupt')
            (p/'manifest.json').write_text(json.dumps(dict(status='VERIFIED',target='2026-11',sha256='bad')))
            with self.assertRaisesRegex(ValueError,'manifest'):verified(p,'2026-11')
if __name__=='__main__':unittest.main(verbosity=2)
