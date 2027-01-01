"""The Chance and Community Chest decks (values: see data/SOURCES.md)."""

import csv
from dataclasses import dataclass
from pathlib import Path

CARDS_FILE = Path(__file__).resolve().parent.parent / "data" / "cards.csv"
DECK_NAMES = ("chance", "community_chest")
NUMBER_COLUMNS = ("square", "steps", "money", "hotel_money")


@dataclass(frozen=True, slots=True)   # frozen=True: a printed card never changes
class Card:
    deck: str                 # "chance" or "community_chest"
    action: str               # what it does, for example "move_to"
    square: int | None        # where "move_to" sends you
    steps: int | None         # how far "move_back" goes
    money: int | None         # used by the money rules
    hotel_money: int | None   # repairs: cost per hotel (money is per house)
    summary: str              # our own short description


def load_cards(path=CARDS_FILE):
    """Read the 32 cards from the CSV file."""
    cards = []
    with open(path, encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):                  # one dictionary per line
            for column in NUMBER_COLUMNS:                 # text -> number or None
                row[column] = int(row[column]) if row[column] else None
            cards.append(Card(**row))                     # ** fills fields by name
    return cards


def new_decks(cards, rng):
    """Split the cards into the two decks and shuffle each one."""
    decks = {}
    for name in DECK_NAMES:
        deck = [card for card in cards if card.deck == name]
        deck.sort(key=lambda card: rng.random())   # give each card a random number
        decks[name] = deck                         # the first item is the top card
    return decks


def draw(deck):
    """Take the top card. All except Get Out of Jail Free go to the bottom."""
    card = deck.pop(0)
    if card.action != "jail_free":   # a player keeps that one until it is used
        deck.append(card)
    return card
