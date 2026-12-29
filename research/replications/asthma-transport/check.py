"""Reconcile published survey weights, proportions and univariate odds ratios."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).parent
SOURCE = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC10436788.1/PMC10436788.1.xml'
DIGEST = '76542b6b70c110aa853a96dc8e6c99d52f4db082676bc9d243b3a7aa74b8ff74'
TOTALS = (602569, 4723797, 5326366)
REFERENCES = [(4, 6, 5), (8, 11, 10), (13, 16, 14), (18, 21, 19), (23, 25, 25), (27, 29, 28)]


def extract(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('XML differs from the screened version')
    tables = ET.fromstring(raw).findall('.//table-wrap')
    for table in (2, 3):
        source = tables[table-1]
        for i, row in enumerate(source.findall('.//tr'), 1):
            cells = [' '.join(''.join(c.itertext()).split()).replace(',', '') for c in row]
            if i == 1:
                if any(str(n) not in cell for n, cell in zip(TOTALS, cells[1:4])):
                    raise ValueError('Check visit totals')
            elif cells[1] and (table == 2 or i in (3, 4)):
                values = [v for text in cells[1:4] for v in re.findall(r'\d+(?:\.\d+)?', text)]
                ratio = re.findall(r'\d+(?:\.\d+)?', cells[4])
                if len(values) != 6 or len(ratio) not in (0, 3):
                    raise ValueError(f'Check table {table} row {i}')
                yield [str(table), str(i), *values, *(ratio or ['', '', ''])]


def rounding(text):
    return 0.5 * 10**(-len(text.partition('.')[2]))


def calculate(rows):
    groups = {(t, int(i)): (int(a), int(b)) for t, i, a, _, b, *_ in rows}
    for t, i, a, pa, b, pb, n, pn, ratio, low, high in rows:
        i, a, b, n = map(int, (i, a, b, n))
        percentages = [100*k/d for k, d in zip((a, b, n), TOTALS)]
        issues = []
        for name, reported, value, denom in zip(('ems', 'other', 'total'), (pa, pb, pn),
                                                  percentages, TOTALS):
            if abs(value - float(reported)) > rounding(reported) + 100/denom:
                issues.append(name)
        computed = outside = match = ''
        if ratio:
            if t == '3':
                c, d = groups[t, 3]
            elif i >= 31:
                c, d = TOTALS[0] - a, TOTALS[1] - b
            else:
                ref = next(r for start, end, r in REFERENCES if start <= i <= end)
                c, d = groups[t, ref]
            computed = f'{a*d/(b*c):.7f}'
            match = int(abs(a*d/(b*c) - float(ratio)) <= rounding(ratio))
            outside = int(not float(low) <= float(ratio) <= float(high))
        yield [t, i, a+b-n, *(f'{v:.6f}' for v in percentages), '|'.join(issues),
               computed, match, outside]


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
        writer.writerow(['table', 'row', 'sum_minus_total', 'ems_pct', 'other_pct',
                         'total_pct', 'pct_mismatch', 'calculated_or', 'or_match', 'outside_interval'])
        writer.writerows(calculate(rows))
