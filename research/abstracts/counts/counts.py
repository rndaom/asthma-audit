"""Check explicit abstract count triples against displayed percentage precision."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import csv
import gzip
import html
import json
import re

HERE = Path(__file__).resolve().parent
INPUT = HERE.parents[2] / '.local' / 'direct'
INTEGER = r'(?:[1-9][0-9]{0,2}(?:,[0-9]{3})+|[0-9]{1,10})'
PERCENT = r'(?P<p>(?:[0-9]{1,3}(?:[.,·][0-9]{1,4})?|[.,·][0-9]{1,4}))\s*%'
N, DEN = rf'(?P<n>{INTEGER})', rf'(?P<d>{INTEGER})'
OF = r'(?:\s*/\s*|\s+(?:out of|of)\s+(?:the\s+)?)'
UNIT = r'(?:\s+(?:participants|patients|subjects|children|adults|individuals|cases|visits|respondents|studies|samples|women|men|boys|girls))?'
SHAPES = {
    'counts_first': rf'{N}{OF}{DEN}{UNIT}\s*[(\[]\s*{PERCENT}\s*[)\]]',
    'percent_first': rf'{PERCENT}\s*[(\[]\s*(?:n\s*=\s*)?{N}{OF}{DEN}\s*[)\]]',
    'count_percent_of': rf'{N}\s*[(\[]\s*{PERCENT}\s*[)\]]\s+of\s+(?:the\s+)?{DEN}(?![\w/]|[,.][0-9]|\s*%)',
    'percent_comma_counts': rf'[(\[]\s*{PERCENT}[,;]\s*{N}{OF}{DEN}\s*[)\]]',
}
PATTERNS = [(tag,re.compile(pat,re.I)) for tag,pat in SHAPES.items()]
START = re.compile(r'[0-9]+|[(\[.,·](?=[0-9])')
BAD_PREFIX = re.compile(r'[\w/.,·*+~<>=≈≥≤−–-]$|[0-9][,./–-]\s*$|[0-9] $')
CAVEATS = {
    'weight': r'\b(?:survey|weight(?:ed|ing|s)|stratified|representative)\b',
    'model': r'\b(?:adjusted|adjustment|standardized|standardised|modeled|modelled|pooled|imputed|imputation)\b',
    'subset': r'\b(?:subgroup|subset|missing|available|eligible|respondents|follow-up|complete cases)\b',
}
HINTS = {k:re.compile(v,re.I) for k,v in CAVEATS.items()}


def normalize(text):
    return ' '.join(re.sub('<[^>]+>', ' ', html.unescape(text or '')).split())


def triples(body):
    if '%' not in body:
        return
    stop = 0
    for a in START.finditer(body):
        start = a.start()
        if start < stop or '%' not in body[start:start+70]:
            continue
        if BAD_PREFIX.search(body[max(0,start-8):start]):
            continue
        for tag,pattern in PATTERNS:
            m = pattern.match(body,start)
            if m:
                n,d = [int(m[k].replace(',','')) for k in ('n','d')]
                p = m['p'].replace(',','.').replace('·','.')
                prefix = body[max(0,start-70):start]
                suffix = body[m.end():m.end()+24]
                if re.search(r'(?:compound|nearly|about|roughly|approximately|cut-off [<>]) $', prefix, re.I):
                    continue
                if tag == 'percent_first' and re.search(r'percentiles?',prefix,re.I):
                    continue
                if tag == 'count_percent_of' and re.match(r' (?:[0-9]|and [0-9])',suffix):
                    continue
                if 0 <= n <= d and d and D(p) <= 100:
                    yield start, tag, n, d, p
                    stop = m.end()
                break


def check(n,d,p):
    value = D(p)
    half = D(5).scaleb(value.as_tuple().exponent-1)
    # Cross-multiplication keeps exact half-unit boundaries inclusive.
    extra = abs(n*100-d*value)-d*half
    return 'fits' if extra <= 0 else 'small_gap' if extra < d else 'review'


def run():
    tally = Counter()
    seen = set()
    query = None
    fields = 'source id doi pmcid page position offset match form numerator denominator printed_pct decimals calculated_pct gap_pp context record'.split()
    with (HERE/'flags.csv').open('w',newline='') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(fields)
        for page,path in enumerate(sorted(INPUT.glob('*.json.gz'))):
            info = json.loads(path.with_suffix('.meta').read_text())
            if page != int(path.name.split('.')[0]) or (query and info['query'] != query):
                raise ValueError('Unexpected page sequence')
            query = info['query']
            tally['pages'] += 1
            with gzip.open(path) as f:
                records = json.load(f)
            if len(records) != info['n']:
                raise ValueError('Page size differs from metadata')
            for r in records:
                key = (r['source'],r['id'])
                if key in seen:
                    tally['duplicates'] += 1
                    continue
                seen.add(key)
                tally['records'] += 1
                body = normalize(r.get('abstractText'))
                if not body:
                    continue
                tally['with_text'] += 1
                flags = 0
                for pos,(start,tag,n,d,p) in enumerate(triples(body),1):
                    if pos == 1:
                        tally['records_with_triples'] += 1
                    tally['triples'] += 1
                    state = check(n,d,p)
                    tally[state] += 1
                    if state != 'review':
                        continue
                    flags += 1
                    value = D(100*n)/d
                    match = 'title' if 'asthma' in normalize(r.get('title')).lower() else 'other'
                    hints = '|'.join(k for k,rx in HINTS.items() if rx.search(body))
                    url = 'https://europepmc.org/article/'+key[0]+'/'+key[1]
                    writer.writerow([*key,r.get('doi'),r.get('pmcid'),page,pos,start,match,tag,n,d,p,
                                     -D(p).as_tuple().exponent,round(value,6),round(abs(value-D(p)),6),hints,url])
                if flags:
                    tally['flagged_records'] += 1
            del records
    summary = {'query':query,'last_observation_utc':info['observed'],'exhausted':not info.get('next'),'counts':dict(sorted(tally.items()))}
    (HERE/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)


if __name__ == '__main__':
    run()
