# Window Elevation Tool (Excel to AutoCAD DXF)

Updated 2026-12-09.

## What it does
`python make_elevations.py schedule.xlsx out.dxf` reads a window schedule from Excel and writes a DXF with one elevation per window. Open it in AutoCAD, check it, save as DWG. It is a quick-reference sheet, not construction drawings.

## Decisions
- Standalone Python (`ezdxf`, `openpyxl`, `pytest`). No AutoCAD needed to run it.
- DXF R2018, model space, millimetres, no title block.
- Excel columns: Window No., Type, Width, Height, Frame Width, Sill Height, Quantity, Unit (mm, in or ft per row, decimals only).
- Types: Fixed, Single-hung, Double-hung, Casement, Sliding.
- Each window is a block with attributes (number, type, width, height, quantity). It has a double-line frame, a floor line at the sill height, a label, and width, height and sill dimensions.
- Settings (text heights, grid columns, layers, hinge side) live in `window_elevations/config.py`.
- Bad Excel rows are reported with row numbers and skipped. Valid rows still draw.

## Status
Done: Excel reader, validator, drafter-style drawing for all five types, dimensions, layout (20-window test), Excel template with dropdowns, messy-rows sample, README. 93 tests pass.
Not done: your review of the DXFs in AutoCAD.

## Next
1. You review `review/drafter-style-elevations/sample_5windows.dxf` and `review/drafter-style-elevations/stress_test_20windows.dxf` in AutoCAD.
2. Design tweaks as needed (see README, "Changing the design").
3. Open a pull request when you are happy.

## Where things are
- Code: this repo (GitHub `Krellow/CAD-creation-Tool`, branch `main`). Everything is committed and pushed.
- Review outputs: `review/<milestone>/` in this repo. Current milestone: `review/drafter-style-elevations/`.
- Test schedules: `samples/` (includes `stress_test_20windows.xlsx`).
- `simple\` is a rejected rebuild and can be deleted.

## Rules
- Keep replies short. Ask before pushing anything to GitHub.
- Ask before changing the decisions above.

## Open questions
- Should the casement hinge side come from Excel instead of config?
- Add optional DWG output through the ODA File Converter?
