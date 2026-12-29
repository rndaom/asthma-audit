"""Recheck aggregate prevalence and selected adjusted intervals in two articles."""
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from math import erfc, log, sqrt
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

PAPERS = {
    "PMC6733816": "4177686aa90d2ef0b62de83926451e48cccfb73abac09c1b2bdfc686a2508d7a",
    "PMC3814422": "4b07a3ced71a3a3b4342465e490b1a6f7165d3bb8e6234d2efb87d4d07df8bbf",
}


def table(folder, pmcid, name):
    src = (folder / f"{pmcid}.1.xml").read_bytes()
    assert sha256(src).hexdigest() == PAPERS[pmcid]
    grid = ET.fromstring(src).find(f".//table-wrap[@id='{name}']")
    return {i: [' '.join(''.join(c.itertext()).split()) for c in row]
            for i, row in enumerate(grid.iter('tr'), 1)}


def limits(s):
    x = Decimal(s)
    half = Decimal(5).scaleb(x.as_tuple().exponent - 1)
    return float(x-half), float(x+half)


def bounds(values):
    # Independent rounding intervals enlarge the set of compatible values.
    (a, b), (l, h), (u, v), (p, q) = map(limits, values)
    assert 0 < a <= b and 0 < l <= h < u <= v
    sym = a*a <= h*v and b*b >= l*u
    low = 0 if a <= 1 <= b else min(abs(log(a)), abs(log(b)))
    high = max(abs(log(a)), abs(log(b)))
    pmin = erfc(3.92*high/log(u/h)/sqrt(2))
    pmax = erfc(3.92*low/log(v/l)/sqrt(2))
    return sym, pmin, pmax, pmax >= p and pmin <= q


def percent(x, n, unit):
    return (Decimal(100*x)/n).quantize(Decimal(unit), rounding=ROUND_HALF_UP)


def original(folder):
    counts = table(folder, "PMC6733816", "Tab2")
    assert [int(re.search(r'n = (\d+)', c)[1]) for c in counts[1][1:]] == [95, 48, 68]
    for r in (3, 4, 5, 6, 7):
        for n, c in zip((95, 48, 68), counts[r][1:], strict=True):
            x, p = map(int, re.findall(r'\d+', c))
            assert percent(x, n, '1') == p
    assert counts[7][1:] == ['8 (8)', '0 (0)', '4 (6)']
    grid = table(folder, "PMC6733816", "Tab3")
    seen = {}
    for r, row in grid.items():
        if len(row) != 7:
            continue
        for j in (1, 3, 5):
            if row[j] != 'xx':
                terms = re.findall(r'\d+\.\d+', row[j]) + [row[j+1]]
                seen[r, (j+1)//2] = ' '.join(terms)
    other = table(folder, "PMC3814422", "tbl1")
    assert [other[8][j] for j in (1, 3)] == ['5513', '2203']
    for j, expected in [(2, [257, 1489, 3767]), (4, [41, 815, 3018])]:
        assert [int(other[r][j].split()[0]) for r in (6, 7, 8)] == expected
    assert [other[r][4].split()[1] for r in (6, 7, 8)] == ['(6.4)', '(32.3)', '(61.3)']
    assert other[12][1:5] == ['4648', '576 (12.4%)', '3290', '393 (12.0%)']
    return seen


# Table 3. Row from first header, comparison from left, OR, limits and P.
CHECKS = {
    (4, 3): "0.91 0.29 2.84 0.911",
    (11, 1): "4.41 0.38 50.7 0.402",
    (13, 1): "0.36 0.53 8.45 0.528",
    (13, 3): "0.27 0.03 2.30 0.427",
    (14, 3): "2.36 0.34 16.2 0.762",
    (18, 2): "0.20 0.01 0.64 0.020",
}


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) > 2:
        raise SystemExit("Run with assertions enabled and at most one XML directory")
    if len(sys.argv) == 2:
        cells = original(Path(sys.argv[1]))
        assert len(cells) == 31
        assert {k: row for k, row in cells.items() if not bounds(row.split())[3]} == CHECKS
        assert {k for k, row in cells.items() if not bounds(row.split())[0]} == {(13, 1), (18, 2)}
        print('Verified XML counts and screened all 31 numerical entries')
    for key, row in CHECKS.items():
        sym, lo, hi, p_ok = bounds(row.split())
        assert not p_ok
        print(key, 'log symmetry possible:', sym, 'P bounds:', f'{lo:.5f}', f'{hi:.5f}')
    assert sum((257, 1489, 3767)) == 5513
    assert sum((41, 815, 3018)) == 3874 > 2203
    assert sum((141, 712, 1350)) == 2203
    assert [str(percent(x, 2203, '0.1')) for x in (141, 712, 1350)] == ['6.4', '32.3', '61.3']
    assert percent(576, 4648, '0.1') == Decimal('12.4')
    assert percent(393, 3290, '0.1') == Decimal('11.9')
    assert percent(393, 3290, '0.01').quantize(Decimal('0.1'), rounding=ROUND_HALF_UP) == 12
    print('Verified category totals and asthma rounding')
