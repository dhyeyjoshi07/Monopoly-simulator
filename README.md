<div align="center">

# 🎲 Monopoly Simulator

### Where do players land most, and what should you buy because of it?

A Monte Carlo simulation of the US Monopoly board: three runs of a million games each, cross-checked with a no-dice probability calculation.

[Key findings](#-key-findings) · [Quick start](#-quick-start) · [Commands](#-commands) · [How it works](#-how-it-works) · [Conclusion](#-conclusion)

</div>

---

## 📌 Key Findings

- **Jail is the most common place for a move to finish:** 3.90% of all moves. The busiest property is Illinois Avenue, at 3.17%.
- **Orange pays for itself fastest** with three houses on each street, in 8.8 rounds.
- **Jail changes the answer.** Take it off the board and dark blue climbs from fourth to first (8.2 rounds), while orange drops to third.
- **Before anyone can build, railroads are the best buy,** with or without Jail.

### 🎯 Where moves finish

| Rank | Place | Share of all moves |
|---|---|---|
| 1 | In Jail | 3.90% |
| 2 | Illinois Avenue | 3.17% |
| 3 | Reading Railroad | 3.05% |
| 4 | B. & O. Railroad | 3.05% |
| 5 | GO | 3.02% |

A move can end in 41 places (the 40 squares, with "In Jail" counted separately from "Just Visiting"), so an equal share would be about 2.4% each. [See all 41 places ranked](results/ranking_wait_seed0_1000000.csv).

### 🏠 Best buy by building level

| Building level | Best with Jail | Best without Jail |
|---|---|---|
| No houses | Railroads | Railroads |
| 3 houses | Orange | Dark blue |
| Hotels | Orange | Light blue |

---

## 💡 Practical Advice

1. Aim to own the orange streets and build three houses on each.
2. Consider railroads, red and dark blue as the next-best choices.
3. Build up to the third house early. For every colour group except brown, it is the building step that pays back fastest.
4. Treat brown and the utilities as low priorities.

---

## 🚀 Quick Start

You need **Python 3.12 or newer** and **Git**.

```bash
git clone https://github.com/dhyeyjoshi07/Monopoly-simulator.git
cd Monopoly-simulator
```

Create and activate a virtual environment.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Then install, check and run:

```bash
python -m pip install -r requirements.txt
python check_setup.py      # Python version, virtual environment, seeded dice
python -m pytest -q        # 128 tests
python -m monopoly.demo
```

### 🎬 The demo

The demo plays 10,000 games with the normal rules and 10,000 with Jail removed, then prints them beside the saved million-game results. It takes about ten seconds and saves nothing.

| Option | Meaning | Default |
|---|---|---|
| `--games N` | Games in each live run (at least 100) | 10,000 |
| `--seed N` | Which set of games to play | 1 |
| `--cores N` | Processor cores to use | all |

If a run hangs or fails, try `--cores 1`.

---

## 🎮 Commands

Run these from the project folder.

| Command | What it does |
|---|---|
| `python -m monopoly.board` | Summarises the 40 squares |
| `python -m monopoly.turns [seed]` | Follows one piece for 20 turns |
| `python -m monopoly.counting [pay]` | Plays 100,000 rounds with four pieces and no money, then lists the ten busiest places. With `pay`, jailed pieces pay at once |
| `python -m monopoly.game [seed]` | Plays one game with money, showing the first three rounds and final standings |
| `python -m monopoly.game many` | Plays 1,000 games and shows how cash, property and bankruptcies develop |
| `python -m monopoly.simulate` | Runs the three big experiments and saves them in `results/` |
| `python -m monopoly.ranking [file]` | Ranks all 41 places and draws a bar chart and board heatmap |
| `python -m monopoly.roi` | Ranks the colour groups, railroads and utilities by payback time |
| `python -m monopoly.exact` | Works out landing shares without dice and compares them with the saved runs |
| `python -m monopoly.demo` | Plays quick new runs beside the saved results |

### 🧪 Running the experiments

`simulate` runs the three scenarios described in [How It Works](#-how-it-works).

```bash
python -m monopoly.simulate --games 10000   # quick version: seconds
python -m monopoly.simulate                 # 1,000,000 games per run: minutes
```

`--seed` (default 0) picks a different set of games, and `--cores` limits the processor cores used. With the default seed, the full run rewrites the saved results with the same numbers.

### 📊 Analysing the results

These read the saved million-game runs, so they work straight after installation:

```bash
python -m monopoly.ranking
python -m monopoly.roi               # three houses on each street
python -m monopoly.roi --level 5     # 0 to 4 houses, or 5 for a hotel
python -m monopoly.exact
```

To analyse your own quick runs, create them first:

```bash
python -m monopoly.simulate --games 10000
python -m monopoly.ranking results/wait_seed0_10000.csv
python -m monopoly.roi --games 10000
```

With only 10,000 games, close results can swap places (red and the railroads, for example).

---

## 🧠 How It Works

The project uses **Monte Carlo simulation**: instead of working out every possibility by hand, it plays the game a very large number of times with random dice and counts what happens.

1. **Play the games.** Four computer players start with $1,500 each and play up to 60 rounds. They buy any property they can afford, pay rent and taxes, follow the Chance and Community Chest cards, and can go bankrupt.
2. **Record the moves.** The program notes where every move ends.
3. **Calculate the payback.** For each property group, it divides the total cost by the average rent collected per round. The result is the payback time: the number of rounds (one turn for each player) needed to earn the money back, so lower is better.

For example, for the orange group:

1. The three streets cost \$560, and three houses on each cost a further \$900, giving a total of \$1,460.
2. The simulation shows that three opponents together pay about $166 in rent per round.
3. \$1,460 ÷ \$166 gives a payback time of about 8.8 rounds.

Three scenarios are compared:

| Scenario | Jail rule |
|---|---|
| `wait` | A jailed player tries to roll a double and pays $50 after three failed attempts. This is the main scenario. |
| `pay` | A jailed player pays $50 to leave at their next turn. |
| `nojail` | Nothing sends a player to Jail. This is a hypothetical comparison. |

---

## 🚧 Assumptions & Limitations

- The computer players never build houses or trade. Payback times are calculated afterwards from published house prices and rents.
- Payback times assume that one player owns the whole group and all three opponents are still playing.
- They show how quickly money comes back, not whether a player can afford to wait for it.
- There are no auctions or mortgages, and a player who cannot pay is bankrupt immediately.
- Utility rent depends on the dice roll, so payback times assume an average roll of 7.
- The US board and rules are used. Games stop after 60 rounds because, without building or trading, they rarely produce a winner.

---

## ✅ Validation

- **Independent check.** A second method calculates the landing probabilities mathematically, without rolling any dice. It agrees with the simulation to within 0.02 percentage points.
- **Automated tests.** 128 tests check the rules and calculations, including a comparison with published figures from [Project Euler problem 84](https://projecteuler.net/problem=84).
- **Reproducibility.** The dice are controlled by a "seed", which is a starting number. The same seed always produces the same games, so results can be repeated exactly.

---

## 🏁 Conclusion

- **Orange pays for itself fastest.** A player leaving Jail is 6, 8 or 9 squares behind the orange streets, and these are common totals for two dice.
- **Jail changes the best choice.** Without it, dark blue would be fastest. With it, the "Go To Jail" square removes players shortly before they reach the dark blue streets, so fewer arrive.
- **Before any houses are built, railroads pay back fastest.**
- **With hotels, orange is still fastest.** Without Jail, light blue would be.
- **The way you leave Jail matters little.** If players pay to leave instead of waiting, every group pays back 4% to 8% sooner and the order is almost unchanged.

---

## 🔭 Future Scope

- Allow players to build and trade, to test whether the fastest-paying groups also win games.
- Add auctions and mortgages.
- Compare different buying strategies.
- Add an interactive view of the board.

---

## 📁 Project Structure

```text
Monopoly-simulator/
├── monopoly/
│   ├── board.py         # loads the 40 squares
│   ├── rules.py         # fixed amounts and rule constants
│   ├── dice.py          # two seeded dice
│   ├── cards.py         # Chance and Community Chest decks
│   ├── turns.py         # one turn: dice, doubles, Jail, cards
│   ├── money.py         # buying, rent, taxes, bankruptcy
│   ├── game.py          # whole games
│   ├── counting.py      # where moves finish
│   ├── simulate.py      # the multi-core big runs
│   ├── ranking.py       # ranked table of places
│   ├── roi.py           # payback analysis
│   ├── charts.py        # the three charts
│   ├── exact.py         # no-dice cross-check
│   ├── demo.py          # live demo
│   └── demo_report.py   # what the demo prints
├── data/                # board.csv, cards.csv and their sources
├── docs/                # report, decisions log, demo script and cue card
├── results/             # saved run totals, ranked tables and charts
├── tests/               # pytest suite
├── check_setup.py
└── requirements.txt
```

Built with Python, pandas, Matplotlib and pytest.

### 📖 Documentation

| Document | What's in it |
|---|---|
| [Report](docs/report.pdf) | The full written report |
| [Decisions log](docs/decisions.md) | Design choices and where the rules are simplified |
| [Demo script](docs/demo_script.md) | A five-minute presentation |
| [Cue card](docs/demo_cue_card.md) | The one-page version |
| [Sources](data/SOURCES.md) | Where the board and card data come from |

---

## 📚 Sources & Disclaimer

Board and card data sources are documented in [`data/SOURCES.md`](data/SOURCES.md). This is an independent educational project. Monopoly is a trademark of Hasbro, and this project is not affiliated with, endorsed by or sponsored by Hasbro.

---

<div align="center">

**Built with Python, probability, and a little Monopoly strategy.** 🎲

</div>
