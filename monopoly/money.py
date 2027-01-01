"""Money and property: salary, buying, rent, taxes, cards and bankruptcy."""

from dataclasses import dataclass, field

from monopoly.rules import (BOARD_SIZE, COLOUR_SET_FACTOR, GO_SALARY,
                            NEAREST_RAILROAD_FACTOR, NEAREST_UTILITY_MULTIPLIER,
                            RAILROAD_RENT, RAILROAD_SQUARES,
                            UTILITY_MULTIPLIER, UTILITY_SQUARES)


def colour_groups(board):
    """The squares of each colour, for example {"brown": [1, 3], ...}."""
    groups = {}
    for square in board:
        if square["type"] == "street":
            groups.setdefault(square["group"], []).append(square["index"])
    return groups


@dataclass(slots=True)
class Bank:
    """What the money rules need to know about one game."""

    board: list     # the 40 squares from board.csv
    players: list   # everyone who started the game
    groups: dict    # colour -> its squares, from colour_groups()
    owners: list = field(default_factory=lambda: [None] * BOARD_SIZE)  # None: unowned


def collect_salary(player):
    player.cash += GO_SALARY


def pay(table, player, amount, creditor):
    """Move money from a player to creditor (None means the bank)."""
    if player.cash < amount:
        go_bankrupt(table, player, creditor)
        return
    player.cash -= amount
    if creditor is not None:
        creditor.cash += amount


def go_bankrupt(table, player, creditor):
    """Hand everything to the creditor, or back to the bank, and leave the game."""
    player.bankrupt = True
    if creditor is None:                          # owed the bank
        for card in player.jail_cards:
            table.decks[card.deck].append(card)   # under its own deck again
    else:                                         # owed a player: they get it all
        creditor.cash += player.cash
        creditor.jail_cards.extend(player.jail_cards)
    player.cash = 0
    player.jail_cards.clear()
    owners = table.bank.owners
    for square in range(BOARD_SIZE):
        if owners[square] is player:
            owners[square] = creditor             # None makes it unowned again


def rent_due(table, square, dice, card_action=None):
    """What a visitor owes the owner of this square."""
    bank = table.bank
    info = bank.board[square]
    owner = bank.owners[square]
    if info["type"] == "street":
        full_set = all(bank.owners[s] is owner for s in bank.groups[info["group"]])
        return info["rent"] * (COLOUR_SET_FACTOR if full_set else 1)
    if info["type"] == "railroad":
        rent = RAILROAD_RENT[sum(bank.owners[s] is owner for s in RAILROAD_SQUARES)]
        if card_action == "nearest_railroad":
            return rent * NEAREST_RAILROAD_FACTOR
        return rent
    if card_action == "nearest_utility":          # the card asks for a new throw
        first, second = table.roll()
        return NEAREST_UTILITY_MULTIPLIER * (first + second)
    owned = sum(bank.owners[s] is owner for s in UTILITY_SQUARES)
    return UTILITY_MULTIPLIER[owned] * dice


def land(table, player, dice, card_action=None):
    """The money side of a square: buy it, pay its rent, or pay tax."""
    square = player.position
    info = table.bank.board[square]
    if info["type"] == "tax":
        pay(table, player, info["tax"], None)
    elif info["price"] is not None:               # a street, railroad or utility
        owner = table.bank.owners[square]
        if owner is None:
            if player.cash >= info["price"]:      # buy whenever affordable
                player.cash -= info["price"]
                table.bank.owners[square] = player
        elif owner is not player:
            rent = rent_due(table, square, dice, card_action)
            pay(table, player, rent, owner)


def card_money(table, player, card):
    """Obey a card that moves money."""
    others = [p for p in table.bank.players if p is not player and not p.bankrupt]
    if card.action == "collect":
        player.cash += card.money
    elif card.action == "pay":
        pay(table, player, card.money, None)
    elif card.action == "collect_each":
        for other in others:
            pay(table, other, card.money, player)
    elif card.action == "pay_each":
        for other in others:
            if player.bankrupt:
                break
            pay(table, player, card.money, other)
    # "repairs" charges per house and hotel, and this game has none
