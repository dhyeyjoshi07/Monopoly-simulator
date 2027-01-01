"""Read the 40 board squares from data/board.csv."""
import csv
from pathlib import Path

# The project folder is one level above the folder that holds this file.
BOARD_FILE = Path(__file__).resolve().parent.parent / "data" / "board.csv"

# Columns that hold numbers. Everything else stays as text.
NUMBER_COLUMNS = ["index", "price", "rent", "rent_1", "rent_2", "rent_3",
                  "rent_4", "rent_hotel", "house_cost", "tax"]


def load_board(path=BOARD_FILE):
    """Return the squares in board order. Each square is a dictionary."""
    board = []
    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            for column in NUMBER_COLUMNS:
                row[column] = int(row[column]) if row[column] else None
            board.append(row)
    return board


def count_types(board):
    """Count the squares of each type."""
    counts = {}
    for square in board:
        counts[square["type"]] = counts.get(square["type"], 0) + 1
    return counts


def main():
    board = load_board()
    print("Squares:", len(board))
    for square_type, count in count_types(board).items():
        print(f"  {square_type}: {count}")
    print("First:", board[0]["name"])
    print("Last:", board[-1]["name"], "costs", board[-1]["price"])


if __name__ == "__main__":  # true only when this file is run, not when imported
    main()
