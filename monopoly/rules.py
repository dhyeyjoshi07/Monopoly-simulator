"""Fixed amounts from the rulebook, the cards and our choices (see data/SOURCES.md)."""

START_CASH = 1500   # money each player starts with
GO_SALARY = 200     # collected for passing or landing on GO
JAIL_FINE = 50      # cost of leaving jail without rolling a double

# Rent on a railroad, by how many railroads its owner has.
RAILROAD_RENT = {1: 25, 2: 50, 3: 100, 4: 200}

# Utility rent is the dice total times this, by how many utilities the owner has.
UTILITY_MULTIPLIER = {1: 4, 2: 10}

# Owning a full colour set multiplies the rent of its streets without houses.
COLOUR_SET_FACTOR = 2

# Movement and jail.
BOARD_SIZE = 40         # squares on the board
JAIL_SQUARE = 10        # the corner with "In Jail" and "Just Visiting"
GO_TO_JAIL_SQUARE = 30
DOUBLES_LIMIT = 3       # this many doubles in a row sends you to jail
MAX_JAIL_ROLLS = 3      # tries at a double before you must pay and leave

# Squares the cards care about (a test checks them against data/board.csv).
CARD_SQUARES = {2: "community_chest", 7: "chance", 17: "community_chest",
                22: "chance", 33: "community_chest", 36: "chance"}
RAILROAD_SQUARES = (5, 15, 25, 35)   # in board order
UTILITY_SQUARES = (12, 28)           # in board order

# Money in a game.
ROUNDS_PER_GAME = 60              # our choice: a round is one turn for each piece
NEAREST_RAILROAD_FACTOR = 2       # "next railroad" cards double the rent
NEAREST_UTILITY_MULTIPLIER = 10   # "next utility" card: 10 times a new throw
