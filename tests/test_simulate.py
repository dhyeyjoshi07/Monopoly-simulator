"""The big run: every game once, and the same totals however it is split."""

import csv
from concurrent.futures import ThreadPoolExecutor

import pytest

from monopoly import simulate as sim
from monopoly.board import load_board
from monopoly.cards import load_cards
from monopoly.game import play_game, still_in

BOARD, CARDS = load_board(), load_cards()


def landings(rows):
    """The 41 landing totals of a run."""
    return [sim.total(rows, spot) for spot in sim.SPOTS]


def test_each_run_seed_has_its_own_block_of_game_seeds():
    assert sim.game_seed(0, 42) == 42               # the demo game is game 42
    assert sim.game_seed(1, 0) == 1_000_000_000
    assert sim.game_seed(0, 999_999_999) < sim.game_seed(1, 0)


def test_batches_play_every_game_exactly_once():
    for games in (100, 199, 1234, 1_000_000):
        next_game = 0
        jobs = sim.batch_jobs(games, 0, False)
        for first, size, _, _, _ in jobs:
            assert first == next_game and size > 0
            next_game += size
        assert next_game == games and len(jobs) <= 100


def test_a_batch_row_is_the_sum_of_its_games():
    # Games 100 to 139 include bankruptcies and, under each strategy, a game
    # that ends early with a winner, so no check below compares nothing.
    for pay_at_once in (False, True):
        row = sim.play_batch((100, 40, 0, pay_at_once, True))
        games = [play_game(BOARD, CARDS, seed, pay_at_once=pay_at_once)
                 for seed in range(100, 140)]
        tables = [g.table for g in games]
        left = [len(still_in(t)) for t in tables]            # players at the end
        assert (row["games"], row["pay_at_once"]) == (40, pay_at_once)
        assert row["in_jail"] == sum(g.counts.landings[40] for g in games)
        assert row["sq24"] == sum(g.counts.landings[24] for g in games)
        assert row["jail_turns"] == sum(g.counts.jail_turns for g in games)
        assert row["turns"] == sum(g.counts.turns for g in games) > 0
        assert row["card_rail"] == sum(g.counts.card_rail for g in games) > 0
        assert row["jail"] == 1
        assert row["rounds"] == sum(g.rounds for g in games) < 40 * 60
        assert row["with_bankruptcy"] == sum(n < 4 for n in left) > 0
        assert row["won"] == sum(n == 1 for n in left) > 0
        assert row["sold"] == sum(o is not None for t in tables for o in t.bank.owners)
        assert row["cash"] == sum(p.cash for t in tables for p in t.bank.players)


def test_a_no_jail_batch_sends_nobody_to_jail():
    row = sim.play_batch((100, 40, 0, False, False))
    games = [play_game(BOARD, CARDS, seed, jail=False) for seed in range(100, 140)]
    assert (row["jail"], row["in_jail"], row["jail_turns"]) == (0, 0, 0)
    assert row["turns"] == sum(g.counts.turns for g in games) > 0
    assert row["sq30"] == sum(g.counts.landings[30] for g in games) > 0


def test_totals_do_not_depend_on_cores_or_batches(monkeypatch):
    rows = sim.simulate(200, cores=1)
    assert sim.simulate(200, cores=2) == rows       # two processes, same rows
    one_batch = sim.play_batch((0, 200, 0, False, True))  # all 200 in one go
    for column in sim.SPOTS + ["cash", "jail_turns", "won"]:
        assert sim.total(rows, column) == one_batch[column]
    asked = []                                      # Windows stops at 61
    monkeypatch.setattr(sim, "ProcessPoolExecutor", lambda max_workers:
                        asked.append(max_workers) or ThreadPoolExecutor())
    assert sim.simulate(200, cores=200) == rows and asked == [61]


def test_the_run_seed_decides_the_results():
    assert landings(sim.simulate(100, run_seed=3)) == landings(sim.simulate(100, 3))
    assert landings(sim.simulate(100, run_seed=3)) != landings(sim.simulate(100, 4))


def test_a_saved_run_loads_back_unchanged(tmp_path):
    rows = sim.simulate(100, run_seed=3)
    sim.save(rows, tmp_path / "run.csv")
    assert sim.load(tmp_path / "run.csv") == rows


def test_a_share_and_its_standard_error():
    rows = [dict.fromkeys(sim.SPOTS, 0) for _ in range(2)]
    rows[0].update(in_jail=10, sq0=90)              # 10% in one batch
    rows[1].update(in_jail=30, sq0=70)              # 30% in the other
    share, error = sim.share(rows, "in_jail")
    assert share == 20
    assert error == pytest.approx(10)


def test_main_saves_one_file_per_run(tmp_path, monkeypatch):
    monkeypatch.setattr(sim, "RESULTS", tmp_path)   # leave the real results alone
    sim.main(["--games", "150", "--seed", "2", "--cores", "1"])
    for name, (pay_at_once, jail) in sim.RUNS.items():
        path = tmp_path / f"{name}_seed2_150.csv"
        with open(path, encoding="utf-8", newline="") as file:
            saved = [{column: int(text) for column, text in row.items()}
                     for row in csv.DictReader(file)]
        assert saved == sim.simulate(150, 2, pay_at_once, jail=jail)
        # only the no-jail board has nobody in jail
        assert (sim.total(saved, "in_jail") == 0) == (name == "nojail")


def test_a_run_is_labelled_by_how_it_was_played():
    assert sim.run_label({"pay_at_once": 0, "jail": 1}) == "waiting in jail"
    assert sim.run_label({"pay_at_once": 1, "jail": 1}) == "paying at once"
    assert sim.run_label({"pay_at_once": 0, "jail": 0}) == "no jail"
    assert sim.run_label({"pay_at_once": 0}) == "waiting in jail"   # old files


def test_a_run_needs_at_least_one_game_per_batch():
    with pytest.raises(SystemExit):
        sim.main(["--games", "99"])
