"""Reconcile listed table files, access decisions and tests for each reviewed batch."""
import csv
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(file):
    with file.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f, strict=True):
            if None in row or None in row.values():
                raise ValueError(f'Incorrect field count in {file}')
            yield row


def index(file, key='item'):
    out = {}
    for r in read(file):
        if not r[key] or r[key] in out:
            raise ValueError(f'Empty or duplicate {key} in {file}')
        out[r[key]] = r
    return out


def check(folder, objects, seen):
    batch = index(folder/'batch.csv')
    status = index(folder/'status.csv')
    files = index(folder/'digests.csv')
    if batch.keys() != status.keys() or files.keys() != {
            k for k, r in status.items() if r['triage_status'] == 'selected_safe_aggregate'}:
        raise ValueError('Review population differs from registered items')
    for k, r in batch.items():
        name = r['key']
        source = objects[name]
        if name in seen or source['type'] != 'table' or not status[k]['skip_or_select_reason']:
            raise ValueError(f'Invalid inclusion or missing reason for {name}')
        seen.add(name)
        for col in ('pmcid', 'key', 'bytes'):
            if not (source[col] == r[col] == status[k][col]):
                raise ValueError(f'Inconsistent {col} for {name}')
        if k in files:
            f = files[k]
            if (f['key'] != name or f['pmcid'] != r['pmcid'] or
                    not (r['bytes'] == f['expected_bytes'] == f['bytes_read']) or
                    not re.fullmatch('[0-9a-f]{64}', f['sha256'])):
                raise ValueError(f'Digest record mismatch for {name}')
    tests, flags = Counter(), Counter()
    blocked = set()
    groups = set()
    for r in read(folder/'checks.csv'):
        k, rule = r['item'], r['rule']
        if (k, rule) in groups or r['pmcid'] != files[k]['pmcid']:
            raise ValueError(f'Mismatched rule group {k} {rule}')
        groups.add((k, rule))
        n, nf = int(r['comparisons']), int(r['flags'])
        if not 0 <= nf <= n or n == 0:
            raise ValueError(f'Invalid test count for {k} {rule}')
        flags[k, rule] = nf
        if rule == 'static_parse':
            blocked.add(k)
        else:
            tests[k] += n
    actual = Counter()
    for r in read(folder/'flags.csv'):
        if r['pmcid'] != files[r['item']]['pmcid']:
            raise ValueError('Flag document mismatch')
        actual[r['item'], r['rule']] += 1
    if actual != flags or blocked.intersection(tests):
        raise ValueError('Unmatched flags or results for a file with a parse limit')
    print(folder.name, 'listed', len(batch), 'opened', len(files), 'limited', len(blocked),
          'parsed without comparisons', len(files.keys() - tests.keys() - blocked),
          'files with comparisons', len(tests), 'rule checks', tests.total(),
          'flag records excluding parse limits', sum(v for (k, _), v in flags.items() if k not in blocked))


def main():
    objects = index(HERE/'objects.csv', 'key')
    seen = set()
    for path in ('content/candidates.csv', 'content-next/batch.csv'):
        for r in read(HERE/path):
            k = r['key']
            if k in seen or objects[k]['type'] != 'table':
                raise ValueError(k)
            seen.add(k)
    for folder in sorted(HERE.glob('batch[0-9]*'), key=lambda p: int(p.name[5:])):
        if (folder/'checks.csv').is_file():
            check(folder, objects, seen)
    print('Unique listed keys assigned', len(seen), 'remaining',
          sum(r['type'] == 'table' for r in objects.values()) - len(seen))


if __name__ == '__main__':
    main()
