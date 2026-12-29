"""Reconcile PubMed EFetch batches against the broad-only MED records.

NCBI terms and copyright: https://www.ncbi.nlm.nih.gov/home/about/policies/
Keep the downloaded citations local. This program exports counts, digests and IDs.
"""
import argparse
import csv
from collections import Counter
from datetime import datetime, timezone
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SIZE = 180
QUEUE_HASH = '6ec6dcf576b738f58cbac34c4353e7b565bbd207a3a18e387dedc7c2350b8bdc'
PAGE_FIELDS = ('page start count ids_sha256 received with_text book_texts distinct_relations '
               'xml_sha256 text_sha256 utc').split()
LINK_FIELDS = 'page pmid relation other_pmid'.split()
MISSING_FIELDS = 'page position pmid'.split()
RELATIONS = {'ErratumIn', 'ErratumFor', 'ExpressionOfConcernIn', 'ExpressionOfConcernFor',
             'RetractionIn', 'RetractionOf', 'RetractedandRepublishedIn',
             'RetractedandRepublishedFrom', 'PartialRetractionIn', 'PartialRetractionOf'}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ids_hash(ids):
    return sha(('\n'.join(ids) + '\n').encode('ascii'))


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, strict=True):
            check(None not in r and None not in r.values(), f'Uneven CSV at {path.name}')
            yield r


def queue():
    """Original source records, in broad index order. No fuzzy name or DOI matches."""
    def med(group):
        for path in sorted((ROOT / 'data' / group).glob('index-*.csv')):
            for r in read(path):
                if r['source'] == 'MED':
                    yield r['id']

    previous = set()
    for name in ['broad-number-overlap/streams.csv', 'broad-extra-overlap/coverage.csv',
                 'broad-extra-90000/added.csv', 'broad-extra-94000/coverage.csv']:
        for r in read(HERE.parent / name):
            if r['record'].startswith('MED:'):
                previous.add(r['record'][4:])
    direct = set(med('direct'))
    ids = [n for n in med('broad') if n not in direct and n not in previous]
    check(len(set(ids)) == len(ids) and ids_hash(ids) == QUEUE_HASH, 'Queue changed')
    return ids


def stop_if_needed(flag):
    if flag is not None and flag.exists():
        raise SystemExit('Stop requested')


def parse(raw, wanted):
    root = ET.fromstring(raw)
    check(root.tag == 'PubmedArticleSet', 'Unexpected response')
    texts, relations, book_texts = {}, set(), 0
    for item in root:
        if item.tag == 'PubmedArticle':
            citation = item.find('MedlineCitation')
            path = 'Article/Abstract/AbstractText'
        elif item.tag == 'PubmedBookArticle':
            citation = item.find('BookDocument')
            path = 'Abstract/AbstractText'
        else:
            raise ValueError('Unexpected entry ' + item.tag)
        n = citation.findtext('PMID')
        check(n in wanted and n not in texts, 'Unexpected or repeated PMID')
        parts = [''.join(x.itertext()) for x in citation.findall(path)]
        texts[n] = ' '.join(' '.join(parts).split())
        if item.tag == 'PubmedBookArticle' and texts[n]:
            book_texts += 1
        for link in citation.findall('CommentsCorrectionsList/CommentsCorrections'):
            kind = link.get('RefType')
            if kind in RELATIONS:
                target = link.findtext('PMID') or ''
                check(not target or target.isdigit(), 'Malformed related PMID')
                relations.add((n, kind, target))
    check(len(texts) * 10 >= len(wanted) * 9, 'Check low response count')
    return texts, sorted(relations), book_texts


def get_batch(wanted):
    now = datetime.now(ZoneInfo('America/New_York'))
    if now.weekday() < 5 and 5 <= now.hour < 21:
        raise SystemExit('Use the NCBI off-peak window, 9 pm to 5 am Eastern or weekends')
    url = ('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed'
           '&retmode=xml&tool=asthma_audit&id=' + ','.join(wanted))
    contact = os.environ.get('NCBI_EMAIL')
    if not contact:
        raise SystemExit('Set NCBI_EMAIL to your NCBI contact address to request new pages')
    url += '&' + urllib.parse.urlencode({'email': contact})
    req = urllib.request.Request(url, headers={
        'User-Agent': 'asthma-audit/1 (+https://github.com/rndaom/asthma-audit)',
        'Accept-Encoding': 'gzip'})
    limit = 16 * 1024**2
    with urllib.request.urlopen(req, timeout=65) as res:
        if res.headers.get('Content-Encoding', '').lower() == 'gzip':
            with gzip.GzipFile(fileobj=res) as f:
                raw = f.read(limit)
        else:
            raw = res.read(limit)
    check(len(raw) < limit, 'Large response')
    return raw


def obtain(folder, i, wanted, fetch):
    data = folder / f'{i:05d}.xml.gz'
    receipt = data.with_suffix('.meta')
    if data.exists() or receipt.exists() or not fetch:
        meta = json.loads(receipt.read_text(encoding='utf-8'))
        packed = data.read_bytes()
        check(sha(packed) == meta['sha256'], f'Compressed digest at {i}')
        raw = gzip.decompress(packed)
        texts, links, book_texts = parse(raw, set(wanted))
    else:
        raw = get_batch(wanted)
        texts, links, book_texts = parse(raw, set(wanted))
        packed = gzip.compress(raw, compresslevel=4, mtime=0)
        meta = dict(start=SIZE*i, count=len(wanted), ids_sha256=ids_hash(wanted),
                    received=len(texts), sha256=sha(packed), xml_sha256=sha(raw),
                    utc=datetime.now(timezone.utc).isoformat())
        with data.open('xb') as f:
            f.write(packed)
        with receipt.open('x', encoding='utf-8') as f:
            print(json.dumps(meta, sort_keys=True), file=f)
    check((meta['start'], meta['count'], meta['ids_sha256'], meta['received'], meta['xml_sha256'])
          == (SIZE*i, len(wanted), ids_hash(wanted), len(texts), sha(raw)), f'Receipt mismatch at {i}')
    return meta, texts, links, book_texts


def totals(ids, pages, links, missing):
    check(0 < len(pages) <= (len(ids) + SIZE - 1)//SIZE, 'Invalid number of pages')
    returned, with_text, named, times = 0, 0, 0, []
    by_page = Counter(int(r['page']) for r in links)
    gaps = Counter(int(r['page']) for r in missing)
    for i, page in enumerate(pages):
        batch = ids[i*SIZE:(i+1)*SIZE]
        check(list(page) == PAGE_FIELDS and int(page['page']) == i, 'Page order or columns')
        check(int(page['count']) == len(batch) and int(page['start']) == i*SIZE
              and ids_hash(batch) == page['ids_sha256'], f'Identifier order at {i}')
        got = int(page['received'])
        full = int(page['with_text'])
        check(len(batch) - got == gaps[i] and 0 <= full <= got <= len(batch), f'Count at {i}')
        check(0 <= int(page['book_texts']) <= full, f'Book abstract count at {i}')
        check(int(page['distinct_relations']) == by_page[i], f'Link count at {i}')
        for name in ('xml_sha256', 'text_sha256'):
            digest = page[name]
            check(len(digest) == 64 and bytes.fromhex(digest).hex() == digest, 'Invalid digest')
        times.append(datetime.fromisoformat(page['utc']))
        check(times[-1].utcoffset() == timezone.utc.utcoffset(None), 'Expected UTC')
        named += len(batch)
        returned += got
        with_text += full
    check(times == sorted(times), 'Out of order retrieval')
    absent = set()
    for gap in missing:
        k = int(gap['position']) - 1
        check(list(gap) == MISSING_FIELDS and 0 <= k < named and k//SIZE == int(gap['page'])
              and ids[k] == gap['pmid'] and ids[k] not in absent, 'Invalid missing entry')
        absent.add(ids[k])
    keys = set()
    for r in links:
        i = int(r['page'])
        k = tuple(r.values())
        check(list(r) == LINK_FIELDS and 0 <= i < len(pages) and k not in keys
              and r['pmid'] in ids[i*SIZE:(i+1)*SIZE] and r['pmid'] not in absent
              and r['relation'] in RELATIONS and (not r['other_pmid'] or r['other_pmid'].isdigit()),
              'Link key or direction')
        keys.add(k)
    check(named == returned + len(absent), 'Coverage mismatch')
    books = sum(int(p['book_texts']) for p in pages)
    return dict(queue=len(ids), queue_sha256=QUEUE_HASH, pages=len(pages), requested=named,
                remaining=len(ids)-named, received=returned, not_returned=len(absent),
                with_text=with_text, without_text=returned-with_text,
                article_abstracts=with_text-books, book_abstracts=books,
                identifiers_with_selected_links=len({r['pmid'] for r in links}),
                distinct_relations=dict(sorted(Counter(r['relation'] for r in links).items())),
                relations_without_target_pmid=sum(not r['other_pmid'] for r in links))


def replay(ids, args):
    pages, links, missing = [], [], []
    check(0 < args.pages <= (len(ids)+SIZE-1)//SIZE, 'Bad page limit')
    for i in range(args.pages):
        stop_if_needed(args.stop)
        start = SIZE*i
        wanted = ids[start:start+SIZE]
        new_page = args.fetch and not (args.cache / f'{i:05d}.xml.gz').exists()
        meta, texts, edges, book_texts = obtain(args.cache, i, wanted, args.fetch)
        h = hashlib.sha256()
        for pos, n in enumerate(wanted, start+1):
            if n not in texts:
                missing.append(dict(page=i, position=pos, pmid=n))
                continue
            h.update((n+'\t'+texts[n]+'\n').encode('utf-8'))
        for pmid, relation, other in edges:
            links.append(dict(page=i, pmid=pmid, relation=relation, other_pmid=other))
        pages.append(dict(page=i, start=start, count=len(wanted), ids_sha256=meta['ids_sha256'],
                          received=len(texts), with_text=sum(bool(t) for t in texts.values()),
                          book_texts=book_texts, distinct_relations=len(edges),
                          xml_sha256=meta['xml_sha256'],
                          text_sha256=h.hexdigest(), utc=meta['utc']))
        if new_page and i + 1 < args.pages:
            time.sleep(1.9)
    result = totals(ids, pages, links, missing)
    stop_if_needed(args.stop)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, header, records in [('pages', PAGE_FIELDS, pages), ('links', LINK_FIELDS, links),
                                  ('not_returned', MISSING_FIELDS, missing)]:
        with (args.out / (name+'.csv')).open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=header, lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
    (args.out/'summary.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pages', type=int)
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--stop', type=Path)
    parser.add_argument('--fetch', action='store_true', help='Request missing pages only')
    args = parser.parse_args()
    stop_if_needed(args.stop)
    ids = queue()
    if args.pages is None and not args.cache and not args.out and not args.fetch:
        result = totals(ids, *[list(read(HERE/name)) for name in
                                ['pages.csv', 'links.csv', 'not_returned.csv']])
        check(result == json.loads((HERE/'summary.json').read_text(encoding='utf-8')),
              'Summary differs from the ledger')
    elif not (args.pages and args.cache and args.out):
        parser.error('Use --pages, --cache and --out together')
    elif args.out.resolve() == HERE or args.cache.resolve() == HERE:
        parser.error('Use a separate local destination outside the report directory')
    elif args.fetch:
        args.cache.mkdir(parents=True, exist_ok=True)
        with (args.cache.parent/'lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            queue_path = args.cache.parent/'requested.txt'
            if queue_path.exists():
                check(sha(queue_path.read_bytes()) == QUEUE_HASH, 'Different request list')
            else:
                with queue_path.open('x', encoding='ascii') as f:
                    f.write('\n'.join(ids)+'\n')
            result = replay(ids, args)
    else:
        result = replay(ids, args)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
