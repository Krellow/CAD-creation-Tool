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


SymbolFn = Callable[[object, WindowRecord, Rect, str], None]

SYMBOLS: dict[str, SymbolFn] = {
    "Fixed": _fixed,
}


def draw_window(layout, rec: WindowRecord) -> bool:
    """Draw frame, sash and symbol. Returns False if the type has no symbol yet."""
    sash = draw_frame_and_sash(layout, rec)
    fn = SYMBOLS.get(rec.type)
    if fn is None:
        return False
    fn(layout, rec, sash, layer("symbols"))
    return True
