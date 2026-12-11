"""Check a sharp probability interval without a numerical solver."""
import csv
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GATES = "ABCDEFGH"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def observations():
    with (HERE / "pairs.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = set(GATES) | {"".join(pair) for pair in combinations(GATES, 2)}
    data = {r["gates"]: Fraction(int(r["numerator"]), int(r["denominator"])) for r in rows}
    require(len(rows) == len(expected) and set(data) == expected, "Incorrect measurement rows")
    # XY + XZ - YZ <= X pointwise. Each violation needs a bad pair.
    require(data["AF"] + data["BF"] - data["AB"] > data["F"], "First conflict missing")
    require(data["BE"] + data["BF"] - data["EF"] > data["B"], "Second conflict missing")
    del data["BF"]  # Only this pair occurs in both conflicts.
    return data


def trigger(bits):
    return int(bits[:5].count("1") >= 3 and "1" in bits[5:])


def bounds(bits):
    # Both polynomials have degree at most two and contain no BF term.
    # Their means therefore depend only on reliable observations.
    a, b, c, d, e, _, g, h = map(int, bits)
    x, y, z = a + e, b + c, g + h
    k = a + b + c + d
    lower = (-3*a*e - b*c - x*y - 4*y - 8*d + d*(5*x + 7*y)
             + z*(3*x + 5*y + 3*d - 3) - 5*g*h)
    upper = k*(k - 1)//2 + e*(6 - 2*k)
    return Fraction(lower, 27), Fraction(upper, 3)


def verify(certificate):
    data = observations()
    states = {"".join(x) for x in product("01", repeat=len(GATES))}
    for state in states:
        low, high = bounds(state)
        require(low <= trigger(state) <= high, f"Invalid pointwise bound at {state}")
    for index, (key, endpoint) in enumerate((("low_model", "lower"), ("high_model", "upper"))):
        weights = {s: Fraction(p) for s, p in certificate[key].items()}
        require(weights.keys() <= states, "Unknown state")
        require(sum(weights.values()) == 1 and min(weights.values()) >= 0, "Invalid probabilities")
        for gates, expected in data.items():
            observed = sum(p for s, p in weights.items() if all(s[GATES.index(g)] == "1" for g in gates))
            require(observed == expected, f"{key} disagrees with {gates}")
        value = sum(p * trigger(s) for s, p in weights.items())
        limit = sum(p * bounds(s)[index] for s, p in weights.items())
        require(value == limit == Fraction(certificate[endpoint]), f"Unproved {endpoint}")
    guaranteed = Fraction(certificate["lower"]) >= Fraction(45, 100)
    require(certificate["guaranteed"] is guaranteed, "Incorrect guarantee")


if __name__ == "__main__":
    answer = json.loads((HERE / "certificate.json").read_text())
    verify(answer)
    print(f"Faulty pair BF | sharp interval [{answer['lower']}, {answer['upper']}]"
          f" | 45% guaranteed? {answer['guaranteed']}")
