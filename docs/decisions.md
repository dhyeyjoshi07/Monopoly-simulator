# Decisions log

| # | Question | Options considered | Chosen | Date |
|---|---|---|---|---|
| 1 | Hours per day | open answer | about 2 | 2026-12-22 |
| 2 | What is one game? | A movement only; B movement plus a simple economy | B | 2026-12-22 |
| 3 | Players and length | tokens: 1, 4 or other; turns: fix now or decide later | 4 tokens; turns decided in Phase 4 | 2026-12-22 |
| 4 | What counts as a landing? | A where a move finishes; B the same plus turns in jail; C every square touched | B | 2026-12-22 |
| 5 | Board edition | A US; B UK; C other | B, later replaced by 9 | 2026-12-22 |
| 6 | Jail strategy | A wait it out; B pay at once; C both | C, with waiting as the main run | 2026-12-22 |
| 7 | Libraries | A standard library, matplotlib, unittest; B plain Python, pandas, matplotlib, pytest; C B plus NumPy | B | 2026-12-22 |
| 8 | Schedule after choosing the economy | A about 18 days; B back to movement only; C 2.6 hours a day | A | 2026-12-22 |
| 9 | Source of UK numbers | A public sources; B public sources plus a real set; C switch to the US board | C | 2026-12-22 |
| 10 | Source of US numbers | own file, cross-checked; reuse an unlicensed GitHub file | own file | 2026-12-23 |
| 11 | Data file format | CSV; JSON; Python file | CSV | 2026-12-23 |
| 12 | Folder layout | folders by job; one flat folder | folders by job | 2026-12-23 |
| 13 | How to store a piece's state | dataclass; dictionary | dataclass | 2026-12-24 |
| 14 | How tests control the dice | pass in a roll function; search for seeds | roll function | 2026-12-24 |
| 15 | How one die is rolled | `int(rng.random() * 6) + 1`; `rng.randint(1, 6)` | `random()` based | 2026-12-24 |
| 16 | Which Community Chest cards? | 2021 cards; older classic cards | 2021 cards | 2026-12-26 |
| 17 | When is a Get Out of Jail Free card used? | in place of paying; handled another way | in place of paying | 2026-12-26 |
| 18 | After a double, which finishes count? | every move; only the last move | every move | 2026-12-26 |
| 19 | Which turns count as spent in jail? | stuck turns only; stuck turns plus the arrival turn | stuck turns only | 2026-12-26 |
| 20 | Scope, given that games rarely end | keep no houses; add simple house building | keep no houses | 2026-12-26 |
| 21 | Rounds per game | 30; 60; 100 | 60 | 2026-12-26 |
| 22 | A player who can't pay | bankrupt at once; mortgage first | bankrupt at once | 2026-12-26 |
| 23 | Set rent doubling and a bankrupt player's property | follow the rulebook; property always to the bank; no doubling | follow the rulebook | 2026-12-26 |
| 24 | How each game gets its seed | one seed per game; one seed per batch | one per game | 2026-12-27 |
| 25 | Processor cores for the big run | all cores; one core | all cores | 2026-12-27 |
| 26 | What a run saves | totals per batch; final totals only; one row per game | totals per batch | 2026-12-27 |
| 27 | Games in the pay-at-once run | 1,000,000; 100,000 | 1,000,000 | 2026-12-27 |
| 28 | What the ranking is ordered by | landings only, stuck turns in their own column; landings plus stuck turns | landings only | 2026-12-27 |
| 29 | How the chart looks | ranked bars by property group; bars plus a shaded board map | bars plus board map | 2026-12-27 |
| 30 | How the results are checked | basic sanity checks; also an exact calculation without dice | exact calculation too | 2026-12-27 |
| 31 | Building level for the main return ranking | 3 houses; another level | 3 houses, with every level saved | 2026-12-28 |
| 32 | How the Jail hypothesis is tested | a board with no jail; another test | a board with no jail: same dice and cards, but nothing sends you there | 2026-12-28 |
| 33 | What the jail strategy comparison shows | the effect on returns only; a wider comparison | the effect on returns | 2026-12-28 |
| 34 | Length of the report | short plus an appendix; full plus a summary; short only | full, with a one-page summary on top | 2026-12-30 |
| 35 | Who the report and demo are for | teacher or examiner; teammates who code; people who don't code | teacher or examiner, and people who don't code | 2026-12-30 |
| 36 | What the demo opens with | the answer; the live run; the code | the answer | 2026-12-30 |
| 37 | How the live run is done | one demo command; the existing commands | one demo command | 2026-12-30 |
| 38 | Style of the PDF report (a sample was supplied) | like the sample, with code; the same look with little code | like the sample | 2026-12-30 |
| 39 | What happens to the Markdown report | replace it; keep both | replace it | 2026-12-30 |

## Defaults stated and not objected to

- Python's `venv` and `pip`.
- Two ordinary dice, no Speed Die.
- Card effects will be written in our own words, with their source.

## Taken from the sources

- Taxes are flat amounts: $200 Income Tax and $100 Luxury Tax.
- A third double in a row sends you to jail without moving that roll.
- Being sent to jail ends the turn, even after a double.
- Leaving jail: pay $50 at the start of your next turn and play it normally; or roll a double, move, and end the turn; after a third miss, pay $50 and move by that roll.
- A drawn card is obeyed, then goes to the bottom of its deck.
- A Get Out of Jail Free card is kept until used at the start of a turn, then goes to the bottom of its own deck.
- Everyone starts with $1,500. Moving forward onto or past GO pays $200, also by card. Going to jail or moving back does not.
- A full colour set doubles the rent of its streets. Railroad and utility rent depend on how many the owner has.
- The next-railroad cards double the rent. The next-utility card charges 10 times a new throw.
- An owner in jail still collects rent. Free Parking pays nothing.
- A bankrupt player's property, cash and jail cards go to the player owed. If the bank is owed, the property is unowned again and the jail cards return to their decks.

## How decision 4 works in the code

- A piece sent to jail finishes "In Jail", so the Go To Jail square records no finishes.
- A card that moves a piece counts only where the piece ends up, so those visits to Chance and Community Chest are not counted.

## How decision 17 works in the code

- A piece that pays at once uses its card at its next turn.
- A waiting piece tries for a double twice and uses the card on the third turn.

## Small money rules of our own

- A piece that pays at once but has under $50 waits and rolls instead: nothing is owed until it chooses to pay.
- If a card makes you pay every other player and you run out, the one you could not pay gets what is left.
- A game stops after 60 rounds, or earlier when one player is left.

## Simplifications (where we differ from the real rules)

- Owners always ask for rent.
- A property nobody buys stays with the bank (no auctions).
- No mortgages or selling back, so bankruptcy comes sooner.
- No houses, hotels or trading in simulated games. House costs and rents feed the return-on-investment calculation (R4).
- With no buildings, the repairs cards cost nothing.

## Small choices of our own about the big run

- Game number n of run seed s uses the seed s x 1,000,000,000 + n. The run seed is 0 unless you give one, so game 42 of the main run is `python -m monopoly.game 42`.
- A run is saved as 100 batches (10,000 games each at full size), so it needs at least 100 games.
- The run seed and the number of games are in each file name, so a quick run does not overwrite the full results.

## Small choices of our own about the ranking

- The table and pictures show the waiting run unless you give another results file.
- The margin is two standard errors. Two neighbours are "too close to call" when their ranges, share plus or minus margin, overlap.
- The group colours are the board's colours, adjusted until a colour-vision check passed, and each bar also names its group in words.
- The board's shading starts at zero, so differences are not exaggerated.
- The exact calculation draws every card with equal chance, keeps no Get Out of Jail Free card and has no money.

## Small choices of our own about return on investment

- You own the whole set: all four railroads, both utilities. The cost is the printed price plus houses, with no mortgages or trades.
- Return is shown as rounds to pay back: the cost divided by the rent three opponents bring in per round. The same figure as a percentage per round is in the saved tables.
- The number of times an opponent's turn ends on a square is counted in the games themselves, so the big runs now also count turns.
- "Next railroad" cards charge double. Those trips are counted in the games, not estimated.
- Utility rent uses an average dice total of 7.
- The main ranking uses the waiting run.

## Small choices of our own about the board with no jail

- Go To Jail is an ordinary square, and the Go to Jail cards do nothing.
- A third double in a row is moved like any other throw, and the turn ends.
- The Get Out of Jail Free cards are blank and go back under their decks.
- It is simulated with the same seeds, 1,000,000 games, and pieces still buy, pay rent and go bankrupt.

## Small choices of our own about the demo

- The live run plays 10,000 games with the normal rules and 10,000 with jail removed. The pay-at-once run is not replayed.
- It uses seed 1, so its games are not among the saved million, which used seed 0.
- It saves no files.
- It lists the top five places and all ten sets.
- The script is written word for word with timings, and there is a separate one-page cue card.
