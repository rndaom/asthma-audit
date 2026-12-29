"""Test the printed quintile order in Tables 1, 2 and S5 of Cheng and Zhang."""
from hashlib import sha256
from itertools import permutations
from math import erfc, exp, sqrt
from pathlib import Path
import sys

# Each column follows the displayed order Q1 to Q5.
header = (324, 317, 333, 329, 326)
sex = [(157, 160), (170, 163), (177, 147), (176, 153), (198, 128)]
asthma = [(32, 285), (33, 300), (36, 288), (41, 288), (47, 279)]
treatment = [(28, 289), (23, 310), (21, 303), (30, 299), (26, 300)]
table2 = (36, 32, 33, 41, 47)
s5_total = (33, 32, 36, 41, 47)
s5_events = (10, 6, 15, 13, 21)


def verify(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != "6a440865d22c4c9d0074a107cef4b8fa51d799a62fc1e4780c2788dc5c2c459f":
        raise ValueError("Expected the checked version of S5")
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "supplements/content"))
    from static_cells import legacy
    cells = legacy(raw)[1]
    for i, row in enumerate((5, 4, 6, 7, 8)):
        assert cells[row, 1].startswith(f"Q{i+1}")
        assert cells[row, 2] == s5_total[i] and int(cells[row, 3].split()[0]) == s5_events[i]
    assert float(cells[9, 5]) == .381


def trend(totals, cases, scores):
    # Grouped binomial logistic regression with intercept and linear score.
    a = b = 0.
    for _ in range(30):
        p = [1/(1+exp(-a-b*x)) for x in scores]
        residual = [y-n*q for y, n, q in zip(cases, totals, p)]
        weights = [n*q*(1-q) for n, q in zip(totals, p)]
        u = sum(residual)
        v = sum(x*r for x, r in zip(scores, residual))
        aa = sum(weights)
        ab = sum(x*w for x, w in zip(scores, weights))
        bb = sum(x*x*w for x, w in zip(scores, weights))
        det = aa*bb - ab*ab
        if max(abs(u), abs(v)) < 1e-9:
            return erfc(abs(b)/sqrt(2*aa/det))
        a += (u*bb - v*ab)/det
        b += (v*aa - u*ab)/det
    raise ValueError("Trend fit did not converge")


def main():
    if len(sys.argv) == 2:
        verify(sys.argv[1])
    for block in (sex, asthma, treatment):
        print("Table 1 counts", [sum(col) for col in block])
    order, = [s for s in permutations(range(5)) if tuple(sum(asthma[i]) for i in s) == header]
    assert tuple(asthma[i][0] for i in order) == table2
    print("Table 1 positions in Table 2 order", [i+1 for i in order])
    print("Table 1 treated", sum(pair[0] for pair in treatment), "S5 complement", sum(s5_total)-sum(s5_events))
    matched = [s5_total.index(n) for n in table2]
    print("S5 positions in Table 2 order", [i+1 for i in matched])
    print("Treated difference if S5 events are untreated",
          [treatment[i][0] - (s5_total[j] - s5_events[j]) for i, j in zip(order, matched)])
    for label, totals, cases in (("Table 2", header, table2), ("S5", s5_total, s5_events)):
        odds = [y/(n-y) for y, n in zip(cases, totals)]
        print(label, "crude ORs", [round(x/odds[1], 4) for x in odds])
        print(label, "ordinal Wald P", trend(totals, cases, (1, 2, 3, 4, 5)))
    for scores in permutations(range(1, 6)):
        p = trend(s5_total, s5_events, scores)
        if abs(p-.381) <= .0005:
            print("S5 trend match", scores, p)


if __name__ == "__main__":
    main()
