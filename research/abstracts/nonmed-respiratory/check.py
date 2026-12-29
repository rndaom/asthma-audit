"""Recalculate the aggregate checks in Tables 1 and 3–5."""
import csv
from math import erfc, exp, log, pi, sqrt
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent
Z = NormalDist().inv_cdf(.975)


def tail(w):
    return erfc(sqrt(w / 2))


def contrast(a, b, c, d):
    odds = a * d / (b * c)
    se = sqrt(sum(1 / k for k in (a, b, c, d)))
    chi = (a * d - b * c)**2 * (a + b + c + d) / ((a+b)*(c+d)*(a+c)*(b+d))
    print("OR, CI, Wald P, Pearson statistic, P", odds, odds * exp(-Z * se), odds * exp(Z * se),
          tail((log(odds) / se)**2), chi, tail(chi))
    return odds


def table5():
    counts = [[19, 49, 22, 20], [94, 148, 47, 31], [124, 127, 38, 15], [49, 38, 16, 5]]
    totals = list(map(sum, counts))
    columns = list(zip(*counts))
    n = sum(totals)
    assert totals == [110, 320, 304, 108] and n == 842
    assert list(map(sum, columns)) == [286, 362, 123, 71]
    for severe in ([169, 190, 51, 24], [sum(c[2:]) for c in columns]):
        print("Below 50% or grades III–IV", severe, sum(severe))
        for cut in (2, 1):
            a, b = sum(severe[cut:]), sum(severe[:cut])
            c = sum(map(sum, columns[cut:])) - a
            contrast(a, b, c, n - a - b - c)
    mean = sum(i * size for i, size in enumerate(totals)) / n
    var = sum((i - mean)**2 * size for i, size in enumerate(totals))
    for col, printed in zip(columns, (29.247, 4.363, 3.652, 21.035)):
        f = sum(col) / n
        chisq = sum((x - f * k)**2 / (k * f * (1 - f)) for x, k in zip(col, totals))
        assert round(chisq, 3) == printed
        p = tail(chisq) + sqrt(2 * chisq / pi) * exp(-chisq / 2)
        trend = sum((i - mean) * x for i, x in enumerate(col))**2 / (var * f * (1 - f))
        print("Within grade %", [round(100*x/k, 2) for x, k in zip(col, totals)])
        print("Pearson df 3, P, trend P", chisq, p, tail(trend))
        a, c = sum(col[2:]), sum(col[:2])
        contrast(a, sum(totals[2:]) - a, c, sum(totals[:2]) - c)


def regression():
    b, s = -.459, .23255
    assert [round(x, 3) for x in (exp(b), exp(b-Z*s), exp(b+Z*s), tail((b/s)**2))] == [.632, .401, .997, .048]
    print("Smallest binary SE with 842 independent participants", 4 / sqrt(842))
    with (ROOT / "regression.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    t = .0005
    for table, size, expected in [(3, 14, [14, 7, 12]), (4, 12, [7, 5, 7])]:
        flags = []
        for r in rows:
            if int(r["table"]) != table:
                continue
            b, w, o, l, h = [float(r[k]) for k in ("beta", "wald", "odds_ratio", "low", "high")]
            if r["p"] == "<0.001":
                mismatch = tail(w+t) >= .001
            else:
                p = float(r["p"])
                mismatch = tail(w+t) > p+t or tail(w-t) < p-t
            flags.append([exp(b-t) > o+t or exp(b+t) < o-t, mismatch,
                          (l-t)*(h-t) > (o+t)**2 or (l+t)*(h+t) < (o-t)**2])
            s = abs(b) / sqrt(w)
            print(table, r["term"], "flags", flags[-1], "OR, P, CI from beta and Wald",
                  exp(b), tail(w), exp(b-Z*s), exp(b+Z*s))
        assert len(flags) == size and list(map(sum, zip(*flags))) == expected
        print("Table", table, "incompatible counts", expected)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    regression()
    table5()
