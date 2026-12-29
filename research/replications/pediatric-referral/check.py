"""Recalculate the printed referral estimates and test aggregate counterexamples."""
import argparse
import csv
import hashlib
import xml.etree.ElementTree as ET
from itertools import combinations
from math import erfc, exp, log, sqrt
from pathlib import Path
from statistics import NormalDist

SHA = '11499995ee7ffdd969bb4bb842adfc1c67e9da61cd4f1ba781f76c030ebb269b'
Z = NormalDist().inv_cdf(.975)
# Table 2 XML row, comparison, coefficient, SE, adjusted odds ratio, limits and P.
PRINTED = [
    (4, 'Female', '-.36 .20 .70 .48 1.03 .07'),
    (7, 'Age 6–12', '.66 .24 1.93 1.21 3.08 .006'),
    (8, 'Age 13–18', '2.36 .25 10.61 6.53 17.24 .001'),
    (11, 'Black', '.60 .48 1.82 .71 4.71 .21'),
    (12, 'Multiracial or other', '.56 .53 1.74 .61 4.96 .30'),
    (15, 'Public insurance', '-.14 .22 .87 .57 1.33 .52'),
    (16, 'Self-pay', '-.94 .64 .39 .11 1.36 .14'),
    (19, 'Previous controller medication', '.42 .28 1.53 .89 2.63 .13'),
    (22, '1–2 prior visits', '.47 .32 1.60 .85 3.01 .14'),
    (23, 'At least 3 prior visits', '.65 .33 1.91 1.01 3.62 .05'),
    (26, 'Any prior hospitalization', '.91 .28 1.34 .77 2.30 .29'),
]


def verify(raw):
    assert hashlib.sha256(raw).hexdigest() == SHA
    first, second = ET.fromstring(raw).findall('.//table-wrap')

    def cells(table, n):
        row = table.findall('.//tr')[n-1]
        return [' '.join(''.join(c.itertext()).split()).replace('−', '-') for c in row]

    for i, _, values in PRINTED:
        assert ' '.join(cells(second, i)[1:]).replace(',', '') == values
    assert not ET.fromstring(raw).findall('.//fig')
    assert cells(second, 6)[0] == '1 – 5 (Reference)'
    assert [i for i, _, _ in PRINTED
            if second.findall('.//tr')[i-1].find('.//bold') is not None] == [7, 8, 23]
    assert cells(first, 22)[1:] == ['1264 (56%)', '97 (69%)', '901 (42%)']
    assert cells(first, 23)[1:] == ['44 (44%)', '43 (31%)', '1222 (58%)']
    for i, expected in [(3, ['6.3 ± 4.3', '10.2 ± 4.5', '6.1 ± 4.2']),
                        (27, ['3.5 ± 5.5', '6.5 ± 6.6', '3.1 ± 5.4']),
                        (28, ['1.1 ± 2.2', '1.7 ± 2.2', '1.1 ± 2.2']),
                        (30, ['NA', '0.59 ± 1.2', '0.79 ± 1.3'])]:
        assert cells(first, i)[1:] == expected


def bounds(value):
    half = 0.5 * 10 ** -len(value.split('.')[1])
    return float(value)-half, float(value)+half


def p_range(values, omit_beta=False, critical=Z):
    # Each pair of limits defines two half-planes in (coefficient, SE).
    constraints = []
    for j, (x, y) in enumerate([(1, 0), (0, 1), (1, 0), (1, -critical), (1, critical)]):
        if j == 0 and omit_beta:
            continue
        lo, hi = bounds(values[j])
        if j >= 2:
            lo, hi = log(lo), log(hi)
        constraints.extend([(x, y, hi), (-x, -y, -lo)])
    probabilities = []
    for (a, b, c), (d, e, f) in combinations(constraints, 2):
        det = a*e - b*d
        if not det:
            continue
        beta, se = (c*e-b*f)/det, (a*f-c*d)/det
        if se > 0 and all(x*beta+y*se <= k+1e-12 for x, y, k in constraints):
            probabilities.append(erfc(abs(beta/se)/sqrt(2)))
    if probabilities:
        return min(probabilities), max(probabilities)
    return None


def fmt(x):
    return '' if x is None else f'{x:.10g}'


def contrasts(out):
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['xml_row', 'comparison', 'beta', 'se', 'adjusted_or', 'lower', 'upper',
                     'printed_p', 'exp_beta', 'wald_p', 'joint_p_min', 'joint_p_max',
                     'all_fields_compatible', 'p_min_without_beta', 'p_max_without_beta'])
    for i, label, line in PRINTED:
        values = line.split()
        beta, se = map(float, values[:2])
        p0, p1 = bounds(values[-1])
        joint = p_range(values)
        without = p_range(values, omit_beta=True)
        feasible = joint is not None and joint[0] <= p1 and p0 <= joint[1]
        assert feasible == (i not in (8, 26))
        if i == 23:
            assert joint[0] < .047 < joint[1]
        if i == 26:
            assert joint is None and .295 < without[0] < without[1] < .305
            assert p_range(values, True, 1.96)[0] > .295
            largest_z = Z*log(.775*2.305)/log(2.305/.775)
            assert abs(erfc(largest_z/sqrt(2))-without[0]) < 1e-12
            assert round(exp(.2895-Z*.278), 2) == .77
            assert round(exp(.2895+Z*.278), 2) == 2.30
            assert round(exp(.2895), 2) == 1.34
            print('Hospitalization example P', erfc(.2895/.278/sqrt(2)))
        numbers = [exp(beta), erfc(abs(beta/se)/sqrt(2)), *(joint or [None, None])]
        writer.writerow([i, label, *values, *map(fmt, numbers), int(feasible), *map(fmt, without)])


def summarize(counts, frequency):
    n = sum(frequency)
    total = sum(x*f for x, f in zip(counts, frequency))
    squares = sum(x*x*f for x, f in zip(counts, frequency))
    return n, total/n, sqrt((squares-total**2/n)/(n-1))


def admissions():
    counts = [0, 1, 4, 5, 9]
    total = [1380, 531, 54, 212, 85]
    assert round(100*total[0]/sum(total)) == 61
    for yes in ([85, 3, 25, 27, 0], [76, 18, 10, 36, 0], [56, 43, 30, 6, 5]):
        no = [a-b for a, b in zip(total, yes)]
        assert min(no) >= 0
        for f, target in [(total, (2262, 1.1)), (yes, (140, 1.7)), (no, (2122, 1.1))]:
            n, mean, sd = summarize(counts, f)
            assert (n, round(mean, 1), round(sd, 1)) == (*target, 2.2)
        print('Illustrative crude OR', sum(yes[1:])*no[0]/(sum(no[1:])*yes[0]))


def visits():
    mean = (6.5*140 + 3.1*2122)/2262
    assert mean+.05 < 3.45
    print('Prior ED visit mean bounds', mean-.05, mean+.05)
    n, a, s = summarize(range(5), [112, 0, 2, 25, 1])
    m, b, t = summarize(range(5), [1540, 33, 14, 535, 0])
    assert (n, m, round(a, 2), round(b, 2), round(s, 1), round(t, 1)) == (140, 2122, .59, .79, 1.2, 1.3)
    df = n+m-2
    var = ((n-1)*s*s + (m-1)*t*t)/df
    stat = (b-a)/sqrt(var*(1/n+1/m))
    # Integrate Student's t for even degrees of freedom by the finite beta series.
    u = stat/sqrt(df+stat*stat)
    term = central = u
    for j in range(1, df//2):
        term *= (1-u*u)*(2*j-1)/(2*j)
        central += term
    assert (round(stat, 2), round(1-central, 2)) == (1.70, .09)
    print('Illustrative pooled t and two-sided P', stat, 1-central)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--xml', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.xml:
        verify(args.xml.read_bytes())
    admissions()
    visits()
    with args.out.open('w', encoding='utf-8', newline='') as stream:
        contrasts(stream)
