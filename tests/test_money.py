"""Money tests: decide who owns what, force the dice, check the cash."""

from monopoly.money import colour_groups
from monopoly.rules import RAILROAD_SQUARES
from monopoly.turns import send_to_jail, take_turn
from tests.helpers import BOARD, card, money_table


def test_colour_groups_hold_all_22_streets():
    sizes = {colour: len(squares) for colour, squares in colour_groups(BOARD).items()}
    assert sizes == {"brown": 2, "light_blue": 3, "pink": 3, "orange": 3,
                     "red": 3, "yellow": 3, "green": 3, "dark_blue": 2}


def test_an_unowned_square_is_bought_if_affordable():
    table = money_table((1, 2))                 # to Baltic Avenue, price $60
    p1 = table.bank.players[0]
    take_turn(p1, table)
    assert table.bank.owners[3] is p1
    assert p1.cash == 1440


def test_it_is_not_bought_if_too_expensive():
    table = money_table((1, 2))
    p1 = table.bank.players[0]
    p1.cash = 59
    take_turn(p1, table)
    assert table.bank.owners[3] is None
    assert p1.cash == 59


def test_rent_goes_to_the_owner_and_a_full_set_doubles_it():
    for owned, rent in (((3,), 4), ((1, 3), 8)):    # one brown street, then both
        table = money_table((1, 2))
        p1, p2 = table.bank.players[:2]
        for square in owned:
            table.bank.owners[square] = p2
        take_turn(p1, table)
        assert (p1.cash, p2.cash) == (1500 - rent, 1500 + rent)


def test_your_own_square_costs_nothing():
    table = money_table((1, 2))
    p1 = table.bank.players[0]
    table.bank.owners[3] = p1
    take_turn(p1, table)
    assert p1.cash == 1500


def test_an_owner_in_jail_still_collects():
    table = money_table((1, 2))
    p1, p2 = table.bank.players[:2]
    table.bank.owners[3] = p2
    send_to_jail(p2)
    take_turn(p1, table)
    assert p2.cash == 1504


def test_railroad_rent_grows_with_the_number_owned():
    for count, rent in enumerate((25, 50, 100, 200), start=1):
        table = money_table((2, 3))             # to Reading Railroad
        p1, p2 = table.bank.players[:2]
        for square in RAILROAD_SQUARES[:count]:
            table.bank.owners[square] = p2
        take_turn(p1, table)
        assert p1.cash == 1500 - rent


def test_utility_rent_is_4_or_10_times_the_dice():
    for owned, rent in (((12,), 28), ((12, 28), 70)):
        table = money_table((3, 4))
        p1, p2 = table.bank.players[:2]
        p1.position = 5                         # 5 + 7 = Electric Company
        for square in owned:
            table.bank.owners[square] = p2
        take_turn(p1, table)
        assert p1.cash == 1500 - rent


def test_the_next_railroad_card_doubles_the_rent():
    table = money_table((3, 4), chance=card("nearest_railroad"))
    p1, p2 = table.bank.players[:2]
    table.bank.owners[15] = p2
    take_turn(p1, table)                        # Chance on 7, then on to 15
    assert p1.cash == 1450                      # twice $25


def test_the_next_utility_card_charges_10_times_a_new_throw():
    table = money_table((3, 4), (2, 3), chance=card("nearest_utility"))
    p1, p2 = table.bank.players[:2]
    table.bank.owners[12] = p2
    take_turn(p1, table)
    assert p1.cash == 1450                      # 10 x (2 + 3)


def test_an_unowned_utility_reached_by_card_is_bought_with_no_new_throw():
    table = money_table((3, 4), chance=card("nearest_utility"))
    p1 = table.bank.players[0]
    take_turn(p1, table)                        # a second roll would raise an error
    assert table.bank.owners[12] is p1


def test_taxes_go_to_the_bank():
    for start, left in ((1, 1300), (35, 1400)):     # Income Tax, then Luxury Tax
        table = money_table((1, 2))
        p1 = table.bank.players[0]
        p1.position = start
        take_turn(p1, table)
        assert p1.cash == left


def test_passing_go_by_dice_pays_200():
    table = money_table((2, 3))
    p1 = table.bank.players[0]
    p1.position = 35                            # 35 + 5 = GO
    take_turn(p1, table)
    assert p1.cash == 1700


def test_passing_go_by_card_pays_200():
    table = money_table((3, 4), chance=card("move_to", square=11))
    p1 = table.bank.players[0]
    p1.position = 29                            # Chance on 36, then round to 11
    table.bank.owners[11] = p1                  # already theirs: only the salary moves
    take_turn(p1, table)
    assert p1.cash == 1700


def test_no_salary_for_going_back_three():
    table = money_table((3, 4), chance=card("move_back", steps=3))
    p1 = table.bank.players[0]
    p1.position = 15                            # Chance on 22, back to 19
    table.bank.owners[19] = p1
    take_turn(p1, table)
    assert p1.cash == 1500


def test_no_salary_on_the_way_to_jail():
    table = money_table((3, 4), chance=card("go_to_jail"))
    p1 = table.bank.players[0]
    p1.position = 29                            # Chance on 36, jail is "past" GO
    take_turn(p1, table)
    assert p1.cash == 1500


def test_money_cards():
    expected = {"collect": (1550, 1500), "pay": (1450, 1500),
                "collect_each": (1650, 1450), "pay_each": (1350, 1550)}
    for action, (mine, theirs) in expected.items():
        table = money_table((3, 4), chance=card(action, money=50))
        p1, p2 = table.bank.players[:2]
        take_turn(p1, table)
        assert (p1.cash, p2.cash) == (mine, theirs), action


def test_paying_to_leave_jail_costs_50():
    table = money_table((1, 2))
    p1 = table.bank.players[0]
    send_to_jail(p1)
    table.bank.owners[13] = p1
    take_turn(p1, table, pay_at_once=True)
    assert (p1.cash, p1.position) == (1450, 13)


def test_a_payer_without_50_waits_instead():
    table = money_table((1, 2))
    p1 = table.bank.players[0]
    send_to_jail(p1)
    p1.cash = 40
    assert take_turn(p1, table, pay_at_once=True) == []
    assert p1.in_jail and p1.cash == 40 and not p1.bankrupt


def test_the_third_miss_costs_50_or_means_bankruptcy():
    for cash, bankrupt, left in ((1500, False, 1450), (40, True, 0)):
        table = money_table((1, 2))
        p1 = table.bank.players[0]
        send_to_jail(p1)
        p1.failed_rolls, p1.cash = 2, cash
        table.bank.owners[13] = p1
        take_turn(p1, table)
        assert (p1.bankrupt, p1.cash) == (bankrupt, left)


def test_bankrupt_to_a_player_hands_over_everything():
    keep = card("jail_free")
    table = money_table((1, 2))                 # Baltic rent is $4
    p1, p2 = table.bank.players[:2]
    p1.cash, p1.jail_cards = 3, [keep]
    table.bank.owners[1], table.bank.owners[3] = p1, p2
    take_turn(p1, table)
    assert p1.bankrupt and p1.cash == 0 and p1.jail_cards == []
    assert p2.cash == 1503 and p2.jail_cards == [keep]
    assert table.bank.owners[1] is p2


def test_bankrupt_to_the_bank_frees_the_property():
    keep = card("jail_free")
    table = money_table((1, 3))                 # to Income Tax, $200
    p1 = table.bank.players[0]
    p1.cash, p1.jail_cards = 100, [keep]
    table.bank.owners[1] = p1
    take_turn(p1, table)
    assert p1.bankrupt
    assert table.bank.owners[1] is None
    assert table.decks["chance"][-1] == keep


def test_a_bankrupt_player_does_not_roll_again():
    table = money_table((2, 2))                 # a double onto Income Tax
    p1 = table.bank.players[0]
    p1.cash = 100
    assert take_turn(p1, table) == [4]          # a second roll would raise an error


def test_pay_each_leaves_the_rest_to_the_player_you_could_not_pay():
    table = money_table((3, 4), chance=card("pay_each", money=50))
    p1, p2, p3, p4 = table.bank.players
    p1.cash = 60
    take_turn(p1, table)
    assert p1.bankrupt
    assert (p2.cash, p3.cash, p4.cash) == (1550, 1510, 1500)
