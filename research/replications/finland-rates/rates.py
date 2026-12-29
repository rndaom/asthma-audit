"""Check aggregate rates in Lemmetyinen et al., BMJ Open Respiratory Research (2024)."""

import argparse
import csv
import hashlib
import io
import math
import re
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = {'asthma': 1394, 'comparison': 2398}
MAX_YEARS = 17
FULL_N = 1648 + 3310
FIELDS = 'table position first_code group time_column events rate low high'.split()
EXPECTED_XML = '0b43c4c8ab2125908c22e039411076ad78d266448cc89ee8c7b5ed4c51f4b925'
CHANGES = {
    'J01': ((4.33, 2.30, 8.16), (4.26, 2.30, 8.33)),
    'J47': ((1.45, 1.16, 1.82), (1.53, 1.06, 2.22)),
}


def box(text):
    """Interval under rounding to the last displayed decimal."""
    mid = float(text)
    delta = 0.5 * 10 ** -len(text.partition('.')[2])
    return mid - delta, mid + delta


def poisson_endpoint(k, target):
    """Find mean giving P(X <= k) = target at the specified count."""
    lo, hi = 0., k + 20 * math.sqrt(k + 1) + 20
    for _ in range(60):
        mu = (lo + hi) / 2
        term = total = math.exp(-mu)
        for i in range(1, k + 1):
            term *= mu / i
            total += term
        if total > target:
            lo = mu
        else:
            hi = mu
    return (lo + hi) / 2


def rate_checks(rows):
    totals = {}
    for row in rows:
        code = row['first_code']
        group = row['group']
        time = float(row['time_column'])
        n = int(row['events'])
        tmin, tmax = box(row['time_column'])
        rmin, rmax = box(row['rate'])
        smallest_py = 10000 * n / rmax
        years = smallest_py / N[group]
        tlo, thi = max(tmin, n / rmax), min(tmax, n / rmin)
        fit_rate = tlo <= thi
        # A central Poisson interval and its rate must use the same time.
        vlo, vhi = poisson_endpoint(n - 1, .975), poisson_endpoint(n, .025)
        for value, field in [(vlo, 'low'), (vhi, 'high')]:
            low, high = box(row[field])
            tlo, thi = max(tlo, value / high), min(thi, value / low)
        inside = float(row['low']) <= float(row['rate']) <= float(row['high'])
        yield [code, group, n / time, fit_rate, smallest_py, years,
               smallest_py > FULL_N * MAX_YEARS, time * 1000 / N[group],
               inside, vlo / time, vhi / time, tlo <= thi]
        totals.setdefault(code, []).append((time, tmin, tmax))
    if len(totals) != 29 or any(len(pair) != 2 for pair in totals.values()):
        raise ValueError('Incomplete outcome pairs')
    sums = [tuple(map(sum, zip(*pair))) for pair in totals.values()]
    n = sum(N.values())
    print('Paired time totals', min(sums)[0], max(sums)[0])
    print('Fixed N mean follow-up range under 1,000 scale',
          min(sums)[0] * 1000 / n, max(sums)[0] * 1000 / n)
    print('Fixed N scale required for 14.2 to 15.1 years, including rounding',
          max(n * 14.15 / hi for _, _, hi in sums), min(n * 15.15 / lo for _, lo, _ in sums))


def numeric(text):
    return re.findall(r'\d+(?:\.\d+)?', text)


def pull_xml(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED_XML:
        raise ValueError('Different XML version. Compare the file before using this extraction.')
    root = ET.fromstring(raw)
    output, full = [], []
    problems = []
    checked = 0
    for index, t in enumerate(root.findall('.//table-wrap')[1:3], 2):
        trs = list(t.iter('tr'))
        if '10 000 person years' not in ' '.join(''.join(trs[0].itertext()).split()):
            raise ValueError('Check the rate unit')
        for i in range(1, len(trs), 3):
            code = re.search(r'\(([A-Z]\d\d)', ''.join(trs[i].itertext()))[1]
            for off, group in enumerate(['comparison', 'asthma'], 1):
                cells = [''.join(x.itertext()).strip() for x in trs[i + off]]
                expected = 'No asthma' if off == 1 else 'Asthma'
                if len(cells) != 6 or cells[0] != expected:
                    raise ValueError(f'Unexpected row at {code}')
                fields = [v for cell in cells[1:] for v in numeric(cell)]
                if len(fields) != (7 if off == 1 else 11):
                    raise ValueError(f'Check values at {code}')
                output.append([str(index), str((i + 2) // 3), code, group, *fields[:5]])
                full.append(tuple(map(float, fields)))
                if off != 2:
                    continue
                for col, label in [(4, 'matched'), (5, 'adjusted')]:
                    m, l, u = map(box, numeric(cells[col]))
                    checked += 1
                    if m[1] < math.sqrt(l[0]*u[0]) or m[0] > math.sqrt(l[1]*u[1]):
                        problems.append((code, label))
    print('Log-Wald comparisons', checked, 'outside rounding', problems)
    return output, full


def compare_pdf(filename, rows, full, earlier):
    text = subprocess.check_output(['pdftotext', '-layout', filename, '-']).decode('utf-8')
    found = []
    for table, count in [(2, 28), (3, 30)]:
        block = text.split(f'Table {table} Matched and adjusted', 1)[1].split('Adjusted Cox', 1)[0]
        if '10 000' not in ' '.join(block.split()):
            raise ValueError('Check table scale')
        lines = [s for s in block.splitlines() if re.search(r'\s\d+\.\d+\s+\d+\s+\d+\.\d+\s+\(', s)]
        if len(lines) != count:
            raise ValueError(f'Check PDF Table {table} row extraction')
        found.extend(tuple(map(float, numeric(line))) for line in lines)
    changes = []
    for row, expected, actual in zip(rows, full, found, strict=True):
        if actual != expected:
            code = row['first_code']
            if (not earlier or row['group'] != 'asthma' or actual[:-3] != expected[:-3]
                    or CHANGES.get(code) != (actual[-3:], expected[-3:])):
                raise ValueError(f'Unexpected PDF difference at {code}')
            changes.append(code)
    print('PDF rows', len(found), 'version differences from current XML', changes)
    if earlier and set(changes) != set(CHANGES):
        raise ValueError('Different PDF version')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--xml', type=Path, help='Check the original open XML against the compact inputs')
    cli.add_argument('--pdfs', nargs=2, metavar=('EARLY', 'CURRENT'), help='Also compare both PDFs with pdftotext')
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    if args.pdfs and not args.xml:
        cli.error('--pdfs requires --xml')
    with (HERE / 'inputs.csv').open(newline='', encoding='utf-8') as f:
        r = csv.DictReader(f, strict=True)
        rows = list(r)
        if r.fieldnames != FIELDS or any(None in row or not all(row.values()) for row in rows):
            raise ValueError('Misaligned input fields')
    if len(rows) != 58 or len({(r['first_code'], r['group']) for r in rows}) != 58:
        raise ValueError('Check outcome and group keys')
    if args.xml:
        reread, full = pull_xml(args.xml)
        if reread != [list(r.values()) for r in rows]:
            raise ValueError('Inputs differ from the XML')
        if args.pdfs:
            for i, path in enumerate(args.pdfs):
                compare_pdf(path, rows, full, earlier=i == 0)
    out = io.StringIO()
    w = csv.writer(out, lineterminator='\n')
    w.writerow(('first_code group events_per_time fits_time_rounding min_implied_py '
                'min_years_per_table1_person exceeds_all_invitees_17y years_if_unit_1000 '
                'rate_in_printed_limits poisson_lower poisson_upper joint_poisson_fit').split())
    calc = list(rate_checks(rows))
    for arr in calc:
        w.writerow([f'{v:.6f}' if isinstance(v, float) else v for v in arr])
    print('Years per Table 1 participant at printed scale, minimum', min(s[5] for s in calc))
    print('Person-years required even at a single group minimum', min(s[4] for s in calc))
    print('Total available with every invitee', FULL_N * MAX_YEARS)
    for k in [3, 6, 8, 11]:
        print(k, Counter(rec[k] for rec in calc))
    print('Age counts', sum([893, 862, 84, 16]), 'residual', N['asthma'] - sum([893, 84, 16]))
    dest = HERE / 'checks.csv'
    if args.check:
        if dest.read_bytes() != out.getvalue().encode('utf-8'):
            raise ValueError('Output differs from checks.csv')
    else:
        dest.write_bytes(out.getvalue().encode('utf-8'))


if __name__ == '__main__':
    main()
