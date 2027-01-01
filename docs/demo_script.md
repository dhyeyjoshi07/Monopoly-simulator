# Five-minute demo script

For a teacher or examiner, and people who don't code. The quoted blocks are what you say; **Do** lines are what you do. The words take about four minutes at a calm pace, which leaves a minute for the run, scrolling and pointing.

## Before you start

1. Open a terminal in the `monopoly-sim` folder and switch on the environment.
   - macOS: `source .venv/bin/activate`
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
2. Make the text large and the window wide (Cmd and + on macOS, Ctrl and + on Windows).
3. Open two pictures from `results/`: `board_wait_seed0_1000000.png` and `roi_chart_level3_seed0_1000000.png`.
4. Run `python -m monopoly.demo` once to check it works, then type `clear`.
5. Type `python -m monopoly.demo` again, and don't press Enter yet.

## 0:00 The answer (30 seconds)

> I simulated a million games of Monopoly to test an idea: Jail is the most visited square, and that changes which properties are worth buying. Both are true, with one condition. Once you can build houses, the orange streets pay for themselves fastest. Take Jail out of the game, and dark blue would.

## 0:30 Run it live (60 seconds)

**Do:** Press Enter.

> The computer is now playing twenty thousand new games: ten thousand with the normal rules, and ten thousand with Jail removed. In each game, four players roll two dice, follow the jail and card rules, buy what they land on and pay rent. The program notes where every move ends.
>
> Then it asks a money question about each colour set, the railroads and the utilities. With three houses on each street, how many rounds, one turn each, does it take for rent from the other three players to repay what you spent? Fewer is better.
>
> Why might Jail matter? There are three ways in: the Go To Jail square, some cards, and three doubles in a row.

## 1:30 Where pieces land (40 seconds)

**Do:** Scroll up to the first table.

> This is where moves end. The left column is the games we just ran, and the right is the million I saved earlier. Jail is first, with about four moves in every hundred. The busiest property is Illinois Avenue.

**Do:** Show the board picture.

> Here is the same thing on the board. Darker means more visits, and the darkest spot is Jail.

## 2:10 What to buy, and what Jail changes (70 seconds)

**Do:** Scroll to the second table.

> Being visited is not the same as being worth buying, so this table counts money. With Jail, orange is first: your money comes back in under nine rounds. Railroads, red and dark blue follow, at about ten.

**Do:** Show the chart with the two columns.

> This shows the order with Jail on the left and without it on the right. Orange drops from first to third, and dark blue jumps from fourth to first. Why? A piece leaving jail is six, eight or nine squares short of the orange streets, and those are common dice throws. And the Go To Jail square lifts pieces off the board seven or nine squares before dark blue, so fewer get there.

## 3:20 Why you can trust it (50 seconds)

**Do:** Scroll to the last lines on the screen.

> How do I know this is right? First, the games we just ran are new ones, a hundred times fewer than the million, and they agree closely. Second, I worked out the visits a completely different way, with probabilities and no dice, and it agrees to within two hundredths of a percentage point. Third, anyone can repeat it: a starting number called a seed fixes every dice roll, so the same seed gives the same games. The prices and rents come from named sources, and more than a hundred automatic tests check the program.

## 4:10 Limits and advice (35 seconds)

> There are limits. The players in my games never build houses or trade, so the payback figures assume you already own the whole set. They measure how fast money comes back, not whether you survive while you wait. My advice: if you can get orange, build it to three houses. Before anyone can build, take the railroads. Leave brown and the utilities until last.

## 4:45 Close (15 seconds)

> So the idea holds: Jail is the most visited spot, and once houses are in play it changes the best buy. Thank you. Any questions?

## Questions you may get

**Why a million games? Wouldn't fewer do?**
The top answers show up with far fewer. Close ones don't: with 10,000 games, red and the railroads can swap places. A million leaves very little luck in the figures.

**What is a seed?**
The starting number of the random generator. The saved games used seed 0. The live ones use seed 1, so none of them is among the saved games.

**How do the computer players decide what to buy?**
They buy every property they land on if they have the money. No houses, trading or auctions.

**Illinois Avenue is visited more than any orange street. Why is orange better?**
Visits are only half of it. Orange costs $1,460 with three houses and brings in about $166 a round. Red, which includes Illinois, costs $2,030 and brings in about $206.

**Does paying to get out of jail change the answer?**
Not much. Every set pays back 4% to 8% sooner, because opponents move more. The order stays the same except for red and the railroads, which are tied.

**What about hotels?**
Orange still leads with Jail. Without Jail, light blue would.

**How do you know the rules are right?**
They follow Hasbro's rulebook. Tests force particular dice to check jail and doubles. One case worked out by hand: with no cards, the chance of being in jail after the first turn is 13 in 2592, and the program agrees.

**What is Monte Carlo simulation?**
Instead of working out every possibility, you play the random process a great many times and count what happens.

**Where is that in the code?** (in the `monopoly/` folder)
`turns.py` plays one turn, `game.py` a whole game, `simulate.py` the million, `roi.py` the payback sums and `demo.py` this demo.

**What would you do next?**
Let the players build and trade, and see whether the sets that repay fastest are also the ones that win games.

## What the screen should show

The figures should match exactly; only the seconds differ.

```
10,000 games played now (seed 1), beside 1,000,000 saved games (seed 0)

Playing 10,000 games, normal rules:
  100 of 100 batches (3 s)
Playing 10,000 games, jail removed:
  100 of 100 batches (3 s)

Where do moves end? (share of all moves)
                              now    saved
  1  In Jail                3.90%    3.90%
  2  Illinois Avenue        3.17%    3.17%
  3  Reading Railroad       3.04%    3.05%
  4  B. & O. Railroad       3.05%    3.05%
  5  GO                     3.03%    3.02%

Rounds to get your money back, 3 houses a street (fewer is better)
                 with jail        jail removed  
  set              now   saved       now   saved
  orange          8.78    8.77      9.07    9.06
  railroads       9.84    9.83      8.97    8.97
  red             9.85    9.86      9.62    9.64
  dark blue       9.97    9.95      8.19    8.18
  yellow         10.15   10.14     10.10   10.07
  pink           11.22   11.20     10.09   10.10
  light blue     11.44   11.44      9.58    9.58
  green          11.55   11.56     10.95   10.95
  brown          22.19   22.22     18.68   18.67
  utilities      23.08   23.09     22.09   22.06

In the 1,000,000 saved games:
  Most moves end: In Jail (3.90%).
  Best with jail: orange. Best without: dark blue.
How far to trust it:
  Above, now and saved differ by at most 0.01 points and 0.03 rounds.
  A method with no dice matches every saved share to 0.019 points.
```

## If something goes wrong

- **The run fails or hangs:** press Ctrl and C, then run `python -m monopoly.demo --cores 1`. It takes longer but uses a single processor core.
- **No time to run it again:** show the block above.
- **Running long:** skip the sentence on the three ways into jail, and the board picture.
