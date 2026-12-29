"""Fast synthetic unit tests for the release gates (not fiscal observations)."""
import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from openpyxl import Workbook
from run import should_skip,gdp_file
from rtn_source import discover,read_table,MAP
from validate_release import close


class ReleaseTests(unittest.TestCase):
    def test_latest_catalog_and_host(self):
        catalog={"result":{"resources":[
            {"name":"Resultado - Série Histórica - Mensal","url":"https://www.tesourotransparente.gov.br/old.xlsx","last_modified":"2026-10"},
            {"name":"Resultado - Série Histórica - Mensal","url":"https://www.tesourotransparente.gov.br/new.xlsx","last_modified":"2026-11"},
            {"name":"Resultado - Série Histórica - Mensal","url":"https://test.invalid/fake.xlsx","last_modified":"2027-01"}]}}
        self.assertTrue(discover(catalog)["url"].endswith("new.xlsx"))
        with self.assertRaises(ValueError):discover({"result":{"resources":[]}})

    def test_idempotency_and_pending(self):
        state={"integrated_release":"v1","workbook_sha256":"abc","pending_sources":[]}
        self.assertTrue(should_skip(state,"abc","v1"))
        self.assertFalse(should_skip(state,"def","v1"))
        self.assertFalse(should_skip(state,"abc","v2"))
        self.assertFalse(should_skip(state,"abc","v1",True))
        self.assertFalse(should_skip({**state,"pending_sources":["bcb_primary"]},"abc","v1"))

    def test_gdp_merge(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)/"base.csv";out=Path(td)/"out.csv"
            base.write_text("period,value_brl_mn\n2026-10,100\n")
            changed,cut=gdp_file(base,{"D":{"2026-11":110,"2026-12":120}},out,"2026-11")
            self.assertTrue(changed);self.assertEqual(cut,"2026-11")
            with out.open() as f:self.assertEqual(list(csv.DictReader(f))[-1]["period"],"2026-11")
            with self.assertRaises(ValueError):gdp_file(base,{"D":{"2026-11":0}},out,"2026-11")

    def fixture(self,path,*,wrong=False,missing=False):
        w=Workbook();s=w.active;s.title="1.2"
        dates=[datetime(2025+(i//12),i%12+1,1) for i in range(13)]
        s.append(["Discriminação",*dates])
        amounts={"1":100,"2":10,"3":90,"4":80,"5":10,"6":0,"7":0,"8":10,
                 "4.1":30,"4.2":20,"4.3":10,"4.4":20,"4.4.1":15,"4.4.2":5}
        for code in sorted(set(MAP.values())):
            row=[amounts.get(code,0)]*len(dates)
            if code in ("6","7","8"):row[-1]=None
            if wrong and code=="3":row[-1]=91
            if missing and code=="4":row[-1]=None
            s.append([code+" synthetic",*row])
        w.save(path)

    def test_rtn_coverage_and_identities(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"test.xlsx"
            self.fixture(path)
            rows=read_table(path);self.assertEqual(max(rows),"2026-01")
            self.assertEqual(rows["2026-01"]["AX"],10)
            self.assertIsNone(rows["2026-01"]["BA"])
            self.fixture(path,wrong=True)
            with self.assertRaises(ValueError):read_table(path)
            self.fixture(path,missing=True)
            with self.assertRaises(ValueError):read_table(path)

    def test_blank_is_not_zero(self):
        close(None,None);close(0,0)
        with self.assertRaises(ValueError):close(0,None)
        with self.assertRaises(ValueError):close(None,0)
        with self.assertRaises(ValueError):close(1,0)


if __name__=="__main__":unittest.main()
