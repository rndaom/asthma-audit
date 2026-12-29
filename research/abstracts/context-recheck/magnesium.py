"""Recalculate selected risk ratios from two pediatric trials."""
import argparse
import csv
import gzip
import hashlib
import json
import re
from math import erfc, exp, log, sqrt
from pathlib import Path


def risk(label, a, n, b, m, expected):
    ratio = (a/n)/(b/m)
    se = sqrt(1/a - 1/n + 1/b - 1/m)
    p = erfc(abs(log(ratio)/se)/sqrt(2))
    result = tuple(round(ratio*exp(z*se), 2) for z in (0, -1.96, 1.96))
    assert result == expected
    print(label, result, f'P={p:.6g}')
    return p


def abstracts(cache):
    hashes = Path(__file__).resolve().parent.parent / 'markup-recovery/pages.csv'
    with hashes.open(encoding='utf-8') as f:
        digest = next(r['raw_page_sha256'] for r in csv.DictReader(f) if int(r['page']) == 9)
    page = gzip.decompress((cache / '00009.json.gz').read_bytes())
    assert hashlib.sha256(page).hexdigest() == digest
    records = {r['id']: r for r in json.loads(page) if r['source'] == 'MED'}
    for pmid, clauses in [
        ('40562457', ['RR=1.52, 95% CI 1.26 to 1.84', 'RR=6.30, 95% CI 2.62 to 15.17']),
        ('40562459', ['(MD)=0.70, 95% CI 0.54 to 0.90', '(RR)=0.17, 95% CI 0.15 to 0.54, p=0.003, n=143']),
    ]:
        r = records[pmid]
        text = ' '.join(re.sub('<[^>]*>', '', r['abstractText']).split())
        assert all(s in text for s in clauses)
        assert not r.get('commentCorrectionList')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path)
    args = parser.parse_args()
    if args.cache:
        abstracts(args.cache)

    # Trial Table 3, aminophylline first to match the review comparison.
    risk('Hospital admission', 63, 66, 42, 65, (1.48, 1.22, 1.78))
    risk('Secondary failure', 32, 66, 5, 65, (6.30, 2.62, 15.17))
    risk('Intensive care', 7, 66, 3, 65, (2.30, .62, 8.50))

    # Indexed supplement, separate from the trial.
    risk('Admission, supplement', 63, 65, 42, 66, (1.52, 1.26, 1.84))
    p = risk('Intensive care, supplement', 7, 66, 4, 65, (1.72, .53, 5.61))
    assert round(p, 2) == .37

    # Second trial, magnesium first.
    assert (3+1, 16+6) == (4, 22)
    p = risk('Non-invasive ventilation', 3, 76, 16, 67, (.17, .05, .54))
    assert round(p, 3) == .003
