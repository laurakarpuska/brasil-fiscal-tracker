import unittest,json,copy
from pathlib import Path
from refresh import HERE,convert,validate,bridge,ratio,digest,v,agg,build,validate_book,months
from tempfile import TemporaryDirectory
class TestOfficial(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  state=json.loads((HERE/'state.json').read_text());cls.asof=state['asof'];cls.raw=json.loads((HERE/'releases'/f"{state['month']}_{state['sha256'][:12]}"/'raw_sgs.json').read_text());cls.d=convert(cls.raw,cls.asof);cls.end=validate(cls.d)[0]
 def test_release(self):
  self.assertEqual(self.end,min(max(self.d[c]) for c in self.d));self.assertEqual(digest(self.d),json.loads((HERE/'state.json').read_text())['sha256'])
 def test_partial(self):
  d=copy.deepcopy(self.d);d[4649].pop(self.end)
  with self.assertRaises(ValueError):validate(d)
 def test_identity(self):
  d=copy.deepcopy(self.d);d[4649][self.end]+=1
  with self.assertRaises(ValueError):validate(d)
 def test_coverage_stock(self):
  self.assertIsNone(agg(self.d,4649,'2002-01',12));self.assertIsNone(v(self.d,13761,'2000-01'));self.assertEqual(agg(self.d,13761,self.end,12),v(self.d,13761,self.end))
 def test_bridge(self):
  for n in (1,12):
   a=bridge(self.d,self.end,n);self.assertAlmostEqual(a[0],sum(a[1:5]));self.assertAlmostEqual(a[5],sum(a[6:]))
 def test_next_complete_release(self):
  # Artificial next month only in memory: a complete independent BCB release.
  d=copy.deepcopy(self.d)
  from refresh import months
  nextmonth=months(self.end,'2027-12')[1]
  for c,a in d.items():
   if nextmonth not in a:a[nextmonth]=a[self.end]
  self.assertEqual(validate(d)[0],nextmonth)
  self.assertNotEqual(digest(d),digest(self.d))
 def test_xlsx(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'check.xlsx';build(p,self.d,self.end,self.asof);validate_book(p,self.d,self.end)
if __name__=='__main__':unittest.main()
