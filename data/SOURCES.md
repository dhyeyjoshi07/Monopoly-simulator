# Where the numbers come from

`board.csv` and `cards.csv` were typed for this project and checked against the sources below. No source file is copied into the project.

| | Source | Used for | Licence or terms |
|---|---|---|---|
| A | https://falstad.com/monopoly.html (read 2026-12-22). The page says its table was taken from Wikipedia's Monopoly (game) article, revision 81502832. | Streets, railroads, utilities | No notice on the page. Wikipedia publishes its text under CC BY-SA. |
| B | https://github.com/jm-contreras-zz/monopoly, file `board.csv`, commit 137d091 (2017-12-20) | All 40 squares | No licence stated. Used only to compare. |
| C | Hasbro rulebook C1009 (© 1935, 2021), https://consumercare.hasbro.com/api/download/C1009_en-us | Rules; positions and prices read from the board drawing on page 2; sample title deeds | © Hasbro. Cited only; not included. |
| D | OpenBSD games, `monop`, file `cards.inp`, https://raw.githubusercontent.com/openbsd/src/master/games/monop/cards.inp (read 2026-12-26) | Chance effects and amounts; classic Community Chest, for comparison | BSD 3-clause, © Regents of the University of California |
| E | Monopoly Wiki, Chance, https://monopoly.fandom.com/wiki/Chance?oldid=4511 | Chance cards | Fandom's default for wiki text is CC BY-SA 3.0 (https://www.fandom.com/Licensing) |
| F | Monopoly Wiki, Community Chest, https://monopoly.fandom.com/wiki/Community_Chest_(card) | The 16 Community Chest cards of the 2021 print | As E; no notice seen on the page itself |
| G | https://www.monopolyland.com/list-monopoly-chance-community-chest-cards/ | Second check of both decks | No open licence seen. Used only to compare. |
| H | https://projecteuler.net/problem=84 | Three published figures used in one test | CC BY-NC-SA |
| I | Hasbro rulebook C1009, Australian English printing, https://consumercare.hasbro.com/api/download/C1009_en-au (seen as search-result text, 2026-12-29) | Hotel cost on the sample title deeds | © Hasbro. Cited only; not included. |
| J | Monopoly Wiki, Park Place, https://monopoly.fandom.com/wiki/Park_Place (seen as search-result text, 2026-12-29) | Hotel cost for dark blue | As E |

C shows the London board. Its squares sit in the same positions, and where it prints an amount, that amount matches ours.

## What was checked

| Value | Sources | Result |
|---|---|---|
| Position and type of all 40 squares | B, C | agree |
| 28 purchase prices | A, B, C | agree |
| 22 streets: house cost and six rents | A, B (C shows three of these streets) | agree |
| Railroad rents 25, 50, 100, 200 | A, C | agree |
| Utility rent: 4 times the dice, 10 times with both | A, C | agree |
| Income Tax 200, Luxury Tax 100 | B, C | agree |
| Doubles, Go To Jail, leaving jail | C, page 2 | taken from the rulebook alone |
| 16 Chance cards: effects and amounts | D, E, G | agree (D calls the $15 fine a poor tax) |
| 16 Community Chest cards (2021): effects and amounts | F, G | agree |
| Drawing, returning and keeping cards | C, page 2 | taken from the rulebook alone |
| Starting cash, GO salary, rent, jailed owners, bankruptcy | C | taken from the rulebook alone |
| Higher rent on the next-railroad and next-utility cards | D | taken from its card text |

## Notes

- A hotel costs the price of one house, plus the four houses it replaces. The sample title deeds show this for light blue (C), red and green (I), and dark blue (J). Brown, pink, orange and yellow are assumed to follow the same rule. It matters only for the hotel rows of the return-on-investment tables.
- Mortgage values are not recorded because this version has no mortgages.
- Card descriptions in `cards.csv` are in our own words.
- The classic Community Chest cards (D) move pieces the same way as the 2021 ones: one to GO, one to jail, one jail card.
- The two next-railroad cards also double the rent owed, and the next-utility card charges ten times a dice throw (D). Those two amounts are in `monopoly/rules.py`.
