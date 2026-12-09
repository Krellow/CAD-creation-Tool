"""One window elevation: geometry, floor line, dimensions, label.

All coordinates are relative to the window's bottom-left corner.
`extents()` must stay in step with `draw()`; layout uses it to size cells.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import config
from .validator import WindowRecord
from .window_types import draw_window, layer

# Average glyph width as a fraction of text height. Deliberately generous
# (Arial capitals average ~0.7) so layout never underestimates label width.
CHAR_WIDTH_FACTOR = 0.8


def label_text(rec: WindowRecord) -> str:
    return f"{rec.number} - {rec.type} x{rec.quantity}"


def fmt_mm(v: float) -> str:
    return f"{v:.0f}" if abs(v - round(v)) < 0.05 else f"{v:.1f}"


def width_dim_below_floor(rec: WindowRecord) -> bool:
    """Width dimension goes under the floor line when the sill is too low
    to fit it between the window and the floor."""
    return rec.sill_height < config.DIM_OFFSET + 150


def width_dim_y(rec: WindowRecord) -> float:
    if width_dim_below_floor(rec):
        return -rec.sill_height - config.DIM_OFFSET
    return -config.DIM_OFFSET


@dataclass(frozen=True)
class Extents:
    xmin: float
    ymin: float
    xmax: float
    ymax: float

    @property
    def width(self) -> float:
        return self.xmax - self.xmin

    @property
    def height(self) -> float:
        return self.ymax - self.ymin


def extents(rec: WindowRecord) -> Extents:
    """Conservative bounding box of everything draw() produces."""
    dim_text_reach = config.DIM_OFFSET + config.DIM_TEXT_GAP + config.DIM_TEXT_HEIGHT * 1.2
    label_w = len(label_text(rec)) * config.LABEL_TEXT_HEIGHT * CHAR_WIDTH_FACTOR
    xmin = min(-config.FLOOR_OVERHANG, -dim_text_reach)
    xmax = max(rec.width + config.FLOOR_OVERHANG, rec.width + dim_text_reach, label_w)
    ymin = min(-rec.sill_height, width_dim_y(rec) - config.DIM_EXT_BEYOND - config.DIM_ARROW_SIZE)
    ymax = rec.height + config.LABEL_GAP + config.LABEL_TEXT_HEIGHT * 1.3
    return Extents(xmin, ymin, xmax, ymax)


def draw(layout, rec: WindowRecord) -> bool:
    """Draw the whole elevation into a layout (normally the window's block)."""
    has_symbol = draw_window(layout, rec)
    w, h, sill = rec.width, rec.height, rec.sill_height

    # Floor line (finished floor level).
    layout.add_line((-config.FLOOR_OVERHANG, -sill), (w + config.FLOOR_OVERHANG, -sill),
                    dxfattribs={"layer": layer("floor")})

    dim = {"dimstyle": config.DIM_STYLE, "dxfattribs": {"layer": layer("dimensions")}}
    # Overall width (below).
    layout.add_linear_dim(base=(w / 2, width_dim_y(rec)), p1=(0, 0), p2=(w, 0), **dim).render()
    # Overall height (left side).
    layout.add_linear_dim(base=(-config.DIM_OFFSET, h / 2), p1=(0, 0), p2=(0, h),
                          angle=90, **dim).render()
    # Sill height (right side), floor line to window bottom.
    if sill > 0:
        layout.add_linear_dim(base=(w + config.DIM_OFFSET, -sill / 2), p1=(w, -sill),
                              p2=(w, 0), angle=90, **dim).render()

    # Label.
    layout.add_text(label_text(rec), height=config.LABEL_TEXT_HEIGHT, dxfattribs={
        "layer": layer("text"), "style": config.TEXT_STYLE,
        "insert": (0, h + config.LABEL_GAP),
    })
    return has_symbol
