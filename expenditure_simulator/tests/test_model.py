import sys
import unittest
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_model as model


class ExpenditureSimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.history = pd.read_csv(ROOT / "results/history_components.csv")
        cls.projection = pd.read_csv(ROOT / "results/annual_projection.csv")

    def test_historical_components_reconcile_to_rtn_total(self):
        total = self.history[[c for c in model.HISTORY_COMPONENTS]].sum(axis=1)
        np.testing.assert_allclose(total, self.history.Primary_total, rtol=0, atol=1e-6)

    def test_2027_official_cash_anchor_and_component_partition(self):
        self.assertAlmostEqual(sum(model.PLOA_CASH.values()), model.PLOA_CASH_TOTAL, places=6)
        base = self.projection.query("scenario == 'LC200_baseline' and year == 2027").iloc[0]
        self.assertAlmostEqual(base.unconstrained_primary_expenditure_brl_bn, model.PLOA_CASH_TOTAL, places=5)
        self.assertAlmostEqual(base.effective_primary_balance_brl_bn, 18.6, places=4)
        self.assertAlmostEqual(base.target_adjusted_primary_balance_brl_bn, 83.3356, places=4)

    def test_ceiling_and_balance_identities(self):
        expected_total = (self.projection.outside_ceiling_spending_proxy_brl_bn
                          + self.projection.inside_ceiling_spending_brl_bn)
        np.testing.assert_allclose(expected_total, self.projection.total_primary_expenditure_brl_bn, atol=1e-6)
        np.testing.assert_allclose(self.projection.inside_ceiling_nonfund_spending_brl_bn
                                   + self.projection.pec_investment_fund_reallocation_brl_bn,
                                   self.projection.inside_ceiling_spending_brl_bn, atol=1e-6)
        self.assertTrue((self.projection.inside_ceiling_spending_brl_bn
                         <= self.projection.ceiling_brl_bn + 1e-6).all())
        np.testing.assert_allclose(self.projection.revenue_brl_bn - self.projection.total_primary_expenditure_brl_bn,
                                   self.projection.effective_primary_balance_brl_bn, atol=1e-6)
        np.testing.assert_allclose(self.projection.effective_primary_balance_brl_bn
                                   + self.projection.target_adjustment_brl_bn,
                                   self.projection.target_adjusted_primary_balance_brl_bn, atol=1e-6)

    def test_legal_scenarios_are_distinct_and_triggered_with_lags(self):
        y27 = self.projection.query("year == 2027").set_index("scenario")
        self.assertTrue(bool(y27.loc["PEC_non_cumulative", "debt_trigger_lagged_dbgg_increase"]))
        self.assertAlmostEqual(y27.loc["LC239_conditional", "ceiling_brl_bn"], 2564.026722, places=3)
        self.assertAlmostEqual(y27.loc["PEC_non_cumulative", "ceiling_brl_bn"],
                               model.PLOA_CEILING - model.PEC_2027_ANNOUNCED_SAVING, places=4)
        self.assertAlmostEqual(y27.loc["PEC_non_cumulative", "pec_investment_fund_reallocation_brl_bn"], 17.3, places=3)
        self.assertAlmostEqual(y27.loc["PEC_non_cumulative", "additional_unallocated_pec_cut_required_brl_bn"], 13.3, places=3)
        y28 = self.projection.query("year == 2028").set_index("scenario")
        self.assertNotAlmostEqual(y28.loc["PEC_non_cumulative", "ceiling_brl_bn"],
                                  y28.loc["PEC_cumulative_1.8", "ceiling_brl_bn"], places=3)

    def test_filed_pec_text_is_mapped_separately_from_faq_scenario_inputs(self):
        mapping = pd.read_csv(ROOT / "results/pec26_legal_mapping.csv")
        self.assertGreaterEqual(len(mapping), 12)
        self.assertEqual(set(mapping.proposal), {"PEC 26/2026, initial Senate text filed 2026-12-08"})
        self.assertIn("Tax expenditures", set(mapping.measure))
        self.assertIn("Temporary below-1.8% spending growth", set(mapping.measure))
        growth = mapping.loc[mapping.measure.eq("Temporary below-1.8% spending growth"),
                             "core_model_treatment"].iloc[0]
        self.assertIn("not stated as a statutory amount", growth)
        report = json.loads((ROOT / "results/run_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["pec_legislative_status"]["identifier"], "PEC 26/2026")
        self.assertEqual(report["pec_legislative_status"]["initial_text_filed_date"], "2026-12-08")

    def test_floor_is_cross_cutting_not_added(self):
        row = self.projection.query("scenario == 'LC200_baseline' and year == 2027").iloc[0]
        self.assertAlmostEqual(row.floor_protected_health_education_brl_bn, 272.16 + 138.8, places=4)
        self.assertLess(row.floor_protected_health_education_brl_bn,
                        row.inside_ceiling_demand_brl_bn)
        self.assertAlmostEqual(row.total_primary_expenditure_brl_bn, model.PLOA_CASH_TOTAL, places=4)

    def test_rolling_origin_backtests_and_dashboard_exist(self):
        scores = pd.read_csv(ROOT / "results/backtest_scores.csv")
        self.assertIn("validation", set(scores.period))
        self.assertIn("holdout", set(scores.period))
        self.assertTrue((ROOT / "results/benchmark_backtests.csv").exists())
        summary = pd.read_csv(ROOT / "results/benchmark_method_summary.csv")
        self.assertIn("bottom_up_nested_selected", set(summary.method))
        self.assertIn("bottom_up_logtrend5", set(summary.method))
        self.assertTrue((ROOT / "results/model_vs_official_benchmarks.csv").exists())
        self.assertTrue((ROOT / "results/dashboard.html").exists())
        self.assertTrue((ROOT / "results/pec_announced_measures.csv").exists())
        self.assertTrue((ROOT / "results/figures/debt_scenarios.png").exists())
        self.assertFalse((ROOT / "results/figures/chart_palette.json").exists())

    def test_plan_savings_and_overlap_accounting(self):
        savings = pd.read_csv(ROOT / "results/plan_savings_comparison.csv")
        interactions = pd.read_csv(ROOT / "results/plan_interactions.csv")
        self.assertEqual(set(savings.scenario), set(model.SCENARIOS))
        baseline = savings[savings.scenario.eq("LC200_baseline")]
        np.testing.assert_allclose(baseline.annual_savings_nominal_brl_bn, 0.0, atol=1e-8)
        np.testing.assert_allclose(baseline.cumulative_savings_real2027_brl_bn, 0.0, atol=1e-8)
        np.testing.assert_allclose(savings.effective_primary_balance_improvement_brl_bn,
                                   savings.annual_savings_nominal_brl_bn, atol=1e-6)
        row = interactions.query("year == 2027").iloc[0]
        self.assertAlmostEqual(row.interaction_annual_combined_minus_standalone_sum_brl_bn,
                               row.combined_annual_savings_brl_bn - row.standalone_sum_annual_savings_brl_bn,
                               places=6)
        self.assertTrue((ROOT / "results/policy_scenario_registry.csv").exists())
        self.assertTrue((ROOT / "results/figures/scenario_savings_all_plans.png").exists())
        dashboard = (ROOT / "results/dashboard.html").read_text(encoding="utf-8")
        self.assertIn("Cumulative real spending savings vs LC 200", dashboard)
        self.assertIn("Overlap / erosion", dashboard)

    def test_category_paths_reconcile_and_show_allocation_assumptions(self):
        paths = pd.read_csv(ROOT / "results/component_group_scenario_paths.csv")
        self.assertEqual(set(paths.allocation_rule), {
            "unconstrained_demand", "discretionary_first", "pro_rata"
        })
        for rule in paths.allocation_rule.unique():
            rows = paths[paths.allocation_rule.eq(rule)]
            self.assertEqual(set(rows.scenario), set(model.SCENARIOS))
            self.assertEqual(len(rows), len(model.SCENARIOS) * 10)
            if rule == "unconstrained_demand":
                np.testing.assert_allclose(
                    rows.total_grouped_spending_brl_bn,
                    rows.scenario_total_primary_expenditure_brl_bn, atol=1e-6
                )
            else:
                np.testing.assert_allclose(
                    rows.total_grouped_spending_brl_bn,
                    rows.scenario_total_primary_expenditure_brl_bn, atol=1e-6
                )
                np.testing.assert_allclose(
                    rows.allocation_reconciliation_error_brl_bn, 0.0, atol=1e-6
                )
        demand = paths[paths.allocation_rule.eq("unconstrained_demand")]
        np.testing.assert_allclose(
            demand.groupby("year").mandatory_flow_controlled_brl_bn.nunique(), 1
        )
        np.testing.assert_allclose(
            demand.groupby("year").discretionary_brl_bn.nunique(), 1
        )
        self.assertTrue((ROOT / "results/figures/mandatory_discretionary_scenarios.png").exists())
        dashboard = (ROOT / "results/dashboard.html").read_text(encoding="utf-8")
        for expected in ("Mandatory / flow-controlled and discretionary spending",
                         "Discretionary absorbs in-ceiling cuts first",
                         "Pro-rata allocation of in-ceiling spending",
                         "not estimated or observed category execution",
                         "id=\"categoryTable\""):
            self.assertIn(expected, dashboard)


if __name__ == "__main__":
    unittest.main()
