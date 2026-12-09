"""Per-type elevation geometry.

Every window gets an outer frame. A type function then
draws what is inside the frame (sashes, glass, opening symbol). To add a
type: write `fn(layout, rec, inner, lyr)` that draws into `layout`, where
`inner` is the opening inside the frame and `lyr` the symbol layer; register
it in TYPES under its canonical name and add the name to config.WINDOW_TYPES.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from . import config
from .validator import WindowRecord


@dataclass(frozen=True)
class Rect:
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def corners(self):
        return [(self.x0, self.y0), (self.x1, self.y0),
                (self.x1, self.y1), (self.x0, self.y1)]


def layer(key: str) -> str:
    return config.LAYERS[key][0]


def _line(layout, a, b, key, **attribs):
    layout.add_line(a, b, dxfattribs={"layer": layer(key), **attribs})


def _rect(layout, r: Rect, key):
    layout.add_lwpolyline(r.corners, close=True, dxfattribs={"layer": layer(key)})


def _glass(layout, r: Rect):
    """Glass pane with two diagonal reflection lines near the upper right."""
    if r.x1 - r.x0 < 20 or r.y1 - r.y0 < 20:
        return
    _rect(layout, r, "glass")
    s = min(r.x1 - r.x0, r.y1 - r.y0)
    if s < 250:
        return
    for dx in (0, -0.1 * s):
        _line(layout, (r.x1 - .55 * s + dx, r.y1 - .55 * s),
              (r.x1 - .15 * s + dx, r.y1 - .15 * s), "glass")


def _sash(layout, r: Rect):
    """Sash outline with its glass inset by the bead width."""
    _rect(layout, r, "sash")
    b = config.BEAD_WIDTH
    _glass(layout, Rect(r.x0 + b, r.y0 + b, r.x1 - b, r.y1 - b))


def _arrow(layout, x_from, x_to, y):
    d = 1 if x_to > x_from else -1
    _line(layout, (x_from, y), (x_to, y), "symbols")
    _line(layout, (x_to, y), (x_to - d * 80, y + 40), "symbols")
    _line(layout, (x_to, y), (x_to - d * 80, y - 40), "symbols")


def _fixed(layout, rec, inner, lyr):
    _sash(layout, inner)


def _casement(layout, rec, inner, lyr):
    """Dashed triangle whose point touches the hinge side; handle opposite."""
    _sash(layout, inner)
    my = (inner.y0 + inner.y1) / 2
    right = config.CASEMENT_HINGE_SIDE == "right"
    far, hinge = (inner.x0, inner.x1) if right else (inner.x1, inner.x0)
    dashed = {"linetype": "DASHED"}
    _line(layout, (far, inner.y0), (hinge, my), "symbols", **dashed)
    _line(layout, (far, inner.y1), (hinge, my), "symbols", **dashed)
    cx = far + (config.BEAD_WIDTH / 2 if right else -config.BEAD_WIDTH / 2)
    _rect(layout, Rect(cx - 12, my - 60, cx + 12, my + 60), "symbols")


def _hung(layout, rec, inner, lyr):
    """Upper and lower sash overlapping at a meeting rail."""
    my = (inner.y0 + inner.y1) / 2
    r = config.MEETING_RAIL
    _sash(layout, Rect(inner.x0, my - r, inner.x1, inner.y1))
    _sash(layout, Rect(inner.x0, inner.y0, inner.x1, my + r))


def _sliding(layout, rec, inner, lyr):
    """Two overlapping sashes, an arrow on each pointing opposite ways."""
    mx, my = (inner.x0 + inner.x1) / 2, (inner.y0 + inner.y1) / 2
    r = config.MEETING_RAIL
    _sash(layout, Rect(inner.x0, inner.y0, mx + r, inner.y1))
    _sash(layout, Rect(mx - r, inner.y0, inner.x1, inner.y1))
    pw = (inner.x1 - inner.x0) / 2
    _arrow(layout, mx - pw * .2, inner.x0 + pw * .25, my)
    _arrow(layout, mx + pw * .2, inner.x1 - pw * .25, my)


TypeFn = Callable[[object, WindowRecord, Rect, str], None]

TYPES: dict[str, TypeFn] = {
    "Fixed": _fixed,
    "Casement": _casement,
    "Single-hung": _hung,
    "Double-hung": _hung,
    "Sliding": _sliding,
}


def draw_window(layout, rec: WindowRecord) -> bool:
    """Draw the frame and the type's contents. Origin = bottom-left of the window.
    Returns False if the type has no drawing function."""
    fn = TYPES.get(rec.type)
    if fn is None:
        return False
    w, h, f = rec.width, rec.height, rec.frame_width
    _rect(layout, Rect(0, 0, w, h), "frame")
    fn(layout, rec, Rect(f, f, w - f, h - f), layer("symbols"))
    return True
