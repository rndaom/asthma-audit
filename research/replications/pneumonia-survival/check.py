"""Compare Table 5 ratios with possible aggregate tables under fixed margins."""

import csv
from decimal import Decimal, ROUND_DOWN
from math import erfc, exp, sqrt
from pathlib import Path
from statistics import NormalDist

N, DEATHS = 97, 11
Z = NormalDist().inv_cdf(0.975)
# Table 5 XML row -> (Table 1 XML row, number with factor).
MARGINS = {
    14: (9, 9), 17: (12, 5), 18: (13, 2), 19: (14, 13), 27: (22, 1),
    35: (30, 5), 36: (31, 4), 37: (32, 3), 38: (33, 2), 39: (34, 6),
}


def display(numbers, row):
    def show(x, places):
        return Decimal(f"{x:.3f}").quantize(Decimal(places), rounding=ROUND_DOWN)

    return tuple(show(x, "0.001" if row == 27 and i == 2 else "0.01")
                 for i, x in enumerate(numbers))


def matches(row, m, printed):
    n = N - m
    risk, odds = [], []
    for x in range(max(0, DEATHS - n), min(DEATHS, m) + 1):
        y = DEATHS - x
        a, b = m - x, n - y
        chi2 = N * (N * x - m * DEATHS) ** 2 / (m * n * DEATHS * (N - DEATHS))
        p = erfc(sqrt(chi2 / 2))
        if min(a, b) > 0:
            rr = (b / n) / (a / m)
            half = Z * sqrt(1 / a - 1 / m + 1 / b - 1 / n)
            if display((rr, rr * exp(-half), rr * exp(half), p), row) == printed:
                risk.append(x)
        if min(a, b, x, y) > 0:
            ratio = x * b / (a * y)
            if printed[0] in (display([ratio], row)[0], display([1 / ratio], row)[0]):
                odds.append(x)
    return risk, odds


def main():
    path = Path(__file__).resolve().parents[2] / "fulltext/broad/candidates.csv"
    with path.open(encoding="utf-8") as source:
        flags = {int(r["row"]): tuple(map(Decimal, r["numbers"].split("|")))
                 for r in csv.DictReader(source)
                 if r["pmcid"] == "PMC7406928" and r["version"] == "1"
                 and r["table"] == "5" and r["rule"] == "ci_excludes_null"}
    assert set(flags) == set(MARGINS) | {8}
    print("Table 5 row | Table 1 row | m | ratio, lower, upper, P | survival matches | OR matches")
    for row, (source_row, m) in MARGINS.items():
        rr, odds = matches(row, m, flags[row])
        print(row, source_row, m, " ".join(map(str, flags[row])), rr, odds, sep=" | ")
        assert rr == [0] and not odds
    # Unflagged HMG-CoA reductase inhibitors, Table 1 row 23 and Table 5 row 28.
    hmg = tuple(map(Decimal, ("0.84", "0.76", "0.93", "0.03")))
    assert matches(28, 26, hmg) == ([0], [])
    print("Unflagged row 28 | Table 1 row 23 | m = 26 | match at zero deaths")
    print("Row 8, exploratory only. Candidate margins and death counts")
    possible = [(m, x) for m in range(1, N) for x in matches(8, m, flags[8])[0]]
    print(possible)
    assert possible == [(4, 0)]


if __name__ == "__main__":
    main()
