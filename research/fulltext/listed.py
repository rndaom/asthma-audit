"""Check PMC inventory versions outside the standard open access and later-version lists."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime
import fcntl
from hashlib import sha256
from itertools import islice
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import collect
import export
from verify_reviews import rows

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INVENTORY = HERE.parent / 'discovery' / 'pmc' / 'versions.csv'


def missing(row, prior):
    """Reserve all v1 jobs in either Y inventory, even ahead of the live scan."""
    pmc = row['pmcid']
    if not re.fullmatch(r'PMC[1-9][0-9]*', pmc):
        raise ValueError('Invalid identifier')
    flags = {row['direct'], row['broad']}
    if flags - {'Y', 'N', ''} or flags == {''}:
        raise ValueError(f'Bad inventory flags for {pmc}')
    if not row['versions']:
        return []
    tokens = row['versions'].split('|')
    if len(set(tokens)) != len(tokens) or not all(re.fullmatch(r'[1-9][0-9]*', t) for t in tokens):
        raise ValueError(f'Bad version list for {pmc}')
    return sorted(int(t) for t in tokens if not (t == '1' and 'Y' in flags)
                  and (pmc, int(t)) not in prior)


def jobs(scope):
    prior = {(r['pmcid'], int(r['version'])) for r in rows(HERE/'direct-versions'/'files.csv')}
    todo = {}
    seen = set()
    for r in rows(INVENTORY):
        if bool(r['direct']) != (scope == 'direct'):
            continue
        k = r['pmcid']
        if k in seen:
            raise ValueError(f'Repeated inventory ID {k}')
        seen.add(k)
        versions = missing(r, prior)
        if versions:
            todo[k] = versions
    shards = sorted((ROOT/'data'/scope).glob('index-*.csv'))
    for part, path in zip(range(0, len(shards)*25, 25), shards):
        if path.name != f'index-{part:04}.csv':
            raise ValueError('Incomplete series of shards')
        for r in rows(path):
            k = r['pmcid']
            for v in todo.pop(k, ()):
                yield k, part, v
    if todo:
        raise ValueError('Listed versions unmatched to search shards')


def check_prefix(path, order):
    count = 0
    if not path.exists():
        return count
    for item in cache_rows(path):
        if (item['pmcid'], item['part'], item['version']) != next(order, None):
            raise ValueError(f'Unexpected cache entry {count+1}')
        export.check(item)
        count += 1
    return count


def stopped():
    return (ROOT/'.local/stop').exists()


def retrieve(path, order, rate, limit):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        count = check_prefix(path, order)
        pending = islice(order, limit)
        pace = collect.Pace(rate)
        failures = 0
        errors = 0
        with path.open('a') as out, ThreadPoolExecutor(2) as pool:
            while not stopped():
                batch = list(islice(pending, 6))
                if not batch:
                    break
                for record in pool.map(lambda x: None if stopped() else collect.fetch(x, pace), batch):
                    if record is None:
                        return
                    export.check(record)
                    out.write(json.dumps(record, allow_nan=False, separators=(',', ':'))+'\n')
                    out.flush()
                    count += 1
                    failures = 0 if record['attempts'][-1] in ('HTTP_200','HTTP_404') else failures+1
                    errors += bool(record.get('errors'))
                    if failures >= 10 or errors >= 10:
                        raise RuntimeError('Inspect repeated failures before continuing')
                    if not count % 250:
                        print(count, flush=True)
        print(f'Completed {count} versions', flush=True)


def read_table(path, fields):
    with path.open(encoding='utf-8', newline='') as src:
        data = csv.DictReader(src, strict=True)
        if data.fieldnames != fields:
            raise ValueError(f'Unexpected columns in {path}')
        for r in data:
            if None in r or None in r.values():
                raise ValueError(f'Malformed row in {path}')
            yield r


def valid_candidate(r):
    if export.withhold(r.get('pmcid'), r['rule']):
        if r['numbers'] != '[withheld]' or r['qualifier']:
            return False
        if r['method'] == 't_pairs':
            return r['rule'] == 'two_sided_bound'
        return r['rule'] in export.RULES.get(r['method'], set())
    nums = r['numbers'].split('|')
    if any(not re.fullmatch(r'[-+]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?', x)
           or not math.isfinite(float(x)) for x in nums):
        return False
    method = r['method']
    if method == 't_pairs':
        if r['rule'] != 'two_sided_bound' or r['qualifier'] not in ('down', 'across') or len(nums) != 3:
            return False
        result = collect.tests.evaluate(*nums[:2])
        return result and result[1] and nums[2] == format(result[0], '.10g')
    return (r['rule'] in export.RULES.get(method, set())
            and r['qualifier'] in ('', 'lt', 'le', 'gt', 'ge', 'equal'))


def verify(path, order):
    """Check the published files against the full eligible sequence, without network access."""
    stats = Counter()
    statuses = Counter()
    methods = Counter()
    counts = Counter()
    by_key = {}
    unique = set()
    compared = set()
    for i, r in enumerate(read_table(path/'files.csv', export.HEADER), 1):
        key = r['pmcid'], int(r['version'])
        if (key[0], int(r['shard']), key[1]) != next(order, None):
            raise ValueError(f'File sequence mismatch at {i}')
        unique.add(key[0])
        good = r['attempts'].split('|')[-1] == 'HTTP_200'
        if ((good and not re.fullmatch(r'[0-9a-f]{64}', r['sha256']))
                or (not good and (r['sha256'] or r['status'] != r['attempts'].split('|')[-1]))):
            raise ValueError(f'Digest or retrieval status mismatch at {i}')
        if (not re.fullmatch(r'[a-zA-Z0-9_.-]{0,64}', r['article_type'])
                or not re.fullmatch(r'[a-zA-Z0-9_|]+', r['attempts'])
                or not re.fullmatch(r'[a-zA-Z0-9_]+', r['status'])
                or set(r['mentions'].split('|')) - {'','title','abstract','keyword','table','body','reference'}
                or not re.fullmatch(r'[A-Za-z0-9_=|]*', r['errors'])
                or datetime.fromisoformat(r['utc']).tzinfo is None):
            raise ValueError(f'Invalid metadata at {i}')
        flags = int(r['flags']) + int(r['t_flags'])
        statuses[r['status']] += 1
        tests = {m:int(r[m] or 0) for m in (*export.RULES, 't_pairs')}
        if min(*tests.values(), int(r['flags']), int(r['t_flags']), int(r['tables'] or 0)) < 0:
            raise ValueError('Negative count')
        if sum(tests.values()):
            if r['status'] != 'parsed' or int(r['tables'] or 0) <= 0:
                raise ValueError('Tests asserted for an unchecked file')
            compared.add(key[0])
        if flags:
            counts[key, False] += int(r['flags'])
            counts[key, True] += int(r['t_flags'])
            by_key[key] = int(r['tables']), tests
        methods.update({m:n for m,n in tests.items() if m == 't_pairs' or r[m]})
        stats.update(files=1, table_documents=int(int(r['tables'] or 0)>0),
                     compared_documents=int(sum(tests.values())>0), flagged_documents=int(flags>0),
                     flag_records=flags, documents_with_failed_methods=int(bool(r['errors'])))
    actual = Counter()
    for r in read_table(path/'candidates.csv', export.DETAIL):
        key = r['pmcid'], int(r['version'])
        tables, tests = by_key.get(key, (0, {}))
        if (not tests.get(r['method']) or not valid_candidate(r)
                or not 1 <= int(r['table']) <= tables or min(int(r['row']), int(r['col'])) < 1):
            raise ValueError(f'Invalid candidate for {key}')
        actual[key, r['method']=='t_pairs'] += 1
    summary = json.loads((path/'summary.json').read_text())
    expected = dict(scope=path.name, summary=dict(stats), statuses=dict(statuses),
                    comparisons=dict(methods), remaining_eligible_in_supplied_index=sum(1 for _ in order))
    if not stats or counts != actual or summary != expected:
        raise ValueError('Candidate counts or summary do not match file rows')
    signature = path/'checksums.sha256'
    if signature.read_text() != digests(path):
        raise ValueError('File content changed after export')
    print(expected)
    print('Distinct PMCIDs attempted:', len(unique), 'compared:', len(compared),
          'flagged:', len({k for k, v in by_key}))


def cache_rows(path):
    with path.open('rb') as src:
        for line in src:
            if not line.endswith(b'\n'):
                raise ValueError('Incomplete cached row')
            yield json.loads(line)


def digests(path):
    return ''.join(f'{sha256((path/name).read_bytes()).hexdigest()}  {name}\n'
                   for name in ('files.csv', 'candidates.csv', 'summary.json'))


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('scope', choices=['direct','broad'])
    cli.add_argument('action', choices=['plan','collect','export','verify'])
    cli.add_argument('--rate', type=float, default=1)
    cli.add_argument('--limit', type=int, help='new requests to collect')
    cli.add_argument('--upto', type=int, help='number of rows to export')
    args = cli.parse_args()
    if not 0 < args.rate <= 2 or any(x is not None and x <= 0 for x in (args.upto,args.limit)):
        cli.error('Use positive counts and a positive rate no higher than 2')
    name = 'listed-'+args.scope
    path = collect.CACHE/(name+'.jsonl')
    order = iter(list(jobs(args.scope)))
    if args.action == 'plan':
        counts = Counter(k for k, _, _ in order)
        print(len(counts), 'PMCIDs,', sum(counts.values()), 'versions')
    elif args.action == 'collect':
        retrieve(path, order, args.rate, args.limit)
    elif args.action == 'verify':
        verify(HERE/name, order)
    else:
        with TemporaryDirectory(dir=collect.CACHE) as folder:
            out = Path(folder)/name
            export.export_rows(name, args.upto, out, cache_rows(path), order)
            (out/'checksums.sha256').write_text(digests(out))
            verify(out, jobs(args.scope))
            target = HERE/name
            target.mkdir(exist_ok=True)
            # Publish the manifest last, so any partial replacement fails verification.
            for filename in ('files.csv','candidates.csv','summary.json','checksums.sha256'):
                (out/filename).replace(target/filename)


if __name__ == '__main__':
    main()
