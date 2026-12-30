"""Primary oil feeds must match the approved cash scope and units."""
import csv
import unittest
from unittest.mock import patch
import run
import update_fiscal as u


class OilTests(unittest.TestCase):
    def test_signed_feeds(self):
        root=u.REVIEW
        snapshots=root/'source_snapshots'
        files={u.FEEDS['anp_royalties_2026.xlsx']:snapshots/'2026-12-29-followup/anp_royalties_2026.xlsx',
               u.FEEDS['eia_brent.html']:snapshots/'2026-12-29/eia_brent.html'}
        def get(url):
            return files[url].read_bytes()
        with patch.object(u,'get',get),patch.object(u,'bcb',return_value={'2026-11':1.}):
            actual,warnings=u.fetch_ancillary('2026-11')
            self.assertEqual(warnings,[])
            self.assertNotIn('2026-12',actual['I'])
            self.assertNotIn('2026-12',actual['H'])
            self.assertAlmostEqual(u.selected_union_2026(get(u.FEEDS['anp_royalties_2026.xlsx']))['2026-12'],992.42812001)
        for key,src in [('I','anp_selected'),('H','brent')]:
            with (root/'review'/('source_'+src+'.csv')).open() as f:
                expected={m:float(v) for m,v in list(csv.reader(f))[1:] if '2014-01'<=m<='2026-11'}
            self.assertEqual(actual[key].keys(),expected.keys())
            for m,v in expected.items():
                self.assertAlmostEqual(actual[key][m],v,8)

    def test_blank_cash_date_and_missing_amount(self):
        header=b'caixa;comando da marinha;mct;fundo social\n'
        with patch.object(u,'get',return_value=header+b';;;\n46023;10;20;30\n'):
            self.assertAlmostEqual(sum(u.royalties(2026).values()),.00006)
        with patch.object(u,'get',return_value=header+b'46023;10;;30\n'):
            with self.assertRaises(ValueError):
                u.royalties(2026)
        with self.assertRaises(ValueError):
            u.eia_monthly(b'<html>empty</html>')
