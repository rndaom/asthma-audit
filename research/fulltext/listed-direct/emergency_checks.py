"""Conditional checks of two secondary analyses in the additional direct files."""
import math
from itertools import product


def two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2))


def from_interval(ratio, low, high):
    se = math.log(high / low) / 3.92
    return two_sided(math.log(ratio) / se)


def revisit():
    # PMC10014489, Appendix B (XML T6). Retain displayed precision.
    for row, (hr, lo, hi, printed) in enumerate([
        ("0.96", "0.29", "3.16", "3.16"),
        ("1.17", "0.79", "1.75", "1.75"),
        ("0.32", "0.12", "0.9", "0.90"),
        ("0.76", "0.36", "1.61", "1.61"),
    ], 10):
        if float(printed) != float(hi):
            raise ValueError("Rightmost entry differs from the adjacent endpoint")
        bounds = []
        for number in [hr, lo, hi]:
            half = .5 * 10 ** (-len(number.split(".")[1]))
            bounds.append((float(number)-half, float(number)+half))
        # All HR ranges lie on one side of 1. The extreme log-Wald
        # probabilities over each independent rounding box are at corners.
        values = [from_interval(*triple) for triple in product(*bounds)]
        center = from_interval(float(hr), float(lo), float(hi))
        print(f"Appendix B row {row}: printed {printed}, implied {center:.5f}, "
              f"rounding envelope {min(values):.5f} to {max(values):.5f}")


def referral():
    # PMC10939958, Table 2. Endpoint rounding permits small deviations.
    for row, b, se, ratio, low, high, p in [
        (8, 2.36, .25, 10.61, 6.53, 17.24, .001),
        (26, .91, .28, 1.34, .77, 2.30, .29),
    ]:
        interval = [math.exp(b + k*se) for k in (-1.96, 1.96)]
        print(f"Referral row {row}: exponentiated coefficient {math.exp(b):.4f}, "
              f"Wald limits {interval[0]:.4f} to {interval[1]:.4f}, "
              f"p from coefficient {two_sided(b/se):.6g}, "
              f"p from ratio and limits {from_interval(ratio,low,high):.6g}, printed {p}")


if __name__ == "__main__":
    revisit()
    referral()
