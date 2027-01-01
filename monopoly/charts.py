"""The pictures: sorted bars and a shaded board (R3), and payback order (R4)."""

import textwrap                      # breaks a long name into short lines

import matplotlib
matplotlib.use("Agg")                # draw straight into files; no window needed
import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Patch, Rectangle

# The board's group colours, adjusted until a colour-vision check passed.
STREET_COLOURS = {"brown": "#893500", "light_blue": "#36bef3", "pink": "#fd64a4",
                  "orange": "#ed7300", "red": "#e0133c", "yellow": "#cbb72b",
                  "green": "#1d7e49", "dark_blue": "#1857ac"}
GROUP_COLOURS = STREET_COLOURS | {"railroad": "#3d3d3d", "utility": "#8a8a8a"}
NOT_FOR_SALE = "#cfcfcf"
# One hue from light to dark, for "how much".
BLUES = LinearSegmentedColormap.from_list("blues", [
    "#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced",
    "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"])
TEXT, SOFT_TEXT, GRID = "#191919", "#666666", "#e7e7e7"

# Board sizes: a corner is wider than the nine squares between two corners.
CORNER, SIDE = 1.6, 1.0
WIDTH = 2 * CORNER + 9 * SIDE
INNER = 1.05                         # the "In Jail" box inside corner 10
STRIPE = 0.2                         # thickness of a group's colour stripe


def draw_bars(table, path, caption):
    """Horizontal bars in ranking order, coloured by property group."""
    figure, axes = plt.subplots(figsize=(9, 12))
    figure.subplots_adjust(left=0.30, right=0.97, top=0.92, bottom=0.05)
    heights = range(len(table))                    # one row for each place
    colours = [GROUP_COLOURS.get(group, NOT_FOR_SALE) for group in table["group"]]
    axes.barh(heights, table["share_percent"], color=colours, height=0.72)

    labels = []
    for row in table.itertuples():
        colour_name = ""                           # in words, not just in colour
        if row.group in STREET_COLOURS:
            colour_name = f" ({row.group.replace('_', ' ')})"
        labels.append(f"{row.rank}. {row.place}{colour_name}")
        if row.rank <= 5:                          # only the leaders get a number
            axes.text(row.share_percent + 0.03, row.rank - 1,
                      f"{row.share_percent:.2f}%", va="center", fontsize=8)
        if row.place == "Go To Jail" and row.share_percent == 0:
            axes.text(0.03, row.rank - 1, "0: a move onto it finishes in jail",
                      va="center", fontsize=8, color=SOFT_TEXT)

    axes.set_yticks(heights, labels, fontsize=8)
    axes.set_ylim(len(table) - 0.4, -0.6)          # upside down: rank 1 on top
    axes.set_xlim(0, table["share_percent"].max() * 1.1)
    axes.set_xlabel("Share of all finished moves (%)")
    axes.xaxis.grid(True, color=GRID)
    axes.set_axisbelow(True)                       # grid lines behind the bars
    axes.spines[["top", "right", "bottom"]].set_visible(False)
    axes.spines["left"].set_color("#c2c2c2")       # a soft baseline
    axes.tick_params(length=0)

    keys = [Patch(color=colour, label=name.replace("_", " "))
            for name, colour in GROUP_COLOURS.items()]
    keys.append(Patch(color=NOT_FOR_SALE, label="not for sale"))
    axes.legend(handles=keys, loc="lower right", frameon=False, fontsize=9)

    figure.text(0.02, 0.968, f"{table['place'].iloc[0]} is where moves finish most often",
                fontsize=15, weight="bold", color=TEXT)
    figure.text(0.02, 0.945, f"{caption}. Margin at most ±{table['margin'].max():.3f} "
                "points.", fontsize=10, color=SOFT_TEXT)
    figure.savefig(path, dpi=150)
    plt.close(figure)                              # free the memory


def square_box(square):
    """(left, bottom, width, height) of a square. GO is bottom right."""
    far = WIDTH - CORNER
    edge, step = divmod(square, 10)                # which edge, and how far along
    if step == 0:                                  # one of the four corners
        left, bottom = [(far, 0), (0, 0), (0, far), (far, far)][edge]
        return left, bottom, CORNER, CORNER
    onward = CORNER + (step - 1) * SIDE            # counting from left or bottom
    back = far - step * SIDE                       # counting from right or top
    return [(back, 0, SIDE, CORNER),               # bottom edge, going left
            (0, onward, CORNER, SIDE),             # left edge, going up
            (onward, far, SIDE, CORNER),           # top edge, going right
            (far, back, CORNER, SIDE)][edge]       # right edge, going down


def stripe_box(square):
    """A thin strip on the side of a square that faces the middle."""
    left, bottom, width, height = square_box(square)
    return [(left, bottom + height - STRIPE, width, STRIPE),    # bottom edge
            (left + width - STRIPE, bottom, STRIPE, height),    # left edge
            (left, bottom, width, STRIPE),                      # top edge
            (left, bottom, STRIPE, height)][square // 10]       # right edge


def add_box(axes, box, colour, layer=1):
    """Paint one rectangle with a thin white gap around it."""
    left, bottom, width, height = box
    axes.add_patch(Rectangle((left, bottom), width, height, facecolor=colour,
                             edgecolor="white", linewidth=1.5, zorder=layer))


def go_to_jail_is_empty(table):
    """True when no move finishes on Go To Jail, as on every board with a jail."""
    return table.loc[table["place"] == "Go To Jail", "share_percent"].iloc[0] == 0


def draw_board(table, path, caption):
    """The board itself, each square shaded by how often moves finish on it."""
    figure, axes = plt.subplots(figsize=(11, 11))
    figure.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.99)
    top = table["share_percent"].max()
    scale = Normalize(0, top)                      # turns 0...top into 0...1
    for row in table.itertuples():
        value = row.share_percent
        box = square_box(row.square)
        layer = 1
        if row.place == "In Jail":                 # a box inside corner 10
            box = (CORNER - INNER, CORNER - INNER, INNER, INNER)
            layer = 2                              # painted over Just Visiting
        add_box(axes, box, BLUES(scale(value)), layer)
        if row.group in STREET_COLOURS:
            add_box(axes, stripe_box(row.square), STREET_COLOURS[row.group])

        left, bottom, width, height = box
        x, y = left + width / 2, bottom + height / 2       # the middle of the box
        if row.place == "Just Visiting":           # write in the strip below
            y = (CORNER - INNER) / 2
        name = textwrap.fill(row.place.split(" (square")[0], 13)
        ink = "white" if value > 0.45 * top else "#0b0b0b"     # readable on the fill
        axes.text(x, y, f"{name}\n{value:.2f}%", ha="center", va="center",
                  fontsize=7.5, color=ink, zorder=3)

    if go_to_jail_is_empty(table):
        jail_note = "A move onto Go To Jail finishes in jail, so that square is 0."
    else:                                          # the board with no jail
        jail_note = "No jail on this board: Go To Jail is an ordinary square."
    middle = WIDTH / 2
    axes.text(middle, 8.1, "How often each square is landed on", ha="center",
              fontsize=18, weight="bold", color=TEXT)
    axes.text(middle, 7.5, caption, ha="center", fontsize=11, color=SOFT_TEXT)
    strip = axes.inset_axes([0.27, 0.47, 0.46, 0.022])     # where the key goes
    figure.colorbar(ScalarMappable(norm=scale, cmap=BLUES), cax=strip,
                    orientation="horizontal", label="Share of all finished moves (%)")
    axes.text(middle, 3.9, "Darker means more moves finish there.\n"
              "Stripes show the property groups.\n"
              f"{jail_note}\n"
              f"Margin at most ±{table['margin'].max():.3f} points.",
              ha="center", fontsize=10, color=SOFT_TEXT, linespacing=1.6)
    axes.set_xlim(0, WIDTH)
    axes.set_ylim(0, WIDTH)
    axes.set_aspect("equal")                       # a square board stays square
    axes.axis("off")
    figure.savefig(path, dpi=150)
    plt.close(figure)


def set_name(group):
    """How a property set is written on a chart."""
    plural = {"railroad": "railroads", "utility": "utilities"}
    return plural.get(group, group.replace("_", " "))


def payback_headline(table):
    """One sentence that says what the comparison shows."""
    best = table["group"].iloc[0]                       # rank 1 with jail
    best_without = table["group"][table["nojail_rank"] == 1].iloc[0]
    if best != best_without:
        return (f"Best with jail: {set_name(best)}. "
                f"Best without: {set_name(best_without)}")
    if (table["rank"] != table["nojail_rank"]).any():
        return f"Best with or without jail: {set_name(best)}. Others change places"
    return "Jail does not change the order"


def draw_payback(table, path, caption):
    """Each set's place in the order with jail (left) and without it (right)."""
    figure, axes = plt.subplots(figsize=(9, 7))
    figure.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.02)
    for row in table.itertuples():
        colour = GROUP_COLOURS[row.group]
        heights = [row.rank, row.nojail_rank]
        axes.plot([0, 1], heights, color=colour, linewidth=2.5, marker="o",
                  markersize=8)
        name = set_name(row.group)                      # words, not just colour
        axes.text(-0.06, row.rank, f"{row.rank}.  {name}  {row.rounds_to_pay_back:.2f}",
                  ha="right", va="center", fontsize=11, color=TEXT)
        axes.text(1.06, row.nojail_rank,
                  f"{row.nojail_rank}.  {name}  {row.nojail_rounds:.2f}",
                  ha="left", va="center", fontsize=11, color=TEXT)

    axes.text(0, 0.1, "With jail", ha="center", fontsize=11, weight="bold", color=TEXT)
    axes.text(1, 0.1, "No jail", ha="center", fontsize=11, weight="bold", color=TEXT)
    axes.set_xlim(-0.75, 1.75)
    axes.set_ylim(len(table) + 0.5, -0.4)               # rank 1 at the top
    axes.axis("off")
    figure.text(0.02, 0.955, payback_headline(table), fontsize=15, weight="bold",
                color=TEXT)
    figure.text(0.02, 0.918, "Order of payback, fastest at the top. Numbers are "
                "rounds to pay back with three opponents.", fontsize=10, color=SOFT_TEXT)
    figure.text(0.02, 0.888, f"{caption}.", fontsize=10, color=SOFT_TEXT)
    figure.savefig(path, dpi=150)
    plt.close(figure)
