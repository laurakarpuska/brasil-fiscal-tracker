"""Tests for the material capture risks: omissions, unknowns, signs and periods."""
import copy
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import process_siga_multiyear_ui as processor


def capture(rows):
    return {'universe': 'LOA - Despesa Execução.unx', 'columns': processor.SOURCE_COLUMNS,
            'query_filters': [], 'rows': rows,
            'query_reported_rows': len(rows), 'captured_rows': len(rows)}


class SigaCaptureTests(unittest.TestCase):
    def test_missing_row_number_and_duplicate_dimensions_fail(self):
        data = capture([[1, '2010/01', 'F - ORCAMENTO FISCAL', '1 - DESP. PRIM. OBRIGATÓRIA', '1.00', '0.00'],
                        [3, '2010/02', 'F - ORCAMENTO FISCAL', '1 - DESP. PRIM. OBRIGATÓRIA', '2.00', '0.00']])
        with self.assertRaisesRegex(ValueError, 'Source row numbers'):
            processor.decode_capture(data)
        duplicate = copy.deepcopy(data)
        duplicate['rows'][1] = [2, *duplicate['rows'][0][1:]]
        with self.assertRaisesRegex(ValueError, 'Duplicate period/sphere/EOF'):
            processor.decode_capture(duplicate)

    def test_unknown_offsets_do_not_become_known_primary(self):
        data = capture([[1, '2005/01', 'F - ORCAMENTO FISCAL', 'NÃO INFORMADO - NÃO INFORMADO', '10.00', '0.00'],
                        [2, '2005/01', 'S - ORCAMENTO DE SEGURIDADE SOCIAL', 'NÃO INFORMADO - NÃO INFORMADO', '-10.00', '0.00']])
        summary = processor.summarize(processor.decode_capture(data))
        self.assertIsNone(summary['primary_cash_brl'])
        self.assertEqual(summary['classification_available'], 'false')
        self.assertEqual(summary['unknown_cash_brl'], Decimal('0.00'))
        self.assertEqual(summary['unknown_absolute_amount_brl'], Decimal('20.00'))
        self.assertEqual(summary['unknown_share_of_abs_amount_pct'], Decimal('100.000000000000'))

    def test_code_and_label_are_both_required(self):
        self.assertEqual(processor.classify('F', '3 - DESP. PRIM. DISC. (PAC)')[0], 'primary')
        self.assertEqual(processor.classify('F', '3 - PRIMÁRIO SEM IMPACTO FISCAL')[0], 'unknown')
        self.assertEqual(processor.classify('F', '0 - DESP. FINANCEIRA')[0], 'financial')
        self.assertEqual(processor.classify('NÃO APLICÁVEL', '1 - DESP. PRIM. OBRIGATÓRIA')[0], 'unknown')

    def test_special_period_is_not_rolled_into_next_year(self):
        data = capture([[1, '2013/13', 'NÃO APLICÁVEL - NÃO APLICÁVEL', 'NÃO INFORMADO - NÃO INFORMADO', '0.00', '0.00']])
        row = processor.decode_capture(data)[0]
        self.assertEqual(row['source_period'], '2013/13')
        self.assertEqual(row['period_kind'], 'fiscal_special')
        self.assertEqual(row['month'], '')

    def test_universe_update_is_not_month_close_or_observation_cutoff(self):
        folder = ROOT / 'data/siga_direct/multiyear_2026-11-23'
        data = json.loads((folder / 'siga_expense_universe_metadata.json').read_text(encoding='utf-8'))
        metadata = processor.decode_metadata(data)
        self.assertEqual(metadata['database_update_date'], '2026-11-19')
        self.assertFalse(metadata['month_close_certified'])
        self.assertEqual(metadata['universe_objective_raw'], 'Despesas executados desde 2002')
        self.assertNotIn('data_through', metadata)
        manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
        self.assertIsNone(manifest['coverage']['data_through'])
        self.assertFalse(manifest['coverage']['month_close_status_object_present'])

    def test_actual_capture_coverage_and_independent_2010_identity(self):
        folder = ROOT / 'data/siga_direct/multiyear_2026-11-23'
        original = folder / 'siga_all_ui_capture.json'
        self.assertEqual(hashlib.sha256(original.read_bytes()).hexdigest(),
                         '41e844a31a13c822af5670c54c5b44cef25326d8bbbe9891ad71ed234eadf6f5')
        data = json.loads(original.read_text(encoding='utf-8'))
        rows = processor.decode_capture(data)
        monthly = processor.monthly_table(rows, data['captured_at_utc'])
        self.assertEqual(len(rows), 3234)
        self.assertEqual(len(monthly), 311)
        self.assertEqual(processor.missing_months([row['month'] for row in monthly]), [])
        self.assertTrue(all(row['primary_cash_brl'] is None for row in monthly if row['month'] < '2010-01'))
        self.assertEqual(monthly[-1]['coverage'], 'current_partial_month')
        special = [row for row in rows if not row['month']]
        self.assertEqual(len(special), 236)
        self.assertTrue(all(row['absolute_amount_brl'] == 0 for row in special))
        comparison = processor.compare_2010(monthly, ROOT / 'data/siga_direct/2010/siga_monthly.csv')
        self.assertTrue(all(row['total_difference_brl'] == 0 and row['financial_difference_brl'] == 0 for row in comparison))
        self.assertEqual(sum(row['primary_difference_brl'] for row in comparison), Decimal('-110138.96'))
        self.assertEqual(sum(row['unknown_difference_brl'] for row in comparison), Decimal('110138.96'))


if __name__ == '__main__':
    unittest.main()
