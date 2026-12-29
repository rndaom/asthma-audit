"""Reconstruct Figures 2–4 of PMC13105850 from aggregate plot rows."""
from math import exp, log, sqrt

# Odds ratio, lower and upper limits, percentage weight in figure order.
PANELS = {
    2: [(3.62,1.55,8.46,10.44),(1.10,.32,3.82,6.22),(1.47,.81,2.67,14.86),
        (3.70,1.81,7.55,12.61),(2.40,1.50,3.83,17.69),(1.79,1.19,2.68,19.14),
        (1.07,.71,1.61,19.04)],
    3: [(1.51,.92,2.47,40.93),(3.53,1.72,7.25,35.88),(8.00,2.15,29.80,23.19)],
    4: [(1.27,.48,3.37,23.92),(1.69,.55,5.20,18.05),(1.35,.42,4.33,16.74),
        (2.50,1.19,5.25,41.29)],
}


def fit(rows):
    y = [log(r[0]) for r in rows]
    v = [(log(r[2]/r[1])/3.92)**2 for r in rows]

    def score(t):
        w = [1/(s+t) for s in v]
        m = sum(a*b for a,b in zip(w,y))/sum(w)
        # Twice the restricted likelihood score for the variance.
        return sum((a*(b-m))**2 for a,b in zip(w,y)) - sum(w) + sum(a*a for a in w)/sum(w), m, w

    low, high = 0, 1
    assert score(high)[0] < 0
    if score(0)[0] > 0:
        for _ in range(70):
            mid = (low+high)/2
            if score(mid)[0] > 0:
                low = mid
            else:
                high = mid
    _, mean, weights = score(low)
    half = 1.96/sqrt(sum(weights))
    error = max(abs(100*w/sum(weights)-r[3]) for w,r in zip(weights,rows))
    return [exp(mean+d) for d in (0,-half,half)], low, error


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    assert sum(l > 1 or h < 1 for _,l,h,_ in PANELS[2]) == 4
    for panel, rows in PANELS.items():
        estimates, variance, error = fit(rows)
        print(panel, estimates, variance, error)
        published = {2:(1.90,1.33,2.71), 3:(3.01,1.24,7.35), 4:(1.79,1.11,2.88)}
        assert all(abs(a-b)<.006 for a,b in zip(estimates,published[panel]))
        assert error < .04
