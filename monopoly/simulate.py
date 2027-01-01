"""The big run: many seeded games on several cores, saved as totals per batch."""

import argparse                      # reads options such as --games 10000
import csv
import math
import os
import statistics
import time
from concurrent.futures import ProcessPoolExecutor   # work on several cores
from pathlib import Path

from monopoly.board import load_board
from monopoly.cards import load_cards
from monopoly.game import PIECES, play_game, still_in
from monopoly.rules import BOARD_SIZE, ROUNDS_PER_GAME

RESULTS = Path(__file__).resolve().parent.parent / "results"
GAMES = 1_000_000                    # games per jail strategy
BATCHES = 100                        # a run is saved as at most this many rows
MOST_CORES = 61                      # Windows cannot start more processes than this
SEEDS_PER_RUN = 1_000_000_000        # each run seed owns a block of game seeds
SPOTS = [f"sq{n}" for n in range(BOARD_SIZE)] + ["in_jail"]   # landing columns
# The runs that are saved: name -> (pay_at_once, jail)
RUNS = {"wait": (False, True),       # the main run
        "pay": (True, True),         # the other jail strategy
        "nojail": (False, False)}    # what if nothing sent a piece to jail?


def game_seed(run_seed, number):
    """The seed of game `number` in the run with this run seed."""
    return run_seed * SEEDS_PER_RUN + number


def batch_jobs(games, run_seed, pay_at_once, jail=True):
    """Cut a run into batches: which games each one plays, and how."""
    size = math.ceil(games / BATCHES)
    return [(first, min(size, games - first), run_seed, pay_at_once, jail)
            for first in range(0, games, size)]


def play_batch(job):
    """Play one batch of games and add them up into one row."""
    first, games, run_seed, pay_at_once, jail = job
    board, cards = load_board(), load_cards()
    row = {"run_seed": run_seed, "pay_at_once": int(pay_at_once), "jail": int(jail),
           "first_game": first, "games": games, "rounds": 0, "turns": 0,
           "with_bankruptcy": 0, "won": 0, "sold": 0, "cash": 0,
           "jail_turns": 0, "card_rail": 0}
    landings = [0] * len(SPOTS)
    for number in range(first, first + games):
        result = play_game(board, cards, game_seed(run_seed, number),
                           pay_at_once=pay_at_once, jail=jail)
        left = len(still_in(result.table))
        bank = result.table.bank
        row["rounds"] += result.rounds
        row["with_bankruptcy"] += left < PIECES          # True counts as 1
        row["won"] += left == 1
        row["sold"] += sum(owner is not None for owner in bank.owners)
        row["cash"] += sum(player.cash for player in bank.players)
        row["turns"] += result.counts.turns
        row["jail_turns"] += result.counts.jail_turns
        row["card_rail"] += result.counts.card_rail
        for spot, count in enumerate(result.counts.landings):
            landings[spot] += count
    row.update(zip(SPOTS, landings))                     # one column per spot
    return row


def simulate(games, run_seed=0, pay_at_once=False, cores=1, report=None, jail=True):
    """Play the games and return one row per batch, in game order."""
    jobs = batch_jobs(games, run_seed, pay_at_once, jail)
    if cores == 1:                                       # no extra processes
        return collect(map(play_batch, jobs), len(jobs), report)
    with ProcessPoolExecutor(max_workers=min(cores, MOST_CORES)) as pool:
        return collect(pool.map(play_batch, jobs), len(jobs), report)


def collect(results, batches, report):
    """Gather rows as they arrive, telling `report` how far we are."""
    rows = []
    for row in results:                  # both kinds of map keep the job order
        rows.append(row)
        if report:
            report(len(rows), batches)
    return rows


def save(rows, path):
    """Write the rows to a CSV file, making its folder if needed."""
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def load(path):
    """Read a saved run back: one dictionary of whole numbers per batch."""
    with open(path, encoding="utf-8", newline="") as file:
        return [{name: int(value) for name, value in row.items()}
                for row in csv.DictReader(file)]


def total(rows, column):
    """One column added up over all the rows."""
    return sum(row[column] for row in rows)


def share(rows, spot):
    """A spot's share of all landings in percent, and its standard error."""
    per_batch = [100 * row[spot] / sum(row[name] for name in SPOTS) for row in rows]
    overall = 100 * total(rows, spot) / sum(total(rows, name) for name in SPOTS)
    error = statistics.stdev(per_batch) / math.sqrt(len(per_batch))
    return overall, error


def run_label(row):
    """Say in words how the games behind a saved row were played."""
    if not row.get("jail", 1):       # .get: older saved files have no "jail" column
        return "no jail"
    return "paying at once" if row["pay_at_once"] else "waiting in jail"


def describe(rows):
    """Print a few headline figures for one run."""
    games = total(rows, "games")
    landings = sum(total(rows, name) for name in SPOTS)
    jail, error = share(rows, "in_jail")
    print(f"  {landings:,} landings; {total(rows, 'jail_turns'):,} turns stuck in jail")
    print(f"  In Jail: {jail:.3f}% of landings, +/- {2 * error:.3f}")
    print(f"  per game: cash ${total(rows, 'cash') / games:,.0f}, "
          f"{total(rows, 'sold') / games:.1f} of 28 properties sold")
    print(f"  {total(rows, 'with_bankruptcy') / games:.1%} of games had a bankruptcy, "
          f"{total(rows, 'won') / games:.1%} had a winner")


def progress(done, batches):
    """Redraw one line that shows how far the run is."""
    print(f"\r  {done} of {batches} batches", end="", flush=True)


def main(argv=None):
    """Play every run in RUNS, save each one and print its headline figures."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--games", type=int, default=GAMES, help="games per run")
    parser.add_argument("--seed", type=int, default=0, help="run seed, 0 or more")
    parser.add_argument("--cores", type=int, default=os.cpu_count(),
                        help="processor cores to use (default: all)")
    args = parser.parse_args(argv)           # argv=None means: what you typed
    if args.games < BATCHES or args.seed < 0 or args.cores < 1:
        parser.error(f"need --games {BATCHES} or more, --seed 0 or more, "
                     "--cores 1 or more")
    args.cores = min(args.cores, MOST_CORES)

    print(f"Run seed {args.seed}: {args.games:,} games per run, {PIECES} pieces, "
          f"up to {ROUNDS_PER_GAME} rounds, cores used: {args.cores}")
    for name, (pay_at_once, jail) in RUNS.items():
        print(f"Run: {name} "
              f"({run_label({'pay_at_once': pay_at_once, 'jail': jail})})")
        start = time.perf_counter()          # a stopwatch
        rows = simulate(args.games, args.seed, pay_at_once, args.cores, progress,
                        jail)
        print(f" ({time.perf_counter() - start:.0f} s)")
        path = RESULTS / f"{name}_seed{args.seed}_{args.games}.csv"
        save(rows, path)
        describe(rows)
        print(f"  saved {path.name} in {path.parent.name}/")


if __name__ == "__main__":       # needed: each extra core imports this file again
    main()
