# Window Elevation Tool

Reads a window schedule from Excel and writes a DXF (R2018, millimetres) with one elevation per window, for opening in AutoCAD. Plan and fixed decisions: [docs/handover.md](docs/handover.md).

Status: Milestones 1 and 2 (Excel reader, unit conversion, validation). Drawing comes next.

## Setup

```
pip install -r requirements.txt
python -m pytest
```

## Excel format

Use `samples/window_schedule_template.xlsx` (dropdowns for Type and Unit). First sheet, header in row 1; column order doesn't matter, extra columns are ignored.

| Column | Notes |
|---|---|
| Window No. | Text, unique (e.g. W1) |
| Type | Fixed, Single-hung, Double-hung, Casement, Sliding (case-insensitive) |
| Width, Height, Frame Width | Decimal number > 0, in the row's unit |
| Sill Height | Decimal number >= 0, from finished floor level |
| Quantity | Whole number >= 1 |
| Unit | mm, in or ft |

Frame width must be less than half the width and half the height. Bad rows are reported with their Excel row number and skipped; valid rows still go through.

Check a schedule: `python -m window_elevations.validator schedule.xlsx`

Regenerate the template: `python -m window_elevations.template samples/window_schedule_template.xlsx`
