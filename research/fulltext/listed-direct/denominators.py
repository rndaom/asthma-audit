"""Check printed counts, denominators and ratios in two manuscript tables."""
from math import comb


def fisher(events, exposed, total_events, total):
    lo, hi = max(0, exposed + total_events - total), min(total_events, exposed)
    weights = {k: comb(total_events, k) * comb(total - total_events, exposed-k)
               for k in range(lo, hi+1)}
    return sum(x for x in weights.values() if x <= weights[events]) / sum(weights.values())


def examine(group, counts):
    deaths = sum(n for n, _, _ in counts)
    survivors = sum(total - n for n, total, _ in counts)
    for n, total, printed in counts:
        percent = 100 * n / total
        odds100 = 100 * n / (total - n)
        likelihood = (n / deaths) / ((total - n) / survivors)
        print(f"{group:23} {n:2}/{total:3} printed={printed:4.1f} "
              f"percent={percent:6.2f} odds_per_100={odds100:6.2f} "
              f"likelihood_ratio={likelihood:.4f}")


if __name__ == "__main__":
    # PMC10012391.319, Table 3, atopic versus other patients.
    print("Mortality percentages", 100/23, 3100/177,
          "two-sided Fisher", fisher(1, 23, 32, 200))
    # PMC8343954.1, Table 4. Values are deaths, total and printed percent.
    examine("SimpleLab derivation", [(0, 129, 0.0), (10, 131, 8.3), (58, 185, 45.7)])
    examine("SimpleLab validation", [(1, 97, 1.0), (9, 99, 9.1), (29, 99, 29.3)])
    examine("NoLab derivation", [(3, 167, 1.8), (74, 543, 13.6), (44, 96, 45.8)])
    examine("NoLab validation", [(1, 129, 0.8), (40, 350, 11.4), (23, 57, 40.4)])
