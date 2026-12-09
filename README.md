# Window Elevation Tool

Reads a window schedule from Excel and writes a DXF (R2018, millimetres) with one elevation per window, for opening in AutoCAD. Plan and fixed decisions: [docs/handover.md](docs/handover.md).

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

Use `samples/window_schedule_template.xlsm` (dropdowns for Type and Unit). Click *Enable Content* when opening it: changing a row's Unit then converts that row's Width, Height, Frame Width and Sill Height in place (macro in `tools/vba/WindowsSheet.vba`, previous unit kept in hidden column I). `samples/window_schedule_template.xlsx` is the same without the macro. First sheet, header in row 1; column order doesn't matter, extra columns are ignored.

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

Regenerate the templates: `python -m window_elevations.template samples/window_schedule_template.xlsx`, then on Windows with Excel `powershell -ExecutionPolicy Bypass -File tools\build_xlsm.ps1` (needs "Trust access to the VBA project object model" on while it runs).
