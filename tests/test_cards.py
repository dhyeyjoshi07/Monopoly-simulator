"""Card tests: the data file, the decks, and what each card does to a piece."""

import random

from monopoly.cards import draw, load_cards, new_decks
from monopoly.turns import IN_JAIL, Player, take_turn
from tests.helpers import card, jailed_player, make_table

MOVES = {"move_to", "move_back", "nearest_railroad", "nearest_utility", "go_to_jail"}
MONEY = {"collect", "pay", "collect_each", "pay_each", "repairs"}


def test_there_are_16_cards_in_each_deck():
    decks = [c.deck for c in load_cards()]
    assert decks.count("chance") == 16
    assert decks.count("community_chest") == 16


def test_the_right_cards_move_a_piece():
    cards = load_cards()
    chance = [c for c in cards if c.deck == "chance" and c.action in MOVES]
    chest = [c for c in cards if c.deck == "community_chest" and c.action in MOVES]
    assert len(chance) == 10
    assert sorted(c.square for c in chance if c.action == "move_to") == [0, 5, 11, 24, 39]
    assert [(c.action, c.square) for c in chest] == [("move_to", 0), ("go_to_jail", None)]
    assert sum(c.action == "jail_free" for c in cards) == 2
    assert all(c.action in MOVES | MONEY | {"jail_free"} for c in cards)


def test_every_money_card_has_an_amount():
    for c in load_cards():
        if c.action in MONEY:
            assert c.money > 0


def test_the_same_seed_gives_the_same_shuffle():
    cards = load_cards()
    assert new_decks(cards, random.Random(42)) == new_decks(cards, random.Random(42))
    assert new_decks(cards, random.Random(42)) != new_decks(cards, random.Random(43))


def test_a_drawn_card_goes_to_the_bottom():
    first, second = card("collect"), card("pay")
    deck = [first, second]
    assert draw(deck) == first
    assert deck == [second, first]


def test_a_jail_free_card_is_kept_by_the_player():
    keep = card("jail_free")
    player = Player()
    table = make_table((3, 4), chance=keep)
    take_turn(player, table)
    assert player.jail_cards == [keep]
    assert keep not in table.decks["chance"]


def test_a_move_card_counts_only_where_the_piece_ends_up():
    table = make_table((3, 4), chance=card("move_to", square=24))
    assert take_turn(Player(), table) == [24]


def test_the_next_railroad_is_the_one_ahead():
    for start, railroad in ((0, 15), (15, 25), (29, 5)):   # a 7 reaches Chance
        table = make_table((3, 4), chance=card("nearest_railroad"))
        assert take_turn(Player(position=start), table) == [railroad]


def test_the_next_utility_is_the_one_ahead():
    for start, utility in ((0, 12), (15, 28), (29, 12)):
        table = make_table((3, 4), chance=card("nearest_utility"))
        assert take_turn(Player(position=start), table) == [utility]


def test_back_three_from_the_last_chance_square_draws_another_card():
    # 29 + 7 = 36 (Chance), back 3 = 33 (Community Chest), which says go to GO
    table = make_table((3, 4), chance=card("move_back", steps=3),
                       community_chest=card("move_to", "community_chest", square=0))
    assert take_turn(Player(position=29), table) == [0]


def test_a_go_to_jail_card_ends_the_turn_even_after_a_double():
    player = Player(position=5)
    table = make_table((1, 1), chance=card("go_to_jail"))
    assert take_turn(player, table) == [IN_JAIL]
    assert player.in_jail


def test_a_payer_hands_in_the_card_at_once():
    keep = card("jail_free")
    player = jailed_player()
    player.jail_cards = [keep]
    table = make_table((1, 2))
    assert take_turn(player, table, pay_at_once=True) == [13]
    assert player.jail_cards == []
    assert table.decks["chance"][-1] == keep        # back at the bottom


def test_a_waiter_saves_the_card_until_the_third_turn():
    player = jailed_player()
    player.jail_cards = [card("jail_free")]
    table = make_table((1, 2), (1, 2), (2, 2), (1, 2))
    assert take_turn(player, table) == []
    assert take_turn(player, table) == []
    assert player.jail_cards                        # still held after two misses
    assert take_turn(player, table) == [14, 17]     # free first, so a double rolls on
    assert player.jail_cards == []


def test_a_waiter_who_rolls_a_double_keeps_the_card():
    player = jailed_player()
    player.jail_cards = [card("jail_free")]
    assert take_turn(player, make_table((3, 3))) == [16]
    assert player.jail_cards
