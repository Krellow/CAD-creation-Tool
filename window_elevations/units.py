"""Length parsing and conversion to millimetres."""
from __future__ import annotations

MM_PER_UNIT = {"mm": 1.0, "in": 25.4, "ft": 304.8}

# Spellings accepted for each unit (compared lower-case, stripped).
_UNIT_ALIASES = {
    "mm": "mm",
    "in": "in", "inch": "in", "inches": "in", '"': "in",
    "ft": "ft", "foot": "ft", "feet": "ft", "'": "ft",
}


class LengthParseError(ValueError):
    """A cell value could not be read as a length."""


def normalize_unit(raw) -> str | None:
    """Return 'mm', 'in' or 'ft', or None if blank/unknown."""
    if raw is None:
        return None
    return _UNIT_ALIASES.get(str(raw).strip().lower())


def parse_number(raw) -> float:
    """Read a decimal number from a cell value.

    Only plain decimals are supported. Architectural strings such as
    3'-6 1/2" are out of scope: add a parser here (e.g. parse_feet_inches)
    and call it before the float() fallback when that is needed.
    """
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        raise LengthParseError("value is missing")
    if isinstance(raw, bool):
        raise LengthParseError(f"{raw!r} is not a number")
    if isinstance(raw, (int, float)):
        return float(raw)
    text = str(raw).strip()
    try:
        return float(text)
    except ValueError:
        if any(c in text for c in "'\"/-"):
            raise LengthParseError(
                f"{text!r} is not a decimal number "
                "(feet-inch strings are not supported yet)"
            ) from None
        raise LengthParseError(f"{text!r} is not a number") from None


def to_mm(value: float, unit: str) -> float:
    """Convert a value in 'mm', 'in' or 'ft' to millimetres."""
    try:
        return value * MM_PER_UNIT[unit]
    except KeyError:
        raise ValueError(f"unknown unit {unit!r}") from None
