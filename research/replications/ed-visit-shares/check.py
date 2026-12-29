"""Counts and shares of emergency visits in two intervals of 2019 and 2020."""
from hashlib import sha256
from math import exp, sqrt
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

# Table 2, rows counting both headers. Each pair gives 2019 then 2020.
TOTAL = [(62846, 18001), (129465, 55215)]
COUNTS = {
    5: [(433, 103), (822, 255)],
    6: [(85, 65), (216, 176)],
    18: [(27679, 7867), (57987, 30987)],
    19: [(661, 240), (1296, 724)],
    22: [(25011, 7172), (53384, 28707)],
    29: [(6743, 1892), (13802, 2144)],
    31: [(2387, 360), (4658, 740)],
    35: [(6285, 1673), (12079, 3438)],
    36: [(2881, 676), (5788, 1337)],
    44: [(14, 10), (25, 20)],
}


def verify(path):
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == '97f4a6edc1561b41a0e66b5bdfa0a0d6aa3d2634cbba535c4d53ae4f42d1d01d'
    table = ET.fromstring(raw).find(".//table-wrap[@id='t0010']")
    rows = [[''.join(c.itertext()).strip().replace(',', '') for c in r]
            for r in table.iter('tr')]
    for period, start in enumerate((1, 6)):
        for i in (0, 1):
            assert str(TOTAL[period][i]) in rows[1][start+i]
            for j, pairs in COUNTS.items():
                assert int(rows[j-1][start+i].split()[0]) == pairs[period][i]
    assert rows[33][7].startswith('199 (2.4)')


def compare(a, b, n, m):
    p, q = a/n, b/m
    d = 100*(q-p)
    h = 196*sqrt(p*(1-p)/n + q*(1-q)/m)
    rr = q/p
    width = 1.96*sqrt(1/a + 1/b - 1/n - 1/m)
    return (100*(b/a-1), 100*p, 100*q, d, d-h, d+h, rr, rr*exp(-width), rr*exp(width))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    if len(sys.argv) > 2:
        raise SystemExit('Usage: check.py [article.xml]')
    if len(sys.argv) == 2:
        verify(sys.argv[1])
    print('row period count_change_pct share19_pct share20_pct diff lower upper ratio lower upper')
    results = {}
    for j, pairs in COUNTS.items():
        for i, pair in enumerate(pairs):
            r = compare(*pair, *TOTAL[i])
            print(j, ['early', 'late'][i], *(f'{v:.4f}' for v in r))
            results[j, i] = r
    assert [tuple(round(v, 1) for v in results[j, i][-3:])
            for j in (5, 36) for i in range(2)] == [
        (.8, .7, 1.0), (.7, .6, .8), (.8, .8, .9), (.5, .5, .6)]
    assert round(results[22, 0][2], 2) == 39.84
    assert round(results[22, 0][3], 3) == .045
    assert [round(v, 3) for v in results[31, 1][3:6]] == [-2.258, -2.397, -2.118]
    assert [round(v, 3) for v in results[18, 1][-3:]] == [1.253, 1.241, 1.265]
    assert [round(v, 1) for v in results[29, 0][3:6]] == [-.2, -.7, .3]
    assert [round(results[44, i][0]) for i in range(2)] == [-29, -20]
    print('Row 34 late share', 100*199/TOTAL[1][1])
