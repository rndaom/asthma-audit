"""Recheck selected aggregate entries in two pediatric trials."""
from math import comb, erfc, log, sqrt


def family_history():
    a, b, n, m = 47, 59, 76, 67
    assert a+b == 106
    q = (a*m-b*n)**2*(n+m)/(n*m*(a+b)*(n+m-a-b))
    p = erfc(sqrt(q/2))
    # Two-sided Fisher test, ordered by probability conditional on margins.
    ways = [comb(n,x)*comb(m,a+b-x) for x in range(n+1) if 0 <= a+b-x <= m]
    observed = comb(n,a)*comb(m,b)
    fish = sum(k for k in ways if k <= observed)/sum(ways)
    assert round(p,6) == .000354 and round(fish,6) == .000477
    print('Family history', q, p, fish)


def width(odds, low, high, target):
    se = log(high/low)/3.92
    p = erfc(abs(log(odds)/se)/sqrt(2))
    assert round(p,4) == target
    print('Odds ratio, geometric midpoint, approximate P', odds, sqrt(low*high), p)


def difference(a, s, b, t, expected):
    se = sqrt(s*s/65+t*t/66)
    limits = tuple(round(a-b+z*se,2) for z in (-1.98,1.98))
    assert limits == expected
    print('Mean difference and approximate limits', round(a-b,2), limits)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    family_history()
    width(.680,.238,.836,.2289)
    width(2.639,1.205,4.108,.0019)
    difference(4.9,2.5,8.6,2.8,(-4.62,-2.78))
    difference(93.9,1.3,93.1,2.6,(.09,1.51))
