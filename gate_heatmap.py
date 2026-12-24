import numpy as np
import matplotlib.pyplot as plt                  # R13: plotting
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from gate_matrix import flight_label
from colors import GRAPH_COLORS, TEXT_DARK

# Codes used inside the colour matrix
FREE, ON_TIME, DELAYED, DELAY_HOURS = 0, 1, 2, 3


def status_matrix(matrix, flight_list):
    """Build a second matrix of the same shape that stores a colour code
    (0-3) for every cell instead of a flight code."""
    codes = np.zeros(matrix.shape, dtype=int)
    for row in range(matrix.shape[0]):
        for hour in range(matrix.shape[1]):
            value = matrix[row, hour]
            if value == 0:
                continue                                 # stays FREE
            flight = flight_list[value - 1]
            if flight["delay_min"] == 0:
                codes[row, hour] = ON_TIME
            elif hour < flight["departure_hour"]:
                codes[row, hour] = DELAYED               # normal stay
            else:
                codes[row, hour] = DELAY_HOURS           # extra stay due to delay
    return codes


def draw_heatmap(ax, matrix, gate_list, flight_list, show_numbers=True):
    """Draw the colour-coded heat map on one set of axes (ax)."""
    codes = status_matrix(matrix, flight_list)
    num_gates, num_hours = matrix.shape

    # One colour per code, in the same order as the codes 0, 1, 2, 3
    cmap = ListedColormap([GRAPH_COLORS["Free"], GRAPH_COLORS["On Time"],
                           GRAPH_COLORS["Delayed"], GRAPH_COLORS["Delay hours"]])
    ax.imshow(codes, cmap=cmap, aspect="auto", vmin=0, vmax=3)

    # Row labels = gate IDs (with size), column labels = hours
    gate_names = []
    for g in gate_list:
        gate_names.append(f"{g['gate_id']} ({g['max_size']})")
    ax.set_yticks(range(num_gates), gate_names)
    ax.set_xticks(range(num_hours), range(num_hours), fontsize=8)

    ax.set_title("Gate Occupancy Heat Map (Gate x Hour)", fontweight="bold",
                 color=TEXT_DARK, loc="left")
    ax.set_xlabel("Hour of day (0-23)")
    ax.set_ylabel("Gate (max size)")

    # White lines between cells
    ax.set_xticks(np.arange(-0.5, num_hours, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, num_gates, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    for side in ax.spines.values():
        side.set_visible(False)

    # Flight number inside each busy cell (nested loop)
    if show_numbers:
        for row in range(num_gates):
            for hour in range(num_hours):
                if matrix[row, hour] != 0:
                    # dark text on yellow, white text on green / red
                    if codes[row, hour] == DELAYED:
                        text_color = TEXT_DARK
                    else:
                        text_color = "white"
                    ax.text(hour, row, flight_label(flight_list, matrix[row, hour]),
                            ha="center", va="center", fontsize=6,
                            color=text_color, fontweight="bold")

    # Legend (colour key) under the title
    legend_items = [Patch(color=GRAPH_COLORS["Free"], label="Free"),
                    Patch(color=GRAPH_COLORS["On Time"], label="On time"),
                    Patch(color=GRAPH_COLORS["Delayed"], label="Delayed (scheduled hours)"),
                    Patch(color=GRAPH_COLORS["Delay hours"], label="Extra hours due to delay")]
    ax.legend(handles=legend_items, loc="upper left", bbox_to_anchor=(0, -0.18),
              ncol=4, frameon=False, fontsize=9)


def show_heatmap(matrix, gate_list, flight_list, show_numbers=True, save_name=None):
    """Draw the gate occupancy heat map in its own window.
    matrix       : 2-D array of flight codes (0 = free)
    gate_list    : list of gate dictionaries (for the row labels)
    flight_list  : list of flight dictionaries (to turn codes into flight numbers)
    show_numbers : True -> write the flight number inside each occupied cell
    save_name    : file name such as "heatmap.png" to also save the picture
    """
    fig, ax = plt.subplots(figsize=(14, 5))
    draw_heatmap(ax, matrix, gate_list, flight_list, show_numbers)
    fig.tight_layout()
    if save_name is not None:                    # optional: save as picture
        fig.savefig(save_name, dpi=150)
    plt.show()


if __name__ == "__main__":
    from file_handler import read_flights, read_gates
    from allocation import allocate_gates
    from gate_matrix import create_matrix, fill_matrix
    flights = read_flights()
    gates = read_gates()
    allocate_gates(flights, gates)
    occupancy = create_matrix(len(gates))
    fill_matrix(occupancy, flights, gates)
    show_heatmap(occupancy, gates, flights, show_numbers=True)
