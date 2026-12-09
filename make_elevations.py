"""Excel window schedule -> DXF elevations.

Usage: python make_elevations.py input.xlsx output.dxf
"""
from __future__ import annotations

import argparse
import sys

from window_elevations.dxf_writer import write
from window_elevations.excel_reader import ScheduleFormatError, read_rows
from window_elevations.validator import validate


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("input", help="Excel schedule (.xlsx)")
    ap.add_argument("output", help="DXF file to write")
    ap.add_argument("--sheet", help="worksheet name (default: first sheet)")
    args = ap.parse_args(argv)

    try:
        rows = read_rows(args.input, args.sheet)
    except (ScheduleFormatError, FileNotFoundError, KeyError) as e:
        print(f"Cannot read {args.input}: {e}", file=sys.stderr)
        return 2

    records, report = validate(rows)
    if report:
        print(report.format())
    if not records:
        print("No valid windows; nothing written.", file=sys.stderr)
        return 1

    for w in write(records, args.output):
        print(f"Warning: {w}")
    print(f"Wrote {len(records)} window(s) to {args.output}")
    return 1 if report else 0


if __name__ == "__main__":
    sys.exit(main())
