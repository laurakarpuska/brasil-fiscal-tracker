import unittest, tempfile, json, math, copy
from pathlib import Path
from run import sgs, alloc, primary_metrics, CONFIG, aggregate
class RefreshTests(unittest.TestCase):
    def setUp(self):
        self.cfg=json.loads(CONFIG.read_text());self.base=self.cfg['scenarios']['2027E Own']
    def test_missing_source_is_error(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(FileNotFoundError):sgs(Path(t)/'missing.json')
    def test_duplicate_source_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'foo.json';p.write_text(json.dumps([{'data':'01/01/2026','valor':'1'},{'data':'01/01/2026','valor':'2'}]))
            with self.assertRaises(ValueError):sgs(p)
    def test_empty_source_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'foo.json';p.write_text('[]')
            with self.assertRaises(ValueError):sgs(p)
    def test_revised_history_detectable(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'foo.json';p.write_text('[{"data":"01/01/2026","valor":"1"}]')
            a=sgs(p);p.write_text('[{"data":"01/01/2026","valor":"2"}]');b=sgs(p)
            self.assertEqual(b['2026-01']-a['2026-01'],1)
    def test_sign(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'foo.json';p.write_text('[{"data":"01/01/2026","valor":"3"}]')
            self.assertEqual(sgs(p,-1)['2026-01'],-3)
    def test_seasonality_and_exact_total(self):
        a=alloc(10,[1]*11+[3]);self.assertAlmostEqual(sum(a),10);self.assertAlmostEqual(a[-1]/a[0],3)
    def test_invalid_weights(self):
        with self.assertRaises(ValueError):alloc(10,[0]*12)
    def test_driver_change(self):
        b=primary_metrics(self.base,self.cfg);c=copy.deepcopy(self.cfg);c['beta']+=.01
        a=primary_metrics(self.base,c)
        self.assertAlmostEqual(a['struct'],b['struct'])
        self.assertAlmostEqual(a['demand']-b['demand'],-.01*(self.base['credit']-c['credit_reference']*self.base['gdp']))
    def test_accounting_mismatch_detectable(self):
        b=primary_metrics(self.base,self.cfg);a=primary_metrics({**self.base,'rev':self.base['rev']+5},self.cfg)
        self.assertAlmostEqual(a['bridge']-b['bridge'],-5)
    def test_zero_denominator_rejected(self):
        with self.assertRaises(AssertionError):primary_metrics({**self.base,'gdp':0},self.cfg)
if __name__=='__main__':unittest.main(verbosity=2)
