"""Cross-check retained abstract coverage against fixed full-text and review cutoffs."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import islice
from pathlib import Path
import sys

sys.path.insert(0, str(Path('scripts').resolve()))
from coverage import broad_text, rows

FULL = Path('research/fulltext')
METHODS = ('aggregate_counts', 'intervals', 'regression', 'scales', 't_pairs')


def index(scope):
    for path in sorted(Path('data', scope).glob('index-*.csv')):
        for row in rows(path):
            yield row['source'] + ':' + row['id'], row


def reviewed(scope, limit):
    if scope == 'listed-broad':
        yield from rows(FULL / scope / 'adjudications.csv')
        return
    last = 0
    for batch in rows(FULL / scope / 'reviewed.csv'):
        if int(batch['last']) > limit:
            break
        assert int(batch['first']) == last + 1
        last = int(batch['last'])
        yield from rows(FULL / batch['folder'] / 'adjudications.csv')
    assert last == limit


def main():
    direct = {key for key, row in index('direct')}
    covered = broad_text()
    missing = {}
    for key, row in index('broad'):
        if key in direct or key in covered:
            continue
        pmcid = row['pmcid'] or (row['id'] if row['source'] == 'PMC' else '')
        missing[key] = pmcid
    assert len(missing) == 80221
    assert sha256(''.join(k+'\n' for k in sorted(missing)).encode()).hexdigest() == (
        '80490cef8852ce3ee406721c1e4df3732e0e261c07bc7661b30f0c48b899e424')
    print('No retained text by source', Counter(k.split(':')[0] for k in missing))
    pmcids = set(missing.values()) - {''}
    assert len(pmcids) == sum(bool(k) for k in missing.values()) == 60093
    stages = defaultdict(set)
    matches = []
    for scope, limit in [('broad', 225000), ('listed-broad', 30000)]:
        flags = Counter()
        count = 0
        for row in islice(rows(FULL / scope / 'files.csv'), limit):
            count += 1
            k = row['pmcid']
            if k not in pmcids:
                continue
            stages['requested'].add(k)
            if row['status'] != 'parsed':
                continue
            stages['parsed'].add(k)
            if int(row['tables']):
                stages['tables'].add(k)
            if any(int(row[m] or 0) for m in METHODS):
                stages['compared'].add(k)
            n = int(row['flags']) + int(row['t_flags'])
            if n:
                flags[k, row['version'], row['sha256']] = n
                stages['flagged'].add(k)
        assert count == limit
        found = [r for r in reviewed(scope, limit)
                 if (r['pmcid'], r['version'], r['sha256']) in flags]
        assert Counter((r['pmcid'], r['version'], r['sha256']) for r in found) == flags
        matches.extend(found)
    for name, files in stages.items():
        print(name, sum(k in files for k in missing.values()), 'IDs,', len(files), 'PMCIDs')
    pending = pmcids - stages['requested']
    inventory = {r['pmcid']: bool(r['versions'])
                 for r in rows(Path('research/discovery/pmc/versions.csv'))
                 if r['pmcid'] in pending}
    assert pending == inventory.keys()
    listed = sum(inventory.values())
    print('No request:', len(missing) - len(pmcids), 'without a PMCID,',
          len(pending) - listed, 'without a listed version,', listed, 'listed')
    print('Entries', len(matches), Counter(r['verdict'] for r in matches))
    print('Relevance', Counter(r['asthma_relevance'] for r in matches))
    for r in matches:
        print(r['review_id'], r['pmcid'], r['version'], r['verdict'], r['asthma_relevance'])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    main()
