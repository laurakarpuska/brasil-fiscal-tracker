"""Contract tests use synthetic rows only; no official fiscal observations."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("validate_siga_export", Path(__file__).resolve().parents[1] / "scripts" / "validate_siga_export.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
DISCOVER_SPEC = importlib.util.spec_from_file_location("discover_tesouro", Path(__file__).resolve().parents[1] / "scripts" / "discover_tesouro.py")
DISCOVER = importlib.util.module_from_spec(DISCOVER_SPEC)
DISCOVER_SPEC.loader.exec_module(DISCOVER)


def row(**changes):
    result = {
        "mes_calendario": "2026-11", "exercicio": "2026", "rp_codigo": "0",
        "orgao_codigo": "00001", "uo_codigo": "00001", "acao_codigo": "000A",
        "gnd_codigo": "3", "fonte_codigo": "1000", "esfera_codigo": "10",
        "identificador_uso_codigo": "0", "valor_pago_exercicio_brl": "100.01",
        "valor_rap_pago_brl": "9.99", "valor_empenhado_brl": "200", "valor_liquidado_brl": "150",
        "data_corte": "2026-11-23", "extraido_em": "2026-11-23T15:00:00-03:00",
        "unidade": "BRL", "periodicidade": "mensal", "cobertura": "parcial"
    }
    result.update(changes)
    return result


class ValidationTests(unittest.TestCase):
    def test_exact_sum_preserves_financial_rp_without_primary_classification(self):
        result = MODULE.validate_rows([row()])[0]
        self.assertEqual(result["valor_pago_mais_rap_brl"], "110.00")
        self.assertEqual(result["rp_codigo"], "0")
        self.assertNotIn("primario", result)

    def test_missing_payment_is_not_zero(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "ausência"):
            MODULE.validate_rows([row(valor_pago_exercicio_brl="")])

    def test_negative_net_payment_is_allowed(self):
        result = MODULE.validate_rows([row(valor_pago_exercicio_brl="-100.01")])[0]
        self.assertEqual(result["valor_pago_mais_rap_brl"], "-90.02")

    def test_duplicate_same_vintage_is_rejected(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "duplicata"):
            MODULE.validate_rows([row(), row()])

    def test_equal_instants_in_different_timezones_are_duplicates(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "duplicata"):
            MODULE.validate_rows([row(), row(extraido_em="2026-11-23T18:00:00+00:00")])

    def test_monthly_and_ytd_cannot_mix(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "mistura"):
            MODULE.validate_rows([row(), row(periodicidade="acumulado_ano")])

    def test_ytd_is_preserved_and_never_differenced(self):
        result = MODULE.validate_rows([row(periodicidade="acumulado_ano")])[0]
        self.assertEqual(result["periodicidade"], "acumulado_ano")
        self.assertEqual(result["valor_pago_mais_rap_brl"], "110.00")

    def test_future_month_rejected(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "posterior"):
            MODULE.validate_rows([row(mes_calendario="2026-12")])

    def test_brazilian_number_requires_explicit_normalization(self):
        for value in ("1.000,50", "1000,50", "1,000.50", "NaN", "1e3"):
            with self.subTest(value=value), self.assertRaisesRegex(MODULE.ValidationError, "decimal"):
                MODULE.validate_rows([row(valor_pago_exercicio_brl=value)])

    def test_thousand_separator_cannot_masquerade_as_three_decimal_places(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "centavos"):
            MODULE.validate_rows([row(valor_pago_exercicio_brl="1.234")])

    def test_incomplete_month_cannot_be_called_closed(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "andamento"):
            MODULE.validate_rows([row(cobertura="fechado")])

    def test_earlier_month_requires_closed_coverage(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "anterior ao corte"):
            MODULE.validate_rows([row(mes_calendario="2026-10")])

    def test_subtotal_and_wrong_unit_rejected(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "subtotal"):
            MODULE.validate_rows([row(acao_codigo="TOTAL")])
        with self.assertRaisesRegex(MODULE.ValidationError, "unidade"):
            MODULE.validate_rows([row(unidade="BRL_million")])

    def test_data_cannot_be_extracted_before_cutoff(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "extraido_em anterior"):
            MODULE.validate_rows([row(extraido_em="2026-11-22T15:00:00-03:00")])

    def test_execution_year_is_not_original_rap_year(self):
        with self.assertRaisesRegex(MODULE.ValidationError, "ano de execução"):
            MODULE.validate_rows([row(exercicio="2025")])


class MockResponse:
    status = 200
    url = "https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional"
    headers = {"Content-Type": "application/json"}

    def __init__(self, payload):
        self.raw = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self, _limit):
        return self.raw


class DiscoveryTests(unittest.TestCase):
    def test_invalid_or_empty_catalogue_is_never_reported_as_download_success(self):
        invalid_payloads = [
            [],
            {"success": False},
            {"success": True, "result": {"resources": []}},
            {"success": True, "result": {"resources": ["invalid resource"]}}
        ]
        for payload in invalid_payloads:
            with self.subTest(payload=payload), tempfile.TemporaryDirectory() as temporary:
                with patch.object(DISCOVER.request, "urlopen", return_value=MockResponse(payload)):
                    status = DISCOVER.discover("resultado-do-tesouro-nacional", Path(temporary), 1)
                self.assertEqual(status["status"], "error")
                self.assertFalse((Path(temporary) / "resultado-do-tesouro-nacional_resources.json").exists())

    def test_valid_catalogue_preserves_resource_url_without_guessing_coverage(self):
        resource_url = "https://www.tesourotransparente.gov.br/ckan/dataset/example/download/official.xlsx"
        payload = {"success": True, "result": {"resources": [{"id": "synthetic", "name": "Synthetic fixture", "format": "XLSX", "url": resource_url}]}}
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            with patch.object(DISCOVER.request, "urlopen", return_value=MockResponse(payload)):
                status = DISCOVER.discover("resultado-do-tesouro-nacional", output, 1)
            self.assertEqual(status["status"], "metadata_downloaded")
            self.assertEqual(status["coverage_status"], "not_verified_in_resource_contents")
            self.assertEqual(len(status["sha256"]), 64)
            resources = json.loads((output / "resultado-do-tesouro-nacional_resources.json").read_text())
            self.assertEqual(resources[0]["url"], resource_url)


if __name__ == "__main__":
    unittest.main()
