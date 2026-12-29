"""Sensitivity analysis for major sequelae using the Figure 2 denominators."""
from math import comb, sqrt
from statistics import NormalDist

from check import ages, event_counts, studies

z = NormalDist().inv_cdf(.975)


def invert_cdf(n, k, target):
    lo, hi = 0., 1.
    for _ in range(55):
        p = (lo+hi)/2
        cdf = sum(comb(n, j)*p**j*(1-p)**(n-j) for j in range(k+1))
        if cdf > target:
            lo = p
        else:
            hi = p
    return (lo+hi)/2


def variance(n, k):
    low = invert_cdf(n, k-1, .975) if k else 0
    high = invert_cdf(n, k, .025) if k < n else 1
    return ((high-low)/(2*z))**2


def pool(group):
    risks = [k/n for k, n in group]
    variances = [variance(n, k) for k, n in group]
    w = [1/v for v in variances]
    fixed = sum(x*y for x, y in zip(w, risks))/sum(w)
    q = sum(x*(y-fixed)**2 for x, y in zip(w, risks))
    c = sum(w) - sum(x*x for x in w)/sum(w)
    tau2 = max(0, (q-len(group)+1)/c)
    weights = [1/(v+tau2) for v in variances]
    mean = sum(x*y for x, y in zip(weights, risks))/sum(weights)
    half = z/sqrt(sum(weights))
    print(f"{len(group)} studies, {sum(k for k, n in group)}/{sum(n for k, n in group)}, "
          f"{mean:.4%} ({mean-half:.4%} to {mean+half:.4%})")


def main():
    ns = [s[2] for s in studies]
    data = list(zip(event_counts(), ns))
    pool(data)
    for label, first in (
        ("Nonhospital vs hospital", [7, 8, 9]),
        ("Table 5 loss counts", [7, 10, 13, 18, 19]),
        ("Appendix loss below 25% vs rest", [i for i, s in enumerate(studies, 7) if s[1] < .25]),
        ("Median age below 24 months vs rest", [i for i, age in enumerate(ages, 7) if age < 24]),
    ):
        print(label)
        for include in (True, False):
            pool([pair for i, pair in enumerate(data, 7) if (i in first) == include])


if __name__ == "__main__":
    main()
