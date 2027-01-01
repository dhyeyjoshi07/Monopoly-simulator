"""Return on investment, checked against sums worked by hand."""

import pandas as pd
import pytest

from monopoly import charts, roi
from monopoly import simulate as sim
from tests.helpers import BOARD


def batch(turns=1000, card_rail=0, **landings):
    """A made-up saved row: no landings except the ones given."""
    row = {"turns": turns, "card_rail": card_rail, "pay_at_once": 0, "jail": 1}
    row.update(dict.fromkeys(sim.SPOTS, 0))
    row.update(landings)
    return row


def even(landings=10, **changes):
    """A made-up row where every square gets the same number of landings."""
    row = batch(**{f"sq{n}": landings for n in range(40)})
    row.update(changes)
    return row


def test_cost_is_the_printed_prices_plus_houses():
    sets = roi.property_sets(BOARD)
    assert len(sets) == 10 and sets["orange"] == [16, 18, 19]
    assert roi.investment(BOARD, sets["orange"], 0) == 180 + 180 + 200
    assert roi.investment(BOARD, sets["orange"], 3) == 560 + 9 * 100
    assert roi.investment(BOARD, sets["orange"], 5) == 560 + 15 * 100   # hotels
    assert roi.investment(BOARD, sets["railroad"], 0) == 800
    assert roi.investment(BOARD, sets["utility"], 0) == 300


def test_rent_when_the_whole_set_is_yours():
    assert roi.rent(BOARD, 16, 0) == 28        # a full set doubles the $14
    assert roi.rent(BOARD, 16, 3) == 550
    assert roi.rent(BOARD, 16, 5) == 950
    assert roi.rent(BOARD, 5, 0) == 200        # all four railroads
    assert roi.rent(BOARD, 12, 0) == 70        # both utilities: 10 x 7


def test_orange_with_three_houses_by_hand():
    rows = [batch(sq16=10, sq18=10, sq19=20)]
    line = roi.payback(rows, BOARD, "orange", 3)
    # 1,000 turns bring 10 x $550 + 10 x $550 + 20 x $600 = $23,000
    assert line["cost"] == 1460
    assert line["rent_per_round"] == pytest.approx(3 * 23)      # 3 opponents
    assert line["rounds_to_pay_back"] == pytest.approx(1460 / 69)
    assert line["return_per_round_percent"] == pytest.approx(100 * 69 / 1460)


def test_a_next_railroad_card_pays_double():
    rows = [batch(sq5=30, card_rail=10)]       # 10 of the 30 came by card
    # 30 visits x $200, and $200 once more for each of the 10
    assert roi.rent_per_turn(rows, BOARD, "railroad", 0) == pytest.approx(8.0)
    assert roi.rent_per_turn(rows, BOARD, "orange", 0) == 0    # not for streets


def test_the_margin_is_two_standard_errors_over_batches():
    rows = [batch(sq5=100), batch(sq5=50)]     # 800/60 and 800/30 rounds
    assert roi.margin(rows, BOARD, "railroad", 0) == pytest.approx(800 / 60)
    assert roi.margin([rows[0], rows[0]], BOARD, "railroad", 0) == 0


def test_the_ranking_is_fastest_first_and_streets_alone_get_houses():
    table = roi.ranking([even(), even()], BOARD, level=3)
    assert list(table["rank"]) == list(range(1, 11))
    assert table["rounds_to_pay_back"].is_monotonic_increasing
    built = dict(zip(table["group"], table["level"]))
    assert built["orange"] == 3 and built["railroad"] == built["utility"] == 0


def test_every_level_of_every_set_is_listed():
    table = roi.all_levels([even()], BOARD)
    assert len(table) == 8 * 6 + 2            # 8 colours x 6 levels, plus two
    assert list(table[table["group"] == "railroad"]["level"]) == [0]


def test_a_building_step_is_extra_cost_over_extra_rent():
    levels = roi.all_levels([even(sq16=10, sq18=10, sq19=20)], BOARD)
    orange = levels[levels["group"] == "orange"].set_index("level")
    # Third house: $300 more, and rent per round goes from $25.20 to $69
    assert orange.loc[3, "step_rounds"] == pytest.approx(300 / (69 - 25.2))
    assert pd.isna(orange.loc[0, "step_rounds"])          # not a step
    assert roi.best_steps(levels)["orange"] == 3


def test_the_other_runs_are_put_beside_the_main_one():
    busy = [even(sq1=1000, sq3=1000)] * 2     # no jail: brown gets busy
    runs = {"wait": [even()] * 2, "pay": [even(turns=500)] * 2, "nojail": busy}
    table = roi.compare(runs, BOARD).set_index("group")
    assert table.loc["brown", "nojail_rank"] == 1
    assert table.loc["brown", "rank"] != 1
    assert table.loc["red", "pay_rounds"] == pytest.approx(        # half the turns,
        table.loc["red", "rounds_to_pay_back"] / 2)                # twice the pace
    assert list(table["pay_rank"]) == list(table["rank"])          # same order


def test_close_calls_are_neighbours_with_overlapping_ranges():
    table = pd.DataFrame({"group": ["a", "b", "c", "d"],
                          "rounds_to_pay_back": [8.0, 8.1, 9.0, 9.1],
                          "margin": [0.0, 0.2, 0.2, 0.0]})
    assert roi.close_calls(table) == [("a", "b"), ("c", "d")]


def test_the_chart_headline_follows_the_data():
    table = pd.DataFrame({"group": ["orange", "railroad"], "rank": [1, 2],
                          "nojail_rank": [1, 2]})
    assert charts.payback_headline(table) == "Jail does not change the order"
    third = pd.DataFrame({"group": ["orange", "red", "pink"], "rank": [1, 2, 3],
                          "nojail_rank": [1, 3, 2]})
    assert charts.payback_headline(third) == (
        "Best with or without jail: orange. Others change places")
    table["nojail_rank"] = [2, 1]
    assert charts.payback_headline(table) == ("Best with jail: orange. "
                                              "Best without: railroads")


def test_main_reads_the_three_runs_and_saves_the_tables(tmp_path, monkeypatch,
                                                        capsys):
    monkeypatch.setattr(roi, "RESULTS", tmp_path)
    for name, (pay_at_once, jail) in sim.RUNS.items():
        sim.save(sim.simulate(100, 0, pay_at_once, jail=jail),
                 tmp_path / f"{name}_seed0_100.csv")
    roi.main(["--games", "100"])
    ranked = pd.read_csv(tmp_path / "roi_ranking_level3_seed0_100.csv")
    assert len(ranked) == 10 and "nojail_rounds" in ranked.columns
    assert len(pd.read_csv(tmp_path / "roi_all_levels_seed0_100.csv")) == 50
    chart = tmp_path / "roi_chart_level3_seed0_100.png"
    assert chart.read_bytes().startswith(b"\x89PNG")
    assert "3 houses a street" in capsys.readouterr().out

    roi.main(["--games", "100", "--level", "5"])
    assert "a hotel a street" in capsys.readouterr().out
    assert (tmp_path / "roi_ranking_level5_seed0_100.csv").exists()

    roi.main(["--games", "100", "--level", "1"])
    assert "1 house a street" in capsys.readouterr().out


def test_main_says_what_to_run_when_a_run_is_missing(tmp_path, monkeypatch,
                                                     capsys):
    monkeypatch.setattr(roi, "RESULTS", tmp_path)
    with pytest.raises(SystemExit):
        roi.main(["--games", "100"])
    assert "monopoly.simulate --games 100" in capsys.readouterr().err


def test_main_refuses_runs_saved_before_turns_were_counted(tmp_path, monkeypatch,
                                                          capsys):
    monkeypatch.setattr(roi, "RESULTS", tmp_path)
    old = even()
    del old["turns"]
    for name in sim.RUNS:
        sim.save([old], tmp_path / f"{name}_seed0_100.csv")
    with pytest.raises(SystemExit):
        roi.main(["--games", "100"])
    assert "older version" in capsys.readouterr().err


def test_the_full_runs_pass_sanity_checks():
    runs = {name: sim.load(sim.RESULTS / f"{name}_seed0_1000000.csv")
            for name in sim.RUNS}
    assert all(sim.total(rows, "games") == 1_000_000 for rows in runs.values())
    assert sim.total(runs["nojail"], "in_jail") == 0
    table = roi.compare(runs, BOARD)
    assert sorted(table["nojail_rank"]) == list(range(1, 11))
    # Trips by card can be worked out roughly from the Chance landings: 2 of the
    # 16 cards are "next railroad", and 7 leave the piece there with no jail (6
    # with jail, or 5 while somebody holds the Get Out of Jail Free card).
    for name, low, high in (("wait", 2 / 6, 2 / 5), ("pay", 2 / 6, 2 / 5),
                            ("nojail", 2 / 7 * 0.99, 2 / 7 * 1.01)):
        chance = sum(sim.total(runs[name], f"sq{n}") for n in (7, 22, 36))
        assert low < sim.total(runs[name], "card_rail") / chance < high
