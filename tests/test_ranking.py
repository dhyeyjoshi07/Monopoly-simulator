"""The ranked table and the two pictures."""

import pandas as pd
import pytest

from monopoly import charts, ranking
from monopoly import simulate as sim
from tests.helpers import BOARD


def batch(**landings):
    """A made-up saved row: no landings except the ones given."""
    row = {"run_seed": 0, "pay_at_once": 0, "games": 10, "jail_turns": 5}
    row.update(dict.fromkeys(sim.SPOTS, 0))
    row.update(landings)
    return row


def test_the_table_ranks_all_41_places():
    rows = [batch(in_jail=4, sq24=3, sq10=2, sq7=1) for _ in range(2)]
    table = ranking.ranked_table(rows, BOARD)
    assert len(table) == 41
    assert list(table["place"][:4]) == ["In Jail", "Illinois Avenue",
                                        "Just Visiting", "Chance (square 7)"]
    assert list(table["rank"][:4]) == [1, 2, 3, 4]
    assert list(table["share_percent"][:4]) == pytest.approx([40, 30, 20, 10])


def test_each_place_is_in_the_right_group():
    table = ranking.ranked_table([batch(in_jail=1), batch(in_jail=1)], BOARD)
    group = dict(zip(table["place"], table["group"]))
    assert group["Illinois Avenue"] == "red"
    assert group["Short Line"] == "railroad"
    assert group["In Jail"] == group["Just Visiting"] == "jail"


def test_in_jail_and_just_visiting_are_two_places_on_square_10():
    rows = [batch(in_jail=3, sq10=1) for _ in range(2)]
    table = ranking.ranked_table(rows, BOARD)
    corner = table[table["square"] == 10]
    assert list(corner["place"]) == ["In Jail", "Just Visiting"]
    assert list(corner["stuck_turns"]) == [10, 0]     # 5 in each of 2 batches
    assert table["stuck_turns"].sum() == 10           # no other place has any


def test_the_margin_is_two_standard_errors():
    rows = [batch(in_jail=10, sq0=90), batch(in_jail=30, sq0=70)]
    table = ranking.ranked_table(rows, BOARD).set_index("place")
    assert table.loc["In Jail", "share_percent"] == pytest.approx(20)
    assert table.loc["In Jail", "margin"] == pytest.approx(20)
    assert table.loc["Boardwalk", "margin"] == 0


def test_close_calls_are_neighbours_with_overlapping_ranges():
    table = pd.DataFrame({"place": ["A", "B", "C"],
                          "share_percent": [5.0, 4.88, 3.0],
                          "margin": [0.1, 0.05, 0.1]})
    assert ranking.close_calls(table) == [("A", "B")]


def test_main_saves_the_table_and_both_pictures(tmp_path, capsys):
    rows = [batch(in_jail=4, sq24=3, sq10=2, sq7=1), batch(in_jail=5, sq24=3)]
    sim.save(rows, tmp_path / "tiny.csv")
    ranking.main([str(tmp_path / "tiny.csv")])
    saved = pd.read_csv(tmp_path / "ranking_tiny.csv")
    assert len(saved) == 41 and saved["place"][0] == "In Jail"
    for name in ("bars_tiny.png", "board_tiny.png"):
        assert (tmp_path / name).read_bytes().startswith(b"\x89PNG")
    assert "20 games, waiting in jail, seed 0" in capsys.readouterr().out
    for row in rows:
        row.update(jail=0, sq30=1, in_jail=0)        # a run of the no-jail board
    assert not charts.go_to_jail_is_empty(ranking.ranked_table(rows, BOARD))
    sim.save(rows, tmp_path / "other.csv")
    ranking.main([str(tmp_path / "other.csv")])
    assert "20 games, no jail, seed 0" in capsys.readouterr().out
    with pytest.raises(SystemExit):                  # a mistyped file name
        ranking.main([str(tmp_path / "missing.csv")])
    assert "no saved run at" in capsys.readouterr().err


def test_the_full_run_passes_sanity_checks():
    rows = sim.load(ranking.FULL_RUN)
    table = ranking.ranked_table(rows, BOARD)
    assert sim.total(rows, "games") == 1_000_000
    assert rows[0]["pay_at_once"] == 0              # the main run is "waiting"
    assert table["share_percent"].sum() == pytest.approx(100)
    assert table["landings"].sum() == sum(sim.total(rows, s) for s in sim.SPOTS)
    assert table.set_index("place").loc["Go To Jail", "landings"] == 0
    assert charts.go_to_jail_is_empty(table)


def test_the_drawn_board_has_40_squares_in_order_around_the_edge():
    boxes = [charts.square_box(square) for square in range(40)]
    ring = charts.WIDTH ** 2 - (charts.WIDTH - 2 * charts.CORNER) ** 2
    assert sum(w * h for _, _, w, h in boxes) == pytest.approx(ring)
    for square, (x, y, w, h) in enumerate(boxes):
        next_x, next_y, next_w, next_h = boxes[(square + 1) % 40]
        across = min(x + w, next_x + next_w) - max(x, next_x)   # shared width
        up = min(y + h, next_y + next_h) - max(y, next_y)       # shared height
        assert min(across, up) == pytest.approx(0)      # they touch, no overlap
        assert max(across, up) > 0.9                    # along a whole side
    assert boxes[0][0] > charts.WIDTH / 2 and boxes[0][1] == 0  # GO: bottom right
    assert boxes[10][:2] == (0, 0)                              # jail: bottom left
