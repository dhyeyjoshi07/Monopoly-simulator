"""Two ordinary six-sided dice."""


def make_dice(rng):
    """Build a roll() function that throws two dice using the generator rng."""

    def roll():
        first = int(rng.random() * 6) + 1   # random() is from 0 up to, not including, 1
        second = int(rng.random() * 6) + 1  # so each die is 1, 2, 3, 4, 5 or 6
        return first, second

    return roll  # hand back the function itself, without calling it
