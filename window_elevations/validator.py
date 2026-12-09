"""Check raw rows and convert them to millimetre WindowRecords."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import config
from .excel_reader import COLUMNS, RawRow
from .units import LengthParseError, normalize_unit, parse_number, to_mm


@dataclass(frozen=True)
class WindowRecord:
    """One valid window. All lengths in millimetres."""
    number: str
    type: str  # canonical name from config.WINDOW_TYPES
    width: float
    height: float
    frame_width: float
    sill_height: float
    quantity: int
    row_number: int


@dataclass(frozen=True)
class RowError:
    row_number: int
    column: str  # header text, or "" for row-level errors
    message: str

    def __str__(self) -> str:
        where = f"Row {self.row_number}"
        if self.column:
            where += f", {self.column}"
        return f"{where}: {self.message}"


@dataclass
class ErrorReport:
    errors: list[RowError] = field(default_factory=list)

    def __bool__(self) -> bool:
        return bool(self.errors)

    def __len__(self) -> int:
        return len(self.errors)

    @property
    def bad_rows(self) -> list[int]:
        return sorted({e.row_number for e in self.errors})

    def format(self) -> str:
        if not self.errors:
            return "No errors."
        lines = [
            f"{len(self.errors)} error(s) in {len(self.bad_rows)} row(s); "
            "these rows were skipped:"
        ]
        lines += [f"  {e}" for e in sorted(self.errors, key=lambda e: e.row_number)]
        return "\n".join(lines)


def _type_key(text: str) -> str:
    return re.sub(r"[\s_\-]", "", text).lower()


_TYPES = {_type_key(t): t for t in config.WINDOW_TYPES}

_SIZE_FIELDS = ("width", "height", "frame_width")


def _validate_row(row: RawRow) -> tuple[WindowRecord | None, list[RowError]]:
    v = row.values
    errs: list[RowError] = []

    def err(fld: str, msg: str) -> None:
        errs.append(RowError(row.row_number, COLUMNS.get(fld, ""), msg))

    number = "" if v.get("number") is None else str(v["number"]).strip()
    if not number:
        err("number", "value is missing")

    raw_type = v.get("type")
    wtype = _TYPES.get(_type_key(str(raw_type))) if raw_type not in (None, "") else None
    if raw_type in (None, ""):
        err("type", "value is missing")
    elif wtype is None:
        err("type", f"unknown type {raw_type!r}; expected one of "
            + ", ".join(config.WINDOW_TYPES))

    raw_unit = v.get("unit")
    unit = normalize_unit(raw_unit)
    if raw_unit in (None, ""):
        err("unit", "value is missing")
    elif unit is None:
        err("unit", f"unknown unit {raw_unit!r}; expected mm, in or ft")

    lengths: dict[str, float] = {}
    for fld in (*_SIZE_FIELDS, "sill_height"):
        try:
            n = parse_number(v.get(fld))
        except LengthParseError as e:
            err(fld, str(e))
            continue
        if fld in _SIZE_FIELDS and n <= 0:
            err(fld, f"must be greater than zero (got {n:g})")
        elif fld == "sill_height" and n < 0:
            err(fld, f"cannot be negative (got {n:g})")
        else:
            lengths[fld] = n

    quantity = None
    try:
        q = parse_number(v.get("quantity"))
        if q != int(q) or q < 1:
            err("quantity", f"must be a whole number, 1 or more (got {q:g})")
        else:
            quantity = int(q)
    except LengthParseError as e:
        err("quantity", str(e))

    w, h, f = (lengths.get(k) for k in _SIZE_FIELDS)
    if w is not None and f is not None and f * 2 >= w:
        err("frame_width", f"frame width {f:g} must be less than half the width {w:g}")
    if h is not None and f is not None and f * 2 >= h:
        err("frame_width", f"frame width {f:g} must be less than half the height {h:g}")

    if errs:
        return None, errs
    mm = {k: to_mm(n, unit) for k, n in lengths.items()}
    return WindowRecord(
        number=number, type=wtype, quantity=quantity, row_number=row.row_number,
        **mm,
    ), []


def validate(rows: list[RawRow]) -> tuple[list[WindowRecord], ErrorReport]:
    """Return the valid records (in mm) and a report of every error found."""
    report = ErrorReport()
    candidates: list[WindowRecord] = []
    for row in rows:
        rec, errs = _validate_row(row)
        report.errors.extend(errs)
        if rec:
            candidates.append(rec)

    # Window numbers become block names, so they must be unique.
    seen: dict[str, int] = {}
    for row in rows:
        num = str(row.values.get("number") or "").strip()
        if num:
            seen.setdefault(num.lower(), row.row_number)
    valid = []
    for rec in candidates:
        first = seen[rec.number.lower()]
        if first != rec.row_number:
            report.errors.append(RowError(
                rec.row_number, COLUMNS["number"],
                f"duplicate window number {rec.number!r} (first used in row {first})",
            ))
        else:
            valid.append(rec)
    return valid, report


if __name__ == "__main__":  # python -m window_elevations.validator schedule.xlsx
    import sys
    from .excel_reader import read_rows

    recs, rep = validate(read_rows(sys.argv[1]))
    for r in recs:
        print(f"  {r.number:<6} {r.type:<12} {r.width:8.1f} x {r.height:8.1f} mm"
              f"  frame {r.frame_width:.1f}  sill {r.sill_height:.1f}  x{r.quantity}")
    print(f"{len(recs)} valid window(s).")
    print(rep.format())
