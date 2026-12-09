import pytest

from window_elevations.excel_reader import RawRow, read_rows
from window_elevations.validator import validate

GOOD = dict(number="W1", type="Fixed", width=1200, height=1500,
            frame_width=60, sill_height=900, quantity=2, unit="mm")


def row(n=2, **changes):
    return RawRow(n, {**GOOD, **changes})


def errors_for(**changes):
    valid, report = validate([row(**changes)])
    assert valid == []
    return [str(e) for e in report.errors]


def test_good_row_passes():
    (rec,), report = validate([row()])
    assert not report
    assert (rec.number, rec.type, rec.width, rec.height, rec.frame_width,
            rec.sill_height, rec.quantity) == ("W1", "Fixed", 1200, 1500, 60, 900, 2)


@pytest.mark.parametrize("unit,factor", [("mm", 1), ("in", 25.4), ("ft", 304.8)])
def test_converts_all_lengths_to_mm(unit, factor):
    (rec,), _ = validate([row(width=4, height=5, frame_width=0.5,
                              sill_height=2, unit=unit)])
    assert rec.width == pytest.approx(4 * factor)
    assert rec.height == pytest.approx(5 * factor)
    assert rec.frame_width == pytest.approx(0.5 * factor)
    assert rec.sill_height == pytest.approx(2 * factor)


@pytest.mark.parametrize("raw,canonical", [
    ("fixed", "Fixed"), ("CASEMENT", "Casement"), ("single hung", "Single-hung"),
    ("Double-Hung", "Double-hung"), ("sliding", "Sliding"),
])
def test_type_case_insensitive(raw, canonical):
    (rec,), _ = validate([row(type=raw)])
    assert rec.type == canonical


@pytest.mark.parametrize("unit", [None, "", "cm", "metres"])
def test_blank_or_unknown_unit(unit):
    (msg,) = errors_for(unit=unit)
    assert msg.startswith("Row 2, Unit:")


@pytest.mark.parametrize("wtype", ["Awning", "Bay", "Arched", "", None])
def test_unknown_or_missing_type(wtype):
    (msg,) = errors_for(type=wtype)
    assert msg.startswith("Row 2, Type:")


@pytest.mark.parametrize("fld,header", [
    ("number", "Window No."), ("width", "Width"), ("height", "Height"),
    ("frame_width", "Frame Width"), ("sill_height", "Sill Height"),
    ("quantity", "Quantity"),
])
def test_missing_values(fld, header):
    msgs = errors_for(**{fld: None})
    assert f"Row 2, {header}: value is missing" in msgs


@pytest.mark.parametrize("fld", ["width", "height", "frame_width"])
@pytest.mark.parametrize("value", [0, -10])
def test_zero_or_negative_sizes(fld, value):
    msgs = errors_for(**{fld: value})
    assert any("greater than zero" in m for m in msgs)


def test_zero_sill_allowed_negative_not():
    (rec,), _ = validate([row(sill_height=0)])
    assert rec.sill_height == 0
    assert any("negative" in m for m in errors_for(sill_height=-1))


@pytest.mark.parametrize("q", [0, -1, 1.5, "two"])
def test_bad_quantity(q):
    (msg,) = errors_for(quantity=q)
    assert msg.startswith("Row 2, Quantity:")


def test_non_numeric_size():
    (msg,) = errors_for(width="wide")
    assert "not a number" in msg


def test_frame_width_vs_half_width_and_height():
    assert any("half the width" in m for m in errors_for(width=100, frame_width=60))
    assert any("half the height" in m for m in errors_for(height=100, frame_width=60))
    msgs = errors_for(width=100, height=100, frame_width=60)
    assert sum("half the" in m for m in msgs) == 2


def test_frame_width_equal_to_half_is_error():
    # would leave a zero-size sash
    assert any("half the width" in m for m in errors_for(width=120, frame_width=60))


def test_all_errors_in_row_collected():
    msgs = errors_for(type="bay", unit="cm", width=-1, quantity=0)
    assert len(msgs) == 4


def test_duplicate_window_number():
    valid, report = validate([row(2), row(3, number="w1")])
    assert [r.row_number for r in valid] == [2]
    assert "duplicate window number" in str(report.errors[0])
    assert report.bad_rows == [3]


def test_bad_rows_skipped_valid_rows_kept_and_report_formats():
    rows = [row(2), row(3, number="W2", unit="cm"), row(4, number="W3", width=0),
            row(5, number="W4")]
    valid, report = validate(rows)
    assert [r.number for r in valid] == ["W1", "W4"]
    assert report.bad_rows == [3, 4]
    text = report.format()
    assert "2 error(s) in 2 row(s)" in text
    assert "Row 3, Unit" in text and "Row 4, Width" in text


def test_messy_file_end_to_end(make_xlsx):
    path = make_xlsx([
        ("W1", "Fixed", 1200, 1500, 60, 900, 2, "mm"),        # ok
        ("W2", "Awning", 1200, 1500, 60, 900, 1, "mm"),       # bad type
        ("W3", "Casement", 36, 48, 2, 30, 1, ""),             # blank unit
        (None,) * 8,                                          # blank, ignored
        ("W4", "Sliding", 6, 4, 0.25, 3, 1, "ft"),            # ok
        ("W5", "Fixed", "3'-6\"", 48, 2, 30, 1, "in"),        # feet-inch string
        ("W6", "Double-hung", 30, 60, 20, 30, 1, "in"),       # frame > half width
        ("W7", "Single-hung", 900, 1200, 50, 900, 0, "mm"),   # qty 0
    ])
    valid, report = validate(read_rows(path))
    assert [r.number for r in valid] == ["W1", "W4"]
    assert valid[1].width == pytest.approx(1828.8)
    assert report.bad_rows == [3, 4, 7, 8, 9]


def test_mixed_units_file(make_xlsx):
    path = make_xlsx([
        ("W1", "Fixed", 1000, 1000, 50, 900, 1, "mm"),
        ("W2", "Fixed", 40, 40, 2, 36, 1, "in"),
        ("W3", "Fixed", 4, 4, 0.2, 3, 1, "FT"),
    ])
    valid, report = validate(read_rows(path))
    assert not report
    assert [r.width for r in valid] == pytest.approx([1000, 1016, 1219.2])


def test_sample_template_reads_clean(tmp_path):
    from window_elevations.template import EXAMPLE_ROWS, write_template
    valid, report = validate(read_rows(write_template(tmp_path / "t.xlsx")))
    assert not report, report.format()
    assert len(valid) == len(EXAMPLE_ROWS)


def test_template_has_dropdowns(tmp_path):
    from openpyxl import load_workbook
    from window_elevations.template import write_template
    ws = load_workbook(write_template(tmp_path / "t.xlsx")).active
    lists = [dv.formula1 for dv in ws.data_validations.dataValidation if dv.type == "list"]
    assert '"Fixed,Single-hung,Double-hung,Casement,Sliding"' in lists
    assert '"mm,in,ft"' in lists


def test_template_prev_unit_column_hidden_and_ignored(tmp_path):
    from openpyxl import load_workbook
    from window_elevations.template import PREV_UNIT_HEADER, write_template
    path = write_template(tmp_path / "t.xlsx")
    ws = load_workbook(path).active
    assert ws["I1"].value == PREV_UNIT_HEADER
    assert ws.column_dimensions["I"].hidden
    assert ws["I2"].value == ws["H2"].value
    assert "_PrevUnit" not in read_rows(path)[0].values


def test_macro_template_reads_clean():
    from pathlib import Path
    path = Path(__file__).parent.parent / "samples" / "window_schedule_template.xlsm"
    valid, report = validate(read_rows(path))
    assert not report, report.format()
    assert len(valid) == 5
