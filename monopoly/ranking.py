"""The ranked table of all 40 squares plus In Jail, and its two pictures (R3)."""

import argparse
from pathlib import Path

import pandas as pd                  # tables with named columns

from monopoly.board import load_board
from monopoly.charts import draw_bars, draw_board
from monopoly.rules import JAIL_SQUARE
from monopoly.simulate import (GAMES, RESULTS, SPOTS, load, run_label, share,
                               total)
from monopoly.turns import IN_JAIL, spot_name

FULL_RUN = RESULTS / f"wait_seed0_{GAMES}.csv"     # the main run


def place_name(board, spot):
    """A name that is different for every one of the 41 places."""
    name = spot_name(board, spot)
    if name in ("Chance", "Community Chest"):      # each is on three squares
        return f"{name} (square {spot})"
    return name


def ranked_table(rows, board):
    """One line per place, the most landed-on first."""
    lines = []
    for spot, column in enumerate(SPOTS):          # spot 40 is In Jail
        percent, error = share(rows, column)
        square = JAIL_SQUARE if spot == IN_JAIL else spot
        group = board[square]["group"] or board[square]["type"]
        lines.append({
            "square": square,
            "place": place_name(board, spot),
            "group": group,
            "landings": total(rows, column),
            "share_percent": percent,
            "margin": 2 * error,
            "stuck_turns": total(rows, "jail_turns") if spot == IN_JAIL else 0,
        })
    table = pd.DataFrame(lines)                    # a list of dictionaries in
    table = table.sort_values("share_percent", ascending=False, ignore_index=True)
    table.insert(0, "rank", table.index + 1)       # the index runs 0, 1, 2...
    return table


def close_calls(table):
    """Neighbours in the ranking whose ranges, share plus or minus margin, overlap."""
    lines = list(table.itertuples())
    return [(above.place, below.place)
            for above, below in zip(lines, lines[1:])      # 1st+2nd, 2nd+3rd...
            if above.share_percent - below.share_percent < above.margin + below.margin]


def main(argv=None):
    """Make the table and both pictures from a saved run."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("results", nargs="?", type=Path, default=FULL_RUN,
                        help="a file written by monopoly.simulate")
    path = parser.parse_args(argv).results
    if not path.exists():
        parser.error(f"no saved run at {path}: first run python -m monopoly.simulate")
    rows, board = load(path), load_board()
    table = ranked_table(rows, board)

    caption = (f"{total(rows, 'games'):,} games, {run_label(rows[0])}, "
               f"seed {rows[0]['run_seed']}")
    table_file = path.with_name(f"ranking_{path.name}")
    bars_file = path.with_name(f"bars_{path.stem}.png")    # stem: name, no ".csv"
    board_file = path.with_name(f"board_{path.stem}.png")
    table.to_csv(table_file, index=False, float_format="%.4f")
    draw_bars(table, bars_file, caption)
    draw_board(table, board_file, caption)

    print(caption)
    shown = table[["rank", "place", "share_percent", "margin", "stuck_turns"]]
    print(shown.head(10).to_string(index=False, float_format="%.3f"))
    for above, below in close_calls(table):
        print(f"Too close to call: {above} and {below}")
    print(f"Saved {table_file.name}, {bars_file.name} and {board_file.name}")


if __name__ == "__main__":
    main()
