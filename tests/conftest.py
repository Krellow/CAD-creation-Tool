import pytest
from openpyxl import Workbook

from window_elevations.excel_reader import COLUMNS

HEADERS = list(COLUMNS.values())


@pytest.fixture
def make_xlsx(tmp_path):
    """Write rows (header row first unless header=None) to an .xlsx file."""
    def _make(rows, header=HEADERS, name="schedule.xlsx"):
        wb = Workbook()
        ws = wb.active
        if header is not None:
            ws.append(list(header))
        for r in rows:
            ws.append(list(r))
        path = tmp_path / name
        wb.save(path)
        return path
    return _make
