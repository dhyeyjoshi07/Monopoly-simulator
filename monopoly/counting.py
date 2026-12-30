"""Count where moves finish, and how many turns are spent stuck in jail."""

import random
import sys
from dataclasses import dataclass, field

from monopoly.board import load_board
from monopoly.cards import load_cards, new_decks
from monopoly.dice import make_dice
from monopoly.turns import IN_JAIL, Player, Table, spot_name, take_turn

SPOTS = IN_JAIL + 1   # 41 places: squares 0 to 39, then In Jail


@dataclass(slots=True)
class Counts:
    landings: list = field(default_factory=lambda: [0] * SPOTS)   # one per place
    jail_turns: int = 0   # turns stuck in jail (arriving is a landing, not this)
    turns: int = 0        # every turn taken, stuck or not
    card_rail: int = 0    # trips to a railroad by card (these pay double rent)


def record(counts, finishes, drawn=()):
    """Add one turn's result, and the cards drawn in it, to the totals."""
    counts.turns += 1
    counts.card_rail += sum(card.action == "nearest_railroad" for card in drawn)
    if not finishes:                  # an empty list: no move, so stuck in jail
        counts.jail_turns += 1
    for spot in finishes:             # every move counts, so doubles count twice
        counts.landings[spot] += 1


def play(rounds, seed, pieces=4, pay_at_once=False):
    """Let the pieces take turns for a number of rounds and count the results."""
    rng = random.Random(seed)
    table = Table(make_dice(rng), new_decks(load_cards(), rng))
    players = [Player() for _ in range(pieces)]
    counts = Counts()
    for _ in range(rounds):
        for player in players:        # one after another, sharing the decks
            finishes = take_turn(player, table, pay_at_once)
            record(counts, finishes, table.drawn)
    return counts


def main(pay_at_once=False, rounds=100_000, seed=42):
    """Print the ten places landed on most often."""
    board = load_board()
    counts = play(rounds, seed, pay_at_once=pay_at_once)
    total = sum(counts.landings)
    ranked = sorted(range(SPOTS), key=lambda spot: counts.landings[spot],
                    reverse=True)     # most landings first
    how = "paying at once" if pay_at_once else "waiting it out in jail"
    print(f"4 pieces, {rounds:,} rounds, seed {seed}, {how}")
    for rank, spot in enumerate(ranked[:10], start=1):
        share = counts.landings[spot] / total
        print(f"{rank:2}. {spot_name(board, spot):22} {share:6.2%}")
    print(f"Turns stuck in jail: {counts.jail_turns:,}")


if __name__ == "__main__":
    main(pay_at_once="pay" in sys.argv[1:])
