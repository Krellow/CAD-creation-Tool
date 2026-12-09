# Handover: Window Elevation Tool (Excel to AutoCAD DXF)

Status (2026-12-09): Milestones 1–3 done, plus a macro-enabled Excel template. **M3 review in AutoCAD pending.** Next: Milestone 4. See section 13.

## 1. Goal

A standalone Python script that reads a window schedule from an Excel file and writes a DXF drawing of one elevation per window. The user opens the DXF in AutoCAD 2027 to review and edit, then saves as DWG from AutoCAD.

## 2. Decisions already made (do not re-ask)

| Topic | Decision |
|---|---|
| Approach | Standalone Python script, not an AutoCAD plugin. No AutoCAD needed to run it. |
| Libraries | `ezdxf` for DXF output, `openpyxl` for Excel, `pytest` for tests |
| Output | DXF saved as R2018, model space only, no title block or border |
| Purpose | Quick-reference schedule sheet, not construction drawings |
| Volume | Under 20 windows per file, mostly unique |
| Drawing units | Millimetres |
| Input units | mm, in, or ft, set per row in a Unit column. Decimal values only. |
| Window types | Fixed, Single-hung, Double-hung, Casement, Sliding. No awning, bay or arched. |
| Frame drawing | Double line: outer frame plus inner sash inset by the frame width. No mullion details. |
| Frame width | Read from Excel per window |
| Sill height | Measured from finished floor level. Draw a floor line under each window. |
| Opening symbols | Standard elevation convention (see section 5) |
| Layout | Grid that wraps to a new row after a configurable number of columns |
| Annotations | Window number, type name and quantity, overall width and height dimensions, sill height dimension |
| Text height | 75 mm for labels, 60 mm for dimensions, kept in one config block (readable at 1:50) |
| Blocks | Each window is a block with attributes: number, type, width, height, quantity |

## 3. Excel input format

One row per window. Header row required. Create a sample file with dropdowns for Type and Unit.

| Column | Notes |
|---|---|
| Window No. | Text, for example W1 |
| Type | One of the five types, case-insensitive |
| Width | Number, in the row's unit |
| Height | Number, in the row's unit |
| Frame Width | Number, in the row's unit |
| Sill Height | Number, in the row's unit. Measured from finished floor level. |
| Quantity | Whole number, 1 or more |
| Unit | mm, in, or ft |

## 4. Unit conversion and validation

- Convert everything to mm on read: 25.4 mm per inch, 304.8 mm per foot.
- Every module after the reader works only in mm.
- Blank or unknown Unit, unknown Type, missing values, and zero or negative sizes are errors.
- Frame width greater than half the window width or half the window height is an error.
- Collect all errors into a report with row numbers. Print the report, skip bad rows, and still draw valid rows.
- Out of scope: strings like `3'-6 1/2"`. Leave a clear place to add this later.

## 5. Drawing specification

**Elevation (per window block, origin at the bottom-left of the window):**
- Outer rectangle: width by height.
- Inner rectangle (sash/glass): inset by the frame width on all sides.
- Floor line: horizontal line below the window, offset down by the sill height, wider than the window.

**Opening symbols (standard elevation convention):**
- Fixed: no symbol.
- Casement: two lines forming a triangle that points to the hinge side. Hinge side defaults to left. Make it a config option.
- Single-hung and double-hung: horizontal meeting rail across the middle of the inner rectangle.
- Sliding: a vertical divider in the middle with an arrow on each panel pointing in opposite directions.

**Annotations:**
- Label above or beside each window: window number, type, and quantity (for example `W1 - Casement x2`).
- Linear dimensions for overall width (below) and height (side).
- A vertical dimension for sill height between the floor line and the window bottom.

**Layers:** separate layers for frame, sash, symbols, text, dimensions, and floor line. Layer names and colours go in config.

**Layout:** grid cell size is based on the largest window plus a configurable gap. Wrap after N columns (config, default 4). Test that text never overlaps with the smallest and largest windows.

## 6. Architecture

Suggested modules:
- `config`: text heights, gaps, grid columns, layer names and colours, default hinge side.
- `units`: conversion to mm.
- `excel_reader`: reads rows into window records.
- `validator`: returns valid records and an error report.
- `window_types`: one drawing function per type, behind a common interface so new types are easy to add.
- `layout`: places blocks on the grid.
- `dxf_writer`: creates the document, layers, dimension style, blocks and inserts, then saves.
- `main` (CLI): `python make_elevations.py input.xlsx output.dxf`.

Data model: one window record per row (number, type, width, height, frame width, sill height, quantity), all in mm.

## 7. Known pitfalls (verified in ezdxf documentation)

1. **Dimension style units.** The default `ezdxf` dimension style assumes 1 drawing unit = 1 m. Define a custom dimension style for millimetres (text height, arrow size, units) before adding dimensions.
2. **Dimensions need `.render()`.** AutoCAD will not display a dimension unless the anonymous block that `render()` creates exists. Call it on every dimension.
3. **Rendering differs from AutoCAD.** `ezdxf` does not apply every DIMSTYLE variable, so dimensions may look slightly different when opened in AutoCAD. Check in AutoCAD itself.
4. **Test dimensions at Milestone 3,** not at the end, because this is the biggest risk.
5. **DXF, not DWG.** `ezdxf` cannot write DWG. Optional route: the ODA File Converter via `ezdxf.addons.odafc`. Default is opening the DXF in AutoCAD and saving as DWG there.
6. **Dynamic blocks** are not something `ezdxf` creates. Use plain blocks with attributes.

## 8. Milestones and acceptance checks

| # | Milestone | Done when |
|---|---|---|
| 1 | Units and Excel reader | Unit tests pass for mm, in, ft, and bad rows |
| 2 | Validator and error report | Every error case in section 4 is caught, and valid rows still go through |
| 3 | Fixed window drawing with dimensions | DXF opens in AutoCAD 2027 with correct sizes and no errors |
| 4 | Other four types | Each symbol matches section 5 |
| 5 | Layout, floor line, annotations | 15 to 20 windows lay out with no overlapping text |
| 6 | Packaging | One command runs it, with sample Excel, README, and tests |

Show the user the output after Milestones 3, 4, and 5 so they can redirect early.

## 9. Testing

- Automated: unit tests for conversion and validation. For drawings, read the DXF back with `ezdxf` and assert frame sizes, entity counts, layer names and block attributes.
- Manual: open each milestone's DXF in AutoCAD 2027 and check against a short checklist (dimensions, text, layers, block behaviour).
- Test files: a clean file, a messy file with deliberate errors, a mixed-units file, and an extremes file (very small and very large windows).

## 10. Deliverables

- Python package or script with config file
- Sample Excel template with dropdowns
- Sample output DXF
- README: Excel format, how to run, how to add a window type
- Tests

## 11. Working agreement

- The user is comfortable with Python and scripting.
- Keep responses concise and direct.
- Ask the user before pushing anything to GitHub or any remote.
- Ask before changing any decision in section 2.

## 12. Open items (low priority, ask when relevant)

- Whether the casement hinge side should come from Excel instead of a config default.
- Whether to add an optional ODA File Converter step for direct DWG output.

## 13. Progress log (updated 2026-12-09)

### Done
| Item | Where |
|---|---|
| M1 units + Excel reader | `window_elevations/units.py`, `excel_reader.py` |
| M2 validator + error report | `window_elevations/validator.py` (`python -m window_elevations.validator file.xlsx`) |
| M3 fixed window, dims, floor line, label, grid, CLI | `elevation.py`, `window_types.py`, `layout.py`, `dxf_writer.py`, `make_elevations.py` |
| Excel template with dropdowns | `samples/window_schedule_template.xlsx` (generated by `window_elevations/template.py`) |
| Macro template: changing Unit converts the row's sizes in place | `samples/window_schedule_template.xlsm`, VBA in `tools/vba/WindowsSheet.vba`, built by `tools/build_xlsm.ps1` (Windows + Excel, needs "Trust access to the VBA project object model" on during the build). Tested on the user's PC: 36 in → 914.4 mm → 3 ft. |
| Tests | 90 pytest tests pass (`python -m pytest`) |

Architecture note: the reader returns raw cell values (`RawRow`); the validator checks them and converts to mm `WindowRecord`s. Everything after the validator is mm only. Reader matches headers case/spacing-insensitively, ignores extra columns (including the hidden `_PrevUnit` column I used by the macro).

### Choices made during the build (not in section 2; user can overrule)
- Duplicate window numbers are an error (number becomes the block name `WIN_<number>`).
- Sill height 0 is allowed; no sill dimension is drawn when it is 0.
- Frame width equal to half the width/height is an error (zero-size sash).
- Feet-inch strings are rejected with a clear message; the hook for a future parser is `units.parse_number`.
- Dimension style `WIN-MM`: arch ticks, 60 mm text, whole mm (`DIM_DECIMALS` in config), text above line, ByLayer colours. Every dimension is `.render()`ed.
- Each window block holds frame, sash, opening symbol, floor line, all dimensions and the label text. Attributes NUMBER, TYPE, WIDTH, HEIGHT, QUANTITY are invisible.
- Width dimension sits between window and floor; if the sill is under DIM_OFFSET + 150 (400 mm) it goes below the floor line.
- Grid: equal cells sized from the largest elevation + `GRID_GAP`; floor lines aligned within each row. Overlap test exists for small/large windows (`tests/test_dxf_output.py`).
- Non-fixed types currently draw frame + sash only and the CLI prints a warning (symbols are M4).

### Git
- Repo `Krellow/CAD-creation-Tool`, branch `claude/project-thread-w0hh5r`. No PR yet.
- Pushed: M1–M2 commit. **Not pushed** (local only in the cloud session that built them): M3 commit, macro template commit, this handover update. Ask the user before pushing.

### Outputs on the user's PC
All review outputs go to `K:\Programs\Github Projects\cadcreationtool\review\` (user's standing request):
- `review\m3\` — `m3_sample.dxf`, `m3_extremes.dxf` and PNG previews
- `review\window_schedule_template.xlsx` and `.xlsm`
- `review\build\` — scratch copy used to build the .xlsm (can be deleted)

### Pending / next steps
1. **User to review the M3 DXFs in AutoCAD 2027** (dimensions visible, text readable at 1:50, layers, attributes). Then push and start M4.
2. M4: opening symbols in `window_types.SYMBOLS` for Casement (triangle to hinge, `CASEMENT_HINGE_SIDE`), Single/Double-hung (meeting rail), Sliding (centre divider + opposite arrows). Show DXF after.
3. M5: verify 15–20 windows lay out with no overlapping text; refine label width estimate. Show DXF after.
4. M6: packaging, README polish, messy/extremes sample files, sample output DXF refresh.
5. Open items from section 12 still open.
