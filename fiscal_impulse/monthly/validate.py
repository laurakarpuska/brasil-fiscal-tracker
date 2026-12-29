"""Read-only checks for the monthly workbook. Recalculate/save in Excel first."""
import argparse
from pathlib import Path
from math import isclose
from openpyxl import load_workbook

parser=argparse.ArgumentParser()
parser.add_argument("--file",type=Path,default=Path(__file__).with_name("Brasil_Impulso_Fiscal_12m.xlsx"))
path=parser.parse_args().file
values = load_workbook(path, data_only=True)
formulas = load_workbook(path)
assert formulas.sheetnames[:6] == [
    "Dashboard", "Monthly", "Rolling 12m", "% of GDP", "Fiscal Impulse", "Methodology"
]
assert "Annual Comparison" in formulas.sheetnames
assert len(formulas["Dashboard"]._charts) == 3
for sheet in values:
    errors = [cell.coordinate for row in sheet for cell in row if cell.data_type == "e"]
    assert not errors, f"{sheet.title}: Excel errors at {errors[:10]}"

def numeric(x):
    return isinstance(x, (int, float))

def close(a, b):
    return isclose(a, b, abs_tol=1e-8)

imp = values["Fiscal Impulse"]
for r in range(9, imp.max_row + 1):
    _, _, observed, cycle, oil, temporary, calendar, structural, bndes, financial, demand, *_ = [
        c.value for c in imp[r]
    ]
    if numeric(structural):
        assert close(structural, sum([observed, cycle, oil, temporary, calendar])), f"Structural row {r}"
    if numeric(demand):
        assert close(demand, sum([observed, cycle, oil, bndes, financial])), f"Demand row {r}"

gdp = values["% of GDP"]
dashboard = values["Dashboard"]
for column, address in [(3, "N5"), (8, "N6"), (11, "N7")]:
    latest = max((r for r in range(9, gdp.max_row + 1) if numeric(gdp.cell(r, column).value)), default=0)
    assert latest and dashboard[address].value == latest, "Recalculate and save in Excel before validating."
    print(f"{gdp.cell(8, column).value}: {gdp.cell(latest, 2).value:%Y-%m}")

# Reconstructed 2026 IFI receipt benchmark; deviations after revisions require review.
for r in (228, 229):
    expected, reconstructed = (values["Methodology"].cell(r, c).value for c in (3, 4))
    if numeric(expected) and numeric(reconstructed):
        if close(expected, reconstructed):
            print("IFI benchmark reconciled:", r, expected)
        else:
            print("REVIEW: revised IFI benchmark difference", r, reconstructed - expected)

print("PASS: workbook structure, formula results, impulse decomposition and coverage.")
