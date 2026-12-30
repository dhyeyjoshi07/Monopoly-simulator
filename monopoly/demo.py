"""The live demo (R5): games played now, beside the saved million games.

Two quick runs are played in front of the audience, with the normal rules and
with jail removed. demo_report.py then prints them next to the saved figures.
"""

import argparse
import os
import time

from monopoly.simulate import (BATCHES, GAMES, RESULTS, RUNS, load, progress,
                               simulate)

GAMES_NOW = 10_000           # games in each of the two live runs
SEED_NOW = 1                 # the saved runs used seed 0, so these games are new
LIVE = ("wait", "nojail")    # the normal rules, and the same with jail removed


def saved_runs(parser):
    """The three million-game runs in results/, or a message saying what to do."""
    paths = {name: RESULTS / f"{name}_seed0_{GAMES}.csv" for name in RUNS}
    missing = [path.name for path in paths.values() if not path.exists()]
    if missing:
        parser.error(f"no saved run {', '.join(missing)}: first run "
                     "python -m monopoly.simulate (it takes minutes)")
    runs = {name: load(path) for name, path in paths.items()}
    if any("turns" not in rows[0] for rows in runs.values()):
        parser.error("these runs were saved by an older version: run "
                     "python -m monopoly.simulate again")
    return runs


def live_runs(games, seed, cores):
    """Play the new games, showing progress as they go."""
    runs = {}
    for name in LIVE:
        pay_at_once, jail = RUNS[name]
        rules = "normal rules" if jail else "jail removed"
        print(f"Playing {games:,} games, {rules}:")
        start = time.perf_counter()
        runs[name] = simulate(games, seed, pay_at_once, cores, progress, jail)
        print(f" ({time.perf_counter() - start:.0f} s)")
    return runs


def main(argv=None):
    """Play new games and show them beside the saved million-game figures."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--games", type=int, default=GAMES_NOW,
                        help="games in each live run")
    parser.add_argument("--seed", type=int, default=SEED_NOW,
                        help="which set of games to play")
    parser.add_argument("--cores", type=int, default=os.cpu_count(),
                        help="processor cores to use (default: all)")
    args = parser.parse_args(argv)
    if args.games < BATCHES or args.seed < 0 or args.cores < 1:
        parser.error(f"need --games {BATCHES} or more, --seed 0 or more, "
                     "--cores 1 or more")
    saved = saved_runs(parser)     # first, so a missing file stops us at once

    print(f"{args.games:,} games played now (seed {args.seed}), beside "
          f"{GAMES:,} saved games (seed 0)\n")
    now = live_runs(args.games, args.seed, args.cores)

    # Imported here, not at the top: on macOS and Windows every extra core
    # imports this file again, and pandas and matplotlib would slow each start.
    from monopoly.demo_report import report
    report(now, saved)


if __name__ == "__main__":       # needed: each extra core imports this file again
    main()
