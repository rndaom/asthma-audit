"""Check the citation inventory, adjusted conversions and Figure S7 lag-four pool."""
import argparse
import csv
import hashlib
import io
import math
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
WORKBOOK_SHA = '78c1b564aa56ada8ded93ad7f76e632d3b16cc3ebc9df804199e3f39288f53f3'
VALUES = ['change_pct', 'low_pct', 'high_pct']


def read(name):
    with (HERE / name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def check_workbook(path, estimates):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != WORKBOOK_SHA:
        raise ValueError('Expected the archived EHP5312 supplement')
    with ZipFile(io.BytesIO(raw)) as outer:
        data = outer.read('Supplemental Excel File.xlsx')
    with ZipFile(io.BytesIO(data)) as book:
        sheets = ET.fromstring(book.read('xl/workbook.xml')).findall('.//{*}sheet')
        assert sheets[7].get('name') == 'Excel Table S7'
        sheet = ET.fromstring(book.read('xl/worksheets/sheet8.xml'))
        strings = [''.join(s.itertext()) for s in ET.fromstring(book.read('xl/sharedStrings.xml'))]
    cells = {}
    for cell in sheet.findall('.//{*}c'):
        value = cell.findtext('{*}v')
        if value is not None:
            cells[cell.get('r')] = strings[int(value)] if cell.get('t') == 's' else value
    selected = {key[1:] for key, value in cells.items() if key.startswith('F') and
                (value.startswith('Nakamura') or
                 (cells.get('A' + key[1:]) == 'Asthma' and cells.get('C' + key[1:]) == '4'))}
    assert selected == {row['s7_row'] for row in estimates}
    for row in estimates:
        n = row['s7_row']
        assert [cells[col + n] for col in 'ACFDE'] == [
            row[k] for k in ('outcome', 'lag', 'study', 'hospital_admission', 'visit')]
        for col, key in zip('IJK', VALUES):
            assert math.isclose(float(cells[col + n]), float(row[key]), abs_tol=1e-10)


def pool(rows):
    # DerSimonian–Laird random effects on the log scale.
    logs = [[math.log1p(float(row[key]) / 100) for key in VALUES] for row in rows]
    effects = [y for y, _, _ in logs]
    weights = [(3.92 / (hi - lo)) ** 2 for _, lo, hi in logs]

    def mean(w):
        return sum(y * v for y, v in zip(effects, w)) / sum(w)

    fixed = mean(weights)
    q = sum(w * (y - fixed) ** 2 for w, y in zip(weights, effects))
    df = len(effects) - 1
    c = sum(weights) - sum(w * w for w in weights) / sum(weights)
    tau2 = max(0, (q - df) / c)
    random_weights = [1 / (1 / w + tau2) for w in weights]
    estimate = mean(random_weights)
    margin = 1.95996398454 / math.sqrt(sum(random_weights))
    percent = [100 * math.expm1(x) for x in (estimate, estimate - margin, estimate + margin)]
    return percent, 100 * max(0, 1 - df / q)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workbook', type=Path, help='Original ZIP containing Excel Table S7')
    args = parser.parse_args()
    inventory = read('inventory.csv')
    assert len(inventory) == len({r['pmid'] for r in inventory}) == 24
    assert sum('epmc' in r['index'] for r in inventory) == 23
    assert sum('pubmed' in r['index'] for r in inventory) == 18
    assert sum(r['access'] == 'Abstract only' for r in inventory) == 5
    assert sum(r['use'] == 'Context' for r in inventory) == 16
    estimates = read('estimates.csv')
    if args.workbook:
        check_workbook(args.workbook, estimates)
    source = {(int(r['table']), r['lag']): r for r in read('../intervals.csv')
              if r['adjustment'] == 'base'}
    matches = set()
    for row in estimates:
        if not row['study'].startswith('Nakamura'):
            continue
        table = {'Asthma': 3, 'Respiratory disease': 4}[row['outcome']]
        key = table, 'Lag ' + row['lag']
        original = source[key]
        for col, name in zip(VALUES, ('odds_ratio', 'low', 'high')):
            assert math.isclose(100 * (float(original[name]) - 1), float(row[col]), abs_tol=1e-9)
        matches.add(key)
    assert matches == {(t, f'Lag {i}') for t in (3, 4) for i in range(6)}
    rows = [r for r in estimates if r['outcome'] == 'Asthma' and r['lag'] == '4']
    assert [r['s7_row'] for r in rows] == ['29', '30', '31', '32']
    percent, i2 = pool(rows)
    assert [round(x, 2) for x in percent] == [10.29, -0.29, 21.98]
    assert round(i2, 1) == 65.3
    print('24 citing records, 12 matching estimates, 4 inputs to the lag-four pool')
    print('Percent change, 95% limits and I-squared (%)', *percent, i2)


if __name__ == '__main__':
    main()
