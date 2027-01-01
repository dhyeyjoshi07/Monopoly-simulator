"""One turn: dice, doubles, jail and cards, plus money if the table has a bank."""

import random                       # Python's seeded random number generator
import sys                          # lets the demo read a seed you type
from collections.abc import Callable   # the type name for "a function"
from dataclasses import dataclass, field

from monopoly import money
from monopoly.board import load_board
from monopoly.cards import draw, load_cards, new_decks
from monopoly.dice import make_dice
from monopoly.rules import (BOARD_SIZE, CARD_SQUARES, DOUBLES_LIMIT,
                            GO_TO_JAIL_SQUARE, JAIL_FINE, JAIL_SQUARE,
                            MAX_JAIL_ROLLS, RAILROAD_SQUARES, START_CASH,
                            UTILITY_SQUARES)

# Square 10 holds both "In Jail" and "Just Visiting". In Jail gets its own
# counting slot, number 40, so that a plain 10 always means Just Visiting.
IN_JAIL = BOARD_SIZE


@dataclass(slots=True)
class Player:
    """One player: where the piece is and what the player has."""

    position: int = 0       # square number; every piece starts on GO (0)
    in_jail: bool = False   # True only while locked up
    failed_rolls: int = 0   # missed tries at rolling a double to get out
    jail_cards: list = field(default_factory=list)   # a new, empty list each
    cash: int = START_CASH
    bankrupt: bool = False  # True once out of the game
    name: str = "P1"


@dataclass(slots=True)
class Table:
    """What all the pieces share: the dice, the two card decks and the bank."""

    roll: Callable                              # returns two dice
    decks: dict                                 # deck name -> list of cards
    drawn: list = field(default_factory=list)   # cards drawn in the latest turn
    bank: money.Bank | None = None              # None: movement only, no money
    jail: bool = True    # False: a what-if board where nothing sends you to jail


def send_to_jail(player):
    """Lock the piece up and give it three fresh tries."""
    player.position = JAIL_SQUARE   # it sits on corner 10
    player.in_jail = True           # as a prisoner, not a visitor
    player.failed_rolls = 0         # forget misses from an earlier stay


def next_square(position, squares):
    """The first of these squares ahead of position, going round the board."""
    for square in squares:          # they are listed in board order
        if square > position:
            return square
    return squares[0]               # none left before GO: go round to the first


def jump_to(player, table, square):
    """Go forward to a square, collecting the salary if that passes GO."""
    if table.bank and square <= player.position:   # a smaller number: past GO
        money.collect_salary(player)
    player.position = square


def arrive(player, table, dice):
    """Obey the square the piece is on. Return where the move finished."""
    if player.position == GO_TO_JAIL_SQUARE and table.jail:
        send_to_jail(player)
        return IN_JAIL                      # the finish is jail, not square 30
    deck_name = CARD_SQUARES.get(player.position)
    if deck_name is None:                   # not a card square
        if table.bank:
            money.land(table, player, dice)     # buy, pay rent or pay tax
        return player.position
    card = draw(table.decks[deck_name])
    table.drawn.append(card)
    return follow(player, table, card, dice)


def follow(player, table, card, dice):
    """Do what a card says."""
    if card.action == "go_to_jail":
        if not table.jail:
            return player.position          # no jail: the card does nothing
        send_to_jail(player)                # not past GO, so no salary
        return IN_JAIL
    if card.action == "move_to":
        jump_to(player, table, card.square)
        return arrive(player, table, dice)
    if card.action == "move_back":          # backwards, so no salary
        player.position = (player.position - card.steps) % BOARD_SIZE
        return arrive(player, table, dice)  # may be another card square
    if card.action in ("nearest_railroad", "nearest_utility"):
        squares = (RAILROAD_SQUARES if card.action == "nearest_railroad"
                   else UTILITY_SQUARES)
        jump_to(player, table, next_square(player.position, squares))
        if table.bank:                      # these two cards raise the rent
            money.land(table, player, dice, card.action)
        return player.position
    if card.action == "jail_free":
        if table.jail:
            player.jail_cards.append(card)  # keep it for later
        else:                               # no jail: a blank card, so back
            table.decks[card.deck].append(card)     # under its deck
    elif table.bank:
        money.card_money(table, player, card)
    return player.position


def move(player, table, steps):
    """Move forward, obey the square, and return where the move finished."""
    jump_to(player, table, (player.position + steps) % BOARD_SIZE)  # 39 + 1 is 0
    return arrive(player, table, steps)


def use_jail_card(player, table):
    """Hand in a jail card: it goes to the bottom of its own deck."""
    card = player.jail_cards.pop(0)
    table.decks[card.deck].append(card)
    player.in_jail = False


def wait_in_jail(player, table):
    """A turn spent in jail, trying to roll a double."""
    first, second = table.roll()                  # one try per turn
    if first != second:                           # missed
        player.failed_rolls += 1
        if player.failed_rolls < MAX_JAIL_ROLLS:
            return []                             # still locked up; no move
        if table.bank:                            # third miss: $50 is now owed
            money.pay(table, player, JAIL_FINE, None)
            if player.bankrupt:
                return []
    player.in_jail = False
    return [move(player, table, first + second)]  # one move, then the turn is over


def take_turn(player, table, pay_at_once=False):
    """Play one turn and return the spots where moves finished, in order."""
    table.drawn.clear()                      # forget last turn's cards

    if player.in_jail:
        third_turn = player.failed_rolls == MAX_JAIL_ROLLS - 1
        if player.jail_cards and (pay_at_once or third_turn):
            use_jail_card(player, table)     # free, then a normal turn
        elif pay_at_once and player.cash >= JAIL_FINE:
            if table.bank:                   # pay, then a normal turn
                money.pay(table, player, JAIL_FINE, None)
            player.in_jail = False
        else:
            return wait_in_jail(player, table)

    finishes = []                            # where each move ended
    doubles = 0                              # doubles thrown this turn
    while True:                              # repeat until a "return"
        first, second = table.roll()
        if first == second:
            doubles += 1
            if doubles == DOUBLES_LIMIT and table.jail:    # third in a row
                send_to_jail(player)         # this roll is never moved
                finishes.append(IN_JAIL)
                return finishes
        finishes.append(move(player, table, first + second))
        if (first != second or doubles == DOUBLES_LIMIT   # never a 4th throw
                or player.in_jail or player.bankrupt):
            return finishes                  # otherwise loop: roll again


def spot_name(board, spot):
    """The printable name of a square number, or of the In Jail slot."""
    if spot == IN_JAIL:
        return "In Jail"
    if spot == JAIL_SQUARE:
        return "Just Visiting"
    return board[spot]["name"]


def main(seed=42, turns=20):
    """Follow one piece for a few turns and print what happens."""
    board = load_board()
    rng = random.Random(seed)                # one generator for dice and shuffles
    roll = make_dice(rng)
    thrown = []                              # what was rolled this turn

    def roll_and_note():                     # a roll() that also keeps a record
        first, second = roll()
        thrown.append(f"{first}+{second}")
        return first, second

    table = Table(roll_and_note, new_decks(load_cards(), rng))
    player = Player()
    print(f"Seed {seed}, one piece, waiting it out in jail")
    for turn in range(1, turns + 1):         # turns 1 to 20
        thrown.clear()                       # empty the record
        finishes = take_turn(player, table)
        where = " -> ".join(spot_name(board, spot) for spot in finishes)
        print(f"{turn:2}  {', '.join(thrown):15}  {where or 'stays in jail'}")
        for card in table.drawn:
            print(f"      card: {card.summary}")


if __name__ == "__main__":                   # only when run, not when imported
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 42)
