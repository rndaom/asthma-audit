"""Compare education rows in the preprint and journal versions of the 2018 survey."""
from math import sqrt

# Middle school, primary school, literate, illiterate. Both tables use high school or above.
PREPRINT = ((1.91, .678, 1.193), (2.59, .675, 1.199), (2.60, .480, .928), (2.89, .220, .572))
JOURNAL = ((1.88, 1.15, 3.05), (2.48, 1.55, 3.98), (2.53, 1.57, 4.07), (2.78, 1.72, 4.49))


def center(lo, hi, half):
    return sqrt((lo-half)*(hi-half)), sqrt((lo+half)*(hi+half))


def overlap(a, b):
    return max(a[0], b[0]) <= min(a[1], b[1])


def ratio_range(x, y):
    return (x[0]/y[1], x[1]/y[0])


def compare():
    for label, rows, half in (("preprint", PREPRINT, .0005), ("journal", JOURNAL, .005)):
        for value, low, high in rows:
            compatible = overlap(center(low, high, half), (value-.005, value+.005))
            print(label, value, "inside", low <= value <= high, "center feasible", compatible)
    coefficients = [(1, 1)] + [(v-.005, v+.005) for v, _, _ in PREPRINT]
    for i, (_, low, high) in enumerate(PREPRINT, 1):
        c = center(low, high, .0005)
        options = [(j, k) for j, x in enumerate(coefficients) for k, y in enumerate(coefficients)
                   if j != k and overlap(ratio_range(x, y), c)]
        print("preprint row", i, "center", tuple(round(v, 6) for v in c),
              "possible pair indices", options)
    for label, groups, cases in (("preprint", (915, 6476, 6012, 5101), (7, 92, 132, 168)),
                                 ("journal", (1884, 6326, 6179, 4006), (22, 92, 146, 138))):
        print(label, "participants", sum(groups), "cases", sum(cases),
              "unweighted percentages (45–49, 45–59, overall)",
              *(round(100*sum(cases[:k])/sum(groups[:k]), 3) for k in (1, 2, 4)))


if __name__ == "__main__":
    compare()
