"""Check explicitly labelled signed results in the local direct-search snapshot."""
import csv
import gzip
import html
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[2] / '.local' / 'direct'
LABELS = {
    'difference': r'(?:(?:standardized|standardised|weighted|adjusted|absolute|mean|pooled|between[- ]group|risk|treatment|least[- ]squares) +){0,3}difference|SMD|WMD|MD|RD',
    'change': r'(?:(?:mean|relative|absolute|percentage|percent|adjusted) +){0,2}change(?: from baseline)?|Δ',
    'correlation': r'correlation(?: coefficient)?|pearson(?:.s)? r|spearman(?:.s)? (?:rho|r)|rho|ρ|r',
    'coefficient': r'(?:regression |beta |adjusted |standardized )?coefficient|β|beta|slope',
}
LABEL = '|'.join(f'(?P<{k}>{v})' for k, v in LABELS.items())
NUMBER = r'[+−-]? *(?:[0-9]{1,7}(?:\.[0-9]+)?|\.[0-9]+)'
UNIT = r'(?:%|percentage points?|points?|mL(?:/s)?|L(?:/s|/min)?|ppb|days?|years?|mmHg|mg|μg|µg|kg|cm|ms|SD|units?)'
PATTERN = re.compile(
    rf'\b(?:{LABEL})\b[ :=,\[(]*(?:(?:of|was|is|by) +)?(?P<x>{NUMBER}) *(?P<xu>{UNIT})?'
    r'[ ,;(\[]+95 *% *(?:CI\b|confidence intervals?\b(?: *[\[(]CI[\])])?)[ :=,;(\[]*'
    rf'(?P<lo>{NUMBER}) *(?P<lu>{UNIT})? *(?P<sep>to|through|[-–—−,;]) *'
    rf'(?P<hi>{NUMBER})(?: *(?P<hu>{UNIT}))?(?![\w%]|[.,][0-9]| *[×/]| +%)',
    re.I)
CI = re.compile(r'95 *% *(?:CI\b|confidence interval)', re.I)

def clean(value):
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', value or '')).split())

def bounds(value):
    x = Decimal(value)
    half = Decimal('0.5').scaleb(x.as_tuple().exponent)
    return x - half, x + half

def evaluate(x, lo, hi):
    a, b = bounds(x)
    c, d = bounds(lo)
    e, f = bounds(hi)
    if c > f:
        return 'reversed'
    if b < c:
        return 'below'
    if a > f:
        return 'above'
    return 'compatible'

def extract(body):
    for m in PATTERN.finditer(body):
        family = next(k for k in LABELS if m[k])
        if len({m[k].lower() for k in ('xu','lu','hu') if m[k]}) > 1:
            continue
        if m['sep'] == ',' and re.search(r'\d,\d', m[0]) and '.' not in m[0]:
            continue
        vals = [m[k].replace(' ', '').replace('−','-') for k in ('x','lo','hi')]
        yield family, m.start(), *vals, evaluate(*vals)

def run():
    pages = sorted(CACHE.glob('*.json.gz'))
    assert len(pages) == 225
    counts, families, seen = Counter(), Counter(), set()
    with (HERE/'flags.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow('source id doi pmcid page row offset family estimate lower upper status'.split())
        for page, file in enumerate(pages):
            assert file.name == f'{page:05}.json.gz'
            with gzip.open(file) as stream:
                rows = json.load(stream)
            assert len(rows) == json.loads(file.with_suffix('.meta').read_text())['n']
            for row, r in enumerate(rows):
                key = r['source'], r['id']
                counts['records'] += 1
                if key in seen:
                    continue
                seen.add(key)
                body = clean(r.get('abstractText'))
                if not body:
                    continue
                counts['abstracts'] += 1
                if not CI.search(body):
                    continue
                counts['ci_abstracts'] += 1
                found = list(extract(body))
                counts['matched_records'] += bool(found)
                counts['matched_estimates'] += len(found)
                counts['flagged_records'] += any(v[-1] != 'compatible' for v in found)
                for item in found:
                    families[item[0]] += 1
                    counts[item[-1]] += 1
                    if item[-1] != 'compatible':
                        out.writerow([*key,r.get('doi',''),r.get('pmcid',''),page,row,item[1],item[0],*item[2:]])
    totals = dict(counts, pages=len(pages), unique=len(seen), estimates_by_family=dict(families))
    (HERE/'summary.json').write_text(json.dumps(totals, indent=2, sort_keys=True)+'\n')
    print(totals)

if __name__ == '__main__':
    run()
