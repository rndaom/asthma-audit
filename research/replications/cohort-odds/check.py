"""Crude odds from cohort tables and approximate pooling of displayed estimates."""
from hashlib import sha256
from math import exp, log, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET
import re
import sys

# Table, row, cases and respondents in each group, printed crude OR and limits.
ROWS = [
    (4, 5, 319, 5135, 83, 964, .70, .55, .90),
    (4, 6, 142, 3134, 32, 566, .79, .53, 1.17),
    (4, 8, 1288, 4981, 288, 939, .79, .68, .92),
    (4, 9, 312, 3098, 76, 565, .72, .55, .94),
    (6, 5, 46, 818, 143, 2328, .91, .65, 1.28),
    (6, 6, 30, 644, 75, 1699, 1.06, .69, 1.63),
    (6, 8, 173, 797, 582, 2256, .80, .66, .97),
    (6, 9, 70, 637, 173, 1683, 1.08, .80, 1.45),
]
HEADERS = {4: (5695, 1101), 6: (996, 2818)}
PLOT = [(1.39, .85, 2.27), (.88, .74, 1.05), (.88, .52, 1.49), (.95, .70, 1.30)]


def crude(a, n, b, m):
    odds = (a/(n-a))/(b/(m-b))
    h = 1.96*sqrt(1/a + 1/(n-a) + 1/b + 1/(m-b))
    return tuple(round(x, 2) for x in (odds, odds*exp(-h), odds*exp(h)))


def pool(rows):
    y = [log(o) for o, _, _ in rows]
    v = [(log(h/l)/3.92)**2 for _, l, h in rows]
    w = [1/s for s in v]

    def mean(weights):
        return sum(a*b for a, b in zip(weights, y))/sum(weights)

    mu = mean(w)
    q = sum(a*(b-mu)**2 for a, b in zip(w, y))
    tau2 = max(0, (q-len(y)+1)/(sum(w)-sum(a*a for a in w)/sum(w)))
    weights = [1/(s+tau2) for s in v]
    return tuple(round(exp(mean(weights)+z/sqrt(sum(weights))), 4) for z in (0, -1.96, 1.96))


def verify(path):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == 'd9082ccc6a89910e3021c5e18637ddb5399b62b6cf9fd2ba63a867ef26a91e04'
    article = ET.fromstring(data)
    tables = {}
    for k in (4, 6, 7):
        grid = article.find(f".//table-wrap[@id='Tab{k}']")
        tables[k] = [[' '.join(''.join(c.itertext()).split()) for c in row]
                     for row in grid.iter('tr')]
    for k, r, a, n, b, m, o, lo, hi in ROWS:
        row = tables[k][r-1]
        assert [int(s.split()[0]) for s in row[1:5]] == [n, a, m, b]
        assert row[5] == f'{o:.2f} ({lo:.2f}, {hi:.2f})'
        assert tuple(int(re.search(r'n = (\d+)', s)[1]) for s in tables[k][1]) == HEADERS[k]
    assert tables[7][17][2:] == ['4', '0.93 (0.80, 1.07)', '3', '0.97 (0.75, 1.12)', '[6]']
    assert article.findtext(".//ref[@id='CR6']//pub-id[@pub-id-type='doi']") == '10.1371/journal.pmed.1002507'


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) > 2:
        raise SystemExit('Run with assertions enabled and at most one XML file')
    if len(sys.argv) == 2:
        verify(sys.argv[1])
    for k, r, a, n, b, m, o, lo, hi in ROWS:
        actual = crude(a, n, b, m)
        assert actual == (o, lo, hi)
        left, right = HEADERS[k]
        assert crude(a, left, b, right) != actual
        print('Table', k, 'row', r, actual)
    assert pool(PLOT[:3]) == (.9660, .7496, 1.2448)
    assert pool(PLOT) == (.9283, .8062, 1.0690)
    print('Approximate prospective and overall estimates', pool(PLOT[:3]), pool(PLOT))
