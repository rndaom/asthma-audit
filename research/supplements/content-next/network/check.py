"""Offline check of item 447, using only published summary contrasts."""
import argparse
import csv
from collections import defaultdict, namedtuple
from hashlib import sha256
from math import exp, factorial, hypot, log, sqrt
from pathlib import Path
from statistics import NormalDist
import sys

HERE = Path(__file__).resolve().parent
N = NormalDist()
Z = N.inv_cdf(.975)
T = 2.1447866879178  # t(14), 97.5th percentile
TABLE4 = '0a03f3e918d193b5047c59e09cea5bdc9a28caa0085b7e7071576a6d55fd22eb'
TABLE5 = '159ec64e3684317cac5147da84b4fbb571613f07b8a9370241c7ee81374b228f'


def load():
    with (HERE / 'inputs.csv').open(encoding='utf-8') as f:
        data = csv.reader(f)
        Row = namedtuple('Row', next(data))
        return [Row(*(float(v) if i in range(4, 8) else v if i == 16 else int(v)
                      for i, v in enumerate(row))) for row in data]


def effect(x, mode):
    z = N.inv_cdf((1 + x.level) / 2)
    if mode != 'exact' and x.level == .95:
        z = 1.96
    if mode == 'rounded' and x.level == .90:
        z = 1.645
    return log(x.rr), log(x.upper / x.lower) / (2 * z)


def fit(rows, fixed=False, mode='exact'):
    groups = defaultdict(list)
    for x in rows:
        groups[x.node].append(effect(x, mode))

    def evaluate(v):
        q = score = 0
        estimates = {0: (0., 0.)}
        for node, group in groups.items():
            pairs = [(y, 1 / (s*s + v)) for y, s in group]
            wsum = sum(w for _, w in pairs)
            m = sum(w*y for y, w in pairs) / wsum
            estimates[node] = m, sqrt(1 / wsum)
            q += sum(w*(y-m)**2 for y, w in pairs)
            score += sum((w*(y-m))**2 + w*w/wsum - w for y, w in pairs)
        return estimates, q, score

    lo, hi = 0., 2.
    estimates, q, score = evaluate(lo)
    if not fixed:
        assert score > 0 > evaluate(hi)[2]
        for _ in range(65):
            mid = (lo + hi) / 2
            if evaluate(mid)[2] > 0:
                lo = mid
            else:
                hi = mid
        estimates, _, score = evaluate(lo)
        assert abs(score) < 1e-9
    ps = {i: sum(N.cdf((u-m)/hypot(s, r)) for j, (u, r) in estimates.items()
                 if i != j) / len(groups) for i, (m, s) in estimates.items()}
    return lo, q, estimates, ps


def counts(rows):
    assert len({x.arm for x in rows}) == len({x.control for x in rows}) == len(rows)
    return len({x.study for x in rows}), sum(x.analyzed + x.control_analyzed for x in rows)


def scenarios(data):
    primary = [x for x in data if x.primary]
    assert len(primary) == 20 and counts(primary) == (19, 10892)
    assert sum(x.control_analyzed for x in primary) == 4874
    assert sum(x.randomized + x.control_randomized for x in primary) == 11019
    assert all(not x.high and x.weeks >= 24 for x in primary)
    cases = {i: primary for i in (2, 3, 4, 8, 9)}
    cases[5] = [x for x in primary if x.age == 'A']
    cases[6] = [x for x in primary if x.age == 'P']
    cases[7] = [x for x in primary if x.subgroup]
    for i, skip in [(10, 12), (11, 10)]:
        other = {x.study: x for x in data if not x.primary and x.row != skip}
        assert len(other) == 5
        cases[i] = [other.get(x.study, x) for x in primary]
    assert [counts(cases[i]) for i in [5, 6, 7, 10, 11]] == [
        (6, 2766), (3, 1274), (9, 3737), (19, 10893), (19, 10892)]
    return cases


def values(v, m, s):
    d = T * sqrt(v + s*s)
    return exp(m), exp(m-Z*s), exp(m+Z*s), exp(m-d), exp(m+d)


def digest(rows):
    return sha256('\n'.join(sorted(rows)).encode()).hexdigest()


def tables(rows, result):
    v, _, est, ps = result
    t4, t5 = [], []
    for i, (m, s) in est.items():
        arm = [x for x in rows if x.node == i] if i else rows
        n = sum(x.analyzed if i else x.control_analyzed for x in arm)
        studies = len({x.study for x in arm})
        a, b, c, d, e = values(v, m, s)
        rr = f'{a:.2f} ({b:.2f}–{c:.2f})' if i else 'Reference'
        interval = f'{d:.2f}–{e:.2f}' if i else '—'
        t4.append(f'{i}|{studies}|{n:,}|{rr}|{interval}|{ps[i]:.3f}')
        for j, (u, r) in est.items():
            if j != i:
                a, b, c = values(v, m-u, hypot(s, r))[:3]
                t5.append(f'{i}|{j}|{a:.2f} ({b:.2f}–{c:.2f})')
    assert len(t4) == 7 and digest(t4) == TABLE4
    assert len(t5) == 42 and digest(t5) == TABLE5


def workbook(path, data, cases, results):
    blob = path.read_bytes()
    assert sha256(blob).hexdigest() == 'e72216a5b3665eb9677ab8dc4aa191e8c792dcb7eaf9330c96c783fbe73fbed4'
    sys.path.insert(0, str(HERE.parents[1] / 'content'))
    from static_cells import modern
    t = modern(blob)

    def row(i, r, n):
        return [t[i].get((r, c)) for c in range(1, n+1)]

    def close(a, b):
        assert len(a) == len(b) and all(abs(x-y) < 3e-9 for x, y in zip(a, b))

    labels = ['Placebo'] + sorted({t[7][r, 3] for r in range(2, 28)})
    assert len(labels) == 7
    assert row(10, 46, 21)[1:] == row(10, 48, 21)[1:] and t[10][48, 6] == 158
    assert t[10][10, 3] != t[10][12, 3]
    primary = {t[6][i, 1]: row(6, i, 21) for i in range(2, 22)}
    for x in data:
        i = x.row
        a, b = row(7, i, 21), row(9, i+2, 20)
        assert a[:5] == b[:5] and a[7:17] == b[7:17] and a[19] == b[19]
        close(a[17:19], b[17:19])
        assert a[2:4] == [labels[x.node], 'Placebo']
        assert a[7:12] == [x.rr, x.lower, x.upper, x.analyzed, x.weeks]
        assert x.primary == (a[12] == 'Yes') == (a[0] in primary)
        if x.primary:
            assert a == primary[a[0]]
        assert x.level == a[19] and x.high == (a[14] == 'High')
        assert x.age == {'Adults only': 'A', 'Pediatric': 'P'}.get(a[15], '-')
        assert x.subgroup == (a[16] == 'Yes')
        assert x.study == min(k for k in range(2, 28) if t[7][k, 2] == a[1])
        close(a[5:7], effect(x, 'exact'))
        close(b[5:7], effect(x, 'mixed'))
        close(a[17:19], effect(x, 'mixed'))
        assert row(10, x.arm, 6)[1:] == [a[1], a[4], a[2], x.randomized, x.analyzed]
        assert t[10][x.control, 2] == a[1]
        assert row(10, x.control, 6)[3:] == ['Placebo', x.control_randomized, x.control_analyzed]
    assert sum(t[10][i, 6] for i in range(4, 51) if t[10][i, 16] == 'Yes') == 11050
    v, q, est, ps = results[2]
    prob = exp(-q/2) * sum((q/2)**k / factorial(k) for k in range(7))
    close([t[4][i, 2] for i in range(2, 8)], [sqrt(v), v, q, 14, prob, 1-14/q])
    assert t[4][7, 1] == 'I_squared_percent'
    for i in range(2, 9):
        a = row(1, i, 12)
        j = labels.index(a[1])
        arm = [x for x in cases[2] if x.node == j] if j else cases[2]
        assert a[2] == len({x.study for x in arm})
        assert a[3] == sum(x.analyzed if j else x.control_analyzed for x in arm)
        if j:
            close(a[4:], [*values(v, *est[j]), ps[j], *est[j]])
        b = row(3, i, 3)
        j = labels.index(b[0])
        close(b[1:], [ps[j], results[8][3][j]])
    for i in range(2, 8):
        b = row(2, i, 6)
        close(b[1:], values(v, *est[labels.index(b[0])]))
    for i, subset in cases.items():
        a = row(5, i, 10)
        assert tuple(a[1:3]) == counts(subset)
        if i not in results:
            assert set(a[9].split(': ')[1].split(', ')) == set(labels[1:]) - {labels[x.node] for x in subset}
            continue
        v, _, est, ps = results[i]
        order = [labels[j] for j in sorted(ps, key=ps.get, reverse=True)]
        assert a[3] == order[0] and a[8].split(' > ') == order and a[9] == 'OK'
        close(a[4:8], [*values(v, *est[labels.index(a[3])])[:3], v])
    print('Checked the ten-sheet workbook against the inputs and fits.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    data = load()
    assert [x.row for x in data] == list(range(2, 28))
    cases = scenarios(data)
    results = {i: fit(rows, i == 8) for i, rows in cases.items() if i not in (5, 6, 7)}
    for i, expected in [(2, .06219913166), (8, 0.), (10, .054318761), (11, .055139051)]:
        assert abs(results[i][0] - expected) < 1e-9
    assert abs(results[2][1] - 48.18749418835) < 1e-9
    for mode in ['exact', 'mixed', 'rounded']:
        tables(cases[2], fit(cases[2], mode=mode))
    assert [x.row for x in data if (x.lower+.005)*(x.upper+.005) < (x.rr-.005)**2] == [15]
    print('Matched 7 summary rows and 42 directed comparisons under three rounding conventions.')
    print('Checked 19 study labels, 20 contrasts, 10892 analyzed and 11019 randomized.')
    if args.workbook:
        workbook(args.workbook, data, cases, results)


if __name__ == '__main__':
    main()
