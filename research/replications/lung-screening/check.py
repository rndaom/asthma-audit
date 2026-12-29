"""Check the reported weighted screening percentages in PMC11917531.1."""
import argparse
import csv
import hashlib
import itertools
import re
from fractions import Fraction as F
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
XML_SHA = "e8e3b3a0d47d106bf9d985a9d430c29f077a960b2f58beee57f25bd051120c62"
FIG_SHA = "ee0abc0761d63d770dbadf476de5af77da37eae7bd2bafcf182d3d20cdeb2426"
GROUPS = ["neither", "asthma_only", "COPD_only", "both"]
OUTCOMES = ["within_year", "over_year", "never"]
N = (6764606, 712060, 2492888, 1208700)
M = (7596004, 3582251)  # Never and ever
SMOKING = (40, 38.7, 37.7, 34.2)
SMOKING_BY_SCREEN = (38.1, 40.1)
INCOME = (36.8, 47.8, 53.5, 63.8)
INCOME_BY_SCREEN = (57.1, 46.4)
CHRONIC = (36.4, 87.9, 87.5, 100)
CHRONIC_BY_SCREEN = (51.9, 70.7)
# Figure 1, in GROUPS and OUTCOMES order.
CURRENT = [(12.1, 10.8, 77.1), (11.9, 17.7, 70.5), (27.7, 18.6, 53.7), (22.5, 23.9, 53.6)]
FORMER = [(12.2, 11, 76.8), (7.6, 13.9, 78.5), (38.9, 19.2, 41.9), (31.7, 17.8, 50.5)]
OVERALL = [(12.1, 10.9, 77), (10.2, 16.2, 73.6), (31.9, 18.8, 49.2), (25.6, 21.8, 52.5)]
# Table 3, rows for asthma alone, COPD alone and both in each stratum.
CRUDE = [(1.41, 2.91, 2.92), (.91, 4.60, 3.25), (1.20, 3.45, 3.02)]
T3 = {
    5: (1.20, .88, 1.63, 1.23, .88, 1.71),
    6: (3.45, 3.03, 3.94, 2.86, 2.49, 3.28),
    7: (3.02, 2.50, 3.65, 2.85, 2.35, 3.46),
    12: (1.41, .94, 2.12, 1.40, .90, 2.16),
    13: (2.91, 2.46, 2.44, 2.49, 2.08, 2.99),
    14: (2.92, 2.27, 3.75, 2.71, 2.08, 3.52),
    18: (.91, .59, 1.40, .98, .62, 1.56),
    19: (4.60, 3.73, 1.40, 3.63, 2.92, 4.51),
    20: (3.25, 2.47, 4.28, 3.06, 2.31, 4.04),
}


def require(test, message):
    if not test:
        raise ValueError(message)


def verify_xml(path):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == XML_SHA, "Unexpected XML digest")
    root = ET.fromstring(data)
    tables = [[["".join(c.itertext()).strip() for c in row] for row in t.iter("tr")]
              for t in root.iter("table-wrap")]
    for cols, index in ((N, 0), (M, 1)):
        require(tuple(int(v.replace(",", "")) for v in tables[index][3][1:]) == cols,
                "Weighted population differs")
    for row, first, second in [(20, CHRONIC, CHRONIC_BY_SCREEN), (21, SMOKING, SMOKING_BY_SCREEN),
                               (32, INCOME, INCOME_BY_SCREEN)]:
        for j, values in enumerate((first, second)):
            require(tuple(map(float, tables[j][row-1][1:])) == values, f"Table {j+1}, row {row}")
    for row, values in T3.items():
        actual = tuple(map(float, re.findall(r"\d+\.\d+", " ".join(tables[2][row-1][1:]))))
        require(actual == values, f"Table 3 row {row}")
    print("XML digest and specified cells verified")


def mean(values, weights):
    return sum(a*b for a, b in zip(values, weights, strict=True)) / sum(weights)


def blend(p, x, y):
    return (p*x + (100-p)*y) / 100


def mixtures():
    rows = []
    for i, label in enumerate(GROUPS):
        for j, outcome in enumerate(OUTCOMES):
            x, y, z = CURRENT[i][j], FORMER[i][j], OVERALL[i][j]
            for interpretation, p in [("printed", SMOKING[i]), ("opposite", 100-SMOKING[i])]:
                possible = [blend(p+a, x+b, y+c)
                            for a, b, c in itertools.product((-.05, .05), repeat=3)]
                lo, hi = min(possible), max(possible)
                fits = (lo <= z+.05+1e-10 and hi >= z-.05-1e-10)
                rows.append([label, outcome, interpretation, p, x, y, z, f"{blend(p,x,y):.4f}",
                             f"{lo:.5f}", f"{hi:.5f}", int(fits)])
    for hypothesis in ("printed", "opposite"):
        print(hypothesis, "compatible bar intervals", sum(r[-1] for r in rows if r[2] == hypothesis))
    with (HERE/"mixtures.csv").open("w", newline="") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(["group", "screened", "weight_assignment", "current_weight_pct",
                         "figure_current_pct", "figure_former_pct", "figure_combined_pct",
                         "computed_pct", "computed_min_pct", "computed_max_pct", "rounding_overlap"])
        writer.writerows(rows)


def near(value, target, digits=1):
    require(abs(value - F(str(target))) < F(1, 2*10**digits), f"{float(value)} fails {target}")


def witness():
    """One hypothetical set of weighted shares. All arithmetic uses exact rational numbers."""
    n = [F(v) + F(1, 4) for v in N]
    for v, printed in zip(n, N):
        near(v, printed, 0)
    for v, printed in zip(n, [60.5, 6.4, 22.3, 10.8]):
        near(100*v/sum(n), printed)
    # Here the smoking percentage from Table 1 weights the former bars of Figure 1.
    w = [F(a, 1000) for a in (39955, 38663, 37745, 34155)]
    for a, b in zip(w, SMOKING):
        near(a, b)
    c = [[F(a, 1000), F(b, 1000)] for a, b in
         [(12055, 0), (11855, 17655), (27691, 18591), (22455, 23915)]]
    f = [[F(a, 1000), F(b, 1000)] for a, b in
         [(12155, 11024), (7603, 13859), (38899, 19232), (31745, 17800)]]
    # Solve the only still-free cell for the reported total ever screened.
    subtotal = sum(n[i]*blend(w[i], sum(f[i]), sum(c[i]))/100 for i in range(4))
    c[0][1] = (M[1]-subtotal)*10000/(n[0]*(100-w[0]))
    for row in c+f:
        row.append(100-sum(row))
    combined = [[blend(p, a, b) for a, b in zip(x, y)] for x, y, p in zip(f, c, w)]
    for bars, source, ratios in zip((c, f, combined), (CURRENT, FORMER, OVERALL), CRUDE):
        for row, printed in zip(bars, source):
            require(sum(row) == 100 and min(row) > 0, "Invalid percentage triplet")
            for value, target in zip(row, printed):
                near(value, target)
        odds = [(100-row[2])/row[2] for row in bars]
        for value, target in zip(odds[1:], ratios):
            near(value/odds[0], target, 2)
    for row, printed in zip(combined, (23, 26.4, 50.8, 47.5)):
        near(100-row[2], printed, 0 if printed == 23 else 1)
    totals = [mean(col, n) for col in zip(*combined)]
    for value, printed in zip(totals, (17.9, 14.2, 68.0)):
        near(value, printed)
    require(sum(n)*totals[2]/100 == M[0] and sum(n) == sum(M), "Table 2 totals")
    for k in (0, 1):
        share = sum(a*b*(row[2] if k == 0 else 100-row[2]) for a, b, row in zip(n, w, f))/(100*M[k])
        near(share, SMOKING_BY_SCREEN[k])
        near(100*F(M[k], sum(M)), (68, 32)[k])
        print("Table 2 hypothetical smoking share", k, f"{float(share):.6f}")
    print("Solved percentage", f"{float(c[0][1]):.8f}", "overall", [round(float(v), 6) for v in totals])
    print("Opposite weights pass the joint rounding check, including 36 bars and 9 crude ratios")


def checks():
    for group, rows in zip(CRUDE, [(12, 13, 14), (18, 19, 20), (5, 6, 7)]):
        require(tuple(T3[r][0] for r in rows) == group, "Table 3 order")
    for r, values in T3.items():
        for j in (0, 3):
            v, low, high = values[j:j+3]
            ordered = low <= v <= high
            symmetric = ((v-.005)**2 <= (low+.005)*(high+.005)
                         and (v+.005)**2 >= (low-.005)*(high-.005))
            if not (ordered and symmetric):
                print("Table 3 row", r, "column", 2+j//3, "ordered", ordered,
                      "compatible with log symmetry", symmetric)
    print("Group-weighted screening totals", [round(mean(c, N), 5) for c in zip(*OVERALL)])
    print("Smoking marginals", mean(SMOKING, N), mean(SMOKING_BY_SCREEN, M))
    print("Chronic conditions", mean(CHRONIC, N), mean(CHRONIC_BY_SCREEN, M), mean((53.8, 72.4), M))
    print("Income using full denominators", mean(INCOME, N), mean(INCOME_BY_SCREEN, M))
    # Complete weights cannot be negative. Setting the first percentages
    # high and the second low therefore favors agreement under any pattern
    # of missingness. Removing a fraction m can close at most m times the
    # largest remaining contrast at these same favorable endpoints.
    top = max(mean([x+.05 for x in INCOME], wt) for wt in
              itertools.product(*[(v-.5, v+.5) for v in N]))
    bottom = min(mean([x-.05 for x in INCOME_BY_SCREEN], wt) for wt in
                 itertools.product(*[(v-.5, v+.5) for v in M]))
    bound = (bottom-top)/(max(INCOME_BY_SCREEN)-.05-(min(INCOME)+.05))
    print("Conservative lower bound on missing fraction of survey weight", bound)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", type=Path)
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    if args.xml:
        verify_xml(args.xml)
    if args.figure:
        require(hashlib.sha256(args.figure.read_bytes()).hexdigest() == FIG_SHA, "Unexpected figure digest")
        print("Figure digest matches the visually transcribed source")
    checks()
    mixtures()
    witness()
