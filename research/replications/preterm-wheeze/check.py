"""Recalculate unadjusted measures for binary rows in Table 2 of PMC13293732."""
import argparse
import csv
from hashlib import sha256
from math import comb, erfc, exp, sqrt
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).parent
SOURCE = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13293732.1/PMC13293732.1.xml'
DIGEST = 'd64b1fcc190879738ba4b83b6e8c23ba8d52bfbdc76c19060e649d7e19865781'
RDS, CONTROL = 275, 250
N = RDS + CONTROL


def extract(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('XML differs from the screened version')
    rows = ET.fromstring(raw).findall('.//table-wrap')[1].findall('.//tr')
    for i, row in enumerate(rows, 1):
        cells = [' '.join(''.join(c.itertext()).split()) for c in row]
        if i == 1:
            if [int(re.search(r'\d+', c)[0]) for c in cells[1:4]] != [N, RDS, CONTROL]:
                raise ValueError('Check Table 2 denominators')
        elif len(cells) == 6 and re.match(r'\d', cells[4]):
            fields = re.findall(r'\d+(?:\.\d+)?', ' '.join(cells[1:]))
            if len(fields) != 10:
                raise ValueError(f'Check row {i}')
            yield [str(i), *fields]


def fisher(a, b):
    total = a + b

    def weight(k):
        return comb(RDS, k) * comb(CONTROL, total - k)

    masses = (weight(k) for k in range(max(0, total - CONTROL), min(total, RDS) + 1))
    threshold = weight(a)
    return sum(m for m in masses if m <= threshold) / comb(N, total)


def intervals(ratio, se):
    return ratio, ratio * exp(-1.96 * se), ratio * exp(1.96 * se)


def calculate(row):
    index, total, pct, a, pa, b, pb, ratio, lo, hi, p = map(float, row)
    index, a, b = int(index), int(a), int(b)
    if a + b != total:
        raise ValueError(f'Check counts on row {index}')
    c, d = RDS - a, CONTROL - b
    odds = a * d / (b * c)
    se = sqrt(1/a + 1/b + 1/c + 1/d)
    risk = (a / RDS) / (b / CONTROL)
    risk_se = sqrt(1/a - 1/RDS + 1/b - 1/CONTROL)
    chi2 = N * (a*d - b*c)**2 / (RDS * CONTROL * (a+b) * (c+d))
    pearson = erfc(sqrt(chi2 / 2))
    exact = fisher(a, b)
    percentages = (100*total/N, 100*a/RDS, 100*b/CONTROL)
    mismatches = [label for label, observed, expected in zip(
        ('total', 'RDS', 'control'), (pct, pa, pb), percentages)
        if abs(observed - expected) > 0.05000001]
    values = [*percentages, *intervals(odds, se), *intervals(1/odds, se),
              *intervals(risk, risk_se), pearson, exact]
    return [index, *(f'{x:.6f}' for x in values), '|'.join(mismatches),
            int(abs(1/odds - ratio) < 0.005), int(abs(pearson - p) < 0.0005),
            int(abs(exact - p) < 0.0005)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--online', action='store_true')
    args = parser.parse_args()
    with (ROOT / 'inputs.csv').open(newline='') as f:
        rows = list(csv.reader(f))[1:]
    if args.online:
        with urlopen(SOURCE, timeout=30) as response:
            if list(extract(response.read())) != rows:
                raise ValueError('Inputs differ from Table 2')
    with (ROOT / 'results.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['row', 'total_pct', 'rds_pct', 'control_pct', 'rds_or', 'rds_or_low',
                      'rds_or_high', 'control_or', 'control_or_low', 'control_or_high',
                      'rds_rr', 'rds_rr_low', 'rds_rr_high', 'pearson_p', 'fisher_p',
                      'percentage_mismatch', 'control_or_match', 'pearson_match', 'fisher_match'])
        out.writerows(map(calculate, rows))
