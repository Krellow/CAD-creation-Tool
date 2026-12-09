# Window Elevation Tool

Reads a window schedule from Excel and writes a DXF (R2018, millimetres) with one elevation per window, for opening in AutoCAD. Short plan and decisions: [docs/handover.md](docs/handover.md).

Each window is a block with a frame, sash(es), glass, floor line, width/height/sill dimensions and a label. Types: Fixed, Single-hung, Double-hung, Casement (dashed swing to the hinge side), Sliding.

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

`samples/messy_example.xlsx` has deliberate errors (unknown type, missing unit, negative size, frame too wide, duplicate number); run it to see the error report. The exit code is 1 when rows were skipped.

Check a schedule: `python -m window_elevations.validator schedule.xlsx`

Regenerate the template: `python -m window_elevations.template samples/window_schedule_template.xlsx`

## Changing the design

- Look and sizes (text height, bead width, lineweights, layers, hinge side, grid): `window_elevations/config.py`.
- Add a window type: write a function in `window_elevations/window_types.py` that draws the contents inside the frame, register it in `TYPES`, and add its name to `WINDOW_TYPES` in `config.py`.
- After a design change, regenerate the sample: `python make_elevations.py samples/window_schedule_template.xlsx samples/sample_output.dxf`
