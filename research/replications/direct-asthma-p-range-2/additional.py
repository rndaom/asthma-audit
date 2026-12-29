"""Check printed summaries in PMC7764376 Tables 2–3 and PMC8169780 Tables 2–3."""

import argparse
import csv
from itertools import product
from math import comb, erfc, exp, log, sqrt
from pathlib import Path

from check_direct_asthma_p_range_2 import chi2_2xk, t_p_exact, t_pooled, t_welch


# Table 2 row, Table 3 row, metric, method in table order, reference mean and SD,
# comparison mean and SD, p, reported bias, agreement limits, reported correlation.
RESPIRATORY = [
    (3, 3, "Inspiration", 1, 3.50, 1.47, 3.51, 1.38, "0.87", .01, -2.31, 2.34, .66),
    (3, 4, "Inspiration", 2, 3.50, 1.47, 3.48, 1.33, "0.83", -.02, -2.19, 2.16, .69),
    (4, 6, "Expiration", 1, 3.28, 1.19, 3.09, .88, "<0.05", -.19, -2.35, 1.98, .46),
    (4, 7, "Expiration", 2, 3.28, 1.19, 3.04, .83, "0.001", -.24, -2.36, 1.89, .47),
    (5, 9, "I:E", 1, 1.11, .62, .97, .20, "<0.001", -.14, -1.43, 1.16, -.04),
    (5, 10, "I:E", 2, 1.11, .62, .96, .19, "2.63", -.14, -1.42, 1.13, .01),
    (6, 15, "Breathing rate", 1, 9.99, 2.81, 10.21, 2.53, "0.17", .22, -2.51, 2.96, .87),
    (6, 16, "Breathing rate", 2, 9.99, 2.81, 10.28, 2.52, "0.07", .29, -2.54, 3.11, .86),
    (7, 12, "Interbreath interval", 1, 6.77, 2.15, 6.59, 2.05, "0.14", -.19, -2.73, 2.35, .81),
    (7, 13, "Interbreath interval", 2, 6.77, 2.15, 6.52, 1.99, "<0.05", -.25, -2.76, 2.26, .81),
]


def compatible(label, lower, upper):
    if label.startswith("<"):
        return lower < float(label[1:])
    delta = 0.5 * 10 ** -len(label.partition(".")[2])
    return lower <= float(label) + delta and upper >= float(label) - delta


def r_bounds(a, b, diff):
    # The difference SD enters monotonically. For either extreme, the two
    # remaining derivatives cannot vanish together if the difference SD > 0.
    values = []
    for d in diff:
        points = list(product(a, b))
        for x in a:
            y = sqrt(max(x*x - d*d, 0))
            if b[0] <= y <= b[1]:
                points.append((x, y))
        for y in b:
            x = sqrt(max(y*y - d*d, 0))
            if a[0] <= x <= a[1]:
                points.append((x, y))
        values.extend((x*x + y*y - d*d)/(2*x*y) for x, y in points)
    return min(values), max(values)


def window_checks():
    n = 550
    for row in RESPIRATORY:
        t2, t3, metric, method, x, a, y, b, p, bias, lwr, upr, reported = row
        diff_sd = (upr - lwr) / 3.92
        paired = t_p_exact(abs(bias)*sqrt(n)/diff_sd, n-1)
        pooled = t_pooled(x, a, n, y, b, n)[1]
        welch = t_welch(x, a, n, y, b, n)[2]
        # Independent extremes give conservative outer bounds. They need not
        # all occur in one unrounded set of measurements.
        a_limits = (a-.005, a+.005)
        b_limits = (b-.005, b+.005)
        d_limits = (diff_sd-.01/3.92, diff_sd+.01/3.92)
        p_low, p_high = (t_p_exact((abs(bias)-s*.005)*sqrt(n)/d, n-1)
                         for s, d in zip((-1, 1), d_limits))
        u_low, u_high = (t_p_exact(max(0, abs(y-x)-s*.01)*sqrt(n/(a0*a0+b0*b0)), 2*n-2)
                         for s, a0, b0 in zip((-1, 1), a_limits, b_limits))
        r_low, r_high = r_bounds(a_limits, b_limits, d_limits)
        assert -1 <= r_low <= r_high <= 1
        sq_low = 0 if r_low <= 0 <= r_high else min(r_low*r_low, r_high*r_high)
        sq_high = max(r_low*r_low, r_high*r_high)
        yield dict(table2_row=t2, table3_row=t3, metric=metric, method_order=method,
                   windows=n, reference_mean=x, reference_sd=a, method_mean=y, method_sd=b,
                   printed_p=p, bias=bias, lower_limit=lwr, upper_limit=upr,
                   implied_diff_sd=diff_sd, paired_p=paired, paired_min=p_low, paired_max=p_high,
                   within_paired_bounds=compatible(p, p_low, p_high),
                   independent_pooled_p=pooled, independent_welch_p=welch, pooled_min=u_low, pooled_max=u_high,
                   within_pooled_bounds=compatible(p, u_low, u_high), printed_r2=reported,
                   implied_r=(a*a+b*b-diff_sd*diff_sd)/(2*a*b), r_min=r_low, r_max=r_high,
                   compatible_r=compatible(f"{reported:.2f}", r_low, r_high),
                   compatible_r_squared=compatible(f"{reported:.2f}", sq_low, sq_high))


# Counts in the published order of vitamin D groups. The last field marks
# the double dagger in Table 3. Percentages are not used to recover counts.
CATEGORICAL = [
    (2, 4, "Male", (20, 7, 6), "0.107", False),
    (3, 4, "Father education, high school or lower", (16, 5, 8), "0.051", False),
    (3, 7, "Mother education, high school or lower", (17, 6, 4), "0.252", False),
    (3, 9, "Vitamin D supplements", (5, 0, 4), "0.499", False),
    (3, 10, "Other diseases", (8, 8, 6), "1.20", False),
    (3, 11, "Difficulty walking", (9, 2, 1), "0.133", False),
    (3, 12, "Muscle and bone pain", (12, 6, 9), "0.395", False),
    (3, 13, "Knowledge of vitamin D", (26, 14, 15), "0.581", False),
    (3, 14, "Knowledge of sources", (24, 12, 12), "0.914", False),
    (3, 15, "Eggs", (25, 15, 11), "0.284", False),
    (3, 16, "Liver", (16, 7, 11), "0.245", True),
    (3, 17, "Dairy", (29, 16, 14), "0.348", False),
    (3, 18, "Fish", (18, 9, 9), "0.930", True),
    (3, 19, "Fruits", (27, 15, 12), "0.462", False),
    (3, 20, "Vegetables", (23, 12, 8), "0.182", False),
    (3, 21, "Nuts", (18, 10, 9), "0.988", True),
    (3, 22, "Honey", (19, 10, 9), "0.934", True),
]


def exact_2x3(group, yes):
    def mass(counts):
        return comb(group[0], counts[0])*comb(group[1], counts[1])*comb(group[2], counts[2])
    observed = mass(yes)
    weights = []
    for a in range(group[0]+1):
        for b in range(group[1]+1):
            c = sum(yes)-a-b
            if 0 <= c <= group[2]:
                weights.append(mass((a, b, c)))
    assert sum(weights) == comb(sum(group), sum(yes))
    return sum(w for w in weights if w <= observed)/sum(weights), len(weights)


def count_checks():
    group = (29, 16, 15)
    n = sum(group)
    mean_x = sum(i*a for i, a in enumerate(group))/n
    ss_x = sum((i-mean_x)**2*a for i, a in enumerate(group))
    for table, row, name, yes, p, mark in CATEGORICAL:
        no = tuple(a-b for a, b in zip(group, yes))
        chi, pearson = chi2_2xk([yes, no])
        exact, size = exact_2x3(group, yes)
        lr = 2*sum(v*log(v*n/(sum(k)*g)) for k in (yes, no) for g, v in zip(group, k) if v)
        ss_y = sum(yes)*sum(no)/n
        ss_xy = sum((i-mean_x)*a for i, a in enumerate(yes))
        trend = (n-1)*ss_xy**2/(ss_x*ss_y)
        tests = dict(pearson=pearson, conditional_exact=exact,
                     likelihood_ratio=exp(-lr/2), linear_trend=erfc(sqrt(trend/2)))
        yield dict(table=table, row=row, comparison=name, sufficient=yes[0], insufficient=yes[1],
                   deficient=yes[2], printed_p=p, double_dagger=mark, min_cell=min(yes+no),
                   min_expected=min(group)*min(sum(yes), sum(no))/n, possible_tables=size,
                   pearson_chi2=chi, **tests,
                   compatible_tests="|".join(key for key, val in tests.items() if compatible(p, val, val)) or "none")



def alignment_checks():
    # PMC8103044, Table 1, scenario moving the third column down one row.
    for i, name, x, a, y, b, p in [
        (27, "FEV1", 91, 14.4, 96, 13.7, "0.013"),
        (28, "FVC", 94, 13.7, 94, 15.9, "1.000"),
        (29, "FEV1/FVC", 84, 10.5, 86, 8.0, "0.042"),
    ]:
        def probability(gap, shift):
            return t_pooled(0, a+shift, 113, gap, b+shift, 102)[1]
        gap = abs(y-x)
        # Each mean is shown as an integer. Each SD has one decimal.
        low = probability(gap+1, -.05)
        high = probability(max(0, gap-1), .05)
        yield dict(xml_row=i, third_column_from_row=i-1, measurement=name,
                   first_mean=x, first_sd=a, other_mean=y, other_sd=b, printed_p=p,
                   pooled_p=probability(gap, 0), min_p=low, max_p=high,
                   compatible_after_rounding=compatible(p, low, high))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    for name, source in (("windows", window_checks()), ("categories", count_checks()),
                         ("alignment", alignment_checks())):
        rows = list(source)
        with (out / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: format(v, ".10g") if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    main()
