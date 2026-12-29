"""Aggregate asthma control counts in Tables 1, 5 and 6 and Figures 4 and 5."""
from math import erfc, exp, log, sqrt
from pollen import upper

# Figure order. Denominator, before and during (Table 1), controlled (Figure 4).
DATA = [(2220, 723, 1496, 1496), (85, 49, 64, 50), (1363, 421, 850, 850),
        (618, 354, 383, 383), (126, 68, 71, 57)]
PRINTED = [4.28, 2.24, 3.71, 1.22, 1.10]
WEIGHT = [21.8, 16.7, 21.7, 21.3, 18.6]


def pool(column):
    # Marginal odds with independent-binomial variance, as a reproduction check.
    y, w = [], []
    for i, row in enumerate(DATA):
        n, b, a = row[0], row[1], row[column]
        odds = a*(n-b)/(b*(n-a))
        if column == 2:
            assert abs(odds-PRINTED[i]) < .005
        y.append(log(odds))
        w.append(1/(1/a+1/(n-a)+1/b+1/(n-b)))
    fixed = sum(a*b for a,b in zip(y,w))/sum(w)
    q = sum(b*(a-fixed)**2 for a,b in zip(y,w))
    df = len(w)-1
    tau2 = max(0, (q-df)/(sum(w)-sum(a*a for a in w)/sum(w)))
    u = [1/(1/a+tau2) for a in w]
    if column == 2:
        rounded = [round(100*a/sum(u),1) for a in u]
        assert [i for i in range(5) if rounded[i] != WEIGHT[i]] == [3]
        print("Table 6 weights at one decimal", rounded, "printed", WEIGHT)
    center = sum(a*b for a,b in zip(y,u))/sum(u)
    se = 1/sqrt(sum(u))
    result = [exp(center+c*se) for c in (0,-1.959964,1.959964)]
    return result + [erfc(abs(center/se)/sqrt(2)), q, 100*(1-df/q), upper(q,df)]


def proportions():
    # Untransformed proportions as a check on the Table 5 weights.
    y = [r[3]/r[0] for r in DATA]
    w = [r[0]/(p*(1-p)) for p,r in zip(y, DATA)]
    fixed = sum(p*a for p,a in zip(y,w))/sum(w)
    q = sum(a*(p-fixed)**2 for p,a in zip(y,w))
    df = len(DATA)-1
    tau2 = max(0, (q-df)/(sum(w)-sum(a*a for a in w)/sum(w)))
    u = [1/(1/a+tau2) for a in w]
    for label, weights, expected in [('fixed',w,[52.1,1.8,29.9,13.5,2.6]),
                                     ('random',u,[25.5,12.1,24.8,22.9,14.6])]:
        assert [round(a/sum(weights)*100,1) for a in weights] == expected
        mean = sum(p*a for p,a in zip(y,weights))/sum(weights)
        print(label, 'percent and bounds', *(round(100*(mean+c/sqrt(sum(weights))),1)
                                            for c in (0,-1.959964,1.959964)))
    print('Figure 4 I² (%)', round(100*(1-df/q),2))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    assert list(map(sum, zip(*DATA))) == [4412, 1615, 2864, 2836]
    print('Figure 4 percentages', *(round(100*r[3]/r[0], 2) for r in DATA))
    print('Numerators, OR, limits, P for effect, Q, I² (%), P for heterogeneity')
    for col in [2,3]:
        values = pool(col)
        print(['Table 1', 'Figure 4'][col-2], *(f'{v:.7g}' for v in values))
        if col == 2:
            assert [round(x, 3) for x in values[:3]] == [2.214, 1.292, 3.795]
            assert round(values[5], 2) == 96.44
    proportions()
