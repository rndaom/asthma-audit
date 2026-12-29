"""Revisit MED records present in earlier selections without any abstract text."""
import argparse
import gzip
import json
import xml.etree.ElementTree as ET
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(BASE / 'pubmed-coverage'))
import inventory as pubmed

FIRST = 'broad-number-overlap/streams.csv'
LATER = ('broad-extra-overlap/coverage.csv', 'broad-extra-90000/added.csv',
         'broad-extra-94000/coverage.csv')
EXPECTED = '0489a702a0426ff314805f55770a3ddc7a4220862e632fac7618e8da6c0c2dc4'
OUTPUTS = ('pages.csv', 'links.csv', 'not_returned.csv', 'summary.json')


def queue():
    filled = {r['record'] for r in pubmed.read(BASE / FIRST)}
    earlier = set()
    for path in LATER:
        for r in pubmed.read(BASE / path):
            pubmed.check(r['abstract'] in ('0', '1'), 'Unknown text status')
            earlier.add(r['record'])
            if r['abstract'] == '1':
                filled.add(r['record'])
    missing = {k[4:] for k in earlier - filled if k.startswith('MED:')}

    def med(group):
        for f in sorted((ROOT / 'data' / group).glob('index-*.csv')):
            for r in pubmed.read(f):
                if r['source'] == 'MED':
                    yield r['id']

    direct = set(med('direct'))
    ids = [k for k in med('broad') if k in missing and k not in direct]
    pubmed.check(len(ids) == len(set(ids)) and pubmed.ids_hash(ids) == EXPECTED,
                 'Unexpected source keys or order')
    return ids


def check_abstract_notice(directory=None):
    # Distinct DOI targets of the only selected link without a partner PMID.
    path = HERE / 'abstract_targets.csv'
    rows = list(pubmed.read(path))
    named = [r['target_doi'] for r in rows]
    pubmed.check(len(set(named)) == len(named) == 99 and
                 all(r['source_pmid'] == '42561158' and int(r['position']) == i
                     for i, r in enumerate(rows, 1)), 'Abstract target order')
    if directory:
        raw = gzip.decompress((directory / '00017.xml.gz').read_bytes())
        found = []
        for r in ET.fromstring(raw).findall('PubmedArticle/MedlineCitation'):
            if r.findtext('PMID') != '42561158':
                continue
            for node in r.findall('CommentsCorrectionsList/CommentsCorrections'):
                if node.get('RefType') == 'ErratumFor' and not node.findtext('PMID'):
                    found.append(node.findtext('RefSource').removeprefix('doi: ').strip())
        pubmed.check(found == named, 'Original DOI targets differ')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, help='Compare all original response files')
    parser.add_argument('--fetch', action='store_true', help='Request a separate snapshot')
    parser.add_argument('--out', type=Path, help='New inventory directory for a new snapshot')
    parser.add_argument('--stop', type=Path, help='Stop before the next batch if this file exists')
    args = parser.parse_args()
    if args.fetch and not (args.cache and args.out):
        parser.error('--fetch needs a new --cache and --out')
    if args.out and not args.fetch:
        parser.error('--out is for new snapshots only')
    pubmed.stop_if_needed(args.stop)
    ids = queue()
    pubmed.QUEUE_HASH = EXPECTED
    args.pages = (len(ids) + pubmed.SIZE - 1) // pubmed.SIZE
    if args.fetch:
        args.cache.mkdir(parents=True, exist_ok=False)
        args.out.mkdir(parents=True, exist_ok=False)
        result = pubmed.replay(ids, args)
    else:
        check_abstract_notice(args.cache)
        tables = [list(pubmed.read(HERE / p)) for p in OUTPUTS[:3]]
        result = pubmed.totals(ids, *tables)
        pubmed.check([(r['pmid'], r['relation']) for r in tables[1] if not r['other_pmid']]
                     == [('42561158', 'ErratumFor')], 'Unexpected blank targets')
        pubmed.check(result == json.loads((HERE / OUTPUTS[3]).read_text(encoding='utf-8')),
                     'Summary mismatch')
        if args.cache:
            with tempfile.TemporaryDirectory() as temp:
                args.out = Path(temp)
                pubmed.replay(ids, args)
                for name in OUTPUTS:
                    pubmed.check((HERE / name).read_bytes() == (args.out / name).read_bytes(),
                                 f'Archive mismatch in {name}')
    pubmed.check(result['remaining'] == 0, 'Incomplete queue')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
