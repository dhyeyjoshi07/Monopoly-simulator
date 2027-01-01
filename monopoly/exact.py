"""A second way to get the landing shares, with no dice: follow the probabilities.

It is written from the rules, not from turns.py, so two separate pieces of code
have to agree. It simplifies three things: every card is equally likely at every
draw, nobody keeps a Get Out of Jail Free card, and there is no money, so nobody
goes bankrupt.
"""

from monopoly.board import load_board
from monopoly.cards import DECK_NAMES, load_cards
from monopoly.rules import (BOARD_SIZE, CARD_SQUARES, DOUBLES_LIMIT,
                            GO_TO_JAIL_SQUARE, JAIL_SQUARE, MAX_JAIL_ROLLS,
                            RAILROAD_SQUARES, ROUNDS_PER_GAME, UTILITY_SQUARES)
from monopoly.simulate import GAMES, RESULTS, RUNS, SPOTS, load, share, total
from monopoly.turns import IN_JAIL, spot_name

# The 36 equally likely ways two dice can fall.
THROWS = [(first, second) for first in range(1, 7) for second in range(1, 7)]

# A "situation" is (kind, square, count). For a free piece, count is the doubles
# already thrown this turn. For a jailed piece, it is the tries already missed.
JAILED = ("jail", JAIL_SQUARE, 0)


def add(chances, key, chance):
    """Add to a probability in a dictionary, starting from 0 if it is new."""
    chances[key] = chances.get(key, 0) + chance


def card_target(card, square, jail=True):
    """The square this card sends you to from `square`, or None if it does not."""
    if card.action == "go_to_jail":
        return GO_TO_JAIL_SQUARE if jail else None   # square 30 means jail
    if card.action == "move_to":
        return card.square
    if card.action == "move_back":
        return (square - card.steps) % BOARD_SIZE
    if card.action in ("nearest_railroad", "nearest_utility"):
        squares = (RAILROAD_SQUARES if card.action == "nearest_railroad"
                   else UTILITY_SQUARES)
        ahead = [other for other in squares if other > square]
        return ahead[0] if ahead else squares[0]
    return None


def finish_chances(square, decks, jail=True):
    """A move has reached `square`. Where can it finish? Returns {spot: chance}."""
    if square == GO_TO_JAIL_SQUARE and jail:
        return {IN_JAIL: 1.0}
    if square not in CARD_SQUARES:
        return {square: 1.0}
    deck = decks[CARD_SQUARES[square]]
    chances = {}
    for card in deck:                           # each card: 1 chance in 16
        target = card_target(card, square, jail)
        if target is None:                      # the piece stays here
            add(chances, square, 1 / len(deck))
        else:                                   # it moves, and may draw again
            for spot, chance in finish_chances(target, decks, jail).items():
                add(chances, spot, chance / len(deck))
    return chances


def one_turn(starts, finish, pay_at_once, jail=True):
    """Carry every possible situation through one turn.

    starts is {situation: chance} at the start of the turn. Returns the same for
    the next turn, the chance of a finish on each spot, and of a stuck turn.
    """
    ended = {}                                  # where the next turn starts
    landed = [0.0] * len(SPOTS)
    stuck = 0.0
    rolling = starts                            # situations still throwing
    while rolling:
        again = {}                              # threw a double: throws again
        for (kind, square, count), chance in rolling.items():
            if kind == "jail" and pay_at_once:  # pays, then takes a normal turn
                kind, count = "free", 0
            for first, second in THROWS:
                p = chance / len(THROWS)
                double = first == second
                if kind == "jail":
                    if not double and count < MAX_JAIL_ROLLS - 1:
                        stuck += p
                        add(ended, ("jail", square, count + 1), p)
                        continue                # no move from this throw
                    may_throw_again = False     # leaving jail: one move only
                else:
                    last = count == DOUBLES_LIMIT - 1     # third throw
                    if double and last and jail:
                        landed[IN_JAIL] += p    # third double: straight to jail
                        add(ended, JAILED, p)
                        continue
                    may_throw_again = double and not last
                target = (square + first + second) % BOARD_SIZE
                for spot, part in finish[target].items():
                    landed[spot] += p * part
                    if spot == IN_JAIL:
                        add(ended, JAILED, p * part)
                    elif may_throw_again:
                        add(again, ("free", spot, count + 1), p * part)
                    else:
                        add(ended, ("free", spot, 0), p * part)
        rolling = again
    return ended, landed, stuck


def exact_totals(pay_at_once=False, turns=ROUNDS_PER_GAME, jail=True):
    """Expected finishes on each spot, and stuck turns, over one piece's first
    `turns` turns."""
    cards = load_cards()
    decks = {name: [c for c in cards if c.deck == name] for name in DECK_NAMES}
    finish = [finish_chances(square, decks, jail) for square in range(BOARD_SIZE)]
    starts = {("free", 0, 0): 1.0}              # on GO, for certain
    totals = [0.0] * len(SPOTS)
    stuck_total = 0.0
    for _ in range(turns):
        starts, landed, stuck = one_turn(starts, finish, pay_at_once, jail)
        totals = [old + new for old, new in zip(totals, landed)]
        stuck_total += stuck
    return totals, stuck_total


def exact_shares(pay_at_once=False, turns=ROUNDS_PER_GAME, jail=True):
    """Landing shares (%) and stuck turns per 100 landings, worked out exactly."""
    totals, stuck_total = exact_totals(pay_at_once, turns, jail)
    everything = sum(totals)
    shares = [100 * value / everything for value in totals]
    return shares, 100 * stuck_total / everything


def compare(rows):
    """Put the exact shares beside the shares of a saved run."""
    shares, stuck = exact_shares(rows[0]["pay_at_once"],
                                 jail=bool(rows[0].get("jail", 1)))
    simulated = [share(rows, column)[0] for column in SPOTS]
    gaps = [abs(one - other) for one, other in zip(shares, simulated)]
    landings = sum(total(rows, column) for column in SPOTS)
    simulated_stuck = 100 * total(rows, "jail_turns") / landings
    return shares, simulated, gaps, stuck, simulated_stuck


def main():
    """Print the comparison for every saved full run."""
    board = load_board()
    for name, (pay_at_once, jail) in RUNS.items():
        rows = load(RESULTS / f"{name}_seed0_{GAMES}.csv")
        shares, simulated, gaps, stuck, simulated_stuck = compare(rows)
        print(f"{'Run: ' + name:30} {'exact':>6}  simulated")
        top = sorted(range(len(SPOTS)), key=lambda spot: -shares[spot])[:5]
        for spot in top:
            print(f"  {spot_name(board, spot):28} {shares[spot]:6.3f}  {simulated[spot]:6.3f}")
        worst = gaps.index(max(gaps))
        print(f"  Largest gap over all {len(SPOTS)} places: {gaps[worst]:.3f} points "
              f"({spot_name(board, worst)}, square {worst})")
        print(f"  Stuck turns per 100 landings: {stuck:.3f} exact, "
              f"{simulated_stuck:.3f} simulated")
        moves = sum(exact_totals(pay_at_once, jail=jail)[0]) / ROUNDS_PER_GAME
        counted = sum(total(rows, column) for column in SPOTS) / total(rows, "turns")
        print(f"  Moves per turn: {moves:.4f} exact, {counted:.4f} simulated")


if __name__ == "__main__":
    main()
