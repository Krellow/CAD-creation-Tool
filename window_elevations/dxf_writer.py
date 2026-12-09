"""Build the DXF document: layers, styles, blocks and inserts."""
from __future__ import annotations

import re
from pathlib import Path

import ezdxf
from ezdxf import units
from ezdxf.document import Drawing

from . import config
from .elevation import draw, fmt_mm
from .layout import grid_positions
from .validator import WindowRecord

ATTRIBUTES = ("NUMBER", "TYPE", "WIDTH", "HEIGHT", "QUANTITY")


def new_document() -> Drawing:
    doc = ezdxf.new("R2018", setup=True)
    doc.units = units.MM
    doc.header["$MEASUREMENT"] = 1  # metric
    doc.header["$LUNITS"] = 2       # decimal
    doc.header["$LTSCALE"] = 50.0

    for key, (name, colour) in config.LAYERS.items():
        doc.layers.add(name, color=colour, lineweight=config.LINEWEIGHTS.get(key, -3))
    doc.header["$LWDISPLAY"] = 1  # show lineweights

    if config.TEXT_STYLE not in doc.styles:
        doc.styles.add(config.TEXT_STYLE, font=config.TEXT_FONT)

    ds = doc.dimstyles.new(config.DIM_STYLE)
    ds.dxf.dimtxt = config.DIM_TEXT_HEIGHT
    ds.dxf.dimtxsty = config.TEXT_STYLE
    ds.dxf.dimasz = config.DIM_ARROW_SIZE
    ds.dxf.dimexo = config.DIM_EXT_OFFSET
    ds.dxf.dimexe = config.DIM_EXT_BEYOND
    ds.dxf.dimgap = config.DIM_TEXT_GAP
    ds.dxf.dimscale = 1.0
    ds.dxf.dimlfac = 1.0
    ds.dxf.dimlunit = 2   # decimal
    ds.dxf.dimdec = config.DIM_DECIMALS
    ds.dxf.dimzin = 8     # suppress trailing zeros
    ds.dxf.dimtad = 1     # text above the dimension line
    ds.dxf.dimtih = 0     # text aligned with dimension line
    ds.dxf.dimtoh = 0
    ds.dxf.dimclrd = 256  # ByLayer
    ds.dxf.dimclre = 256
    ds.dxf.dimclrt = 256
    if config.DIM_ARROW:
        ds.set_arrows(blk=config.DIM_ARROW)
        if config.DIM_ARROW.upper() in ("ARCHTICK", "OBLIQUE"):
            ds.dxf.dimdle = config.DIM_EXT_BEYOND  # extend line past ticks
    return doc


def block_name(number: str) -> str:
    return "WIN_" + re.sub(r'[<>/\\":;?*|,=`\s]', "_", number)


def add_window_block(doc: Drawing, rec: WindowRecord) -> bool:
    blk = doc.blocks.new(block_name(rec.number))
    has_symbol = draw(blk, rec)
    # Invisible attributes carry the schedule data; the label is plain text.
    h = config.LABEL_TEXT_HEIGHT
    for i, tag in enumerate(ATTRIBUTES):
        blk.add_attdef(tag, insert=(rec.frame_width + h, rec.height - rec.frame_width - h * 1.5 * (i + 1)),
                       dxfattribs={"layer": config.LAYERS["text"][0], "height": h,
                                   "style": config.TEXT_STYLE, "flags": 1})
    return has_symbol


def attribute_values(rec: WindowRecord) -> dict[str, str]:
    return {"NUMBER": rec.number, "TYPE": rec.type, "WIDTH": fmt_mm(rec.width),
            "HEIGHT": fmt_mm(rec.height), "QUANTITY": str(rec.quantity)}


def build(records: list[WindowRecord]) -> tuple[Drawing, list[str]]:
    """Return the document and a list of warnings."""
    doc = new_document()
    msp = doc.modelspace()
    warnings = []
    for rec, pos in zip(records, grid_positions(records)):
        if not add_window_block(doc, rec):
            warnings.append(f"{rec.number}: {rec.type} symbol not implemented yet; "
                            "drawn as frame and sash only")
        ref = msp.add_blockref(block_name(rec.number), pos)
        ref.add_auto_attribs(attribute_values(rec))
    return doc, warnings


def write(records: list[WindowRecord], path: str | Path) -> list[str]:
    doc, warnings = build(records)
    doc.saveas(path)
    return warnings
