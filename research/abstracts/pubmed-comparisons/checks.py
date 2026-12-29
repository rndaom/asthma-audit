"""Check aggregate kidney-group mortality counts and precision in two reports."""
import argparse
import csv
import io
from decimal import Decimal
from itertools import product
from math import exp, log, sqrt
from pathlib import Path
from statistics import NormalDist

HERE = Path(__file__).resolve().parent
Z = NormalDist().inv_cdf(0.975)
PAPERS = ("Khatri", "Kumar")
GROUPS = ("none", "nd", "end")


def read(name):
    with (HERE / name).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, strict=True))
    if any(None in row or None in row.values() for row in rows):
        raise ValueError(name)
    return rows


def limits(na, nb, estimate, lower, upper):
    if not (na > 0 and nb > 0 and 0.005 < lower < estimate < upper):
        raise ValueError("Check the contrast and its limits")
    # For either group intercept, information is at most a quarter per observation.
    min_se = 2 * sqrt(1 / na + 1 / nb)
    half = Z * min_se
    # Each possible displacement is maximized separately. The maxima need not coexist.
    left = log((estimate + 0.005) / (lower - 0.005))
    right = log((upper + 0.005) / (estimate - 0.005))
    span = log((upper + 0.005) / (lower - 0.005))
    return min_se, half, left, right, span


def compare(groups, ratios):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("paper", "location", "exposed", "reference", "model",
                     "n_a", "n_b", "crude_OR_from_counts", "min_SE", "min_log_distance",
                     "max_lower_distance", "max_upper_distance", "max_log_width",
                     "width_too_small", "both_sides_too_short"))
    for paper, row in product(PAPERS, ratios):
        a, b = row["exposed"], row["reference"]
        ea, na = groups[paper, a]
        eb, nb = groups[paper, b]
        crude = ea * (nb - eb) / (eb * (na - ea))
        se, half, left, right, width = limits(
            na, nb, *(float(row[paper + "_" + col]) for col in ("OR", "low", "high")))
        writer.writerow([paper, row["location"], a, b, row["model"], na, nb,
                         f"{crude:.6f}" if row["model"] == "unadjusted" else "",
                         *(f"{x:.6f}" for x in (se, half, left, right, width)),
                         width < 2 * half, max(left, right) < half])
    return output.getvalue()


def main(check):
    data = read("kidney.csv")
    groups = {(r["paper"], r["group"]): (int(r["events"]), int(r["total"])) for r in data}
    if (len(data) != len(groups) or set(groups) != set(product(PAPERS, GROUPS))
            or any(not 0 < e < n for e, n in groups.values())):
        raise ValueError("One complete set of outcome counts per paper required")
    for paper in PAPERS:
        cells = [groups[paper, g] for g in GROUPS]
        events, total = map(sum, zip(*cells))
        q = events / total
        stat = sum((e - n * q)**2 / (n * q * (1 - q)) for e, n in cells)
        print(f"{paper} {events}/{total} = {q:.5%}, Pearson X2(2) = {stat:.6f}, P = {exp(-stat/2):.6g}")
    rows = read("reported.csv")
    tab = [r for r in rows if r["location"] == "tables"]
    print("Identical table endpoints", sum(r["Khatri_" + key] == r["Kumar_" + key]
                                           for r in tab for key in ("low", "high")))
    for key in ("OR", "P"):
        delta = [Decimal(r["Khatri_" + key]) - Decimal(r["Kumar_" + key]) for r in tab
                 if not r["Khatri_" + key].startswith("<")]
        print("Table differences (Khatri minus Kumar)", key, ", ".join(map(str, delta)))
    result = compare(groups, rows).encode()
    path = HERE / "distances.csv"
    if check:
        if path.read_bytes() != result:
            raise SystemExit("distances.csv differs")
    else:
        path.write_bytes(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
