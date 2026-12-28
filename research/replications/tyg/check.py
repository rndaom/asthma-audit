"""Check aggregate event counts and the unadjusted Cox score in PMID 41330704."""
from fractions import Fraction as F
from math import floor

N = (191, 223, 70)  # S2, rows 4–6
TOTAL = 359  # Table 2
NEVER = (151, 160, 51)  # S4, rows 6–8
EVENTS = 260  # Table 2, never
HALF = F(1, 200)


def matches(ratio, printed):
    # Include both endpoints to allow any convention for rounding ties.
    return abs(ratio - F(printed)) <= HALF


def enumerate_partitions():
    for a in range(1, N[0]):
        for b in range(1, N[1]):
            c = TOTAL - a - b
            if 0 < c < N[2]:
                odds = F(a, N[0] - a)
                yield (a, b, c), F(b, N[1] - b) / odds, F(c, N[2] - c) / odds


def score_bound(cases, groups):
    # Upper limits on true HRs that could round to the displayed S4 values.
    weight = (F('0.03') + HALF) * groups[1] + (F('0.10') + HALF) * groups[2]
    remaining = groups[0] - cases[0]
    observed = EVENTS - cases[0]
    upper = EVENTS * weight / (remaining + weight)
    # Necessary for score balance, even if all nonreference subjects stay at risk.
    max_persistent = floor(weight * (EVENTS - observed) / observed)
    return remaining, observed, weight, upper, max_persistent


if __name__ == '__main__':
    assert sum(N) == 484 and sum(NEVER) == 102 + EVENTS
    assert all(a <= b for a, b in zip(NEVER, N))
    rows = list(enumerate_partitions())
    one = [r for r in rows if matches(r[2], '17.91')]
    both = [r for r in one if matches(r[1], '4.03')]
    print('Partitions, matching class 3, matching both:', len(rows), len(one), len(both))
    assert len(rows) == 6141 and len(one) == len(both) == 1
    cases, or2, or3 = both[0]
    print('Events:', cases, 'ORs:', float(or2), float(or3))
    assert cases == (106, 186, 67)
    for g in (NEVER, (160, 151, 51)):
        remaining, observed, weight, upper, persistent = score_bound(cases, g)
        print('Never smokers:', g, 'reference remaining >=', remaining,
              'other events >=', observed, 'other weight <=', float(weight),
              'expected <=', float(upper), 'persistent reference threshold', persistent)
        assert observed > upper and remaining > persistent
