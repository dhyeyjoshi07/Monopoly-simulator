"""Movement and jail tests: set a situation up, force the dice, check the result."""

import random

from monopoly.board import load_board
from monopoly.dice import make_dice
from monopoly.rules import (BOARD_SIZE, CARD_SQUARES, GO_TO_JAIL_SQUARE,
                            JAIL_SQUARE, RAILROAD_SQUARES, UTILITY_SQUARES)
from monopoly.turns import IN_JAIL, Player, send_to_jail, take_turn
from tests.helpers import card, jailed_player, make_table


def test_special_squares_match_the_board_file():
    board = load_board()
    types = [square["type"] for square in board]
    assert len(board) == BOARD_SIZE
    assert types[JAIL_SQUARE] == "jail"
    assert types[GO_TO_JAIL_SQUARE] == "go_to_jail"
    assert CARD_SQUARES == {number: kind for number, kind in enumerate(types)
                            if kind in ("chance", "community_chest")}
    assert list(RAILROAD_SQUARES) == [n for n, kind in enumerate(types) if kind == "railroad"]
    assert list(UTILITY_SQUARES) == [n for n, kind in enumerate(types) if kind == "utility"]


def test_a_roll_moves_the_piece():
    player = Player()
    assert take_turn(player, make_table((3, 4))) == [7]
    assert player.position == 7


def test_the_board_wraps_round_past_go():
    player = Player(position=38)
    assert take_turn(player, make_table((1, 3))) == [2]


def test_a_double_rolls_again():
    player = Player()
    assert take_turn(player, make_table((2, 2), (1, 3))) == [4, 8]


def test_the_third_double_goes_to_jail_without_moving():
    player = Player()
    finishes = take_turn(player, make_table((1, 1), (2, 2), (3, 3)))
    assert finishes == [2, 6, IN_JAIL]
    assert player.in_jail
    assert player.position == JAIL_SQUARE


def test_go_to_jail_ends_the_turn_even_after_a_double():
    player = Player(position=28)
    assert take_turn(player, make_table((1, 1))) == [IN_JAIL]
    assert player.in_jail


def test_landing_on_square_10_is_only_visiting():
    player = Player(position=5)
    assert take_turn(player, make_table((2, 3))) == [10]
    assert not player.in_jail


def test_a_miss_keeps_the_piece_in_jail():
    player = jailed_player()
    assert take_turn(player, make_table((1, 2))) == []
    assert player.in_jail
    assert player.failed_rolls == 1


def test_a_double_leaves_jail_and_ends_the_turn():
    player = jailed_player()
    assert take_turn(player, make_table((3, 3))) == [16]
    assert not player.in_jail


def test_the_third_miss_leaves_jail_using_that_roll():
    player = jailed_player()
    assert take_turn(player, make_table((1, 2))) == []
    assert take_turn(player, make_table((1, 2))) == []
    assert take_turn(player, make_table((1, 2))) == [13]
    assert not player.in_jail


def test_paying_leaves_jail_and_plays_a_normal_turn():
    player = jailed_player()
    finishes = take_turn(player, make_table((2, 2), (1, 2)), pay_at_once=True)
    assert finishes == [14, 17]


def test_a_second_stay_in_jail_gets_three_fresh_tries():
    player = jailed_player()
    take_turn(player, make_table((1, 2)))   # one miss
    take_turn(player, make_table((4, 4)))   # out with a double
    send_to_jail(player)
    assert player.failed_rolls == 0


def test_seed_42_always_gives_these_rolls():
    roll = make_dice(random.Random(42))
    assert [roll() for _ in range(5)] == [(4, 1), (2, 2), (5, 5), (6, 1), (3, 1)]


def test_share_of_turns_from_go_that_end_in_jail():
    # Exact chance: 1/216 (three doubles) plus 1/2592 (two big doubles, then a
    # roll that lands on Go To Jail) = 13/2592.
    chance = 13 / 2592
    trials = 200_000
    table = make_table()                           # cards that move nobody
    table.roll = make_dice(random.Random(1))       # real, seeded dice
    jailed = 0
    for _ in range(trials):
        player = Player()
        take_turn(player, table)
        if player.in_jail:
            jailed += 1
    expected = trials * chance                     # about 1003
    spread = (expected * (1 - chance)) ** 0.5      # typical luck, about 32
    assert abs(jailed - expected) < 4 * spread


def test_no_jail_board_go_to_jail_square_is_an_ordinary_square():
    table = make_table((1, 2))
    table.jail = False
    player = Player(position=27)
    assert take_turn(player, table) == [30]
    assert player.position == 30 and not player.in_jail


def test_no_jail_board_a_third_double_moves_and_ends_the_turn():
    table = make_table((1, 1), (2, 2), (3, 3))     # a 4th roll would raise
    table.jail = False
    player = Player()
    assert take_turn(player, table) == [2, 6, 12]
    assert not player.in_jail


def test_no_jail_board_the_go_to_jail_card_does_nothing():
    table = make_table((3, 4), chance=card("go_to_jail"))
    table.jail = False
    player = Player()
    assert take_turn(player, table) == [7]
    assert not player.in_jail


def test_no_jail_board_the_jail_free_card_goes_back_under_the_deck():
    jail_free = card("jail_free")
    table = make_table((3, 4), chance=jail_free)
    table.jail = False
    player = Player()
    take_turn(player, table)
    assert player.jail_cards == []
    assert table.decks["chance"][-1] is jail_free   # not lost from the deck
    assert len(table.decks["chance"]) == 2
