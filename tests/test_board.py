"""Checks that data/board.csv is complete and sensible."""
from monopoly.board import count_types, load_board

BOARD = load_board()
RENT_COLUMNS = ["rent", "rent_1", "rent_2", "rent_3", "rent_4", "rent_hotel"]

# Read from the board drawing on page 2 of the rulebook (position: price).
# It shows the London board, which uses the same positions.
RULEBOOK_PRICES = {
    1: 60, 3: 60, 5: 200, 6: 100, 8: 100, 9: 120,
    11: 140, 12: 150, 13: 140, 14: 160, 15: 200, 16: 180, 18: 180, 19: 200,
    21: 220, 23: 220, 24: 240, 25: 200, 26: 260, 27: 260, 28: 150, 29: 280,
    31: 300, 32: 300, 34: 320, 35: 200, 37: 350, 39: 400,
}


def rents(index):
    """The six rents of the street at this position."""
    return [BOARD[index][column] for column in RENT_COLUMNS]


def test_forty_squares_in_order():
    assert [square["index"] for square in BOARD] == list(range(40))


def test_special_squares_are_in_the_right_places():
    places = {}
    for square in BOARD:
        if square["type"] != "street":
            places.setdefault(square["type"], []).append(square["index"])
    assert places == {
        "go": [0], "community_chest": [2, 17, 33], "tax": [4, 38],
        "railroad": [5, 15, 25, 35], "chance": [7, 22, 36], "jail": [10],
        "utility": [12, 28], "free_parking": [20], "go_to_jail": [30],
    }
    assert count_types(BOARD)["street"] == 22


def test_prices_match_the_rulebook():
    prices = {}
    for square in BOARD:
        if square["price"]:
            prices[square["index"]] = square["price"]
    assert prices == RULEBOOK_PRICES


def test_rent_rises_with_every_house():
    for square in BOARD:
        if square["type"] == "street":
            values = rents(square["index"])
            assert values == sorted(set(values)), square["name"]


def test_colour_groups():
    groups = {}
    for square in BOARD:
        if square["type"] == "street":
            groups.setdefault(square["group"], []).append(square["house_cost"])
    assert len(groups) == 8
    for name, costs in groups.items():
        assert len(costs) in (2, 3) and len(set(costs)) == 1, name


def test_rents_and_taxes_printed_in_the_rulebook():
    assert rents(6) == [6, 30, 90, 270, 400, 550]
    assert rents(8) == [6, 30, 90, 270, 400, 550]
    assert rents(9) == [8, 40, 100, 300, 450, 600]
    assert [BOARD[i]["tax"] for i in (4, 38)] == [200, 100]
