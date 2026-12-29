import unittest, json
from pathlib import Path
from closeout import camara_rows,DIR,add_cash_sensitivities
from run import primary_metrics,CONFIG
class CloseoutTests(unittest.TestCase):
    def test_conof_complete_and_no_duplicate(self):
        raw=(DIR/'camara_nov.txt').read_text()
        rows=camara_rows(raw)
        self.assertEqual(len(rows),47)
        self.assertEqual(len(set(x[0] for x in rows)),47)
        self.assertEqual(dict((r[0],r[2:4]) for r in rows)['I.3.2'],[2.5,24.8])
        self.assertTrue(all('not RTN' in row[-1] for row in rows))
        line=next(l for l in raw.splitlines() if 'I.3.2 Dividendos' in l)
        with self.assertRaises(ValueError):camara_rows(raw.replace(line,line+'\n'+line))
        with self.assertRaises(ValueError):camara_rows(raw.replace(line,''))
    def test_carryover_cash_equation(self):
        cfg=json.loads(CONFIG.read_text()); base=cfg['scenarios']['2027E Treasury']
        for amount in [0,7.5,13.8,21,30]:
            a=primary_metrics(base,cfg); b=primary_metrics({**base,'expense':base['expense']+amount,'primary':base['primary']-amount,'extra':base['extra']+amount},cfg)
            self.assertAlmostEqual(a['struct'],b['struct'])
            self.assertAlmostEqual(a['demand']-b['demand'],amount)
            self.assertAlmostEqual(a['bridge'],b['bridge'])
    def test_no_baseline_revision(self):
        cfg=json.loads(CONFIG.read_text());base=cfg['scenarios']['2027E Treasury'];before=dict(base);f={'carryover':[]}
        add_cash_sensitivities(f,base,cfg,primary_metrics,lambda *args:None)
        self.assertEqual(before,base)
        self.assertEqual(f['carryover'][0][1:],[0,0,0])
    def test_missing_snapshot_is_not_fabricated(self):
        with self.assertRaises(FileNotFoundError):(DIR/'missing_rtn_nov.xlsx').read_bytes()
if __name__=='__main__':unittest.main(verbosity=2)
