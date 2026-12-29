"""Audit reported response odds in Tables 2 and 3 of PMC7754267."""
import argparse
import csv
from hashlib import sha256
from math import erfc, log, sqrt
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).parent
SOURCE = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC7754267.1/PMC7754267.1.xml'
DIGEST = '800105b08232c64865a903ef78897170f1c1209d7af9daa6cc7c536df8ec7dd0'


def extract(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('XML differs from the screened version')
    for t, table in enumerate(ET.fromstring(raw).findall('.//table-wrap')[1:3], 2):
        for i, row in enumerate(table.findall('.//tr'), 1):
            cells = [' '.join(''.join(c.itertext()).split()) for c in row]
            if i > 1 and cells[1]:
                values = re.findall(r'−?\d+(?:\.\d+)?', cells[1])
                if len(values) != 3:
                    raise ValueError(f'Check table {t} row {i}')
                yield [str(t), str(i), *(v.replace('−', '-') for v in values), cells[2]]


def calculate(rows):
    for table, row, odds, low, high, reported in rows:
        alternatives = [('printed', float(high))]
        if (table, row) == ('2', '7'):
            alternatives.append(('remove_minus', -float(high)))
        if (table, row) == ('3', '10'):
            alternatives.append(('text_limit', 1.032))
        estimate, lower = float(odds), float(low)
        for label, upper in alternatives:
            if upper <= lower:
                yield [table, row, label, upper, 'invalid_limits', '', '', '']
                continue
            center = sqrt(lower * upper)
            se = log(upper / lower) / 3.92
            p_est = erfc(abs(log(estimate)/se)/sqrt(2))
            p_mid = erfc(abs(log(center)/se)/sqrt(2))
            status = 'inside' if lower <= estimate <= upper else 'outside'
            yield [table, row, label, upper, status, f'{center:.7f}', f'{p_est:.7f}', f'{p_mid:.7f}']


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--online', action='store_true')
    args = parser.parse_args()
    with (ROOT / 'inputs.csv').open(newline='') as stream:
        rows = list(csv.reader(stream))[1:]
    if args.online:
        with urlopen(SOURCE, timeout=30) as response:
            if rows != list(extract(response.read())):
                raise ValueError('Check Tables 2 and 3')
    with (ROOT / 'results.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['table', 'row', 'scenario', 'upper', 'estimate_position',
                         'geometric_center', 'p_at_estimate', 'p_at_center'])
        writer.writerows(calculate(rows))
