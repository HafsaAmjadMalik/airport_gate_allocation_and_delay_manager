import matplotlib.pyplot as plt                  
from matplotlib.ticker import MaxNLocator
from matplotlib.patches import Patch
from gate_matrix import (create_matrix, fill_matrix, to_binary,
                         gate_utilisation, stay_hours, NUM_HOURS)
from gate_heatmap import draw_heatmap
from allocation import display_status
from colors import (GRAPH_COLORS, SIZE_COLORS, SIZE_NAMES, LINE_COLOR,
                    TEXT_DARK, TEXT_LIGHT)


def clean_axes(ax):
    """Make a graph look tidy: hide top/right border, light grid behind bars."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cccccc")
    ax.spines["bottom"].set_color("#cccccc")
    ax.tick_params(colors=TEXT_LIGHT)
    ax.grid(axis="y", color="#eeeeee", linewidth=1)
    ax.set_axisbelow(True)                       # grid goes behind the bars


# ---------------- BAR: utilisation per gate ----------------
def draw_bar(ax, matrix, gate_list):
    """Bar chart of hours each gate is busy. Bar colour = gate size."""
    util = gate_utilisation(to_binary(matrix))
    names = []
    colors = []
    for g in gate_list:
        names.append(g["gate_id"])
        colors.append(SIZE_COLORS[g["max_size"]])

    bars = ax.bar(names, util, color=colors, width=0.6)
    for bar in bars:                             # value on top of each bar
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 0.2,
                f"{int(height)} h", ha="center", va="bottom",
                fontsize=9, color=TEXT_DARK)

    average = util.mean()                        # dashed line = average
    ax.axhline(average, color=TEXT_LIGHT, linestyle="--", linewidth=1)
    ax.text(len(names) - 0.5, average + 0.2, f"avg {average:.1f} h",
            ha="right", va="bottom", fontsize=8, color=TEXT_LIGHT)

    ax.set_title("Gate Utilisation (hours busy)", fontweight="bold",
                 color=TEXT_DARK, loc="left")
    ax.set_xlabel("Gate")
    ax.set_ylabel("Hours occupied")
    ax.set_ylim(0, max(util.max(), 1) * 1.25)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    clean_axes(ax)

    sizes_used = []                              # legend: only sizes that exist
    for g in gate_list:
        if g["max_size"] not in sizes_used:
            sizes_used.append(g["max_size"])
    legend_items = []
    for s in ("S", "M", "L"):
        if s in sizes_used:
            legend_items.append(Patch(color=SIZE_COLORS[s], label=SIZE_NAMES[s] + " gate"))
    ax.legend(handles=legend_items, frameon=False, fontsize=8, loc="upper right")


# ---------------- LINE: flights on ground per hour ----------------
def flights_on_ground(flight_list):
    """For every hour, count flights on the ground (at a gate OR at the
    remote stand). Cancelled flights are not counted."""
    counts = [0] * NUM_HOURS
    for f in flight_list:
        if f["status"] == "Cancelled":
            continue
        start, end = stay_hours(f["arrival_hour"], f["departure_hour"], f["delay_min"])
        for hour in range(start, end):
            counts[hour] += 1
    return counts


def draw_line(ax, flight_list):
    """Line graph of flights on ground per hour, busiest hour marked."""
    counts = flights_on_ground(flight_list)
    hours = list(range(NUM_HOURS))

    ax.plot(hours, counts, color=LINE_COLOR, linewidth=2, marker="o", markersize=4,
            label="Flights on ground")
    ax.fill_between(hours, counts, color=LINE_COLOR, alpha=0.12)

    peak = counts.index(max(counts))             # busiest hour
    ax.plot(peak, counts[peak], marker="o", markersize=9, color=LINE_COLOR,
            markeredgecolor="white", markeredgewidth=2)
    ax.annotate(f"Busiest: {peak:02d}:00\n{counts[peak]} flights",
                xy=(peak, counts[peak]), xytext=(peak - 6, counts[peak] + 0.6),
                fontsize=8, color=TEXT_DARK,
                arrowprops=dict(arrowstyle="-", color=TEXT_LIGHT))

    ax.set_title("Flights on Ground per Hour", fontweight="bold",
                 color=TEXT_DARK, loc="left")
    ax.set_xlabel("Hour of day (0-23)")
    ax.set_ylabel("Flights")
    ax.set_xticks(range(0, NUM_HOURS, 2))
    ax.set_xlim(-0.5, NUM_HOURS - 0.5)
    ax.set_ylim(0, max(counts) + 1.5)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))   # whole numbers only
    ax.legend(frameon=False, fontsize=8, loc="upper left")  # R13: legend
    clean_axes(ax)


# ---------------- STATUS: how many flights in each status ----------------
def draw_status(ax, flight_list):
    """Horizontal bars: number of flights On time / Delayed / Remote / Cancelled."""
    order = ["On Time", "Delayed", "Remote Stand", "Cancelled"]
    counts = []
    for status in order:
        total = 0
        for f in flight_list:
            if display_status(f) == status:
                total += 1
        counts.append(total)

    colors = []
    for status in order:
        colors.append(GRAPH_COLORS[status])
    ax.barh(order, counts, color=colors, height=0.55)
    for i in range(len(order)):                  # number at end of each bar
        ax.text(counts[i] + 0.1, i, str(counts[i]), va="center",
                fontsize=10, color=TEXT_DARK, fontweight="bold")

    ax.invert_yaxis()                            # "On Time" on top
    ax.set_title("Flight Status", fontweight="bold", color=TEXT_DARK, loc="left")
    ax.set_xlabel("Number of flights")
    ax.set_xlim(0, max(max(counts), 1) * 1.3)
    clean_axes(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#eeeeee")


# ---------------- Show functions (called from the menu) ----------------
def build_matrix(flight_list, gate_list):
    """Make and fill the occupancy matrix (uses Zumer's functions)."""
    matrix = create_matrix(len(gate_list))
    fill_matrix(matrix, flight_list, gate_list)
    return matrix


def show_bar(flight_list, gate_list, save_name=None):
    """Open the bar chart in its own window."""
    fig, ax = plt.subplots(figsize=(8, 5))
    draw_bar(ax, build_matrix(flight_list, gate_list), gate_list)
    fig.tight_layout()
    if save_name is not None:
        fig.savefig(save_name, dpi=150)
    plt.show()


def show_line(flight_list, save_name=None):
    """Open the line graph in its own window."""
    fig, ax = plt.subplots(figsize=(10, 5))
    draw_line(ax, flight_list)
    fig.tight_layout()
    if save_name is not None:
        fig.savefig(save_name, dpi=150)
    plt.show()


def show_dashboard(flight_list, gate_list, save_name=None):
    """All graphs together in one window: heat map on top, 3 charts below."""
    matrix = build_matrix(flight_list, gate_list)
    fig = plt.figure(figsize=(16, 10))
    fig.suptitle("✈  Airport Gate Allocation & Delay Manager - Dashboard  ✈",
                 fontsize=16, fontweight="bold", color=TEXT_DARK)

    grid = fig.add_gridspec(2, 3, height_ratios=[1.1, 1], hspace=0.55, wspace=0.3)
    draw_heatmap(fig.add_subplot(grid[0, :]), matrix, gate_list, flight_list)
    draw_bar(fig.add_subplot(grid[1, 0]), matrix, gate_list)
    draw_line(fig.add_subplot(grid[1, 1]), flight_list)
    draw_status(fig.add_subplot(grid[1, 2]), flight_list)

    fig.subplots_adjust(left=0.06, right=0.98, top=0.91, bottom=0.07)
    if save_name is not None:
        fig.savefig(save_name, dpi=150)
    plt.show()


if __name__ == "__main__":
    from file_handler import read_flights, read_gates
    from allocation import allocate_gates
    flights = read_flights()
    gates = read_gates()
    allocate_gates(flights, gates)
    show_dashboard(flights, gates)
