"""Inventory workbook sheets and nonempty cells for adapter development."""
from pathlib import Path
import json
from openpyxl import load_workbook
ROOT = Path(__file__).resolve().parent
inventory = []
for path in sorted((ROOT / "raw").glob("*/source.xlsx")):
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheets = []
    for sheet in workbook:
        rows = []
        for row in sheet.iter_rows(max_row=30, max_col=20, values_only=True):
            rows.append(list(row))
        sheets.append(dict(name=sheet.title, max_row=sheet.max_row, max_column=sheet.max_column, sample=rows))
    inventory.append(dict(file=str(path.relative_to(ROOT)), sheets=sheets))
    workbook.close()
if not inventory:
    raise RuntimeError("No workbooks available")
(ROOT / "schema_inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
