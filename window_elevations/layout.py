"""Place elevations on a grid that wraps after config.GRID_COLUMNS."""
from __future__ import annotations

from . import config
from .elevation import extents
from .validator import WindowRecord


def grid_positions(records: list[WindowRecord], columns: int | None = None,
                   gap: float | None = None) -> list[tuple[float, float]]:
    """Insertion point (window bottom-left) for each record.

    All cells are the same size (largest elevation plus the gap). Within a
    row every floor line sits at the same level, so sill heights compare
    visually. Rows run downwards from y = 0.
    """
    if not records:
        return []
    columns = columns or config.GRID_COLUMNS
    gap = config.GRID_GAP if gap is None else gap
    ext = [extents(r) for r in records]
    # Extents measured from the floor line rather than the window origin.
    above = max(e.ymax + r.sill_height for e, r in zip(ext, records))
    below = max(-(e.ymin + r.sill_height) for e, r in zip(ext, records))
    cell_w = max(e.width for e in ext) + gap
    cell_h = above + below + gap
    out = []
    for i, (e, r) in enumerate(zip(ext, records)):
        col, row = i % columns, i // columns
        floor_y = -row * cell_h - above
        out.append((col * cell_w - e.xmin, floor_y + r.sill_height))
    return out
