
import os

os.system("")      # switches ON colour support in the Windows terminal

# ---------- Graph colours (hex codes for matplotlib) ----------
GRAPH_COLORS = {
    "Free":         "#ececec",
    "On Time":      "#0aac23",
    "Delayed":      "#fbb315",
    "Delay hours":  "#dc3c3d",
    "Cancelled":    "#9c9c9c",
    "Remote Stand": "#f18a59",
}

# Gate size colours (bar chart): one colour per size
SIZE_COLORS = {"S": "#257de0", "M": "#f47230", "L": "#00b894"}
SIZE_NAMES = {"S": "Small", "M": "Medium", "L": "Large"}

LINE_COLOR = "#257de0"        # line graph colour
TEXT_DARK = "#191919"
TEXT_LIGHT = "#666666"

# ---------- Terminal colours (ANSI codes) ----------
# Printing these special codes changes the colour of the text after them.
RESET = "\033[0m"
BOLD = "\033[1m"
TERMINAL_COLORS = {
    "On Time":      "\033[92m",   # bright green
    "Delayed":      "\033[93m",   # bright yellow
    "Cancelled":    "\033[90m",   # grey
    "Remote Stand": "\033[91m",   # bright red/orange
    "title":        "\033[96m",   # cyan
}


def colored(text, key):
    """Return text wrapped in the terminal colour for this key."""
    return TERMINAL_COLORS.get(key, "") + str(text) + RESET
