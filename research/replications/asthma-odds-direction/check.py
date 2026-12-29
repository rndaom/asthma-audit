"""Check direct and reciprocal symmetry of published odds ratios and limits."""
import argparse
import csv
from hashlib import sha256
from math import erfc, log, sqrt
from pathlib import Path
import re
import time
from urllib.request import urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).parent
ARTICLES = [
    ('PMC10854120', 8, 'd42d1de65b49dea8ba8681da54674e1cae5fc27376d9e0eee899519f42c8b17e'),
    ('PMC5478625', 5, '70b5dde251a1107d865706baba73ef7c298313dc01d75ba68ee5e69a64a6ee23'),
]


def extract(raw, pmc, table, digest):
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'{pmc} differs from the screened version')
    source = ET.fromstring(raw).findall('.//table-wrap')[table-1]
    for i, row in enumerate(source.findall('.//tr'), 1):
        cells = [''.join(c.itertext()).strip() for c in row]
        if table == 8 and i > 1 and cells[1]:
            values = re.findall(r'\d+\.\d+', cells[1])
            yield [pmc, str(i), '2', *values, cells[2]]
        if table == 5 and i > 3 and len(cells) == 13:
            for j in range(1, 13, 2):
                limits = re.findall(r'\d+\.\d+', cells[j+1])
                yield [pmc, str(i), str(j+1), cells[j], *limits, '']


def verify(rows):
    fetched = []
    for pmc, table, digest in ARTICLES:
        if fetched:
            time.sleep(1.1)
        url = f'https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml'
        with urlopen(url, timeout=30) as response:
            fetched.extend(extract(response.read(), pmc, table, digest))
    if rows != fetched:
        raise ValueError('Check table transcription')


def bounds(value):
    half = 0.5 * 10**(-len(value.partition('.')[2]))
    return float(value) - half, float(value) + half


def calculate(row):
    pmc, i, j, point, low, high, p = row
    a, b = bounds(point)
    l0, l1 = bounds(low)
    h0, h1 = bounds(high)
    left, right = sqrt(l0*h0), sqrt(l1*h1)
    if not 0 < l1 < h0 or a <= 0:
        raise ValueError('Expected positive, separated limits')
    direct = a <= right and b >= left
    reciprocal = 1/b <= right and 1/a >= left
    lo, hi = float(low), float(high)
    mid = sqrt(lo*hi)
    se = log(hi/lo) / 3.92
    values = (mid, 1/mid, 1/hi, 1/lo, erfc(abs(log(mid)/se)/sqrt(2)))
    return [pmc, i, j, *(f'{x:.7f}' for x in values), int(direct), int(reciprocal),
            int(b < l0 or a > h1)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--online', action='store_true')
    args = parser.parse_args()
    with (ROOT / 'inputs.csv').open(newline='') as stream:
        rows = list(csv.reader(stream))[1:]
    if args.online:
        verify(rows)
    with (ROOT / 'results.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['pmcid', 'row', 'column', 'geometric_center', 'reciprocal_center',
                         'inverted_low', 'inverted_high', 'implied_wald_p', 'direct_possible',
                         'reciprocal_possible', 'outside_interval'])
        writer.writerows(map(calculate, rows))
