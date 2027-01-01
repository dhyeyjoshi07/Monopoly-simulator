"""The live demo: what it reads, what it prints, and where the verdict comes from."""

import pandas as pd
import pytest

from monopoly import demo, demo_report
from monopoly import simulate as sim
from tests.helpers import BOARD


def run(turns=1000, **landings):
    """A made-up run of two equal batches: 10 landings a square unless given."""
    row = {"turns": turns, "card_rail": 0, "pay_at_once": 0, "jail": 1,
           "jail_turns": 0}
    row.update(dict.fromkeys(sim.SPOTS, 10))
    row.update(landings)
    return [row, row]


def percent(rows, spot):
    """A spot's share of all landings, worked out here rather than by the code."""
    return 100 * rows[0][spot] / sum(rows[0][name] for name in sim.SPOTS)


def test_places_keep_the_saved_order_and_take_new_shares_by_name():
    saved = run(sq24=100, sq16=50)             # Illinois first, then St. James
    now = run(sq16=200)                        # the new games disagree
    table = demo_report.busiest(now, saved, BOARD)
    assert len(table) == 5
    assert list(table["place"])[:2] == ["Illinois Avenue", "St. James Place"]
    assert table["share_percent"].iloc[0] == pytest.approx(percent(saved, "sq24"))
    assert table["now_percent"].iloc[0] == pytest.approx(percent(now, "sq24"))
    assert table["now_percent"].iloc[1] == pytest.approx(percent(now, "sq16"))


def test_each_payback_column_comes_from_its_own_run():
    saved = {"wait": run(sq16=100), "pay": run(sq16=200), "nojail": run(sq16=300)}
    now = {"wait": run(sq16=400), "nojail": run(sq16=500)}
    table = demo_report.paybacks(now, saved, BOARD)
    assert list(table["rank"]) == list(range(1, 11))        # the saved order
    orange = table.set_index("group").loc["orange"]

    def rounds(visits):    # $1,460 over 3 opponents x rent from 1,000 turns
        return 1460 / (3 * (visits * 550 + 10 * 550 + 10 * 600) / 1000)

    assert orange["rounds_to_pay_back"] == pytest.approx(rounds(100))
    assert orange["nojail_rounds"] == pytest.approx(rounds(300))
    assert orange["now_rounds"] == pytest.approx(rounds(400))
    assert orange["now_nojail_rounds"] == pytest.approx(rounds(500))


def screen(capsys, now=(5.1, 9.0), now_nojail=(9.2, 4.0)):
    """Print made-up tables in which brown is best with jail, utilities without."""
    places = pd.DataFrame({"rank": [1, 2], "place": ["Boardwalk", "GO"],
                           "now_percent": [7.5, 3.0], "share_percent": [7.0, 2.9]})
    sets = pd.DataFrame({"group": ["brown", "utility"], "rank": [1, 2],
                         "rounds_to_pay_back": [5.0, 9.0],
                         "nojail_rounds": [9.0, 3.0], "nojail_rank": [2, 1],
                         "now_rounds": list(now),
                         "now_nojail_rounds": list(now_nojail)})
    demo_report.show(places, sets, exact_gap=0.123)
    return capsys.readouterr().out


def test_the_verdict_comes_from_the_figures(capsys):
    out = screen(capsys)
    assert "Most moves end: Boardwalk (7.00%)." in out
    assert "Best with jail: brown. Best without: utilities." in out
    # the largest gap is in the no-jail column: 4.0 new against 3.0 saved
    assert "at most 0.50 points and 1.00 rounds" in out
    assert "to 0.123 points" in out
    assert "too few games" not in out


def test_each_figure_is_printed_under_its_own_heading(capsys):
    lines = screen(capsys).splitlines()
    place = next(line for line in lines if line.startswith("  1  Boardwalk"))
    assert place.split()[-2:] == ["7.50%", "7.00%"]               # now, saved
    brown = next(line for line in lines if line.startswith("  brown"))
    assert brown.split()[-4:] == ["5.10", "5.00", "9.20", "9.00"]  # with, without


@pytest.mark.parametrize("now, now_nojail, leaders", [
    ((9.0, 5.0), (9.2, 4.0), "utilities first with jail and utilities without"),
    ((5.1, 9.0), (4.0, 9.0), "brown first with jail and brown without")])
def test_new_games_that_disagree_are_pointed_out(capsys, now, now_nojail, leaders):
    out = screen(capsys, now, now_nojail)
    assert f"The new games alone put {leaders}: too few games" in out


def test_only_the_second_live_run_has_jail_removed():
    runs = demo.live_runs(100, seed=1, cores=1)
    assert list(runs) == ["wait", "nojail"]
    assert sim.total(runs["wait"], "in_jail") > 0
    assert sim.total(runs["nojail"], "in_jail") == 0
    assert sim.total(runs["nojail"], "jail_turns") == 0


def test_missing_saved_runs_are_reported_before_anything_is_played(
        tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(demo, "RESULTS", tmp_path)
    with pytest.raises(SystemExit):
        demo.main([])
    printed = capsys.readouterr()
    assert "python -m monopoly.simulate" in printed.err
    assert "Playing" not in printed.out


def test_runs_saved_by_an_older_version_are_refused(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(demo, "RESULTS", tmp_path)
    old = run()[0]
    del old["turns"]
    for name in sim.RUNS:
        sim.save([old], tmp_path / f"{name}_seed0_{sim.GAMES}.csv")
    with pytest.raises(SystemExit):
        demo.main([])
    assert "older version" in capsys.readouterr().err


@pytest.mark.parametrize("options", [["--games", "99"], ["--seed", "-1"],
                                     ["--cores", "0"]])
def test_impossible_options_are_refused(options, capsys):
    with pytest.raises(SystemExit):
        demo.main(options)
    assert "need --games 100 or more" in capsys.readouterr().err


def test_the_whole_demo_prints_plain_text(capsys):
    demo.main(["--games", "100", "--cores", "1"])
    out = capsys.readouterr().out
    assert out.isascii()                  # safe in any Windows console
    for words in ("100 games played now (seed 1)", "normal rules", "jail removed",
                  "Most moves end: In Jail", "Best with jail: orange",
                  "matches every saved share to 0.019 points"):
        assert words in out
    # the new-games column is from the run with normal rules, not the no-jail one
    jail = next(line for line in out.splitlines() if line.startswith("  1  In Jail"))
    assert all(3 < float(value.rstrip("%")) < 5 for value in jail.split()[-2:])
