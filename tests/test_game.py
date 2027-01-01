"""Whole games: a seed repeats them, and the books stay sensible."""

from monopoly.board import load_board
from monopoly.cards import load_cards
from monopoly.game import play_game, still_in

BOARD, CARDS = load_board(), load_cards()


def snapshot(result):
    """The parts of a finished game worth comparing."""
    bank = result.table.bank
    return (result.rounds, result.counts.landings, [p.cash for p in bank.players],
            [owner.name if owner else None for owner in bank.owners])


def test_the_same_seed_gives_the_same_game():
    assert snapshot(play_game(BOARD, CARDS, 7)) == snapshot(play_game(BOARD, CARDS, 7))
    assert snapshot(play_game(BOARD, CARDS, 7)) != snapshot(play_game(BOARD, CARDS, 8))


def test_the_books_stay_sensible_over_many_games():
    for seed in range(200):
        result = play_game(BOARD, CARDS, seed, pay_at_once=seed % 2 == 1)
        table = result.table
        assert 1 <= result.rounds <= 60
        assert still_in(table)
        for player in table.bank.players:
            assert player.cash >= 0
            if player.bankrupt:
                assert player.cash == 0 and player.jail_cards == []
        for owner in table.bank.owners:
            assert owner is None or not owner.bankrupt
        # the two jail-free cards are always in a deck or in someone's hand
        in_decks = sum(c.action == "jail_free" for d in table.decks.values() for c in d)
        assert in_decks + sum(len(p.jail_cards) for p in table.bank.players) == 2


def test_a_game_stops_when_one_player_is_left():
    gone = set()

    def watch(number, player, finishes, table):
        assert player.name not in gone          # a bankrupt player takes no turns
        gone.update(p.name for p in table.bank.players if p.bankrupt)

    # Starting with no money, players soon go bankrupt: seed 3 ends early.
    result = play_game(BOARD, CARDS, 3, rounds=1000, start_cash=0, watch=watch)
    assert result.rounds < 1000
    assert len(still_in(result.table)) == 1


def test_a_whole_game_on_the_no_jail_board_never_uses_jail():
    for seed in range(50):
        result = play_game(BOARD, CARDS, seed, jail=False)
        assert result.counts.landings[40] == 0 and result.counts.jail_turns == 0
        in_decks = sum(c.action == "jail_free"
                       for d in result.table.decks.values() for c in d)
        assert in_decks == 2                         # nobody ever keeps one
