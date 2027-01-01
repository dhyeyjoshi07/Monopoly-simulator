"""Whole games with money: play one, watch it, or summarise many."""

import random
import sys
from dataclasses import dataclass

from monopoly.board import load_board
from monopoly.cards import load_cards, new_decks
from monopoly.counting import Counts, record
from monopoly.dice import make_dice
from monopoly.money import Bank, colour_groups
from monopoly.rules import BOARD_SIZE, ROUNDS_PER_GAME, START_CASH
from monopoly.turns import Player, Table, spot_name, take_turn

PIECES = 4


@dataclass(slots=True)
class Result:
    """What one finished game leaves behind."""

    counts: Counts    # landings and stuck turns, for the tables later
    rounds: int       # rounds played, counting the last one
    table: Table      # the final players, owners and decks


def still_in(table):
    """The players who are not bankrupt."""
    return [player for player in table.bank.players if not player.bankrupt]


def play_game(board, cards, seed, rounds=ROUNDS_PER_GAME, pay_at_once=False,
              start_cash=START_CASH, watch=None, jail=True):
    """Play one game: up to the round limit, or until one player is left."""
    rng = random.Random(seed)                  # one seed fixes the whole game
    players = [Player(name=f"P{n}", cash=start_cash) for n in range(1, PIECES + 1)]
    bank = Bank(board, players, colour_groups(board))
    table = Table(make_dice(rng), new_decks(cards, rng), bank=bank, jail=jail)
    counts = Counts()
    for number in range(1, rounds + 1):
        for player in players:
            if player.bankrupt:
                continue                       # out of the game
            finishes = take_turn(player, table, pay_at_once)
            record(counts, finishes, table.drawn)
            if watch:                          # lets the demo look on
                watch(number, player, finishes, table)
            if len(still_in(table)) == 1:
                return Result(counts, number, table)
    return Result(counts, rounds, table)


def changes(board, table, cash_before, owners_before):
    """Describe what one turn did to money and property."""
    notes = []
    for player, before in zip(table.bank.players, cash_before):
        if player.cash != before:
            notes.append(f"{player.name} {player.cash - before:+}")
    for square, owner in enumerate(table.bank.owners):
        if owner is not owners_before[square]:
            who = owner.name if owner else "the bank"
            notes.append(f"{who} gets {board[square]['name']}")
    return ", ".join(notes)


def main(seed=42, shown=3):
    """Play one game: show the first rounds turn by turn, then the standings."""
    board = load_board()
    cash = [START_CASH] * PIECES       # what everyone had before the turn
    owners = [None] * BOARD_SIZE       # who owned what before the turn

    def watch(number, player, finishes, table):
        if number <= shown:
            where = " -> ".join(spot_name(board, spot) for spot in finishes)
            print(f"{number}  {player.name}  {where or 'stays in jail':30} "
                  f"{changes(board, table, cash, owners)}")
        cash[:] = [p.cash for p in table.bank.players]   # remember for next time
        owners[:] = table.bank.owners

    print(f"Seed {seed}: {PIECES} pieces, ${START_CASH:,} each, "
          f"up to {ROUNDS_PER_GAME} rounds")
    print(f"Rounds 1 to {shown} (money changes are in dollars):")
    result = play_game(board, load_cards(), seed, watch=watch)
    bank = result.table.bank
    print(f"At the end, after {result.rounds} rounds:")
    for player in bank.players:
        owned = sum(owner is player for owner in bank.owners)
        sets = [colour for colour, squares in bank.groups.items()
                if all(bank.owners[s] is player for s in squares)]
        state = "bankrupt" if player.bankrupt else f"${player.cash:,}"
        print(f"  {player.name}  {state:>8}  {owned:2} properties, "
              f"full sets: {', '.join(sets) or 'none'}")


def summary(games=1000):
    """Play many games and print how money behaved after 15, 30 and 60 rounds."""
    board, cards = load_board(), load_cards()
    print(f"{games:,} games, seeds 0 to {games - 1}, {PIECES} pieces")
    for limit in (15, 30, ROUNDS_PER_GAME):
        results = [play_game(board, cards, seed, limit) for seed in range(games)]
        tables = [result.table for result in results]
        cash = sum(p.cash for t in tables for p in t.bank.players) / games
        sold = sum(o is not None for t in tables for o in t.bank.owners) / games
        bust = sum(len(still_in(t)) < PIECES for t in tables) / games
        won = sum(len(still_in(t)) == 1 for t in tables) / games
        print(f"after {limit:2} rounds: cash ${cash:,.0f}, properties sold {sold:4.1f} "
              f"of 28, games with a bankruptcy {bust:.1%}, games won {won:.1%}")


if __name__ == "__main__":
    if "many" in sys.argv[1:]:
        summary()
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 42)
