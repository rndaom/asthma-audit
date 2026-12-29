"""Count additional Europe PMC records with abstract text, by source and ID."""
import argparse
from collections import Counter
import csv
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(BASE / 'broad-coverage'))
import snapshot

QUERY = snapshot.QUERY + ' AND NOT SRC:MED AND HAS_ABSTRACT:y'
PRIOR = ('broad-number-overlap/streams.csv', 'broad-extra-overlap/coverage.csv',
         'broad-extra-90000/added.csv', 'broad-extra-94000/coverage.csv')
RECORD_FIELDS = 'record page position membership earlier_text'
PAGE_FIELDS = 'page utc records total keys_sha256 projected_json_sha256'
SOURCE_FIELDS = ('source original earlier_text pubmed_article secondary_prose book_text '
                 'new_nonmed with_text without_text')


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f, strict=True):
            check(None not in row and None not in row.values(), f'Uneven columns in {path}')
            yield row


def digest(data):
    return hashlib.sha256(data).hexdigest()


def keys_digest(ids):
    return digest(''.join(i + '\n' for i in ids).encode())


def page_rows(folder, download, stop):
    """Use the same field projection and page format as the earlier broad search."""
    if download:
        folder.mkdir(parents=True, exist_ok=False)
    snapshot.QUERY = QUERY
    previous = set()
    cursor = '*'
    for n in range(100):
        if stop and stop.exists():
            raise SystemExit('Stopped before page ' + str(n))
        check(cursor not in previous, f'Cursor repeated at page {n}')
        previous.add(cursor)
        if download and n:
            time.sleep(2)
        rows, info, _, _ = snapshot.page_data(folder, n, cursor, download)
        projected = gzip.decompress((folder / f'{n:05d}.json.gz').read_bytes())
        check(all(str(r.get('abstractText') or '').strip() for r in rows),
              f'Empty abstract on page {n}')
        ids = [snapshot.key(r) for r in rows]
        yield (n, info['observed'], len(ids), info['total'], keys_digest(ids),
               digest(projected)), ids
        if not info['next']:
            check(len(list(folder.glob('*.json.gz'))) == n + 1, 'Unexpected extra page')
            return
        check(ids, f'Unexpected empty intermediate page {n}')
        cursor = info['next']
    raise ValueError('Page limit reached')


def public_pages():
    records = iter(read(HERE / 'records.csv'))
    for r in read(HERE / 'pages.csv'):
        n, count = int(r['page']), int(r['records'])
        check(0 <= count <= 1000, 'Invalid page size')
        ids = []
        for j in range(count):
            row = next(records, None)
            check(row and (row['page'], row['position']) == (str(n), str(j + 1)),
                  f'Missing or reordered record {n}/{j+1}')
            ids.append(row['record'])
        check(keys_digest(ids) == r['keys_sha256'], f'Changed keys on {n}')
        raw = r['projected_json_sha256']
        check(len(raw) == 64 and bytes.fromhex(raw), f'Invalid digest on {n}')
        yield (n, r['utc'], count, int(r['total']), r['keys_sha256'], raw), ids
    check(next(records, None) is None, 'Extra records')


def baseline():
    direct = snapshot.index_keys('direct')
    broad = snapshot.index_keys('broad') - direct
    extra = {snapshot.key(r) for r in read(ROOT / 'research/discovery/date-check/differences.csv')
             if r['direct'] == r['broad'] == '0' and r['final_date_window'] == '1'}
    old = {r['record'] for name in PRIOR for r in read(BASE / name)
           if r.get('abstract', '1') == '1'}
    old_in = broad & old
    counts = [Counter(k.split(':')[0] for k in keys) for keys in (broad, old_in)]
    queue = set()
    main = set()
    for batch in read(BASE / 'pubmed-overlap/batches.csv'):
        path = BASE / 'pubmed-overlap' / batch['through'] / 'coverage.csv'
        for r in read(path):
            k = r['record']
            check(k.startswith('MED:') and k in broad and k not in queue and k not in old,
                  f'Unexpected PubMed record {k}')
            queue.add(k)
            if r['abstract'] == '1':
                main.add(k)
    secondary, books = set(), set()
    for r in read(BASE / 'pubmed-other/fields.csv'):
        if r['status'] == 'prose':
            k = r['record']
            check(k in queue and k not in main, f'Unexpected secondary record {k}')
            (books if r['type'] == 'book' else secondary).add(k)
    check(not secondary & books, 'Book and article counted together')
    check(len(queue) == json.loads((BASE / 'pubmed-coverage/summary.json').read_text())['queue'],
          'Incomplete PubMed queue')
    for group in (main, secondary, books):
        counts.append(Counter({'MED': len(group)}))
    return direct, broad, extra, old, counts


def reconcile(inputs):
    direct, broad, extra, old, counts = baseline()
    manifests, positions = [], []
    seen, new = set(), set()
    for n, (page, ids) in enumerate(inputs):
        check(n == page[0] and page[2] == len(ids), 'Out of sequence')
        check(datetime.fromisoformat(page[1]).utcoffset() is not None, 'Missing time zone')
        manifests.append(page)
        for j, k in enumerate(ids, 1):
            src, sep, ident = k.partition(':')
            check(src and src != 'MED' and sep and ident and k not in seen and k not in direct,
                  f'Unexpected or repeated key {k}')
            seen.add(k)
            group = ('broad_only' if k in broad else 'date_addition' if k in extra else 'outside')
            positions.append((k, n, j, group, int(k in old)))
            if k in broad and k not in old:
                new.add(k)
    check(manifests and {r[3] for r in manifests} == {len(seen)}, 'Search count changed')
    counts.append(Counter(k.split(':')[0] for k in new))
    sources = []
    for src in sorted(counts[0]):
        columns = [c[src] for c in counts]
        covered = sum(columns[1:])
        check(covered <= columns[0], 'Overcount ' + src)
        sources.append((src, *columns, covered, columns[0] - covered))
    info = dict(query=QUERY, pages=len(manifests), returned=len(seen),
                returned_by_source=dict(Counter(k.split(':')[0] for k in seen)),
                broad_only_matches=len(seen & broad), previous_broad_text=len(seen & old & broad),
                new_broad_text=len(new), new_broad_ids_sha256=keys_digest(sorted(new)),
                outside_broad_only=len(seen - broad), prior_text_outside=len((seen - broad) & old),
                original_broad_only=len(broad), with_text=sum(r[-2] for r in sources),
                without_text=sum(r[-1] for r in sources))
    return info, (('pages.csv', PAGE_FIELDS, manifests), ('records.csv', RECORD_FIELDS, positions),
                  ('sources.csv', SOURCE_FIELDS, sources))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pages', type=Path, help='Local projected Europe PMC pages')
    parser.add_argument('--collect', action='store_true', help='Collect once into a new directory')
    parser.add_argument('--out', type=Path, help='Write a separate inventory to a new directory')
    parser.add_argument('--stop', type=Path, help='Stop before the next page if this file exists')
    args = parser.parse_args()
    if args.collect and not (args.pages and args.out):
        parser.error('--collect requires --pages and --out')
    if args.out and not args.pages:
        parser.error('--out requires --pages')
    inputs = page_rows(args.pages, args.collect, args.stop) if args.pages else public_pages()
    info, tables = reconcile(inputs)
    summary = json.dumps(info, indent=2, sort_keys=True) + '\n'
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for name, fields, rows in tables:
            snapshot.write_csv(args.out / name, fields, rows)
        (args.out / 'summary.json').write_text(summary, encoding='utf-8')
    else:
        for name, fields, rows in tables:
            with (HERE / name).open(encoding='utf-8', newline='') as f:
                got = list(csv.reader(f, strict=True))
            check(got == [fields.split()] + [list(map(str, r)) for r in rows], name)
        check(summary == (HERE / 'summary.json').read_text(encoding='utf-8'), 'summary.json')
    print(summary, end='')


if __name__ == '__main__':
    main()
