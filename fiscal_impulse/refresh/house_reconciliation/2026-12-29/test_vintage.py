"""Synthetic revisions only. All mutations use temporary copies."""
import tempfile,unittest,shutil,json
from pathlib import Path
from calibrate import read,IN,js,POL
from prepare import dump
from vintage import update
class Release(unittest.TestCase):
    def setUp(self):
        self.scratch=tempfile.TemporaryDirectory();root=Path(self.scratch.name)
        self.out=root/'new'; self.rel=root/'release';self.rel.mkdir()
        for name in ['monthly_plan.csv','manifest.json','revenue_policy_2027.csv']:shutil.copyfile(IN/name,self.rel/name)
    def tearDown(self):self.scratch.cleanup()
    def test_same(self):
        x=update(self.rel,self.out)
        self.assertLess(max(abs(r['required_change_or_outturn_gap']) for r in x),1e-5)
        with self.assertRaises(FileExistsError):update(self.rel,self.out)
    def test_closed_year_and_new_data(self):
        x=read(self.rel/'monthly_plan.csv')
        for r in x:
            if r['month']<='2027-01':r['status']='RTN_actual'
            if r['month']=='2027-01' and r['block']=='revenue' and r['rubric'] in ('import','admin','gross','net') or r['month']=='2027-01' and r['block']=='balance':
                r['value_brl_bn']=float(r['value_brl_bn'])+1
        dump(self.rel/'monthly_plan.csv',x);m=js(self.rel/'manifest.json');m['latest_rtn_month']='2027-01'
        (self.rel/'manifest.json').write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,'Revision isolated'): update(self.rel,self.out)
        bridge=read(self.out/'revision_bridge.csv');self.assertEqual(float(bridge[0]['applied_to_open_months']),0)
        self.assertAlmostEqual(float(bridge[1]['required_change_or_outturn_gap']),-1,5)
        plan=read(self.out/'prospective_plan.csv')
        self.assertTrue(all(float(r['calibration'])==0 for r in plan if r['month']<='2027-01'))
        self.assertAlmostEqual(sum(float(r['calibration']) for r in plan if r['block']=='revenue' and r['rubric']=='net'),-POL['years']['2027']['revenue'],5)
    def test_rollback(self):
        m=js(self.rel/'manifest.json');m['latest_rtn_month']='2026-10';(self.rel/'manifest.json').write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,'rolling back'):update(self.rel,self.out)
if __name__=='__main__':unittest.main()
