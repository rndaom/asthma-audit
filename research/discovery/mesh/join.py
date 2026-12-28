"""Join PMID lists locally. The default cutoff is the frozen broad snapshot."""
import csv
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / 'data'


def inventory(name, cutoff, checksums):
    ids = set()
    count = 0
    selected = [p for p in sorted((DATA / name).glob('index-*.csv')) if int(p.stem[6:]) <= cutoff]
    if not selected or [int(p.stem[6:]) for p in selected] != list(range(0, cutoff + 1, 25)):
        raise ValueError(f'Non-contiguous inventory {name}')
    for path in selected:
        with path.open('rb') as f:
            digest = hashlib.sha256()
            for block in iter(lambda: f.read(65536), b''):
                digest.update(block)
        checksums.append([name, path.name, digest.hexdigest()])
        with path.open(newline='') as source:
            for item in csv.DictReader(source):
                count += 1
                if item['source'] == 'MED':
                    ids.add(item['id'])
    return ids, count


def join(complete):
    direct = json.loads((DATA / 'direct/summary.json').read_text())
    broad = json.loads((DATA / 'broad/summary.json').read_text())
    if not direct['cursor_exhausted'] or (complete and not broad['cursor_exhausted']):
        raise ValueError('Requested inventory incomplete')
    label = 'complete' if complete else '0275'
    checksums = []
    last = max(int(p.stem[6:]) for p in (DATA / 'broad').glob('index-*.csv')) if complete else 275
    a, n = inventory('direct', 200, checksums)
    b, m = inventory('broad', last, checksums)
    if n != 223698 or m != (broad['unique_records'] if complete else 299986):
        raise ValueError('Inventory size mismatch')
    print('direct rows, PMIDs', n, len(a), 'broad rows, PMIDs', m, len(b))
    frozen = HERE / f'inputs-{label}.csv'
    if frozen.exists():
        with frozen.open() as f:
            if list(csv.reader(f))[1:] != checksums:
                raise ValueError('Input files changed since previous join')
    else:
        with frozen.open('w') as f:
            out = csv.writer(f, lineterminator='\n')
            out.writerow(['inventory', 'shard', 'sha256'])
            out.writerows(checksums)
    counts = {}
    with (HERE / 'pubmed.csv').open() as f, (HERE / f'gaps-{label}.csv').open('w') as dest:
        data = csv.DictReader(f)
        counts = {key: Counter() for key in ['all', *data.fieldnames[1:]]}
        out = csv.writer(dest, lineterminator='\n')
        out.writerow(['pmid', 'in_broad'])
        for row in data:
            pmid = row['pmid']
            tag = ('direct' if pmid in a else '') + ('broad' if pmid in b else '')
            for key in counts:
                if key == 'all' or row[key]:
                    counts[key][tag] += 1
            if pmid not in a:
                out.writerow([pmid, int(pmid in b)])
    with (HERE / 'retractions.csv').open() as f:
        notices = {r['notice_pmid'] for r in csv.DictReader(f) if r['notice_pmid']}
        counts['distinct_linked_notices'] = Counter(
            ('direct' if i in a else '') + ('broad' if i in b else '') for i in notices)
    with (HERE / f'counts-{label}.csv').open('w') as dest:
        out = csv.writer(dest, lineterminator='\n')
        out.writerow(['subset', 'total', 'in_both', 'direct_only', 'broad_only', 'neither'])
        for key, c in counts.items():
            out.writerow([key, sum(c.values()), c['directbroad'], c['direct'], c['broad'], c['']])


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--complete']):
        sys.exit('Usage: python join.py [--complete]')
    join('--complete' in sys.argv)
