"""Counting tests, plus one comparison with a published result."""

from monopoly.counting import Counts, play, record
from monopoly.turns import IN_JAIL, Player, take_turn
from tests.helpers import card, jailed_player, make_table


def test_both_moves_of_a_double_are_counted():
    counts = Counts()
    record(counts, take_turn(Player(), make_table((2, 2), (1, 3))))
    assert counts.landings[4] == 1
    assert counts.landings[8] == 1
    assert sum(counts.landings) == 2


def test_arriving_in_jail_is_a_landing_not_a_stuck_turn():
    counts = Counts()
    record(counts, take_turn(Player(position=28), make_table((1, 1))))
    assert counts.landings[IN_JAIL] == 1
    assert counts.jail_turns == 0


def test_a_missed_roll_in_jail_is_a_stuck_turn():
    counts = Counts()
    record(counts, take_turn(jailed_player(), make_table((1, 2))))
    assert counts.jail_turns == 1
    assert sum(counts.landings) == 0


def test_paying_at_once_never_gets_stuck():
    assert play(rounds=2000, seed=1, pay_at_once=True).jail_turns == 0


def test_the_same_seed_gives_the_same_counts():
    assert play(rounds=500, seed=7) == play(rounds=500, seed=7)


def test_close_to_a_published_result():
    # Project Euler problem 84 publishes Jail 6.24%, Illinois Avenue 3.18% and
    # GO 3.09% for a simplified version of these rules, with everyone paying at
    # once. We follow the rulebook more closely, so we allow 0.15 points.
    counts = play(rounds=100_000, seed=1, pay_at_once=True)
    total = sum(counts.landings)
    share = [100 * n / total for n in counts.landings]
    assert abs(share[10] + share[IN_JAIL] - 6.24) < 0.15     # in jail + visiting
    assert abs(share[24] - 3.18) < 0.15
    assert abs(share[0] - 3.09) < 0.15


def test_every_turn_is_counted_even_a_stuck_one():
    counts = Counts()
    record(counts, take_turn(Player(), make_table((2, 2), (1, 3))))    # two moves
    record(counts, take_turn(jailed_player(), make_table((1, 2))))     # no move
    assert counts.turns == 2


def test_a_card_trip_to_a_railroad_is_counted():
    counts = Counts()
    table = make_table((3, 4), chance=card("nearest_railroad"))
    finishes = take_turn(Player(), table)
    record(counts, finishes, table.drawn)
    assert finishes == [15]
    assert counts.card_rail == 1
    assert counts.landings[15] == 1          # the landing itself is counted once
    table = make_table((3, 4), chance=card("nearest_utility"))
    record(counts, take_turn(Player(), table), table.drawn)
    assert counts.card_rail == 1             # a utility card is not a rail trip
