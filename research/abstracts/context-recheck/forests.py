"""Recompute two forest plots from printed aggregate counts."""
from math import exp, log, sqrt, erfc, pi

# Events and totals in the first group, then in the second, in figure order.
INEFFECTIVE = [
    (67, 500, 56, 200), (6, 62, 16, 58), (2, 60, 10, 60), (2, 40, 8, 40),
    (15, 121, 56, 117), (2, 50, 11, 50), (7, 51, 13, 49), (4, 32, 9, 30),
]
EFFECTIVE = [
    (433, 500, 144, 200), (56, 62, 42, 58), (58, 60, 50, 60), (38, 40, 32, 40),
    (106, 121, 61, 117), (48, 50, 39, 50), (44, 51, 36, 49), (28, 32, 21, 30),
]
SUBGROUP = [(2, 3, 5, 28), (10, 27, 44, 69), (236, 398, 2115, 3445), (79, 147, 65, 100)]


def chi_tail(q, df):
    # Upper incomplete gamma recurrence for positive odd degrees of freedom.
    assert df > 0 and df % 2 == 1
    x = q/2
    p = erfc(sqrt(x))
    term = 2*sqrt(x/pi)*exp(-x)
    for i in range(1, df, 2):
        p += term
        term *= 2*x/(i+2)
    return p


def pool(rows, mh):
    effects = []
    r = s = pr = ps_qr = qs = 0
    for a, left, c, right in rows:
        b, d, n = left-a, right-c, left+right
        effects.append((log(a*d/(b*c)), 1/a+1/b+1/c+1/d))
        u, v = a*d/n, b*c/n
        r += u
        s += v
        pr += (a+d)*u/n
        ps_qr += ((a+d)*v+(b+c)*u)/n
        qs += (b+c)*v/n
    df = len(rows)-1
    w = sum(1/v for y, v in effects)
    center = log(r/s) if mh else sum(y/v for y, v in effects)/w
    q = sum((y-center)**2/v for y, v in effects)
    if mh:
        se = sqrt((pr/r**2+ps_qr/(r*s)+qs/s**2)/2)
    else:
        tau2 = max(0, (q-df)/(w-sum(1/v**2 for y, v in effects)/w))
        weights = [1/(v+tau2) for y, v in effects]
        center = sum(y*t for (y, v), t in zip(effects, weights))/sum(weights)
        se = sqrt(1/sum(weights))
    odds = tuple(round(exp(center+i*se), 2) for i in (0, -1.96, 1.96))
    z = abs(center/se)
    print(odds, 'Z', round(z, 3), 'P(effect)', f'{erfc(z/sqrt(2)):.4g}',
          'Q', round(q, 3), 'df', df, 'P(heterogeneity)', round(chi_tail(q, df), 4),
          'I² (%)', round(100*max(0, 1-df/q), 1))
    return odds


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    assert [(n-a, n, m-c, m) for a, n, c, m in INEFFECTIVE] == EFFECTIVE
    assert pool(INEFFECTIVE, True) == (0.29, 0.22, 0.38)
    assert pool(EFFECTIVE, True) == (3.49, 2.64, 4.62)
    assert pool(SUBGROUP, False) == (0.73, 0.41, 1.28)
