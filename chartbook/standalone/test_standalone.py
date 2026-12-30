"""Offline checks on the packaged snapshot; no writes to latest."""
import datetime as dt, json, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import refresh as r

class StandaloneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=r.SEED
        cls.state=json.loads((cls.base/'state.json').read_text())
        cls.registry=json.loads((r.HERE/'mapping_registry.json').read_text())
        cls.raw=json.loads((cls.base/'BCB_raw.json').read_text())
    def args(self,**kwargs):
        a=dict(asof=self.state['asof'],rtn_period=self.state['rtn_period'],offline=False,source='both',rtn_file=None,bcb_json=None)
        a.update(kwargs)
        return SimpleNamespace(**a)
    def test_rtn_cache(self):
        with tempfile.TemporaryDirectory() as d,patch.object(r,'fetch',side_effect=AssertionError('network used')):
            v=r.get_rtn(self.args(source='bcb'),self.base,self.state,Path(d),self.registry)
            self.assertEqual(v[4],self.state['rtn_period']);self.assertTrue(v[-1])
    def test_rtn_failure(self):
        with tempfile.TemporaryDirectory() as d,patch.object(r,'rtn_link',side_effect=OSError('simulated outage')):
            v=r.get_rtn(self.args(),self.base,self.state,Path(d),self.registry)
            self.assertEqual(v[4],self.state['rtn_period']);self.assertFalse(v[-1])
    def test_bcb_cache(self):
        with patch.object(r,'fetch',side_effect=AssertionError('network used')):
            v=r.get_bcb(self.args(source='rtn'),self.base,self.state)
            self.assertEqual(v[3],self.state['bcb_period']);self.assertTrue(v[-1])
    def test_bcb_failure(self):
        with patch.object(r,'fetch',side_effect=OSError('simulated outage')):
            v=r.get_bcb(self.args(),self.base,self.state)
            self.assertFalse(v[-1]);self.assertEqual(v[3],self.state['bcb_period'])
    def test_bcb_incomplete_rejected(self):
        broken={**self.raw,'4649':self.raw['4649'][:-1]}
        with self.assertRaises(AssertionError):r.load_bcb(broken)
    def test_bad_cache_hash(self):
        with self.assertRaises(ValueError):
            r.get_bcb(self.args(offline=True),self.base,{**self.state,'bcb_sha256':'invalid'})
    def test_bcb_pdf_wrong_month(self):
        p=self.base/'BCB_press.pdf'
        if not p.exists():self.skipTest('PDF not bundled; use ledger')
        month=self.state['bcb_period']
        r.get_debt_row(p.read_bytes(),month,'official')
        y,m=map(int,month.split('-'))
        prev=r.period(r.addm(dt.datetime(y,m,1),-1))
        with self.assertRaises(ValueError):r.get_debt_row(p.read_bytes(),prev,'official')
    def test_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);out=p/'latest';out.mkdir();(out/'sentinel').write_text('old')
            with self.assertRaises(FileNotFoundError):r.publish(p/'missing',out)
            self.assertEqual((out/'sentinel').read_text(),'old')
if __name__=='__main__':unittest.main(verbosity=2)
