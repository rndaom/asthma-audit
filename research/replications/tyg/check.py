"""Check aggregate event counts and the unadjusted Cox score in PMID 41330704."""
from fractions import Fraction as F
from math import floor
from itertools import permutations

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
    other_noncases = sum(N[i]-cases[i] for i in (1,2))
    remaining = max(groups[0]-cases[0], sum(groups)-EVENTS-other_noncases)
    observed = EVENTS - (groups[0]-remaining)
    upper = EVENTS * weight / (remaining + weight)
    # Necessary for score balance, even if all nonreference subjects stay at risk.
    max_persistent = floor(weight * (EVENTS - observed) / observed)
    return remaining, observed, weight, upper, max_persistent


def sensitivity(cases, groups):
    # Enumerate feasible class event totals. A pass only removes this objection.
    low = [g - (n-e) for g,n,e in zip(groups,N,cases)]
    high = [min(g,e) for g,e in zip(groups,cases)]
    feasible = [(a,b,EVENTS-a-b)
                for a in range(max(0,low[0]),high[0]+1)
                for b in range(max(0,low[1]),high[1]+1)
                if max(0,low[2]) <= EVENTS-a-b <= high[2]]
    for w in permutations((1000,30,100)):
        # Weights in thousandths. The actual reference weight is exactly 1.
        upper = [x if x==1000 else x+5 for x in w]
        lower = [x if x==1000 else x-5 for x in w]
        def passes(e):
            for mask in range(1,7):
                num = obs = other = 0
                for i in range(3):
                    if mask & (1<<i):
                        num += groups[i]*upper[i]
                        obs += e[i]
                    else:
                        other += (groups[i]-e[i])*lower[i]
                if obs*(num+other)>EVENTS*num:
                    return False
            return True
        count = sum(passes(e) for e in feasible)
        print('Weights per thousand:',w, 'compatible with bounds:',count, '/',len(feasible))
        if w[0]==1000:
            assert not count
        if w==(30,100,1000):
            assert count and count == len(feasible)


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
        sensitivity(cases,g)
