import os          # lets us count CPU cores
import platform    # names your operating system and Python version
import random      # Python's random number generator
import sys         # facts about the Python that is running this file

EXPECTED = [6, 1, 1, 6, 3]  # what seed 42 produced in testing (Python 3.11 to 3.15, Linux)


def roll_five(seed):
    """Roll one six-sided die five times, starting from the given seed."""
    rng = random.Random(seed)                      # a private generator, started from the seed
    return [rng.randint(1, 6) for _ in range(5)]   # five whole numbers from 1 to 6


rolls = roll_five(42)  # run the function once and keep the result

checks = {  # each entry is: description -> True or False
    "Python is 3.12 or newer": sys.version_info >= (3, 12),
    "Running inside a virtual environment": sys.prefix != sys.base_prefix,
    "Seed 42 gives the expected rolls": rolls == EXPECTED,
}

print("System:", platform.system())            # Darwin = macOS, Windows = Windows
print("Python:", platform.python_version())    # for example 3.13.1
print("CPU cores:", os.cpu_count())            # useful later, when we speed things up
for description, passed in checks.items():     # go through the checks one by one
    print("PASS" if passed else "FAIL", "-", description)
print("Rolls for seed 42:", rolls)
print("All checks passed." if all(checks.values()) else "Fix the FAIL lines above, then run again.")
