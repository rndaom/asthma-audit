"""Check two-group summaries in PMC7212209, Tables I–III."""
from math import atan2, comb, cos, erfc, exp, fsum, lgamma, pi, sqrt

# Table and row counting from the first header, then counts in table order.
BINARY = [
    ('I.2', 63, 51, '.284'),
    ('II.9', 60, 12, '.001'),
    ('II.10', 60, 3, '.001'),
    ('II.11', 21, 3, '.023'),
    ('II.12', 36, 12, '.020'),
    ('II.14', 27, 39, '.284'),
    ('II.15', 15, 9, '.448'),
    ('II.16', 27, 3, '.006'),
    ('III.5', 33, 27, '.57'),
]

# Mean and SD in each column, then the printed P entry.
MEANS = [
    ('I.3', 3.33, 2.96, 2.52, 1.68, '.194'),
    ('II.2', -.04, .21, .19, .44, '.045'),
    ('II.3', 743.85, 236.27, 657.95, 203.98, '.137'),
    ('II.4', 2.43, 1.17, 2.75, 4.39, '.704'),
    ('II.5', 5.36, 1.00, 2.60, .74, '.001'),
    ('II.6', 4.26, 1.61, 1.73, 1.32, '.001'),
    ('II.7', 13.26, 4.55, 8.60, 4.81, '.001'),
    ('III.2', 7.33, 5.11, 4.50, 4.59, '.028'),
    ('III.3', 6.77, 5.11, 5.17, 5.75, '2.25'),
    ('III.4', 11.83, 3.24, 12.80, 6.93, '.491'),
]


def counts(a, b, n):
    k = a + b
    def pearson(diff):
        return erfc(diff * sqrt(n / (k * (2*n-k))))
    ways = {j: comb(n, j) * comb(n, k-j)
            for j in range(max(0, k-n), min(n, k)+1)}
    fisher = sum(v for v in ways.values() if v <= ways[a]) / comb(2*n, k)
    return pearson(abs(a-b)), pearson(max(0, abs(a-b)-1)), fisher


def tail(t, df):
    # Integrate the two Student tails by Simpson quadrature, x = sqrt(df) tan(theta).
    start = atan2(t, sqrt(df))
    h = (pi/2 - start)/2048
    c = exp(lgamma((df+1)/2) - lgamma(df/2)) / sqrt(pi)
    mass = fsum((1 if j in (0, 2048) else 4 if j % 2 else 2)
                * cos(start+j*h)**(df-1) for j in range(2049))
    return 2*c*h*mass/3


def means(a, s, b, u, n):
    total = s*s + u*u
    t = abs(a-b) * sqrt(n/total)
    pooled = 2*n-2
    welch = (n-1)*total**2/(s**4+u**4)
    low = (abs(a-b)+.01) * sqrt(n/((s-.005)**2+(u-.005)**2))
    high = max(0, abs(a-b)-.01) * sqrt(n/((s+.005)**2+(u+.005)**2))
    return tail(t, pooled), tail(t, welch), tail(low, pooled), tail(high, pooled)


def main():
    print('Row, printed P, then Pearson, Yates and Fisher for 90 and for 30 per group')
    matches = []
    for row, a, b, printed in BINARY:
        assert a % 3 == b % 3 == 0
        p, q = counts(a, b, 90), counts(a//3, b//3, 30)
        if round(q[0], 3) == float(printed):
            matches.append(row)
        print(row, printed, *(f'{v:.7g}' for v in p+q))
    print('Row, printed P, then pooled, Welch and pooled rounding bounds for 90 and for 30')
    compatible = []
    for row, a, s, b, u, printed in MEANS:
        p, q = means(a, s, b, u, 90), means(a, s, b, u, 30)
        print(row, printed, *(f'{v:.7g}' for v in p+q))
        if row == 'III.3':
            assert p[2] < .05 < p[3] and round(p[0], 6) == .050019
            assert round(q[0], 3) == .259
        elif q[2] < float(printed)+.0005 and q[3] > float(printed)-.0005:
            compatible.append(row)
        assert not (p[2] < float(printed)+.0005 and p[3] > float(printed)-.0005)
    assert matches == ['I.2', 'II.11', 'II.12', 'II.14', 'II.15', 'II.16']
    assert compatible == ['I.3', 'II.3', 'II.4', 'III.2', 'III.4']
    assert round(counts(7, 1, 30)[2], 5) == .05231
    assert round(counts(7, 1, 30)[0], 5) == .02269


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
