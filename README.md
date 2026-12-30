# Monopoly Simulator

Simulates Monopoly (US board) to find which squares players land on most, and turns that into a property-buying strategy.

**Status:** Complete. In Jail is the most common place for a move to finish. With three houses a street, the orange set pays for itself fastest; on a board with no jail it would be dark blue.

## Setup

Needs Python 3.12 or newer. Run these inside the project folder.

macOS:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows (PowerShell):

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Demo

```
python -m monopoly.demo
```

It plays 10,000 games with the normal rules and 10,000 with jail removed, then prints them beside the saved million: the busiest places and how fast each set pays back. It takes about ten seconds and saves nothing. `--games` sets how many to play, `--seed` picks other games (the default is 1, so they are not among the saved ones) and `--cores 1` uses a single processor core if the run gives trouble. The script for a five-minute talk is in `docs/demo_script.md`, with a one-page card in `docs/demo_cue_card.md`.

## Run

```
python check_setup.py
python -m pytest -q
python -m monopoly.board
python -m monopoly.turns
python -m monopoly.counting
python -m monopoly.counting pay
python -m monopoly.game
python -m monopoly.game many
python -m monopoly.simulate --games 10000
python -m monopoly.simulate
python -m monopoly.ranking
python -m monopoly.ranking results/wait_seed0_10000.csv
python -m monopoly.roi
python -m monopoly.roi --games 10000
python -m monopoly.exact
python -m monopoly.demo
```

`monopoly.turns` follows one piece for 20 turns; add a number, such as `python -m monopoly.turns 7`, to try another seed. `monopoly.counting` plays 100,000 rounds with four pieces and prints the ten places landed on most. With `pay`, pieces leave jail by paying at once.

`monopoly.game` plays one game with money and shows the first three rounds and the final standings; add a number to try another seed. With `many`, it plays 1,000 games and prints how cash, property and bankruptcies develop.

`monopoly.simulate` makes three runs on every processor core and saves one file per run in `results/`: `wait` and `pay` are the two jail strategies, and `nojail` is a what-if board where nothing sends a piece to jail. With `--games 10000` it takes seconds. Without it, each run plays 1,000,000 games, which takes minutes and writes the saved full results again with the same numbers. `--seed` picks another set of games and `--cores` limits the cores used.

`monopoly.roi` ranks the eight colour sets, the railroads and the utilities by how many rounds they take to pay back their cost, and saves two tables and a chart in `results/`. It reads the three full runs; with `--games 10000` it reads the quick ones, so run `monopoly.simulate --games 10000` first. `--level` picks the houses on each street (0 to 4, or 5 for a hotel; the default is 3).

`monopoly.ranking` reads a saved run and writes a ranked table and two pictures beside it. Without a file name it uses the waiting run of a million games; the second form uses a quick run. `monopoly.exact` works the shares out without dice and shows how far they are from the three full runs.

## Layout

| Folder | Holds |
|---|---|
| `monopoly/` | the code: `board.py`, `rules.py`, `dice.py`, `cards.py`, `turns.py`, `counting.py`, `money.py`, `game.py`, `simulate.py`, `ranking.py`, `roi.py`, `charts.py`, `exact.py`, `demo.py`, `demo_report.py` |
| `results/` | saved totals from the big runs, the ranked tables and the pictures |
| `tests/` | automated checks |
| `data/` | `board.csv`, `cards.csv` and their sources |
| `docs/` | report (it starts with a one-page summary), demo script, cue card and decisions log |

## Sources

See `data/SOURCES.md`. This is a learning project, not affiliated with Hasbro. Monopoly is Hasbro's trademark.
