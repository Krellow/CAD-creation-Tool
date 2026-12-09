"""Per-type elevation geometry.

Every type draws the same frame and sash; a type only adds its opening
symbol. To add a type: write a function `symbol(layout, rec, sash, layer)`
that draws into `layout`, register it in SYMBOLS under its canonical name,
and add the name to config.WINDOW_TYPES.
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


def draw_frame_and_sash(layout, rec: WindowRecord) -> Rect:
    """Outer frame and inner sash. Origin = bottom-left of the window."""
    outer = Rect(0, 0, rec.width, rec.height)
    f = rec.frame_width
    sash = Rect(f, f, rec.width - f, rec.height - f)
    layout.add_lwpolyline(outer.corners, close=True, dxfattribs={"layer": layer("frame")})
    layout.add_lwpolyline(sash.corners, close=True, dxfattribs={"layer": layer("sash")})
    return sash


def _fixed(layout, rec, sash, lyr):
    pass  # fixed windows have no opening symbol


def _line(layout, a, b, lyr):
    layout.add_line(a, b, dxfattribs={"layer": lyr})


def _casement(layout, rec, sash, lyr):
    """Triangle whose point touches the hinge side."""
    my = (sash.y0 + sash.y1) / 2
    if config.CASEMENT_HINGE_SIDE == "right":
        far, hinge = sash.x0, sash.x1
    else:
        far, hinge = sash.x1, sash.x0
    _line(layout, (far, sash.y0), (hinge, my), lyr)
    _line(layout, (far, sash.y1), (hinge, my), lyr)


def _hung(layout, rec, sash, lyr):
    """Horizontal meeting rail across the middle of the sash."""
    my = (sash.y0 + sash.y1) / 2
    _line(layout, (sash.x0, my), (sash.x1, my), lyr)


def _sliding(layout, rec, sash, lyr):
    """Centre divider with an arrow on each panel, pointing opposite ways."""
    mx, my = (sash.x0 + sash.x1) / 2, (sash.y0 + sash.y1) / 2
    _line(layout, (mx, sash.y0), (mx, sash.y1), lyr)
    pw = sash.x1 - mx
    head = min(80.0, pw * 0.15)
    for x_from, x_to in ((mx - pw * 0.2, sash.x0 + pw * 0.2),
                         (mx + pw * 0.2, sash.x1 - pw * 0.2)):
        d = 1 if x_to > x_from else -1
        _line(layout, (x_from, my), (x_to, my), lyr)
        _line(layout, (x_to, my), (x_to - d * head, my + head / 2), lyr)
        _line(layout, (x_to, my), (x_to - d * head, my - head / 2), lyr)


SymbolFn = Callable[[object, WindowRecord, Rect, str], None]

SYMBOLS: dict[str, SymbolFn] = {
    "Fixed": _fixed,
    "Casement": _casement,
    "Single-hung": _hung,
    "Double-hung": _hung,
    "Sliding": _sliding,
}


def draw_window(layout, rec: WindowRecord) -> bool:
    """Draw frame, sash and symbol. Returns False if the type has no symbol yet."""
    sash = draw_frame_and_sash(layout, rec)
    fn = SYMBOLS.get(rec.type)
    if fn is None:
        return False
    fn(layout, rec, sash, layer("symbols"))
    return True
