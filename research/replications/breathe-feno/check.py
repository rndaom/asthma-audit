"""Check the threshold comparisons in Table 5 of PMC10026007."""
import argparse
import csv
from hashlib import sha256
from itertools import product
from math import comb, erfc, exp, log, pi, prod, sqrt
from pathlib import Path
from urllib.request import urlopen
import xml.etree.ElementTree as ET

XML = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC10026007.1/PMC10026007.1.xml'
DIGEST = '96f419d8d5da4523cefd7072ad22d2785b33028be375da529aaf5b866bf3e29b'
# Order within each severity group follows Table 5, columns 2–5 and 7–10.
ROWS = [
    ('severe', 25, [28, 21, 16, 8], [5, 16, 5, 3], [18, 76, 31, 38], '0.0004'),
    ('severe', 50, [28, 21, 14, 8], [0, 10, 2, 3], [0, 48, 14, 13], '<0.0001'),
    ('mild-moderate', 25, [149, 42, 64, 36], [34, 25, 23, 13], [23, 60, 36, 36], '<0.0001'),
    ('mild-moderate', 50, [149, 40, 64, 36], [11, 17, 14, 7], [7, 39, 22, 19], '<0.0001'),
]


def verify(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('XML differs from the screened version')
    table = ET.fromstring(raw).findall('.//table-wrap')[4]
    rows = [[''.join(cell.itertext()).strip() for cell in tr] for tr in table.findall('.//tr')]
    for group, level, ns, counts, percents, reported in ROWS:
        j = 1 if group == 'severe' else 6
        row = rows[23 if level == 25 else 24]
        expected = [f'{k}/{n} ({p}%)' for n, k, p in zip(ns, counts, percents)]
        if (row[j:j+4] != expected or not row[j+4].startswith(reported)
                or (level == 25 and list(map(int, rows[2][j:j+4])) != ns)):
            raise ValueError('Check transcription against Table 5')
    if rows[22][4] != '17 (7–39)':
        raise ValueError('Check severe blood-only quartiles')


def fisher(ns, x):
    m = sum(x)
    limit = prod(comb(n, k) for n, k in zip(ns, x))
    tail = total = 0
    for a, b, c in product(*(range(min(m, n) + 1) for n in ns[:3])):
        d = m - a - b - c
        if 0 <= d <= ns[3]:
            w = prod(comb(n, k) for n, k in zip(ns, [a, b, c, d]))
            total += w
            if w <= limit:
                tail += w
    if total != comb(sum(ns), m):
        raise ValueError('Incorrect distribution total')
    return tail / total


def chi_square(ns, x, likelihood=False):
    p = sum(x) / sum(ns)
    if likelihood:
        z = 2 * sum(k * log(k / (n*p)) + (n-k) * log((n-k) / (n*(1-p)))
                    for n, k in zip(ns, x))
    else:
        z = sum((k - p*n)**2 / (n*p*(1-p)) for n, k in zip(ns, x))
    # Upper tail for three degrees of freedom.
    return erfc(sqrt(z/2)) + sqrt(2*z/pi) * exp(-z/2)


def run(path):
    with path.open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['severity', 'threshold_ppb', 'scenario', 'counts', 'denominators',
                    'test', 'published_p', 'recalculated_p', 'below_0.0001'])
        for group, level, ns, x, percents, reported in ROWS:
            severe = group == 'severe'
            scenarios = [('printed', ns, x)]
            if level == 50 and severe:
                scenarios += [('header totals', [28, 21, 16, 8], x),
                              ('one blood-only positive', ns, [0, 10, 2, 1]),
                              ('both changes', [28, 21, 16, 8], [0, 10, 2, 1])]
            if level == 50 and not severe:
                scenarios += [('header totals', [149, 42, 64, 36], x),
                              ('16 of 41', [149, 41, 64, 36], [11, 16, 14, 7])]
            for label, sizes, cases in scenarios:
                tests = [('Fisher', fisher(sizes, cases))] if severe else [
                    ('Pearson', chi_square(sizes, cases)),
                    ('likelihood ratio', chi_square(sizes, cases, True))]
                for test, value in tests:
                    w.writerow([group, level, label, '|'.join(map(str, cases)),
                                '|'.join(map(str, sizes)), test, reported,
                                f'{value:.10g}', int(value < 0.0001)])
            for k, n, p in zip(x, ns, percents):
                if (200*k+n)//(2*n) != p:
                    print(group, level, f'{k}/{n}', f'{100*k/n:.3f}%', 'printed', f'{p}%')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--online', action='store_true', help='check the versioned source table')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.online:
        with urlopen(XML, timeout=30) as response:
            verify(response.read(12_000_001))
    run(args.out)
