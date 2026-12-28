"""Screen one finite set of PMC Cloud XML documents and retain numerical results."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
from http.client import HTTPSConnection, HTTPException
from itertools import islice
import json
import math
from pathlib import Path
import re
import sys
import threading
import time
import xml.etree.ElementTree as ET

import aggregate_counts
import intervals
import patterns
import regression
import scales

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import tables as tests

CACHE = ROOT / '.local' / 'fulltext'
HOST = 'pmc-oa-opendata.s3.amazonaws.com'
SCREENS = (aggregate_counts, intervals, regression, scales)
MAX_BYTES = 12_000_000
WORD = re.compile(r'(?<![a-z])asthma', re.I)
CASE = re.compile(r'\bcase (report|presentation|series)\b', re.I)
LOCAL = threading.local()


def candidates(scope, last):
    seen = set()
    for feed in ('direct', 'broad'):
        if scope == 'direct' and feed == 'broad':
            break
        end = 200 if feed == 'direct' else last
        for part in range(0, end + 1, 25):
            path = ROOT / 'data' / feed / f'index-{part:04}.csv'
            with path.open() as src:
                for r in csv.DictReader(src):
                    k = r['pmcid']
                    if r['open_access'] != 'Y' or not re.fullmatch('PMC[0-9]+', k) or k in seen:
                        continue
                    seen.add(k)
                    if feed == scope:
                        yield k, part


def content(nodes):
    return ' '.join(''.join(node.itertext()) for node in nodes)


def relevance(root):
    # Do not count citations to other asthma research as asthma findings.
    front = './front/article-meta/'
    areas = [('title', front + 'title-group'), ('abstract', front + 'abstract'),
             ('keyword', front + 'kwd-group'), ('table', './/table-wrap'),
             ('body', './body'), ('reference', './/ref-list')]
    return [key for key, path in areas if WORD.search(content(root.findall(path)))]


def verify_flags(n, flags, n_tables):
    if type(n) is not int or n < 0 or not isinstance(flags, list):
        raise ValueError('Invalid count')
    for f in flags:
        if not {'table','row','col','rule','numbers'} <= set(f) <= {'table','row','col','rule','numbers','detail'}:
            raise ValueError('Invalid flag fields')
        if not all(type(f[k]) is int and f[k] > 0 for k in ('table','row','col')) or f['table'] > n_tables:
            raise ValueError('Invalid table position')
        if not all(type(x) in (int, float) and math.isfinite(x) for x in f['numbers']):
            raise ValueError('Invalid aggregate')
        if not re.fullmatch('[A-Za-z0-9_.-]{1,96}', f['rule']) or f.get('detail','') not in ('','lt','le','gt','ge','equal'):
            raise ValueError('Invalid classification')


def analyze(pmc, raw):
    if b'<!ENTITY' in raw:
        return {'status':'xml_entity'}
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return {'status':'xml_parse'}
    if root.tag != 'article':
        return {'status':'not_article'}
    ids = [(x.text or '').strip() for x in root.findall('front/article-meta/article-id')
           if x.get('pub-id-type') in ('pmc','pmcid')]
    if not ids or any('PMC'+x.removeprefix('PMC') != pmc for x in ids):
        return {'status':'missing_id' if not ids else 'id_conflict'}
    n = len(root.findall('.//table-wrap'))
    data = dict(status='parsed', tables=n, mentions=relevance(root), checks={}, flags=[])
    kind = root.get('article-type','')
    if re.fullmatch('[a-zA-Z0-9_.-]{1,64}',kind):
        data['article_type'] = kind
    excluded = CASE.search(content(root.findall('./front/article-meta/title-group'))) or kind=='case-report'
    too_long = n and len(root.findall('.//tr')) > 50000
    data['patterns'] = patterns.scan(root,not (excluded or too_long))
    if not n:
        return data
    if excluded:
        data['status'] = 'case_report_skipped'
        return data
    if too_long:
        data['status'] = 'row_limit'
        return data
    pairs = []
    try:
        for i, table in enumerate(root.findall('.//table-wrap'), 1):
            for a, b, direction, t, p in sorted(set(tests.candidates(table)), key=str):
                result = tests.evaluate(t,p)
                if result:
                    pairs.append([i,a,b,direction,t,p,format(result[0],'.10g'),int(result[1])])
        data['pairs'] = pairs
    except (ValueError, TypeError, ArithmeticError, LookupError) as exc:
        data.setdefault('errors', {})['pairs'] = type(exc).__name__
    for module in SCREENS:
        try:
            count, flags = module.scan(root)
            verify_flags(count, flags, n)
        except (ValueError, TypeError, ArithmeticError, LookupError, AttributeError, RecursionError) as exc:
            data.setdefault('errors', {})[module.__name__] = type(exc).__name__
            continue
        data['checks'][module.__name__] = count
        data['flags'].extend(dict(method=module.__name__, **f) for f in flags)
    return data


class Pace:
    def __init__(self, rate):
        self.lock = threading.Lock()
        self.interval = 1/rate
        self.next_time = 0

    def take(self):
        with self.lock:
            time.sleep(max(0, self.next_time - time.monotonic()))
            self.next_time = time.monotonic() + self.interval

    def pause(self, seconds):
        with self.lock:
            self.next_time = max(self.next_time, time.monotonic() + seconds)


def fetch(item, pace):
    pmc, part, version = item
    key = f'{pmc}.{version}'
    record = dict(pmcid=pmc, part=part, version=version, attempts=[])
    for attempt in range(3):
        pace.take()
        if (ROOT/'.local/stop').exists():
            return None
        result = 'network'
        delay = 0
        try:
            if getattr(LOCAL,'conn',None) is None:
                LOCAL.conn = HTTPSConnection(HOST, timeout=35)
            conn = LOCAL.conn
            conn.request('GET', f'/{key}/{key}.xml', headers={'User-Agent':'AsthmaLiteratureAudit/1.0'})
            with conn.getresponse() as response:
                raw = response.read(MAX_BYTES+1)
                result = 'HTTP_' + str(response.status)
                if len(raw) > MAX_BYTES:
                    conn.close()
                    result = 'size_limit'
                elif response.status == 200:
                    record.update(sha256=sha256(raw).hexdigest(), **analyze(pmc, raw))
                    record['attempts'].append(result)
                    break
                elif response.status in (429, 503):
                    retry = response.getheader('Retry-After') or ''
                    delay = max(65, int(retry) if retry.isdigit() else 0)
        except (HTTPException, OSError) as exc:
            result = type(exc).__name__
            if getattr(LOCAL,'conn',None):
                LOCAL.conn.close()
        record['attempts'].append(result)
        record['status'] = result
        if delay:
            pace.pause(delay)
        if result in ('HTTP_400','HTTP_403','HTTP_404','size_limit'):
            break
        if attempt < 2 and not delay:
            time.sleep(2**(attempt+1))
    record['date'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    return record


def records(path):
    if path.exists():
        with path.open() as source:
            for line in source:
                if line.endswith('\n'):
                    yield json.loads(line)


def run(args):
    CACHE.mkdir(parents=True, exist_ok=True)
    lock = (CACHE/'lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
    path = CACHE/(args.scope+'.jsonl')
    if path.exists() and path.stat().st_size:
        with path.open('rb') as source:
            source.seek(-1, 2)
            if source.read(1) != b'\n':
                raise RuntimeError('Incomplete final record; preserve and inspect before resuming')
    done = set()
    order = candidates(args.scope, args.last)
    for r in records(path):
        if next(order, None) != (r['pmcid'], r['part']) or r['version'] != 1:
            raise RuntimeError('Resume inventory differs from completed records')
        done.add(r['pmcid'])
    jobs = ((k, p, 1) for k,p in order)
    jobs = islice(jobs, args.limit)
    pace = Pace(args.rate)
    failed = 0
    counts = Counter()
    with path.open('a') as out, ThreadPoolExecutor(args.workers) as pool:
        while not (ROOT/'.local/stop').exists():
            batch = list(islice(jobs, 4*args.workers))
            if not batch:
                break
            for row in pool.map(lambda item: fetch(item,pace), batch):
                if not row:
                    continue
                status = row['status']
                failed = failed+1 if status not in ('parsed','case_report_skipped','HTTP_404') else 0
                counts[status] += 1
                counts['flagged'] += bool(row.get('flags'))
                counts['errors'] += bool(row.get('errors'))
                counts['tp_flags'] += sum(x[7] for x in row.get('pairs', []))
                done.add(row['pmcid'])
                out.write(json.dumps(row, allow_nan=False, separators=(',',':'))+'\n')
                out.flush()
                if len(done)%500 == 0:
                    print(len(done), dict(counts), flush=True)
                if failed >= 10 or counts['errors'] >= 10:
                    raise RuntimeError('Inspect repeated retrieval or extraction failures')
    print(len(done), dict(counts), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('scope', choices=('direct','broad'))
    parser.add_argument('--last', type=int, default=275)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--rate', type=float, default=2)
    parser.add_argument('--workers', type=int, default=3, choices=range(1,10))
    args = parser.parse_args()
    if not 0 < args.rate <= 8:
        parser.error('Use a positive request rate of at most eight per second')
    run(args)
