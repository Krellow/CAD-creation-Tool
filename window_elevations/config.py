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

# Layer name -> ACI colour.
LAYERS = {
    "frame": ("WIN-FRAME", 7),
    "sash": ("WIN-SASH", 4),
    "symbols": ("WIN-SYMBOL", 1),
    "text": ("WIN-TEXT", 2),
    "dimensions": ("WIN-DIM", 3),
    "floor": ("WIN-FLOOR", 8),
}
