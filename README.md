# Window Elevation Tool

Reads a window schedule from Excel and writes a DXF (R2018, millimetres) with one elevation per window, for opening in AutoCAD. Short plan and decisions: [docs/handover.md](docs/handover.md).

Status: Milestone 3 (frame, sash, floor line, dimensions, label, grid). Opening symbols for non-fixed types come in Milestone 4.

## Setup

```
pip install -r requirements.txt
python -m pytest
```

## Run

```
python make_elevations.py samples/window_schedule_template.xlsx out.dxf
```

Open the DXF in AutoCAD and save as DWG there. Settings (text heights, layers, grid columns, dimension style) are in `window_elevations/config.py`.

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
