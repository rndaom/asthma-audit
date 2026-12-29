"""Aggregate checks of Tables 2, 4 and 6 in retracted article PMC9957635."""
import argparse
import csv
from hashlib import sha256
from math import comb, erfc, exp, sqrt
from pathlib import Path
from urllib.request import urlopen
import xml.etree.ElementTree as ET

URL = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC9957635.1/PMC9957635.1.xml'
SHA = 'a95f083cb8762928daefe299e35e828fae194fa3d2c1401a947e9c79695e49ec'
# Table 2 compares each category with all other categories in each group.
OUTCOMES = [('first category', 28, 17, 7.665), ('second category', 17, 19, 7.132),
            ('third category', 4, 13, 8.574), ('first two combined', 45, 36, 7.636)]
# Table 4 row, factor, first category poor/good, second category poor/good, chi-square, P.
FACTORS = [
    (3, 'age', 22, 25, 21, 30, .135, '0.082'),
    (6, 'sex', 23, 27, 20, 28, .374, '0.073'),
    (9, 'height', 25, 30, 18, 25, .381, '0.072'),
    (12, 'body mass', 18, 24, 25, 31, .533, '0.064'),
    (15, 'family history', 27, 14, 16, 41, 9.872, '<0.001'),
    (18, 'recurrent infections', 38, 13, 6, 41, 8.665, '<0.001'),
    (21, 'allergy history', 30, 15, 3, 40, 8.724, '<0.001'),
    (24, 'birth', 25, 32, 18, 23, .773, '0.052'),
    (27, 'feeding', 26, 32, 17, 23, .124, '0.087'),
]
REGRESSION = [(1.434, 1.238, 7.576, .117), (1.719, 1.108, 8.446, .082),
              (1.553, 1.221, 8.764, .089)]


def verify(raw):
    if sha256(raw).hexdigest() != SHA:
        raise ValueError('Source XML has changed')
    tables = [[[''.join(''.join(c.itertext()).split()) for c in tr] for tr in tab.findall('.//tr')]
              for tab in ET.fromstring(raw).findall('.//table-wrap')]
    t2, t4, t5, t6 = tables[1], tables[3], tables[4], tables[5]
    for i, (_, a, c, stat) in enumerate(OUTCOMES, 2):
        if ([int(r[i].split('(')[0]) for r in t2[1:3]] != [a, c]
                or [r[1] for r in t2[1:3]] != ['49', '49']
                or float(t2[3][i]) != stat or t2[4][i] != '<0.001'):
            raise ValueError('Table 2 mismatch')
    if [tables[2][i][0] for i in (1, 5)] != ['Combinedgroup(n=45)', 'Singlegroup(n=45)']:
        raise ValueError('Table 3 group size mismatch')
    for j, _, a, b, c, d, stat, p in FACTORS:
        if ([int(r[i].split('(')[0]) for r in t4[j-1:j+1] for i in (1, 2, 3)]
                != [a+b, a, b, c+d, c, d] or float(t4[j-1][4]) != stat or t4[j-1][5] != p):
            raise ValueError('Table 4 mismatch')
    if [r[2].lower() for r in t5[1:]] != ['yes=1,no=2'] * 3 + ['bad=1,good=2']:
        raise ValueError('Table 5 coding mismatch')
    for r, expected in zip(t6[1:], REGRESSION, strict=True):
        if tuple(float(r[i]) for i in (1, 2, 3, 5)) != expected or r[4] != '<0.001':
            raise ValueError('Table 6 mismatch')


def tail(stat):
    return erfc(sqrt(stat / 2))


def compare(a, b, c, d, stat):
    n = a+b+c+d
    product = (a+b)*(c+d)*(a+c)*(b+d)
    chi = n * (a*d-b*c)**2 / product
    yates = n * max(0, abs(a*d-b*c) - n/2)**2 / product
    weights = [comb(a+b, i) * comb(c+d, a+c-i) for i in range(min(a+b, a+c)+1)]
    fisher = sum(w for w in weights if w <= weights[a]) / sum(weights)
    return [n, a+c, b+d, *(f'{x:.8g}' for x in (tail(stat), chi, tail(chi), tail(yates), fisher))]


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    overall = sum((a-c)**2/(a+c) for _, a, c, _ in OUTCOMES[:3])
    print(f'Table 2 overall Pearson chi-square {overall:.6f}, df 2, P {exp(-overall/2):.6f}')
    with (out / 'counts.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('table locator label a b c d printed_chi2 printed_p total first_column '
                   'second_column p_from_printed_chi2 pearson_chi2 pearson_p yates_p fisher_p'.split())
        for j, (label, a, c, stat) in enumerate(OUTCOMES, 3):
            data = [a, 49-a, c, 49-c, stat]
            w.writerow([2, f'column {j}', label, *data, '<0.001', *compare(*data)])
        for j, label, *data, p in FACTORS:
            w.writerow([4, f'rows {j}-{j+1}', label, *data, p, *compare(*data)])
    with (out / 'regression.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('row B SE printed_wald printed_OR printed_p exp_B exp_minus_B '
                   'wald_from_B_SE p_from_B_SE p_from_printed_wald'.split())
        for i, (b, se, wald, odds) in enumerate(REGRESSION, 2):
            z2 = (b/se)**2
            w.writerow([i, b, se, wald, odds, '<0.001',
                        *(f'{x:.8g}' for x in (exp(b), exp(-b), z2, tail(z2), tail(wald)))])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--online', action='store_true', help='verify the versioned article tables')
    args = parser.parse_args()
    if args.online:
        with urlopen(URL, timeout=30) as response:
            verify(response.read(12_000_001))
    run(args.out)
