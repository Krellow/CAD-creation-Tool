"""Read raw window rows from an Excel schedule.

The reader only extracts cell values; window_elevations.validator checks
them and converts them to millimetre WindowRecords.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from openpyxl import load_workbook

# Field name -> header text expected in row 1 (matched case-insensitively,
# ignoring spaces, dots, underscores and hyphens).
COLUMNS = {
    "number": "Window No.",
    "type": "Type",
    "width": "Width",
    "height": "Height",
    "frame_width": "Frame Width",
    "sill_height": "Sill Height",
    "quantity": "Quantity",
    "unit": "Unit",
}


class ScheduleFormatError(ValueError):
    """The workbook as a whole cannot be read (e.g. missing columns)."""


@dataclass(frozen=True)
class RawRow:
    """One spreadsheet row, values exactly as read from the cells."""
    row_number: int  # Excel row number, 1-based, as the user sees it
    values: dict


def _key(text) -> str:
    return re.sub(r"[\s._\-]", "", str(text or "")).lower()


_HEADER_KEYS = {_key(h): field for field, h in COLUMNS.items()}


def read_rows(path: str | Path, sheet: str | None = None) -> list[RawRow]:
    """Read every non-blank data row below the header row."""
    wb = load_workbook(path, data_only=True, read_only=True)
    try:
        ws = wb[sheet] if sheet else wb.worksheets[0]
        rows = ws.iter_rows(values_only=True)
        header = next(rows, None)
        if header is None:
            raise ScheduleFormatError("sheet is empty; a header row is required")

        col_index: dict[str, int] = {}
        for i, cell in enumerate(header):
            field = _HEADER_KEYS.get(_key(cell))
            if field and field not in col_index:
                col_index[field] = i
        missing = [COLUMNS[f] for f in COLUMNS if f not in col_index]
        if missing:
            raise ScheduleFormatError(
                "missing column(s) in header row: " + ", ".join(missing)
            )

        out = []
        for row_number, row in enumerate(rows, start=2):
            values = {
                f: (row[i] if i < len(row) else None) for f, i in col_index.items()
            }
            values = {
                f: (v.strip() if isinstance(v, str) else v) for f, v in values.items()
            }
            if all(v is None or v == "" for v in values.values()):
                continue
            out.append(RawRow(row_number, values))
        return out
    finally:
        wb.close()
