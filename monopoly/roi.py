"""Return on investment: how fast each property set pays for itself (R4).

You own a whole set. "Rounds to pay back" is what the set cost, divided by the
rent three opponents bring in per round, on average. Fewer rounds is better.
"""

import argparse
import math
import statistics

import pandas as pd                  # tables with named columns

from monopoly.board import load_board
from monopoly.charts import draw_payback
from monopoly.game import PIECES
from monopoly.money import colour_groups
from monopoly.rules import (COLOUR_SET_FACTOR, NEAREST_RAILROAD_FACTOR,
                            RAILROAD_RENT, RAILROAD_SQUARES,
                            UTILITY_MULTIPLIER, UTILITY_SQUARES)
from monopoly.simulate import GAMES, RESULTS, RUNS, load, total

OPPONENTS = PIECES - 1     # the players who can land on your property
HEADLINE_LEVEL = 3         # houses on each street in the main ranking
HOTEL = 5                  # building level 5 is a hotel
STEPS = {1: "the first house", 2: "the second house", 3: "the third house",
         4: "the fourth house", HOTEL: "the hotel"}
AVERAGE_THROW = 7          # two dice, used for utility rent
# The rent column in board.csv for levels 1 to 5 (level 0 is worked out).
RENT_COLUMNS = {1: "rent_1", 2: "rent_2", 3: "rent_3", 4: "rent_4",
                HOTEL: "rent_hotel"}


def property_sets(board):
    """The ten sets: eight colours, the railroads and the utilities."""
    sets = colour_groups(board)
    sets["railroad"] = list(RAILROAD_SQUARES)
    sets["utility"] = list(UTILITY_SQUARES)
    return sets


def top_level(group):
    """The most you can build on a set. Only streets take houses."""
    return 0 if group in ("railroad", "utility") else HOTEL


def investment(board, squares, level):
    """The price of every square, plus its houses. A hotel costs five houses."""
    return sum(board[s]["price"] + level * (board[s]["house_cost"] or 0)
               for s in squares)


def rent(board, square, level):
    """The rent on one square when its whole set has one owner."""
    info = board[square]
    if info["type"] == "railroad":
        return RAILROAD_RENT[len(RAILROAD_SQUARES)]
    if info["type"] == "utility":
        return UTILITY_MULTIPLIER[len(UTILITY_SQUARES)] * AVERAGE_THROW
    if level == 0:                              # a full set doubles bare rent
        return info["rent"] * COLOUR_SET_FACTOR
    return info[RENT_COLUMNS[level]]


def rent_per_turn(rows, board, group, level):
    """The rent that one opponent turn brings in, on average, in a saved run."""
    dollars = sum(total(rows, f"sq{s}") * rent(board, s, level)
                  for s in property_sets(board)[group])
    if group == "railroad":        # "next railroad" cards charge double, so
        extra = NEAREST_RAILROAD_FACTOR - 1     # add the extra share once more
        dollars += total(rows, "card_rail") * extra * RAILROAD_RENT[4]
    return dollars / total(rows, "turns")


def payback(rows, board, group, level):
    """One set at one building level: cost, income and rounds to pay back."""
    cost = investment(board, property_sets(board)[group], level)
    income = OPPONENTS * rent_per_turn(rows, board, group, level)
    return {"group": group, "level": level, "cost": cost,
            "rent_per_round": income,
            "rounds_to_pay_back": cost / income,
            "return_per_round_percent": 100 * income / cost}


def margin(rows, board, group, level):
    """Two standard errors of the rounds figure, from how the batches differ."""
    per_batch = [payback([row], board, group, level)["rounds_to_pay_back"]
                 for row in rows]
    return 2 * statistics.stdev(per_batch) / math.sqrt(len(per_batch))


def ranking(rows, board, level=HEADLINE_LEVEL):
    """Every set with `level` houses a street, the fastest payback first."""
    lines = []
    for group in property_sets(board):
        built = min(level, top_level(group))    # no houses on railroads
        line = payback(rows, board, group, built)
        line["margin"] = margin(rows, board, group, built)
        lines.append(line)
    table = pd.DataFrame(lines)
    table = table.sort_values("rounds_to_pay_back", ignore_index=True)
    table.insert(0, "rank", table.index + 1)
    return table


def all_levels(rows, board):
    """Every set at every building level, and how fast each step up pays back."""
    lines = []
    for group in property_sets(board):
        below = None
        for level in range(top_level(group) + 1):
            line = payback(rows, board, group, level)
            if below:      # the extra cost, over the extra rent it brings in
                extra_cost = line["cost"] - below["cost"]
                extra_income = line["rent_per_round"] - below["rent_per_round"]
                line["step_rounds"] = extra_cost / extra_income
            lines.append(line)
            below = line
    return pd.DataFrame(lines)


def best_steps(levels):
    """For each colour, the level whose own step pays back fastest."""
    steps = levels.dropna(subset=["step_rounds"])     # level 0 is not a step
    fastest = steps.groupby("group", sort=False)["step_rounds"].idxmin()
    best = steps.loc[fastest]
    return dict(zip(best["group"], best["level"]))


def compare(runs, board, level=HEADLINE_LEVEL):
    """The main ranking, with each set's rounds and rank in the other runs."""
    table = ranking(runs["wait"], board, level)
    for name in ("pay", "nojail"):
        other = ranking(runs[name], board, level).set_index("group")
        # .map looks each set up in the other ranking, keeping the main order
        table[f"{name}_rounds"] = table["group"].map(other["rounds_to_pay_back"])
        table[f"{name}_rank"] = table["group"].map(other["rank"])
    return table


def close_calls(table):
    """Neighbours whose ranges, rounds plus or minus margin, overlap."""
    lines = list(table.itertuples())
    return [(above.group, below.group)
            for above, below in zip(lines, lines[1:])
            if below.rounds_to_pay_back - above.rounds_to_pay_back
            < above.margin + below.margin]


def moved(table, column):
    """The sets whose rank in another run differs from the main one."""
    return [f"{line.group} {line.rank} to {getattr(line, column)}"
            for line in table.itertuples() if line.rank != getattr(line, column)]


def main(argv=None):
    """Rank the sets from the three saved runs and save tables and a chart."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--games", type=int, default=GAMES,
                        help="read the runs that have this many games")
    parser.add_argument("--seed", type=int, default=0, help="their run seed")
    parser.add_argument("--level", type=int, default=HEADLINE_LEVEL,
                        choices=range(HOTEL + 1),
                        help="houses on each street; 5 means a hotel")
    args = parser.parse_args(argv)
    tail = f"seed{args.seed}_{args.games}"      # the end of every file name
    paths = {name: RESULTS / f"{name}_{tail}.csv" for name in RUNS}
    missing = [path.name for path in paths.values() if not path.exists()]
    if missing:
        parser.error(f"no saved run {', '.join(missing)}: first run python -m "
                     f"monopoly.simulate --games {args.games} --seed {args.seed}")
    runs = {name: load(path) for name, path in paths.items()}
    if any("turns" not in rows[0] for rows in runs.values()):
        parser.error("these runs were saved by an older version: run "
                     "monopoly.simulate again")

    board = load_board()
    table = compare(runs, board, args.level)
    names = {1: "1 house", HOTEL: "a hotel"}
    buildings = names.get(args.level, f"{args.level} houses")
    caption = f"{args.games:,} games a run, seed {args.seed}, {buildings} a street"
    table_file = RESULTS / f"roi_ranking_level{args.level}_{tail}.csv"
    levels_file = RESULTS / f"roi_all_levels_{tail}.csv"
    chart_file = RESULTS / f"roi_chart_level{args.level}_{tail}.png"
    table.to_csv(table_file, index=False, float_format="%.4f")
    levels = all_levels(runs["wait"], board)
    levels.to_csv(levels_file, index=False, float_format="%.4f")
    draw_payback(table, chart_file, caption)

    print(caption)
    print("Rounds to pay back with three opponents (fewer is better):")
    shown = table[["rank", "group", "cost", "rent_per_round",
                   "rounds_to_pay_back", "margin", "pay_rounds",
                   "nojail_rounds"]]
    shown = shown.rename(columns={"group": "set", "rent_per_round": "rent/round",
                                  "rounds_to_pay_back": "rounds",
                                  "pay_rounds": "if all pay",
                                  "nojail_rounds": "no jail"})
    print(shown.to_string(index=False, float_format="%.2f",
                          formatters={"margin": "{:.3f}".format}))
    for above, below in close_calls(table):
        print(f"Too close to call: {above} and {below}")
    for column, name in (("pay_rank", "If everyone pays at once"),
                         ("nojail_rank", "On a board with no jail")):
        changes = moved(table, column)
        print(f"{name}, rank changes: {', '.join(changes) or 'none'}")
    steps = best_steps(levels)
    for level in sorted(set(steps.values())):
        colours = [colour for colour, best in steps.items() if best == level]
        print(f"Fastest-paying building step is {STEPS[level]} for: "
              f"{', '.join(colours)}")
    print(f"Saved {table_file.name}, {levels_file.name} and {chart_file.name}")


if __name__ == "__main__":
    main()
