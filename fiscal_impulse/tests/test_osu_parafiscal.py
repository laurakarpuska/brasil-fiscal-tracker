"""Regression checks for the archived OSU programme and method-bridge data."""
from __future__ import annotations

import csv
import json
import math
import unittest
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "fiscal_impulse"
DATA = ROOT / "data"
RESULTS = ROOT / "results"


def rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


class OSUParafiscalAuditTests(unittest.TestCase):
    def test_program_year_extraction_preserves_scope_and_missing_status(self):
        data = rows(DATA / "osu_credit_programs_annual.csv")
        self.assertEqual(len(data), 621)
        self.assertEqual(len({row["program"] for row in data}), 27)
        self.assertEqual((min(int(row["year"]) for row in data), max(int(row["year"]) for row in data)), (2003, 2025))
        self.assertEqual(Counter(row["source_value_status"] for row in data), {
            "reported": 577, "blank": 29, "not_disclosed": 15
        })
        rs_rows = [row for row in data if row["program"] == "Programa Emergencial para o Rio Grande do Sul"]
        self.assertEqual([(int(row["year"]), row["source_value_status"]) for row in rs_rows if int(row["year"]) <= 2023],
                         [(year, "blank") for year in range(2003, 2024)])

    def test_extraction_manifest_and_complete_year_totals(self):
        manifest = json.loads((RESULTS / "osu_credit_programs_extraction_manifest.json").read_text(encoding="utf-8"))
        data = rows(DATA / "osu_credit_programs_annual.csv")
        self.assertEqual(manifest["output_rows"], len(data))
        self.assertEqual(len(manifest["source_sha256"]), 64)
        self.assertEqual(manifest["source_value_status_counts"], dict(Counter(row["source_value_status"] for row in data)))
        checks = manifest["complete_year_total_checks"]
        self.assertEqual({int(check["year"]) for check in checks}, {2024, 2025})
        for check in checks:
            self.assertLessEqual(abs(check["difference_brl_thousand"]), 0.01)

    def test_appendix_c_programme_components_reconcile_to_official_totals(self):
        components = rows(DATA / "osu_credit_methodology_bridge_programs.csv")
        official = {int(row["year"]): row for row in rows(DATA / "osu_credit_methodology_bridge.csv")}
        self.assertEqual(len(components), 40)
        by_year = defaultdict(list)
        for row in components:
            by_year[int(row["year"])].append(row)
        self.assertEqual(set(by_year), {2020, 2021, 2022, 2023, 2024})
        for year, values in by_year.items():
            aggregate = official[year]
            old_sum = sum(float(row["old_method_brl_mn"]) for row in values)
            new_sum = sum(float(row["new_method_simulation_brl_mn"]) for row in values)
            self.assertLessEqual(abs(old_sum - float(aggregate["published_credit_subsidies_brl_mn"])), 0.0011)
            self.assertLessEqual(abs(new_sum - float(aggregate["new_method_comparable_credit_subsidies_brl_mn"])), 0.0011)

    def test_primary_scope_crosswalk_uses_exact_workbook_rows(self):
        data = rows(DATA / "osu_credit_programs_annual.csv")
        programme_by_row = {int(row["source_tab_row"]): row["program"] for row in data if int(row["year"]) == 2025}
        for item in rows(DATA / "osu_credit_primary_scope.csv"):
            if item["tab1_row"]:
                self.assertEqual(programme_by_row[int(item["tab1_row"])], item["osu_workbook_program"])
        statuses = {item["primary_impact_status"] for item in rows(DATA / "osu_credit_primary_scope.csv")}
        self.assertIn("partial", statuses)
        self.assertIn("not_individually_identified", statuses)

    def test_2024_method_revision_is_not_misreported_as_policy_change(self):
        result = rows(RESULTS / "osu_credit_methodology_change_by_program.csv")
        year = [row for row in result if int(row["year"]) == 2024]
        change = {row["program"]: float(row["method_change_brl_mn"]) for row in year}
        self.assertTrue(math.isclose(change["FIES"], -11782.945, abs_tol=0.001))
        self.assertTrue(math.isclose(change["FMM"], 9541.550, abs_tol=0.001))
        audit = json.loads((RESULTS / "osu_credit_methodology_bridge_audit.json").read_text(encoding="utf-8"))
        self.assertEqual(audit["official_aggregate_method_change_brl_mn"]["2024"], -4990.534)
        self.assertLessEqual(audit["maximum_component_total_discrepancy_brl_mn"], 0.0011)


if __name__ == "__main__":
    unittest.main()

