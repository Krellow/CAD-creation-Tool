"""All tunable settings in one place. Drawing values are in millimetres."""

# Window types accepted in the Type column (canonical display names).
WINDOW_TYPES = ("Fixed", "Single-hung", "Double-hung", "Casement", "Sliding")

# Units accepted in the Unit column.
UNITS = ("mm", "in", "ft")

# Text heights (mm), readable at 1:50.
LABEL_TEXT_HEIGHT = 75.0
DIM_TEXT_HEIGHT = 60.0

# Layout grid.
GRID_COLUMNS = 4
GRID_GAP = 1500.0

# Casement hinge side default: "left" or "right".
CASEMENT_HINGE_SIDE = "left"

# Text style used for labels, attributes and dimensions.
TEXT_STYLE = "WIN-TEXT"
TEXT_FONT = "arial.ttf"

# Dimension style (all mm).
DIM_STYLE = "WIN-MM"
DIM_OFFSET = 250.0       # object to dimension line
DIM_ARROW = "ARCHTICK"   # any AutoCAD arrow name, "" for closed filled
DIM_ARROW_SIZE = 40.0
DIM_EXT_OFFSET = 30.0    # gap between object and extension line (DIMEXO)
DIM_EXT_BEYOND = 40.0    # extension past dimension line (DIMEXE)
DIM_TEXT_GAP = 20.0      # dimension line to text (DIMGAP)
DIM_DECIMALS = 0         # decimal places shown in dimension text

# Label above each window ("W1 - Casement x2").
LABEL_GAP = 200.0        # window top to label baseline

# Floor line extends this far past each side of the window.
FLOOR_OVERHANG = 500.0

# Window detailing (mm).
BEAD_WIDTH = 40.0        # sash rail width: sash edge to glass edge
MEETING_RAIL = 15.0      # half the overlap of two sashes at a meeting rail

# Layer name -> ACI colour.
LAYERS = {
    "frame": ("WIN-FRAME", 7),
    "sash": ("WIN-SASH", 4),
    "glass": ("WIN-GLASS", 5),
    "symbols": ("WIN-SYMBOL", 1),
    "text": ("WIN-TEXT", 2),
    "dimensions": ("WIN-DIM", 3),
    "floor": ("WIN-FLOOR", 8),
}

# Layer key -> lineweight in 1/100 mm (heavy frame, light glass).
LINEWEIGHTS = {
    "frame": 50, "sash": 25, "glass": 13,
    "symbols": 18, "text": 18, "dimensions": 13, "floor": 35,
}
