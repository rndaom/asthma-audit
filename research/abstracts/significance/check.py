"""Compare directly paired ratio intervals and significance tests in a cached snapshot."""
import csv
import gzip
import html
import json
import re
import sys
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from screen import interval, pattern

# Remove markup before decoding inequalities, including escaped comparison signs.
TAG = re.compile(r'</?[a-zA-Z][^<>]*?>')
P = re.compile(
    r'[\s,;:)\]\[(]+p(?:[ -]?value)?\s*(=|<|>|≤|≥|<=|>=)\s*'
    r'(0?\.\d+|1(?:\.0+)?|0)(?![\w%]|[.,]\d|\s*(?:[×x⋅*]\s*10|[Ee][-+0-9]))', re.I)
CONTEXT = re.compile(
    r'\b(?:meta[ -]?analys\w*|pooled|heterogene\w*|trend\w*|interact\w*|'
    r'one[ -]?(?:sided|tailed)|multiple (?:comparisons?|testing)|'
    r'bonferroni|false discovery|fdr|adjusted p(?:[ -]?values?)?\b|'
    r'p[ -]?values? (?:were )?adjusted|q[ -]?test|i²|i\^2)\b', re.I)
POST = re.compile(r'\s*(?:for (?:the )?(?:trend|interaction|heterogeneity)|'
                  r'\((?:trend|interaction|heterogeneity|adjusted)\b)', re.I)
ALPHA = D('0.05')

def clean(s):
    return ' '.join(html.unescape(TAG.sub(' ', s or '')).split())

def p_side(op, p):
    x = D(p)
    if not 0 <= x <= 1:
        return None
    if op == '=':
        a,b = interval(p)
        if b < ALPHA:
            return 'low'
        if a > ALPHA:
            return 'high'
    if (op == '<' and x == ALPHA) or (op in ('<','<=','≤') and 0 < x < ALPHA):
        return 'low'
    if (op == '>' and x == ALPHA) or (op in ('>','>=','≥') and ALPHA < x < 1):
        return 'high'
    return None

def classify(estimate, lo, hi, op, p):
    if not 0 < D(lo) <= D(estimate) <= D(hi) or D(lo) >= D(hi):
        return 'invalid_or_unordered'
    l1,l2 = interval(lo)
    u1,u2 = interval(hi)
    side = p_side(op,p)
    if not side or not (u2 < 1 or l1 > 1 or l2 < 1 < u1):
        return 'boundary_or_indeterminate'
    if l2 < 1 < u1 and side == 'low':
        return 'includes_one_low_p'
    if (u2 < 1 or l1 > 1) and side == 'high':
        return 'excludes_one_high_p'
    return 'same_side'

def pairs(body):
    for m in pattern.finditer(body):
        measure, estimate, lo, hi = m.groups()
        if measure == 'or':
            continue
        p = P.match(body,m.end())
        if p is None or POST.match(body,p.end()):
            continue
        hi = hi.replace(',','').replace(' ','')
        op,value = p.groups()
        yield (m.start(),measure,estimate,lo,hi,op,value,classify(estimate,lo,hi,op,value))

def run():
    pages = sorted((ROOT/'.local/direct').glob('*.json.gz'))
    summary = json.loads((ROOT/'data/direct/summary.json').read_text())
    if len(pages) != 225 or not summary['cursor_exhausted'] or summary['repeated_rows']:
        raise ValueError('Expected the complete 225-page direct snapshot without repeat rows')
    prior = set()
    for path in sorted((ROOT/'data/direct').glob('ratios-*.csv')):
        with path.open() as f:
            prior.update((r['source'],r['id']) for r in csv.DictReader(f)
                         if r['check'] != 'in_range_or_rounding')
    counts = Counter(pages=len(pages),prior_flagged_ids=len(prior))
    results = Counter()
    output = []
    for i,path in enumerate(pages):
        meta = json.loads(path.with_suffix('.meta').read_text())
        if i != int(path.name.split('.')[0]) or meta['query'] != summary['query']:
            raise ValueError(path.name)
        with gzip.open(path,'rt') as f:
            page = json.load(f)
        if len(page) != meta['n']:
            raise ValueError(path.name)
        for r in page:
            counts['records'] += 1
            s = clean(r.get('abstractText'))
            if not s:
                continue
            counts['abstracts'] += 1
            if '95' not in s or not re.search(r'\bp(?:[ -]?value)?\s*[=<>≤≥]',s,re.I):
                continue
            items = list(pairs(s))
            if not items:
                continue
            counts['paired_records'] += 1
            counts['pairs'] += len(items)
            key = (r['source'],r['id'])
            context = bool(CONTEXT.search(s+' '+clean(r.get('title'))))
            counts['context_excluded_records' if context else 'eligible_records'] += 1
            for entry in items:
                reason = 'context_excluded' if context else entry[-1]
                results[reason] += 1
                if reason.endswith('_p'):
                    output.append((*key,i,*entry,int(key in prior)))
        del page
    if counts['records'] != summary['unique_records'] or sum(results.values()) != counts['pairs']:
        raise ValueError('Unexpected record or pair count')
    counts['flagged_ids'] = len({r[:2] for r in output})
    counts['flagged_prior_ids'] = len({r[:2] for r in output if r[-1]})
    counts['flagged_prior_pairs'] = sum(r[-1] for r in output)
    counts['flagged_pairs'] = len(output)
    stats = dict(counts=counts, pair_results=results)
    with (HERE/'flags.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('source,id,page_zero_based,normalized_offset,measure,estimate,lower,upper,op,p,category,prior_interval_flag_on_id'.split(','))
        w.writerows(output)
    (HERE/'summary.json').write_text(json.dumps(stats,sort_keys=True,indent=2)+'\n')
    print(stats)

if __name__ == '__main__':
    run()
