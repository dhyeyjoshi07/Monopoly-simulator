"""The dice-free calculation, checked by hand, against our runs and a source."""

import pytest

from monopoly import exact
from monopoly import simulate as sim
from monopoly.cards import DECK_NAMES, load_cards
from monopoly.rules import BOARD_SIZE
from monopoly.turns import IN_JAIL
from tests.helpers import card

CARDS = load_cards()
DECKS = {name: [c for c in CARDS if c.deck == name] for name in DECK_NAMES}


def test_a_plain_square_and_go_to_jail():
    assert exact.finish_chances(24, DECKS) == {24: 1.0}
    assert exact.finish_chances(30, DECKS) == {IN_JAIL: 1.0}


def test_where_a_move_to_chance_square_7_can_finish():
    chances = exact.finish_chances(7, DECKS)
    sixteenths = {spot: 16 * chance for spot, chance in chances.items()}
    assert sixteenths == pytest.approx(
        {0: 1, 24: 1, 11: 1, 39: 1, 5: 1, 15: 2, 12: 1, 4: 1, IN_JAIL: 1, 7: 6})


def test_moving_back_from_square_36_draws_a_second_card():
    chances = exact.finish_chances(36, DECKS)
    assert chances[33] == pytest.approx(14 / 256)        # back 3, then stay
    assert chances[IN_JAIL] == pytest.approx(17 / 256)   # 16/256 plus 1/256


def test_one_turn_from_go_matches_a_sum_done_by_hand():
    # If no card moves anyone, a turn ends in jail after three doubles (1/216)
    # or after two doubles and a throw onto Go To Jail (1/2592).
    still = {name: [card("collect", name)] for name in DECK_NAMES}
    finish = [exact.finish_chances(s, still) for s in range(BOARD_SIZE)]
    ended, _, _ = exact.one_turn({("free", 0, 0): 1.0}, finish, False)
    assert ended[exact.JAILED] == pytest.approx(13 / 2592)
    assert sum(ended.values()) == pytest.approx(1)       # nothing gets lost


def test_agrees_with_the_saved_million_games():
    for name, (pay_at_once, jail) in sim.RUNS.items():
        rows = sim.load(sim.RESULTS / f"{name}_seed0_1000000.csv")
        _, _, gaps, stuck, simulated_stuck = exact.compare(rows)
        assert max(gaps) < 0.03                          # percentage points
        assert abs(stuck - simulated_stuck) < 0.03
        moves = sum(exact.exact_totals(pay_at_once, jail=jail)[0]) / 60
        counted = sum(sim.total(rows, s) for s in sim.SPOTS) / sim.total(rows, "turns")
        assert counted == pytest.approx(moves, abs=0.002)    # moves per turn


def test_with_no_jail_nothing_leads_there():
    assert exact.finish_chances(30, DECKS, jail=False) == {30: 1.0}
    chances = exact.finish_chances(7, DECKS, jail=False)
    assert exact.IN_JAIL not in chances
    assert 16 * chances[7] == pytest.approx(7)          # the jail card stays too
    totals, stuck = exact.exact_totals(jail=False)
    assert totals[IN_JAIL] == 0 and stuck == 0
    assert sum(exact.exact_totals(jail=False, turns=1)[0]) == pytest.approx(
        1 + 1 / 6 + 1 / 36)      # one move, plus one more after each double


def test_the_long_run_matches_a_published_result():
    # Project Euler problem 84: Jail 6.24%, Illinois Avenue 3.18%, GO 3.09%.
    shares, _ = exact.exact_shares(pay_at_once=True, turns=400)
    assert shares[IN_JAIL] + shares[10] == pytest.approx(6.24, abs=0.03)
    assert shares[24] == pytest.approx(3.18, abs=0.03)
    assert shares[0] == pytest.approx(3.09, abs=0.03)
