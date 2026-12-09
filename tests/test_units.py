import pytest

from window_elevations.units import (
    LengthParseError, normalize_unit, parse_number, to_mm,
)


@pytest.mark.parametrize("value,unit,expected", [
    (1200, "mm", 1200.0),
    (1, "in", 25.4),
    (36.5, "in", 927.1),
    (1, "ft", 304.8),
    (3.5, "ft", 1066.8),
])
def test_to_mm(value, unit, expected):
    assert to_mm(value, unit) == pytest.approx(expected)


def test_to_mm_unknown_unit():
    with pytest.raises(ValueError):
        to_mm(1, "cm")


@pytest.mark.parametrize("raw,expected", [
    ("mm", "mm"), (" MM ", "mm"), ("in", "in"), ("Inches", "in"),
    ("ft", "ft"), ("FEET", "ft"), ("cm", None), ("", None), (None, None),
])
def test_normalize_unit(raw, expected):
    assert normalize_unit(raw) == expected


@pytest.mark.parametrize("raw,expected", [
    (12, 12.0), (12.5, 12.5), ("12.5", 12.5), (" 900 ", 900.0), ("-3", -3.0),
])
def test_parse_number(raw, expected):
    assert parse_number(raw) == expected


@pytest.mark.parametrize("raw", [None, "", "  ", "abc", True])
def test_parse_number_rejects(raw):
    with pytest.raises(LengthParseError):
        parse_number(raw)


def test_feet_inch_string_has_clear_message():
    with pytest.raises(LengthParseError, match="feet-inch strings are not supported"):
        parse_number("3'-6 1/2\"")
