# Monopoly simulator: report

## Summary

**The question.** Which squares in Monopoly are landed on most, and should that change what you buy? The idea being tested: Jail is the most visited square, and this changes which properties are worth having.

**What we did.** A program played 1,000,000 games by the US rules, each with four players and up to 60 rounds, and noted where every move ended. For each group of properties it then worked out how many rounds of rent it takes to get back what the group costs. Fewer rounds is better.

**What we found**

- **Jail is the most visited place.** About 4 moves in every 100 end with a piece in jail (3.90%). The busiest property, Illinois Avenue, gets 3.17%.
- **Yes, Jail changes what to buy, once you can build.** With three houses on each street, the orange set pays for itself fastest, in 8.8 rounds. In the same games with Jail removed, dark blue would be fastest.
- **Why:** a piece leaving jail is 6, 8 or 9 squares short of the orange streets, all common dice totals. And Go To Jail lifts pieces off the board 7 or 9 squares before the dark blue streets, so fewer get there.
- **Before anyone can build, railroads are the best buy,** with or without Jail.

| Set | Cost with 3 houses | Rounds to pay back | With Jail removed |
|---|---|---|---|
| Orange | $1,460 | 8.8 | 9.1 |
| Railroads (no houses) | $800 | 9.8 | 9.0 |
| Red | $2,030 | 9.9 | 9.6 |
| Dark blue | $1,950 | 9.9 | 8.2 |

**Advice for a player:** aim for orange and build it to three houses; next best are the railroads, red or dark blue; leave brown and the utilities until last.

**Why the numbers can be trusted**

- Prices, rents and cards come from named sources, listed in `data/SOURCES.md`.
- A second method with no dice, worked out from the rules, agrees with every landing share to within 0.02 percentage points.
- The same seed (the number that fixes the dice and cards) always gives the same games, so anyone can repeat the run.
- More than 100 automated tests check the program.

**What it does not show.** The simulated players never build houses or trade. The payback figures assume you own the whole set and all three opponents are still playing.

*The sections below give the method and the full figures.*

## 1. The question

Which squares do players land on most, and what should that change about which properties to buy? The hypothesis to test is that Jail is the most visited square, and that this changes which properties are worth buying.

## 2. What the simulation covers

The US board with four tokens per game. Players buy what they land on if they can afford it, pay rent and can go bankrupt. There are no houses, trading, auctions or mortgages. Turns spent in jail are counted separately from arrivals. Two jail strategies are compared, and a third, what-if run removes Jail altogether.

## 3. Data

The 40 squares are in `data/board.csv`. Prices, house costs and rents were typed in and checked against two public tables, which agree on all 22 streets. Square positions, prices and taxes also match the board drawing in Hasbro's rulebook, which shows the London edition. Details are in `data/SOURCES.md`. The 16 Chance and 16 Community Chest cards (2021 print) are in `data/cards.csv`, described in our own words.

## 4. How a piece moves

Two dice come from a seeded random number generator, so a run can be repeated exactly. A double rolls again. A third double in a row, or landing on Go To Jail, sends the piece to jail. A jailed piece either waits, trying for a double on up to three turns before paying $50, or pays at the start of its next turn. "In Jail" is kept apart from "Just Visiting".

Each deck is shuffled with the same seeded generator as the dice. A drawn card goes to the bottom. A Get Out of Jail Free card is kept: a piece that pays uses it at its next turn, and a waiting piece uses it on its third turn in jail.

One check against theory: if no card moved anyone, a turn starting on GO would end in jail with an exact probability of 13/2592, about 0.50%. An automated test compares the simulation with that figure. With the real cards the chance is about 1.85%.

A second check uses Project Euler problem 84, which publishes long-run shares for slightly simpler rules: Jail 6.24%, Illinois Avenue 3.18% and GO 3.09%. An automated test requires our pay-at-once run to be within 0.15 percentage points of each.

## 5. What is counted

A landing is counted where each move finishes, including each extra move after a double. If a card moves the piece, only the destination counts. Arriving in jail is a landing; each later turn spent stuck there is counted separately. The number of turns taken is counted too, as are the trips to a railroad made by a "next railroad" card.

## 6. Money and game length

Every player starts with $1,500, buys any property they land on and can afford, pays rent, taxes and card charges, and gets $200 for passing GO. A player who cannot pay is bankrupt at once. A game lasts 60 rounds, or stops when one player is left.

With no houses or trading, games rarely produce a winner. In 1,000 seeded games (`python -m monopoly.game many`), the four players' total cash fell from $6,000 to $2,887 by round 15, while they were buying, then rose to $7,620 by round 60. By then 27.9 of the 28 properties were sold, about 10% of games had seen a bankruptcy and 0.2% had a winner. So each game is cut off at 60 rounds and not played to a winner.

## 7. The big run

Three runs of 1,000,000 games each, of up to 60 rounds, with run seed 0 (`python -m monopoly.simulate`): waiting in jail, paying at once, and a what-if board with no jail. The totals are in `results/`, one row per batch of 10,000 games, with money figures, turns taken and the landings on all 41 places.

Every game has its own seed, so the saved rows do not depend on how many processor cores played them, and replaying a batch gives the same row.

| Over 1,000,000 games | Wait in jail | Pay at once | No jail |
|---|---|---|---|
| Turns taken | 234,822,924 | 233,934,416 | 236,199,450 |
| Landings | 259,092,539 | 277,560,374 | 282,104,296 |
| Turns stuck in jail | 15,077,431 | 16,460 | 0 |
| Games with a bankruptcy | 11.1% | 12.7% | 8.0% |
| Games with a winner | 0.3% | 0.4% | 0.1% |
| Cash of all four players at the end, per game | $7,615 | $7,935 | $9,287 |

On the no-jail board, Go To Jail is an ordinary square, the Go to Jail cards do nothing, the Get Out of Jail Free cards are blank, and a third double is moved like any other throw and ends the turn.

The run also measures how much luck is left in a figure, from the spread between the 100 batches. In Jail takes 3.901% of landings when waiting and 3.916% when paying at once, each with a margin (two standard errors) of 0.002 points.

These are figures for games that start on GO and last 60 rounds, not for a very long game.

## 8. Which squares are landed on most

The ranking uses the waiting run. `python -m monopoly.ranking` writes all 41 places to `results/ranking_wait_seed0_1000000.csv`. A share is the part of all finished moves that ended on that place, and the margin is two standard errors. The first ten:

| Rank | Place | Group | Share | Margin |
|---|---|---|---|---|
| 1 | In Jail | - | 3.901% | 0.002 |
| 2 | Illinois Avenue | red | 3.172% | 0.002 |
| 3 | Reading Railroad | railroad | 3.052% | 0.002 |
| 4 | B. & O. Railroad | railroad | 3.048% | 0.002 |
| 5 | GO | - | 3.021% | 0.002 |
| 6 | Tennessee Avenue | orange | 3.004% | 0.002 |
| 7 | New York Avenue | orange | 2.997% | 0.002 |
| 8 | Free Parking | - | 2.996% | 0.002 |
| 9 | St. James Place | orange | 2.872% | 0.002 |
| 10 | Pennsylvania Railroad | railroad | 2.863% | 0.002 |

![All 41 places as ranked bars](../results/bars_wait_seed0_1000000.png)

![The board shaded by how often moves finish on each square](../results/board_wait_seed0_1000000.png)

What the data shows:

- In Jail comes first. Counting its stuck turns as well raises it to 9.19%.
- Just Visiting is a separate place, 29th with 2.368%. The whole corner is 6.27%.
- All three orange streets are in the first nine, and Illinois Avenue is the most visited property.
- The three Chance squares are near the bottom, because many Chance cards move the piece away. Go To Jail is zero.
- Some neighbours are too close to call: New York Avenue and Free Parking, North Carolina Avenue and Boardwalk, and Income Tax, Just Visiting and Short Line.

The first half of the hypothesis holds: In Jail is the most common finish. Section 11 tests the second half.

## 9. Checks on these figures

- The shares add to 100%, and Go To Jail has no landings.
- `python -m monopoly.exact` works the shares out without dice, from the rules. The largest gap to the million games is 0.019 percentage points when waiting and 0.017 when paying at once.
- That gap is larger than the margin because the exact method simplifies: every card is equally likely at each draw, nobody keeps a Get Out of Jail Free card and there is no money. In a separate 300,000-game trial without money, where that card did nothing, the largest gap was 0.005.
- On the no-jail board the largest gap is 0.004 points. There the simplifications nearly all hold, because nobody keeps a card and money never changes how a piece moves, which supports the explanation above.
- Moves per turn also agree, exact then simulated: 1.1029 and 1.1034 when waiting, 1.1867 and 1.1865 when paying at once, 1.1944 and 1.1943 with no jail.
- The margin measures luck only. It says nothing about whether the rules and the buying behaviour we chose are realistic.

## 10. What each set pays back

The sets are the eight colours, the four railroads and the two utilities. The question for each is how many rounds it takes to get back what you spent (`python -m monopoly.roi`).

- **Cost:** the printed prices, plus three houses on each street. Railroads and utilities take no houses.
- **Income per round:** three opponents, times the rent one opponent turn brings in on average. That average is counted in the million games: how often a turn ends on each square, times the rent there.
- **Rounds to pay back:** cost divided by income per round. Fewer is better. The return per round is the same figure turned over: orange's 8.8 rounds is 11.4% a round.

"Next railroad" cards charge double, and those trips are counted in the games. Utility rent uses an average dice total of 7. In a separate 3,000-game check the throws that really brought pieces to a utility averaged 6.8, so utilities are if anything a little slower than shown.

| Rank | Set | Cost | Income per round | Rounds | If all pay at once | No jail (rank) |
|---|---|---|---|---|---|---|
| 1 | Orange | $1,460 | $166 | 8.77 | 8.13 | 9.06 (3) |
| 2 | Railroads | $800 | $81 | 9.83 | 9.07 | 8.97 (2) |
| 3 | Red | $2,030 | $206 | 9.86 | 9.07 | 9.64 (5) |
| 4 | Dark blue | $1,950 | $196 | 9.95 | 9.26 | 8.18 (1) |
| 5 | Yellow | $2,150 | $212 | 10.14 | 9.39 | 10.07 (6) |
| 6 | Pink | $1,340 | $120 | 11.20 | 10.52 | 10.10 (7) |
| 7 | Light blue | $770 | $67 | 11.44 | 10.70 | 9.58 (4) |
| 8 | Green | $2,720 | $235 | 11.56 | 10.73 | 10.95 (8) |
| 9 | Brown | $420 | $19 | 22.22 | 20.67 | 18.67 (9) |
| 10 | Utilities | $300 | $13 | 23.09 | 22.15 | 22.06 (10) |

The margins in the main column are at most 0.012 rounds.

![Payback order with and without jail](../results/roi_chart_level3_seed0_1000000.png)

How much to build changes the picture. Rounds to pay back, waiting run:

| Set | No houses | 3 houses | Hotel |
|---|---|---|---|
| Orange | 65.0 | 8.8 | 7.3 |
| Railroads | 9.8 | - | - |
| Red | 63.3 | 9.9 | 9.6 |
| Dark blue | 56.0 | 9.9 | 10.0 |
| Yellow | 68.0 | 10.1 | 10.1 |
| Pink | 80.4 | 11.2 | 9.5 |
| Light blue | 99.9 | 11.4 | 7.9 |
| Green | 68.4 | 11.6 | 11.8 |
| Brown | 142.8 | 22.2 | 12.7 |
| Utilities | 23.1 | - | - |

Taken one building step at a time (extra cost divided by extra income), the third house pays back fastest on seven of the eight colours: 2.8 rounds on orange and 3.3 to 4.5 on the other six. Brown is the exception, where the hotel step is fastest (6.5 rounds). All levels are in `results/roi_all_levels_seed0_1000000.csv`.

## 11. Does Jail change what to buy?

Yes, once you can build. The test is the same games with one rule removed: nothing sends a piece to jail.

| Building level | Best with jail | Best with no jail |
|---|---|---|
| No houses | Railroads | Railroads |
| 3 houses | Orange | Dark blue |
| Hotels | Orange | Light blue |

With three houses, orange falls from first to third, dark blue climbs from fourth to first, and light blue climbs from seventh to fourth. Visits per 100 turns show why:

| Set | With jail | No jail | Change |
|---|---|---|---|
| Dark blue | 5.17 | 6.30 | +22% |
| Brown | 4.63 | 5.53 | +20% |
| Light blue | 8.01 | 9.56 | +19% |
| Pink | 8.55 | 9.51 | +11% |
| Red | 9.55 | 9.77 | +2% |
| Orange | 9.79 | 9.46 | -3% |

Jail picks pieces up at Go To Jail and puts them down at square 10, a common dice total (6, 8 or 9) short of orange. From Go To Jail, dark blue is 7 or 9 squares ahead, also common totals, so dark blue loses the most. Green is only 1 to 4 squares ahead, totals that rarely come up, so it loses little. Brown and light blue lose too, because the piece jumps back instead of going on round the board. Removing Jail also lets pieces move more often (1.19 moves a turn instead of 1.10), which speeds up every set alike, so the change in order comes from where they go.

The other jail question, waiting against paying at once, matters much less. If everyone pays at once, opponents move more, so every set pays back 4% to 8% sooner. With three houses the order stays the same apart from red and the railroads, which are tied.

## 12. A buying strategy

1. **Aim for orange.** It pays back fastest with three houses, and with hotels.
2. **Then railroads, red or dark blue**, all close to 10 rounds. Railroads need no houses, so $800 is the whole bill.
3. **Build to the third house** before spreading money elsewhere.
4. **Before anyone can build, railroads stand out:** 9.8 rounds, against 23 or more for everything else.
5. **Green earns the most** ($235 a round) but costs the most ($2,720).
6. **Leave brown and utilities until last.** Utilities are second only while nobody has built, and even then take 23 rounds.

What this does not cover:

- You are assumed to own the whole set. The simulated players never trade, so how hard a set is to get is not measured.
- It measures how fast money comes back, not whether you can afford to build or survive a bad run meanwhile.
- The games that give the visit counts had no houses, so high rents did not change who went bankrupt.
- All three opponents are assumed to stay in the game.
