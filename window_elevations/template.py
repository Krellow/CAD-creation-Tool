"""Create the sample Excel schedule with dropdowns for Type and Unit.

Run:  python -m window_elevations.template samples/window_schedule_template.xlsx
"""
from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from . import config
from .excel_reader import COLUMNS

EXAMPLE_ROWS = [
    ("W1", "Fixed", 1200, 1500, 60, 900, 2, "mm"),
    ("W2", "Casement", 600, 1200, 50, 900, 4, "mm"),
    ("W3", "Double-hung", 36, 60, 2.5, 30, 3, "in"),
    ("W4", "Single-hung", 3, 5, 0.2, 3, 1, "ft"),
    ("W5", "Sliding", 1800, 1200, 60, 1000, 2, "mm"),
]

DATA_ROWS = 200  # rows that get dropdowns/validation

# Hidden helper column used by the .xlsm macro (tools/vba/WindowsSheet.vba)
# to remember each row's previous unit. The reader ignores it.
PREV_UNIT_HEADER = "_PrevUnit"


def build_workbook(examples: bool = True) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = "Windows"
    headers = list(COLUMNS.values())
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="DDEBF7")
        ws.column_dimensions[get_column_letter(c)].width = 14
    ws.freeze_panes = "A2"

    prev_col = len(headers) + 1
    ws.cell(row=1, column=prev_col, value=PREV_UNIT_HEADER)
    ws.column_dimensions[get_column_letter(prev_col)].hidden = True

    if examples:
        for r in EXAMPLE_ROWS:
            ws.append(list(r) + [r[-1]])

    col = {f: get_column_letter(i + 1) for i, f in enumerate(COLUMNS)}
    last = DATA_ROWS + 1

    def add(dv: DataValidation, field: str) -> None:
        ws.add_data_validation(dv)
        dv.add(f"{col[field]}2:{col[field]}{last}")

    add(DataValidation(type="list", formula1='"' + ",".join(config.WINDOW_TYPES) + '"',
                       allow_blank=True, showErrorMessage=True,
                       errorTitle="Window type", error="Pick a type from the list."),
        "type")
    add(DataValidation(type="list", formula1='"' + ",".join(config.UNITS) + '"',
                       allow_blank=True, showErrorMessage=True,
                       errorTitle="Unit", error="Pick mm, in or ft."),
        "unit")
    for f in ("width", "height", "frame_width"):
        add(DataValidation(type="decimal", operator="greaterThan", formula1="0",
                           allow_blank=True, showErrorMessage=True,
                           error="Enter a decimal number greater than 0."), f)
    add(DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0",
                       allow_blank=True, showErrorMessage=True,
                       error="Enter a decimal number, 0 or more."), "sill_height")
    add(DataValidation(type="whole", operator="greaterThanOrEqual", formula1="1",
                       allow_blank=True, showErrorMessage=True,
                       error="Enter a whole number, 1 or more."), "quantity")
    return wb


def write_template(path: str | Path, examples: bool = True) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    build_workbook(examples).save(path)
    return path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "samples/window_schedule_template.xlsx"
    print(f"Wrote {write_template(out)}")
