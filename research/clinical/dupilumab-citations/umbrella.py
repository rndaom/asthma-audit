"""Sensitivity to Xiong 2019 in PMC12162592, Figure 2. Rows remain in plot order."""
from math import exp, sqrt

# Published log ratios and standard errors. Xiong is row 8.
ROWS = [
    (-.5108,.0844), (-.4620,.0651), (-.6539,.1528), (-.3711,.0777),
    (-.5798,.1671), (-.5798,.1090), (-.4780,.0817), (-.3147,.0420),
    (-.8210,.1153), (-.7765,.1057), (-.8210,.1561), (-.5447,.1123),
    (-.6733,.0691), (-.8210,.1646), (-.4620,.0968), (-.5276,.0684),
    (-.4620,.0851), (-.5447,.1428), (-.6733,.0647), (-.7765,.1147),
    (-.6931,.1408), (-.6349,.1564), (-.7765,.1147), (-.4620,.1231),
    (-.5447,.0658), (-.7550,.0923), (-.7985,.2011),
]


def summarize(rows, tau2):
    w = [1 / (s*s + tau2) for y, s in rows]
    mean = sum(weight*y for weight,(y,s) in zip(w, rows)) / sum(w)
    return mean, w


def restricted_score(rows, tau2):
    mean, w = summarize(rows, tau2)
    return (sum(weight**2 * (y-mean)**2 for weight,(y,s) in zip(w,rows))
            - sum(w) + sum(weight**2 for weight in w)/sum(w))


def estimates(rows):
    mu, w = summarize(rows, 0)
    q = sum(weight*(y-mu)**2 for weight,(y,s) in zip(w,rows))
    excess = q - (len(rows)-1)
    dl = max(0, excess / (sum(w)-sum(x*x for x in w)/sum(w)))
    lower, upper = 0, 1
    assert restricted_score(rows,upper) < 0
    for _ in range(75):
        mid = (lower+upper)/2
        if restricted_score(rows,mid) > 0:
            lower = mid
        else:
            upper = mid
    print(f'k={len(rows)}, I²={max(0,excess/q):.2%}')
    for label,tau2 in [('DL',dl),('REML',lower)]:
        mu, weights = summarize(rows,tau2)
        delta = 1.96 / sqrt(sum(weights))
        print(f'{label} tau²={tau2:.6f} RR {exp(mu):.5f} [{exp(mu-delta):.5f}, {exp(mu+delta):.5f}]')
        if rows == ROWS:
            print(f'Xiong weight {weights[7]/sum(weights):.3%}')


if __name__ == '__main__':
    estimates(ROWS)
    estimates(ROWS[:7]+ROWS[8:])
