"""Signed regression, RTN cutover and publication gates. No test writes to source data."""
import copy
import tempfile
import unittest
from pathlib import Path

import house as h
from run import model, INTEGRATED, recover_validated_rtn
from house_workbook import _release


class HouseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy = h.policy()
        cls.base = h.read(h.SIGNED/'inputs/precise.csv')
        cls.ledger = h.read(h.SIGNED/'inputs/revenue_policy_2027.csv')

    def resolve(self,cutoff='2026-11',delta=0.):
        raw = copy.deepcopy(self.base)
        for x in raw:
            if x['month']<=cutoff:
                x['status']='RTN_actual'
            # A real net revenue surprise propagates to all affected totals.
            if x['month']=='2027-01' and x['rubric'] in ('import','admin','gross','net','primary'):
                x['value_brl_bn']=float(x['value_brl_bn'])+delta
        return h.reconcile(raw,cutoff,self.ledger)

    def test_original_release_and_archive(self):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'new'
            src=INTEGRATED/'releases'/self.policy['release']
            book=h.ROOT/'fiscal_impulse/refresh/source_snapshots/2026-12-29-rtn-nov/rtn.xlsx'
            h.build(src,book,dest,model)
            h.check_archive(dest)
            _release(dest)
            for f in ('monthly_plan','annual_by_rubric','annual','monthly_scenarios','weights'):
                signed=h.read(h.SIGNED/'publish'/(f+'.csv'))
                for x,y in zip(h.read(dest/(f+'.csv')),signed,strict=True):
                    self.assertEqual(x.keys(),y.keys())
                    for k,v in x.items():
                        if v!=y[k]:
                            self.assertAlmostEqual(float(v),float(y[k]),places=8,msg=f+' '+k)
            with (dest/'weights.csv').open('a') as fh:
                fh.write('corruption')
            with self.assertRaises(ValueError):
                h.check_archive(dest)

    def test_stale_catalog_requires_exact_validated_rtn(self):
        src=INTEGRATED/'releases'/self.policy['release']
        meta=h.js(src/'manifest.json')
        sha=meta['workbook_sha256']
        state=dict(validation='PASS',workbook_sha256=sha,rtn_month='2026-11',integrated_release=src.name)
        catalog=dict(source='stale-test',workbook_sha256='0'*64)
        archive=h.ROOT/'fiscal_refresh/sources/rtn'
        with tempfile.TemporaryDirectory() as td:
            stage=Path(td)/'current.xlsx'
            def recover(inputs,folder):
                return recover_validated_rtn(stage,[(meta,src)],inputs,'2026-11','2026-10',catalog,folder)
            rows,report=recover(state,archive)
            self.assertEqual(max(rows),'2026-11')
            self.assertEqual(h.digest(stage),sha)
            self.assertEqual(report['catalog_month'],'2026-10')
            self.assertEqual(report['workbook_sha256'],sha)
            with self.assertRaises(ValueError):
                recover(dict(state,validation='FAIL'),archive)
            with self.assertRaises(ValueError):
                recover(dict(state,workbook_sha256='a'*64),archive)
            (Path(td)/f'2026-11_{sha[:12]}.xlsx').write_bytes(b'wrong bytes')
            with self.assertRaises(ValueError):
                recover(state,Path(td))

    def test_regression(self):
        plan,_,_,bridge=self.resolve()
        self.assertTrue(all(x['revision_primary']==0 for x in bridge))
        _,series=h.scenarios(plan,'2026-11')
        for j,s,d in [(1,-.6394,-.2152),(2,-.1890,.1873),(3,.1285,-.2441),(5,-.2230,-.8283)]:
            self.assertAlmostEqual(series[j]['structural_impulse_pp'],s,4)
            self.assertAlmostEqual(series[j]['demand_impulse_pp'],d,4)
        self.assertAlmostEqual(series[2]['divdev'],7.002460259,8)
        self.assertAlmostEqual(series[3]['div'],45.8)
        self.assertEqual(self.policy['beta'],.46)

    def test_closed_year_and_revision(self):
        before=copy.deepcopy(self.policy)
        plan,by,weights,bridge=self.resolve('2027-01',2.)
        self.assertEqual(bridge[0]['status'],'CLOSED_RTN')
        self.assertAlmostEqual(bridge[0]['minus_forecast'],14.803206,6)
        self.assertAlmostEqual(bridge[1]['revision_primary'],-2.,6)
        self.assertAlmostEqual(bridge[1]['calibrated_or_actual'],-72.667)
        self.assertTrue(all(w['month']>'2027-01' for w in weights))
        self.assertTrue(all(x['calibration']==0 for x in plan if x['month']<='2027-01'))
        self.assertTrue(all(x['calibration']==0 for x in plan if x['rubric'] in
                            ('dividends','concessions','extraordinary','ipi_is_compensation','rgps_judicial')))
        self.assertEqual(before,h.policy())
        self.assertEqual((plan,by,weights,bridge),self.resolve('2027-01',2.))

    def test_terminal_and_open_months(self):
        for month in ('2026-12','2027-06','2027-11','2027-12'):
            plan,_,weights,bridge=self.resolve(month,-1.)
            self.assertEqual(len([x for x in plan if x['status']=='RTN_actual']),
                             81*(12+(int(month[-2:]) if month.startswith('2027') else 0)))
            self.assertEqual(bool(weights),month<'2027-12')
            self.assertEqual(bridge[0]['applied_to_open_months'],0.)
            self.assertEqual(bridge[1]['applied_to_open_months'],0. if month=='2027-12' else -25.37037)
        self.assertTrue(all(x['calibration']==0 for x in plan))

    def test_reject_recalibration_mixed_status_and_corruption(self):
        plan,*_=self.resolve()
        bad=copy.deepcopy(self.base)
        bad[0]['value_brl_bn']=float(bad[0]['value_brl_bn'])+10
        for rows,cutoff in [(plan,'2026-11'),(self.base,'2026-10'),(self.base,'2026-12'),
                            (bad,'2026-11'),(self.base[:-1],'2026-11')]:
            with self.assertRaises(ValueError):
                h.reconcile(rows,cutoff,self.ledger)
        with self.assertRaises(ValueError):
            self.resolve('2027-11',5000.)


if __name__=='__main__':
    unittest.main()
