"""Small tools that the tests share."""

from monopoly.board import load_board
from monopoly.cards import Card
from monopoly.money import Bank, colour_groups
from monopoly.turns import Player, Table, send_to_jail

BOARD = load_board()


def card(action, deck="chance", square=None, steps=None, money=None):
    """A made-up card."""
    return Card(deck, action, square, steps, money, None, action)


def fixed_dice(*rolls):
    """A pretend roll() that hands out these rolls in order."""
    waiting = list(rolls)

    def roll():
        return waiting.pop(0)   # raises an error if the code rolls once too often

    return roll


def make_table(*rolls, chance=None, community_chest=None):
    """A table with chosen dice and, if wanted, a chosen card on top of a deck."""
    decks = {}
    for name, top in (("chance", chance), ("community_chest", community_chest)):
        filler = card("collect", name, money=0)   # moves nobody, pays nothing
        decks[name] = [top or filler, filler]
    return Table(fixed_dice(*rolls), decks)


def money_table(*rolls, chance=None, community_chest=None):
    """A table with a bank and players P1 to P4, who own nothing yet."""
    table = make_table(*rolls, chance=chance, community_chest=community_chest)
    players = [Player(name=f"P{n}") for n in range(1, 5)]
    table.bank = Bank(BOARD, players, colour_groups(BOARD))
    return table


def jailed_player():
    player = Player()
    send_to_jail(player)
    return player
