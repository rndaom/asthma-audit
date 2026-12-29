"""Check the printed odds ratios, interval limits and p values row by row."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
from hashlib import sha256
from math import erfc, log, sqrt
from pathlib import Path
from statistics import NormalDist
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
BOOK = 'babae9a42e3928d1a81d237c2ab3986413886b20704fa1f66a41e44344d30deb'
ARTICLE = '9da0bfe0178a0e4b4b1b48eb9f290c7fdd02e86812512334bdec48ffc757923a'
Z = NormalDist().inv_cdf(0.975)


def band(value):
    half = 0.5 * 10 ** -len(value.partition('.')[2])
    return float(value) - half, float(value) + half


def probability(a, b):
    # a and b are log limits. The log odds ratio is their mean.
    return erfc(Z * abs(a + b) / ((b - a) * sqrt(2)))


def extremes(row):
    # Intersect the rectangle of log limits with the permitted strip for their sum.
    left = list(map(log, band(row['lower'])))
    right = list(map(log, band(row['upper'])))
    sums = [2 * log(x) for x in band(row['odds_ratio'])]
    assert left[1] < right[0] and sums[0] * sums[1] > 0
    points = [(a, b) for a in left for b in right if sums[0] <= a + b <= sums[1]]
    for total in sums:
        points.extend((a, total - a) for a in left if right[0] <= total - a <= right[1])
        points.extend((total - b, b) for b in right if left[0] <= total - b <= left[1])
    # On each edge the ratio has fixed sign and is monotonic or constant.
    ps = [probability(a, b) for a, b in points]
    return min(ps), max(ps)


def compare(row, label, odds, interval, p):
    low, high = interval.replace(',', '').split('–')
    assert label.startswith(row['term'])
    assert [odds, low, high, p] == [row[k] for k in ('odds_ratio', 'lower', 'upper', 'p')]


def workbook(path, rows):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == BOOK
    sys.path.insert(0, str(HERE.parent))
    from static_cells import legacy
    sheet = legacy(raw)[1]
    assert sheet[2, 2] == 'Model 3' and sheet[2, 5] == 'Model 4'
    for r in rows:
        n = int(r['source'][4])
        c = 2 if r['model'] == '3' else 5
        assert r['source'] == (f'S2 B{n}:D{n}' if c == 2 else f'S2 E{n}:G{n}')
        compare(r, sheet[n, 1], str(sheet[n, c]), sheet[n, c + 1], str(sheet[n, c + 2]))
    print('Verified the nine S2 rows against the workbook')


def article(path, rows):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == ARTICLE
    root = ET.fromstring(raw)
    assert root.findtext('./front/article-meta/article-id[@pub-id-type="pmcid-ver"]') == 'PMC9066086.1'
    table = root.find('.//table-wrap[@id="T4"]')
    grid = [[' '.join(''.join(c.itertext()).split()) for c in tr] for tr in table.findall('.//tr')]
    assert grid[0] == ['Variable', 'Model 1', 'Model 2']
    source = [(m, cells[0], cells[c:c+3]) for cells in grid[2:-1]
              for m, c in [('1', 1), ('2', 4)] if cells[c] != '-']
    for r, (model, label, values) in zip(rows, source, strict=True):
        assert r['model'] == model
        compare(r, label, *values)
    print('Verified the eleven Table 4 rows against the article')


def main(args):
    with (HERE / 'rows.csv').open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    assert [r['model'] for r in rows] == ['3', '4'] * 4 + ['4'] + ['1', '2'] * 4 + ['2'] * 3
    assert len({(r['model'], r['term']) for r in rows}) == 20
    assert all(r['source'] == 'Table 4' for r in rows[9:])
    missed = []
    for r in rows:
        low, high = extremes(r)
        assert [f'{p:.9f}' for p in (low, high)] == [r['min_p'], r['max_p']]
        a, b = band(r['p'])
        ok = max(a, low) < min(b, high)
        assert r['direct_rounding'] == ('yes' if ok else 'no')
        if not ok:
            missed.append(r['source'])
    assert missed == ['S2 E8:G8']
    assert rows[8]['source'] == 'S2 E8:G8' and rows[8]['p'] == '0.07'
    for key, value in [('odds_ratio', sqrt(0.852 * 223)), ('lower', 0.852), ('upper', 223)]:
        a, b = band(rows[8][key])
        assert a < value < b
    p = probability(log(0.852), log(223))
    assert round(sqrt(0.852 * 223), 4) == 13.7839 and round(p, 5) == 0.06472
    mid = Decimal(str(p)).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)
    assert mid == Decimal('0.065')
    assert mid.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) == Decimal('0.07')
    assert mid.quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN) == Decimal('0.06')
    print('Direct rounding compatible for 8/9 S2 rows and 11/11 Table 4 rows')
    print('S2 E8:G8 is compatible with rounding p twice')
    if args.workbook:
        workbook(args.workbook, rows[:9])
    if args.article:
        article(args.article, rows[9:])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path)
    parser.add_argument('--article', type=Path)
    if not __debug__:
        parser.error('Enable assertions')
    main(parser.parse_args())
