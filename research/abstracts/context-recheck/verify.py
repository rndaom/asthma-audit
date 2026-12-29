"""Check the published ratios and optionally replay the frozen direct screen."""
import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
from itertools import combinations
from math import erfc, log, sqrt
from pathlib import Path
from statistics import NormalDist

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / 'significance'))
from check import CONTEXT, classify, clean, interval, pairs

Z = NormalDist().inv_cdf(.975)
META = re.compile(r'\bmeta[- ]?analys\w*', re.I)
KEYS = ('source', 'id', 'estimate', 'lower', 'upper')


def rows(path):
    with path.open() as f:
        yield from csv.DictReader(f)


def key(r):
    return tuple(r[k] for k in KEYS)


def wald(r):
    # b is log OR, s is its standard error. Each rounded input bounds b - a*s.
    edges = []
    for field, a in zip(KEYS[2:], (0, Z, -Z)):
        low, high = map(log, interval(r[field]))
        edges.append((a, low, high))
    vertices = []
    for (a, x), (c, y) in combinations([(a, v) for a, l, h in edges for v in (l, h)], 2):
        if a == c:
            continue
        s = (y-x)/(a-c)
        b = x+a*s
        if s > 0 and all(l-1e-12 <= b-k*s <= h+1e-12 for k, l, h in edges):
            vertices.append(b/s)
    if not vertices:
        return None
    # Positive s makes b/s monotone or constant along any edge.
    assert min(vertices)*max(vertices) > 0
    values = [erfc(abs(v)/sqrt(2)) for v in vertices]
    return min(values), max(values)


def replay(cache, records, reviews):
    flags = list(rows(HERE.parent/'significance/flags.csv'))
    original = {(r['source'], r['id'], int(r['page_zero_based']), int(r['normalized_offset'])) for r in flags}
    found = set()
    excluded = set()
    meta = {}
    hits = set()
    total = n = skipped = 0
    for page in rows(HERE.parent/'markup-recovery/pages.csv'):
        i = int(page['page'])
        data = gzip.decompress((cache/f'{i:05d}.json.gz').read_bytes())
        assert hashlib.sha256(data).hexdigest() == page['raw_page_sha256']
        for r in json.loads(data):
            n += 1
            s = clean(r.get('abstractText'))
            if '95' not in s or not re.search(r'\bp(?:[ -]?value)?\s*[=<>≤≥]', s, re.I):
                continue
            title = clean(r.get('title'))
            context = CONTEXT.search(s+' '+title)
            types = ' '.join(r.get('pubTypeList', {}).get('pubType', []))
            for pos, measure, est, lo, hi, op, p, category in pairs(s):
                total += 1
                loc = (r['source'], r['id'], i, pos)
                if context:
                    skipped += 1
                    if measure == 'OR' and op == '=':
                        hits.add((*loc, est, lo, hi, p, context[0].lower()))
                if category.endswith('_p'):
                    if not context:
                        found.add(loc)
                    elif META.search(title+' '+types):
                        meta[loc] = (measure, est, lo, hi, op, p, category)
                    else:
                        excluded.add(loc)
    assert (n, total, skipped) == (223698, 7030, 2017)
    assert found == original and len(found) == 26
    assert meta == {('MED', r['pmid'], int(r['page']), int(r['offset'])):
                    (r['measure'], r['estimate'], r['lower'], r['upper'], r['op'], r['p'], r['category'])
                    for r in reviews}
    expected = set()
    for r in records:
        loc = (r['source'], r['id'], int(r['page']), int(r['offset']))
        assert (*loc, *key(r)[2:], r['p'], r['context']) in hits
        if r['assessment'] != 'secondary_width_check':
            expected.add(loc)
    assert excluded == expected
    print('Verified 26 original, 15 meta-analysis and 4 context pairs.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path)
    args = parser.parse_args()
    records = list(rows(HERE/'rows.csv'))
    paths = [*sorted((ROOT/'data/direct').glob('ratios-*.csv')), HERE.parent/'markup-recovery/added.csv']
    ratios = [(key(r), r['measure']) for path in paths for r in rows(path)]
    public = {k for k, measure in ratios if measure == 'OR'}
    all_ratios = {k for k, measure in ratios}
    assert len(records) == 6 and {key(r) for r in records} <= public
    for r in records:
        category = classify(*key(r)[2:], '=', r['p'])
        assert category.endswith('_p') == (r['assessment'] != 'secondary_width_check')
        if r['source'] == 'PPR':
            low, high = wald(r)
            l, h = map(float, interval(r['p']))
            assert high < l or low > h
            if r['estimate'] == '0.391':
                assert high < .05
            else:
                other = {'0.019': '0.032', '0.032': '0.019'}[r['p']]
                a, b = map(float, interval(other))
                assert low < b and high > a
            print(r['estimate'], f'{low:.6f}', f'{high:.6f}')
    reviews = list(rows(HERE/'meta.csv'))
    assert len(reviews) == 15 and len({r['pmid'] for r in reviews}) == 8
    for r in reviews:
        assert ('MED', r['pmid'], r['estimate'], r['lower'], r['upper']) in all_ratios
        assert classify(r['estimate'], r['lower'], r['upper'], r['op'], r['p']) == r['category']
        assert r['category'].endswith('_p')
    if args.cache:
        replay(args.cache, records, reviews)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without -O for verification')
    main()
