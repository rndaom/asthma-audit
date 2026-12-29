"""Reproduce aggregate checks for PMC5083323, including nonrectangular headings."""
import argparse
import csv
import hashlib
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCE = 'f8174847d36ff278e315fa0e5561e23d8d24b1687a98336a2a4fcd097247cfeb'
COLUMNS = ['table', 'row', 'column', 'lag', 'adjustment', 'odds_ratio', 'low', 'high']
EFFECT = re.compile(r'(\d+\.\d{3}) \((\d+\.\d{3})–(\d+\.\d{3})\)')
COVARIATES = ['base', 'SO2', 'NO2', 'Ox', 'SO2+NO2', 'SO2+Ox', 'NO2+Ox', 'spherical']


def text(element):
    return ' '.join(''.join(element.itertext()).split())


def read_xml(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError('Expected the PMC5083323.1 XML file')
    article = ET.fromstring(raw)
    tables = article.findall('.//table-wrap')
    assert len(tables) == 4
    counts = [[text(cell) for cell in row][-6:] for row in tables[0].iter('tr')]
    for section in ([7, 8], [10, 11, 12, 13], [15, 16, 17]):
        rows = [[int(s) for s in counts[n - 1]] for n in section]
        assert all(r[0] == sum(r[1:3]) and r[3] == sum(r[4:]) for r in rows)
        assert list(map(sum, zip(*rows))) == [756, 551, 205, 5421, 4070, 1351]
    humidity = [text(c) for c in list(tables[1].iter('tr'))[15]]
    assert humidity[:4] == ['Humidity, %', '321', '67.49', '13.3']
    assert humidity[7:10] == ['47', '67.2', '8.4'] and humidity[-1] == '0.56b'
    for where, values in [('front/article-meta/abstract', ('1.829', '1.179', '2.806')),
                          ('body', ('1.820', '1.179', '2.808'))]:
        passage = text(article.find(where))
        assert re.search(r'.{0,28}'.join(map(re.escape, values)), passage)
    results = []
    for table, wrapper in enumerate(tables[2:], 3):
        rows = list(wrapper.iter('tr'))
        assert rows[0][0].get('rowspan') == '4'
        assert [i for i, x in enumerate(rows[1]) if x.get('colspan') == 'NaN' and not text(x)] == [0, 3]
        assert [text(c) for c in rows[2]][1:7] == COVARIATES[1:7]
        assert len(rows[3]) == 8 and all(text(c) == 'OR (95% CI)' for c in rows[3])
        for n, r in enumerate(rows[4:], 5):
            if not text(r):
                continue
            assert len(r) == 9 and text(r[0]).startswith('Lag ')
            for column, cell in enumerate(r[1:], 2):
                parts = EFFECT.fullmatch(text(cell))
                if not parts:
                    raise ValueError((table, n, column))
                results.append([str(table), str(n), str(column), text(r[0]),
                                COVARIATES[column - 2], *parts.groups()])
    return results


def two_tail(t, df):
    # Only the short central interval is needed for these near-zero statistics.
    density_at_zero = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    step = abs(t) / 256
    values = [(1 + (j * step) ** 2 / df) ** (-(df + 1) / 2) for j in range(257)]
    integral = step / 3 * (values[0] + 4 * sum(values[1::2]) + 2 * sum(values[2:-1:2]) + values[-1])
    return 1 - 2 * density_at_zero * integral


def humidity_test():
    n, m = 321, 47
    for pooled in (True, False):
        def estimate(a, b, difference):
            if pooled:
                df = n + m - 2
                variance = ((n - 1) * a*a + (m - 1) * b*b) / df * (1/n + 1/m)
            else:
                v, w = a*a/n, b*b/m
                variance = v + w
                df = variance**2 / (v*v/(n - 1) + w*w/(m - 1))
            return difference / math.sqrt(variance), df
        t, df = estimate(13.3, 8.4, 67.49 - 67.2)
        largest, _ = estimate(13.25, 8.35, 67.495 - 67.15)
        # For a common absolute statistic the t reference has heavier tails than normal.
        lower = math.erfc(largest / math.sqrt(2))
        assert lower > 0.565
        print('Pooled' if pooled else 'Welch', f't={t:.6f}, df={df:.4f}, p={two_tail(t, df):.6f}, rounding floor={lower:.6f}')


def examine(rows):
    keys = set()
    for table, line, col, lag, adjustment, o, lo, hi in rows:
        key = (table, lag, adjustment)
        assert key not in keys and COVARIATES[int(col)-2] == adjustment
        keys.add(key)
        # Twice the endpoint at thousandths gives exact half-step bounds.
        a, b, c = (2 * int(s.replace('.', '')) for s in (o, lo, hi))
        if not 0 < b <= a <= c:
            print('Bounds conflict', key)
        if (a+1)**2 < (b-1)*(c-1) or (a-1)**2 > (b+1)*(c+1):
            print('Outside log-symmetry envelope', key, o, lo, hi)
    expected = {(t, 'Lag ' + s, x) for t in ('3', '4') for s in '0 1 2 3 4 5 01 02 03 04 05'.split() for x in COVARIATES}
    assert keys == expected
    print(len(rows), 'intervals examined')
    for center, low, high in [(1.829, 1.179, 2.806), (1.820, 1.179, 2.808)]:
        print(f'Crude estimate {center:.3f}, geometric midpoint {math.sqrt(low * high):.6f}')
    humidity_test()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--xml', type=Path, help='Verify the extract against PMC5083323.1')
    options = parser.parse_args()
    with Path(__file__).with_name('intervals.csv').open(newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        assert next(reader) == COLUMNS
        data = list(reader)
    if options.xml:
        assert read_xml(options.xml) == data
        print('Source digest, Table 1 margins, humidity, crude text and adjusted rows verified')
    examine(data)
