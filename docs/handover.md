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
Done: Excel reader, validator, drawing, dimensions, layout, Excel template (plain and macro versions), all five opening symbols, 20-window layout test. 92 tests pass.
Not done: your review of the DXFs in AutoCAD, and packaging.

## Next
1. You review `review\m4_sample.dxf` and `review\m5_20windows.dxf` in AutoCAD.
2. Packaging: README refresh, messy-rows sample, refreshed sample DXF.

## Where things are
- Code: `original\` (clone of GitHub `Krellow/CAD-creation-Tool`, branch `claude/project-thread-w0hh5r`). My changes since then (symbols, tests) are not committed or pushed.
- Review outputs: `review\`.
- `simple\` is a rejected rebuild and can be deleted.

## Rules
- Keep replies short. Ask before pushing anything to GitHub.
- Ask before changing the decisions above.

## Open questions
- Should the casement hinge side come from Excel instead of config?
- Add optional DWG output through the ODA File Converter?
