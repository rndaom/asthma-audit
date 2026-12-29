"""Check BREATHE Tables 1, 3, 5 and S2–S4 against review Figure E2 and Table E9."""
from math import asin, copysign, cos, erfc, sin, sqrt
from statistics import NormalDist, harmonic_mean

from check import ROWS

# Supplementary Figure E2, in plot order. Each pair gives the NEA count and total.
STUDIES = [(193, 303), (766, 922), (535, 645), (16, 27),
           (48, 94), (22, 31), (46, 67), (13, 20)]


def agreement(a, b, c, d):
    n = a + b + c + d
    kappa = 2*(a*d-b*c) / ((a+b)*(b+d) + (a+c)*(c+d))
    chi = n*(a*d-b*c)**2 / ((a+b)*(a+c)*(b+d)*(c+d))
    return kappa, erfc(sqrt(chi/2))


def threshold_tables(ns, positives):
    neither, both, sputum, blood = ns
    x, y, z, w = positives
    return ((both, sputum, blood, neither),
            (y+z, both+sputum-y-z, x+w, neither+blood-x-w))


def pool(studies, check_weights=False):
    # Freeman–Tukey double arcsine, DerSimonian–Laird between-study variance.
    effects = [asin(sqrt(k/(n+1))) + asin(sqrt((k+1)/(n+1))) for k, n in studies]
    fixed = [n+0.5 for _, n in studies]

    def mean(weights):
        return sum(t*w for t, w in zip(effects, weights)) / sum(weights)

    m = mean(fixed)
    q = sum(w*(t-m)**2 for t, w in zip(effects, fixed))
    df = len(fixed)-1
    tau2 = max(0, (q-df)/(sum(fixed)-sum(w*w for w in fixed)/sum(fixed)))
    weights = [1/(1/w+tau2) for w in fixed]
    if check_weights:
        observed = [round(100*w/sum(weights), 2) for w in weights]
        assert observed == [14.79, 15.31, 15.20, 9.81, 13.30, 10.30, 12.57, 8.71]
    center = mean(weights)
    margin = NormalDist().inv_cdf(0.975)/sqrt(sum(weights))
    size = harmonic_mean(n for _, n in studies)

    def inverse(t):
        s = sin(t)
        return 50*(1-copysign(sqrt(1-(s+(s-1/s)/size)**2), cos(t)))

    return [inverse(t) for t in (center, center-margin, center+margin)] + [
        100*max(0, 1-df/q), 100*weights[0]/sum(weights)]


if __name__ == '__main__':
    # Table S2 compared with Tables 1 and 3.
    control_groups = [(16, 153), (45, 266)]
    positives = sum(k for k, _ in control_groups)
    omitted = 421 - sum(n for _, n in control_groups)
    maximum = positives + omitted
    assert maximum == 63 < 139
    assert 46+36+29+26 == 137 and 5+29 == 34
    print('Table S2 mild to moderate, positives and upper bound', positives, maximum)
    tables = [threshold_tables(ns, pos) for _, level, ns, pos, *_ in ROWS if level == 25]
    severe, mild = tables
    assert severe[0] == (21, 16, 8, 28) and mild[0] == (42, 64, 36, 149)
    assert mild[1][0]+mild[1][2] == 95 > maximum
    combined = [tuple(a+b for a, b in zip(s, m)) for s, m in zip(severe, mild)]
    for label, cells, expected in [
            ('Mild to moderate', mild, [(0.21, 0.0002), (0.20, 0.0005)]),
            ('Severe', severe, [(0.34, 0.003), (0.34, 0.003)]),
            ('Combined', combined, [(0.25, 0), (0.24, 0)])]:
        for marker, row, (k, p) in zip(('Blood', 'FeNO'), cells, expected):
            value, prob = agreement(*row)
            assert round(value, 2) == k
            assert round(prob, 3 if label == 'Severe' else 4) == p
            print(label, marker, row, f'kappa={value:.6f} P={prob:.8g}')
    assert STUDIES[0] == (303-110, 303) and sum(n for _, n in STUDIES) == 2109
    results = [round(v, 2) for v in pool(STUDIES, check_weights=True)]
    assert results == [69.68, 60.34, 78.30, 92.81, 14.79]
    print('Prevalence, limits, I-squared and BREATHE weight (%)', results)

    # Cowan, treatment phase. Table E7 lists four subtypes. Table E8 uses two.
    subtypes = (37, 5, 43, 3)
    assert sum(subtypes) == 88 and 37+51 == 88
    assert [round(100*x/94) for x in subtypes] == [39, 5, 46, 3]
    assert [round(100*x/88) for x in (37, 51)] == [42, 58]
    for cases, expected in [(5+43, [70.22, 61.27, 78.47]), (51, [70.71, 62.06, 78.68])]:
        scenario = STUDIES.copy()
        scenario[4] = (cases, 88)
        revised = pool(scenario)
        estimate = [round(v, 2) for v in revised[:3]]
        assert estimate == expected
        change = revised[0] - pool(STUDIES)[0]
        print(f'Cowan {cases}/88 sensitivity (%)', estimate, f'change {change:+.2f} pp')
