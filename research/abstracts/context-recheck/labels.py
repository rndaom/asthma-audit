"""Check nine selected intervals in four indexed asthma abstracts."""
import argparse
import csv
import gzip
import hashlib
import json
import re
from math import erfc, sqrt
from pathlib import Path

# Page, PMID, Results locator, printed label, estimate, first limit, second limit.
ROWS = [
    (11, '40577515', 'PRAM score', 'RR', -.24, -.54, .06),
    (11, '40577515', 'length of hospital stay', 'RR', -2.69, -6.91, 1.53),
    (80, '26411971', 'forced vital capacity', 'OR', -3.34, -5.35, -1.33),
    (109, '20886804', 'FEV1 measurements', 'OR', .20, -.37, .76),
    (109, '20886804', 'PEFR measurements', 'OR', .42, .22, .62),
    (109, '20886804', 'FVC measurements', 'OR', .45, .17, .72),
    (109, '20886804', 'FEV1/FVC measurements', 'OR', 9.58, 8.14, 11.02),
    (80, '26383773', 'pre-bronchodilator', 'WMD', .75, 3.36, 1.85),
    (80, '26383773', 'post-bronchodilator', 'WMD', .62, 3.32, 2.08),
]


def sources(cache):
    here = Path(__file__).resolve().parent
    with (here.parent / 'markup-recovery/pages.csv').open() as f:
        hashes = {int(r['page']): r['raw_page_sha256'] for r in csv.DictReader(f)}
    for page in sorted({r[0] for r in ROWS}):
        data = gzip.decompress((cache / f'{page:05d}.json.gz').read_bytes())
        assert hashlib.sha256(data).hexdigest() == hashes[page]
        records = {r['id']: r for r in json.loads(data) if r['source'] == 'MED'}
        for i, pmid, outcome, label, est, a, b in ROWS:
            if i != page:
                continue
            record = records[pmid]
            text = record['abstractText'].split('<h4>Results</h4>')[1].split('<h4>Conclusion')[0]
            pattern = re.escape(outcome) + r'.{0,22}?\b' + label + r'\b([^;]{0,18};?[^;]{0,52})'
            match = re.search(pattern, text, re.I)
            assert match, (pmid, outcome)
            numbers = re.findall(r'-?\d+(?:\.\d+)?', match[1])
            assert list(map(float, numbers[:4])) == [est, 95, a, b]
            links = record.get('commentCorrectionList', {}).get('commentCorrection', [])
            assert all(link['type'] == 'Comment in' for link in links)
    print('Verified nine rows against the three frozen pages')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.cache:
        sources(args.cache)
    for _, pmid, outcome, label, est, a, b in ROWS:
        if label == 'WMD':
            assert a > b > est
            a, est = -a, -est  # One possible assignment of signs.
        assert a < est < b and abs(est-(a+b)/2) < .0051
        z = abs(est)*3.92/(b-a)
        p = erfc(z/sqrt(2))
        print(pmid, outcome, f'{(a+b)/2:.3f}', f'{z:.3f}', f'{p:.6g}')
    assert sum(r[4] < 0 for r in ROWS) == 3
