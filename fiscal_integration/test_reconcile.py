import unittest, csv, tempfile
from pathlib import Path
from fiscal_event_registry import load, discretionary_view, memo_view, REGISTRY
from reconcile import check

class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.a = [None,'Month','Net revenue']
        self.b = [None,'Month','Net revenue']
        self.map = [('C','Net revenue','Net revenue')]
    def test_exact(self):
        a={'2026-11':(None,None,100.)}
        r=check(self.a,self.b,a,a,self.map,'2026-11')[0]
        self.assertEqual(r['compared'],1)
        self.assertFalse(r['mismatches'])
    def test_difference_and_missing(self):
        a={'2026-10':(None,None,100.),'2026-11':(None,None,100.)}
        b={'2026-10':(None,None,99.),'2026-11':(None,None,None)}
        r=check(self.a,self.b,a,b,self.map,'2026-11')[0]
        self.assertEqual(r['mismatches'][0]['difference_brl_mn'],1.)
        self.assertEqual(r['one_sided_missing'],['2026-11'])
    def test_zero_not_blank(self):
        a={'2026-11':(None,None,0.)}
        b={'2026-11':(None,None,None)}
        self.assertEqual(check(self.a,self.b,a,b,self.map,'2026-11')[0]['one_sided_missing'],['2026-11'])
    def test_schema(self):
        with self.assertRaises(ValueError):check(self.a,[None,'Month','Gross'],{}, {},self.map,'2026-11')

class RegistryTests(unittest.TestCase):
    def test_registry_views_disjoint(self):
        rows=load()
        self.assertEqual(len(discretionary_view())+len(memo_view()),len(rows))
        self.assertTrue(all(r['horizon']=='Month' for r in rows if r['chartbook_treatment']=='include'))
    def reject(self, rows):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'events.csv'
            with path.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
            with self.assertRaises(ValueError):load(path)
    def test_duplicate_id(self):
        row=load()[0];self.reject([row,row])
    def test_ytd_not_a_monthly_deduction(self):
        row=dict(load()[0]);row['horizon']='YTD';self.reject([row])
    def test_unverified_not_a_deduction(self):
        row=dict(load()[0]);row['evidence_status']='estimated_timing';self.reject([row])

if __name__=='__main__':unittest.main()
