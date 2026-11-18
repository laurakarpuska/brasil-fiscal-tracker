import unittest
from datetime import date
from unittest.mock import patch
from modelos_fiscais.monthly.update_bcb import fetch


class TestBCB(unittest.TestCase):
    def test_monthly_parser(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *args): return False
        class Fake(FakeResponse):
            def read(self): return b'[{"data":"30/09/2026","valor":"82,95"}]'
        with patch("urllib.request.urlopen", return_value=Fake()):
            self.assertEqual(fetch(13762, date(2026,9,1), date(2026,9,30)),
                             {"2026-09": 82.95})


if __name__ == "__main__":
    unittest.main()
