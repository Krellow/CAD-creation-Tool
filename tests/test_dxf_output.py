import ezdxf
import pytest

from window_elevations import config
from window_elevations.dxf_writer import ATTRIBUTES, block_name, write
from window_elevations.elevation import extents, label_text
from window_elevations.layout import grid_positions
from window_elevations.validator import WindowRecord


def rec(number="W1", type="Fixed", width=1200, height=1500, frame_width=60,
        sill_height=900, quantity=2):
    return WindowRecord(number, type, width, height, frame_width, sill_height,
                        quantity, row_number=2)


@pytest.fixture
def written(tmp_path):
    def _write(records):
        path = tmp_path / "out.dxf"
        write(records, path)
        doc = ezdxf.readfile(path)
        return doc
    return _write


def polylines(block, layer):
    return [e for e in block if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == layer]


def bbox(pl):
    pts = list(pl.vertices())
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def test_document_settings(written):
    doc = written([rec()])
    assert doc.dxfversion == "AC1032"  # R2018
    assert doc.units == ezdxf.units.MM
    assert doc.header["$MEASUREMENT"] == 1
    for name, colour in config.LAYERS.values():
        assert doc.layers.get(name).color == colour
    ds = doc.dimstyles.get(config.DIM_STYLE)
    assert ds.dxf.dimtxt == config.DIM_TEXT_HEIGHT
    assert ds.dxf.dimscale == 1.0 and ds.dxf.dimlfac == 1.0
    assert len(doc.audit().errors) == 0


def test_frame_and_sash_sizes(written):
    blk = written([rec()]).blocks.get("WIN_W1")
    (outer,) = polylines(blk, config.LAYERS["frame"][0])
    (sash,) = polylines(blk, config.LAYERS["sash"][0])
    assert bbox(outer) == pytest.approx((0, 0, 1200, 1500))
    assert bbox(sash) == pytest.approx((60, 60, 1140, 1440))
    assert outer.closed and sash.closed


def test_floor_line(written):
    blk = written([rec(sill_height=900)]).blocks.get("WIN_W1")
    (line,) = [e for e in blk if e.dxftype() == "LINE"
               and e.dxf.layer == config.LAYERS["floor"][0]]
    assert line.dxf.start.y == line.dxf.end.y == -900
    assert line.dxf.start.x < 0 and line.dxf.end.x > 1200


def dims(block):
    return [e for e in block if e.dxftype() == "DIMENSION"]


def test_dimensions_rendered_with_correct_values(written):
    doc = written([rec(width=1200, height=1500, sill_height=900)])
    ds = dims(doc.blocks.get("WIN_W1"))
    assert len(ds) == 3
    for d in ds:
        assert d.dxf.layer == config.LAYERS["dimensions"][0]
        assert d.dxf.dimstyle == config.DIM_STYLE
        geometry = d.dxf.get("geometry")
        assert geometry and geometry in doc.blocks  # .render() was called
    assert sorted(round(d.get_measurement()) for d in ds) == [900, 1200, 1500]


def test_zero_sill_has_no_sill_dimension(written):
    doc = written([rec(sill_height=0)])
    assert len(dims(doc.blocks.get("WIN_W1"))) == 2


def test_block_attributes_and_label(written):
    doc = written([rec(number="W 7", width=914.4, quantity=3)])
    name = block_name("W 7")
    assert name == "WIN_W_7"
    (ref,) = doc.modelspace().query("INSERT")
    assert ref.dxf.name == name
    values = {a.dxf.tag: a.dxf.text for a in ref.attribs}
    assert values == {"NUMBER": "W 7", "TYPE": "Fixed", "WIDTH": "914.4",
                      "HEIGHT": "1500", "QUANTITY": "3"}
    assert set(values) == set(ATTRIBUTES)
    texts = [e for e in doc.blocks.get(name) if e.dxftype() == "TEXT"]
    assert [t.dxf.text for t in texts] == ["W 7 - Fixed x3"]
    assert texts[0].dxf.height == config.LABEL_TEXT_HEIGHT


def test_imperial_record_draws_in_mm(written):
    # 36" x 60" with 2.5" frame, as the validator would produce
    blk = written([rec(width=914.4, height=1524, frame_width=63.5)]).blocks.get("WIN_W1")
    (outer,) = polylines(blk, config.LAYERS["frame"][0])
    assert bbox(outer) == pytest.approx((0, 0, 914.4, 1524))


def _boxes(records):
    out = []
    for r, (x, y) in zip(records, grid_positions(records)):
        e = extents(r)
        out.append((x + e.xmin, y + e.ymin, x + e.xmax, y + e.ymax))
    return out


def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def test_grid_no_overlap_small_and_large():
    records = [rec(f"W{i}", width=w, height=h, frame_width=20, sill_height=s)
               for i, (w, h, s) in enumerate(
                   [(300, 300, 0), (6000, 3000, 2000), (450, 2400, 100),
                    (3000, 600, 1500), (300, 300, 900), (1200, 1500, 900)], 1)]
    boxes = _boxes(records)
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            assert not _overlap(boxes[i], boxes[j]), (records[i].number, records[j].number)


def test_grid_wraps_and_aligns_floor_lines():
    records = [rec(f"W{i}", sill_height=s) for i, s in enumerate([900, 0, 1200, 600, 900], 1)]
    pos = grid_positions(records, columns=4)
    floors = [y - r.sill_height for r, (x, y) in zip(records, pos)]
    assert len(set(floors[:4])) == 1           # first row shares a floor level
    assert floors[4] < floors[0]               # fifth wraps to a new row
    assert pos[4][0] == pytest.approx(pos[0][0])


def test_label_fits_cell_for_tiny_window():
    r = rec("W100", type="Double-hung", width=300, height=300, quantity=12)
    e = extents(r)
    assert e.width >= len(label_text(r)) * config.LABEL_TEXT_HEIGHT * 0.6


def test_opening_symbols_drawn_for_each_type():
    import ezdxf
    from window_elevations.dxf_writer import build, block_name
    from window_elevations.validator import WindowRecord
    import inspect
    fields = [f for f in inspect.signature(WindowRecord).parameters]
    expected = {"Fixed": 0, "Casement": 2, "Single-hung": 1, "Double-hung": 1, "Sliding": 7}
    for typ, n in expected.items():
        kw = dict(number="W1", type=typ, width=1200.0, height=1500.0,
                  frame_width=60.0, sill_height=900.0, quantity=1, row_number=2)
        doc, warnings = build([WindowRecord(**{k: kw[k] for k in fields})])
        assert warnings == []
        blk = doc.blocks.get(block_name("W1"))
        assert sum(1 for e in blk if e.dxf.layer == "WIN-SYMBOL") == n, typ


def test_twenty_windows_no_overlap():
    import itertools
    sizes = [(300, 300, 0), (6000, 3000, 2000), (450, 2400, 100), (3000, 600, 1500),
             (1200, 1500, 900), (900, 1200, 1000)]
    types = ["Fixed", "Casement", "Single-hung", "Double-hung", "Sliding"]
    records = [rec(f"W{i + 1}", type=types[i % 5], width=w, height=h, frame_width=40,
                   sill_height=s, quantity=i % 12 + 1)
               for i, (w, h, s) in zip(range(20), itertools.cycle(sizes))]
    boxes = _boxes(records)
    for i, j in itertools.combinations(range(20), 2):
        assert not _overlap(boxes[i], boxes[j]), (records[i].number, records[j].number)
