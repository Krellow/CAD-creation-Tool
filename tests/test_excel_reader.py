import pytest

from window_elevations.excel_reader import ScheduleFormatError, read_rows


def test_reads_rows_with_excel_row_numbers(make_xlsx):
    path = make_xlsx([
        ("W1", "Fixed", 1200, 1500, 60, 900, 2, "mm"),
        ("W2", "Casement", 36, 48, 2, 30, 1, "in"),
    ])
    rows = read_rows(path)
    assert [r.row_number for r in rows] == [2, 3]
    assert rows[0].values == {
        "number": "W1", "type": "Fixed", "width": 1200, "height": 1500,
        "frame_width": 60, "sill_height": 900, "quantity": 2, "unit": "mm",
    }


def test_blank_rows_skipped_but_numbering_kept(make_xlsx):
    path = make_xlsx([
        ("W1", "Fixed", 1200, 1500, 60, 900, 2, "mm"),
        (None,) * 8,
        ("W2", "Fixed", 1200, 1500, 60, 900, 2, "mm"),
    ])
    assert [r.row_number for r in read_rows(path)] == [2, 4]


def test_headers_case_and_order_insensitive_extra_columns_ignored(make_xlsx):
    header = ["unit", "Notes", "WINDOW NO", "type", "width", "height",
              "frame_width", "Sill-Height", "quantity"]
    path = make_xlsx([("ft", "x", "W9", "sliding", 4, 3, 0.25, 3, 1)], header=header)
    (row,) = read_rows(path)
    assert row.values["number"] == "W9"
    assert row.values["unit"] == "ft"
    assert "Notes" not in row.values


def test_strings_are_stripped(make_xlsx):
    (row,) = read_rows(make_xlsx([(" W1 ", " Fixed ", 1, 1, 0.1, 0, 1, " mm ")]))
    assert row.values["number"] == "W1"
    assert row.values["unit"] == "mm"


def test_missing_columns_reported(make_xlsx):
    path = make_xlsx([], header=["Window No.", "Type", "Width"])
    with pytest.raises(ScheduleFormatError, match="Height.*Unit"):
        read_rows(path)


def test_empty_sheet(make_xlsx):
    with pytest.raises(ScheduleFormatError, match="header row"):
        read_rows(make_xlsx([], header=None))


def test_short_bad_rows_still_read(make_xlsx):
    (row,) = read_rows(make_xlsx([("W1", "Fixed")]))
    assert row.values["width"] is None
    assert row.values["unit"] is None
