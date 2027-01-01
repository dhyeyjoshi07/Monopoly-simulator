"""What the demo prints once the games are played: two tables and a verdict.

Nothing new is worked out here. The figures come from ranking.py, roi.py and
exact.py, which the saved results already use.
"""

from monopoly.board import load_board
from monopoly.charts import payback_headline, set_name
from monopoly.exact import compare as exact_compare
from monopoly.ranking import ranked_table
from monopoly.roi import compare, ranking
from monopoly.simulate import GAMES

TOP = 5      # how many places to list


def busiest(now, saved, board):
    """The top places in the saved run, with the same places in the new games."""
    table = ranked_table(saved, board).head(TOP)
    shares = ranked_table(now, board).set_index("place")["share_percent"]
    return table.assign(now_percent=table["place"].map(shares))


def paybacks(now, saved, board):
    """Rounds to pay back, saved and new, with jail and with it removed."""
    table = compare(saved, board)          # one line per set, best saved first
    for column, name in (("now_rounds", "wait"), ("now_nojail_rounds", "nojail")):
        rounds = ranking(now[name], board).set_index("group")["rounds_to_pay_back"]
        table[column] = table["group"].map(rounds)
    return table


def first(table, column):
    """The set with the fewest rounds in one column."""
    return set_name(table.loc[table[column].idxmin(), "group"])


def show(places, sets, exact_gap):
    """Print the two tables and what they say."""
    print("\nWhere do moves end? (share of all moves)")
    print(f"{'':27}{'now':>6}{'saved':>9}")
    for line in places.itertuples():
        print(f"  {line.rank}  {line.place:22}{line.now_percent:5.2f}%"
              f"{line.share_percent:8.2f}%")

    print("\nRounds to get your money back, 3 houses a street (fewer is better)")
    print(f"{'':14}{'with jail':^16}{'':2}{'jail removed':^16}")
    print(f"  {'set':12}{'now':>8}{'saved':>8}{'':2}{'now':>8}{'saved':>8}")
    for line in sets.itertuples():
        print(f"  {set_name(line.group):12}{line.now_rounds:8.2f}"
              f"{line.rounds_to_pay_back:8.2f}{'':2}{line.now_nojail_rounds:8.2f}"
              f"{line.nojail_rounds:8.2f}")

    top = places.iloc[0]
    print(f"\nIn the {GAMES:,} saved games:")
    print(f"  Most moves end: {top['place']} ({top['share_percent']:.2f}%).")
    print(f"  {payback_headline(sets)}.")
    new_leaders = (first(sets, "now_rounds"), first(sets, "now_nojail_rounds"))
    leaders = (first(sets, "rounds_to_pay_back"), first(sets, "nojail_rounds"))
    if new_leaders != leaders:             # only likely with very few games
        print(f"  The new games alone put {new_leaders[0]} first with jail and "
              f"{new_leaders[1]} without: too few games to be sure.")

    points = (places["now_percent"] - places["share_percent"]).abs().max()
    rounds = max((sets["now_rounds"] - sets["rounds_to_pay_back"]).abs().max(),
                 (sets["now_nojail_rounds"] - sets["nojail_rounds"]).abs().max())
    print("How far to trust it:")
    print(f"  Above, now and saved differ by at most {points:.2f} points and "
          f"{rounds:.2f} rounds.")
    print(f"  A method with no dice matches every saved share to "
          f"{exact_gap:.3f} points.")


def report(now, saved):
    """Work out the two tables from the new and saved runs, and print them."""
    board = load_board()
    exact_gap = max(exact_compare(saved["wait"])[2])   # [2]: gap at each place
    show(busiest(now["wait"], saved["wait"], board),
         paybacks(now, saved, board), exact_gap)
