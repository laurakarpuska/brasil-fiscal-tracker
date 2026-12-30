import unittest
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

if __name__=='__main__':unittest.main()
