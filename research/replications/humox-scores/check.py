"""Bounds on within-child mean differences from the HUMOX summaries."""
import argparse
import csv
from hashlib import sha256
from math import sqrt
from pathlib import Path
from urllib.request import urlopen
import xml.etree.ElementTree as ET

SOURCE = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC8812987.1/PMC8812987.1.xml'
DIGEST = 'cfa11964230a5fee4814dc83a188f10d497e90438570dda47cf001c971611b10'
# n, mean, SD followed at each visit by change, lower and upper limits.
ARMS = [
    ('Heated humidified O2', 25, (24, 5.88, 1.10), [
        (21, 5.67, 1.4, -0.3, -0.8, 0.3),
        (18, 5.17, 0.79, -0.8, -1.4, -0.3),
        (17, 5.06, 1.14, -0.9, -1.7, -0.2),
        (12, 4.67, 0.89, -1.5, -2.3, -0.7),
        (6, 3.00, 1.53, -2.0, -3.5, -0.5)]),
    ('Cold humidified O2', 21, (19, 5.79, 0.80), [
        (14, 5.29, 1.2, -0.4, -1.0, 0.3),
        (11, 5.73, 1.42, 0.0, -1.0, 1.0),
        (9, 9.00, 1.27, -0.2, -1.8, 1.4),
        (8, 4.00, 1.20, -1.8, -3.0, -0.5),
        (5, 3.80, 1.30, -2.0, -3.8, -0.2)]),
    ('Standard O2 therapy', 20, (18, 6.11, 1.20), [
        (20, 5.41, 1.28, 0.6, -1.2, 0.0),
        (15, 5.20, 1.66, -0.6, -1.2, -0.1),
        (10, 4.20, 1.48, -1.7, -2.7, -0.7),
        (10, 4.30, 1.89, -1.8, -3.4, -0.2),
        (6, 3.83, 2.56, -2.7, -5.2, -0.1)]),
]


def verify(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('XML differs from the screened version')
    article = ET.fromstring(raw)
    abstract = ' '.join(''.join(article.find('.//abstract').itertext()).split())
    body = ' '.join(''.join(article.find('body').itertext()).split())
    if ('was 5.6 (14.3), 35.1 (28.2) and 32.7 (20.1)' not in abstract
            or '35.1 (28.2) hours, 32.7 (20.1) hours and 25.6 (14.3)' not in body):
        raise ValueError('Check reported step-down times')
    first, second = article.findall('.//table-wrap')
    caption = ''.join(first.find('caption').itertext())
    rows = [[' '.join(''.join(c.itertext()).split()) for c in row] for row in second.findall('.//tr')]
    for (arm, total, (n, mean, sd), visits), row in zip(ARMS, rows[1:], strict=True):
        expected = [arm, f'N = {n}{mean:.2f} ({sd:.2f})']
        for n, mean, sd, change, low, high in visits:
            digits = 1 if len(expected) == 2 and total != 20 else 2
            expected += [f'N = {n}{mean:.2f} ({sd:.{digits}f})',
                         f'{change:.1f} ({low:.1f}, {high:.1f})']
        if row != expected or f'n = {total}' not in caption:
            raise ValueError('Check Tables 1 and 2')


def radius(n, sd, k, precision):
    # Using n rather than n-1 also covers SDs computed with divisor n.
    return 0.005 + (sd + precision) * sqrt((n - k) / k)


def calculate():
    for name, total, (n0, mean0, sd0), visits in ARMS:
        for hour, (n, mean, sd, change, low, high) in zip((2, 4, 6, 8, 12), visits, strict=True):
            for k in range(max(1, n + n0 - total), min(n, n0) + 1):
                width = radius(n0, sd0, k, 0.005)
                width += radius(n, sd, k, 0.05 if hour == 2 and total != 20 else 0.005)
                lower, upper = mean - mean0 - width, mean - mean0 + width
                outside = lower > change + 0.05 or upper < change - 0.05
                yield [name, hour, k, f'{lower:.6f}', f'{upper:.6f}', change, low, high,
                       int(outside), int(change < low - 0.1 or change > high + 0.1)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--online', action='store_true')
    args = parser.parse_args()
    if args.online:
        with urlopen(SOURCE, timeout=30) as response:
            verify(response.read())
    with Path(__file__).with_name('bounds.csv').open('w', newline='') as stream:
        out = csv.writer(stream, lineterminator='\n')
        out.writerow(['arm', 'hour', 'pairs', 'lower', 'upper', 'printed_change', 'ci_low',
                      'ci_high', 'outside_bounds', 'outside_ci'])
        out.writerows(calculate())
