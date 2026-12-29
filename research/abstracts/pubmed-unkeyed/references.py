"""Retain PubMed correction and retraction references without a related PMID."""
import argparse
import csv
from collections import Counter, defaultdict
import gzip
import io
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
COVERAGE = HERE.parent / 'pubmed-coverage'
sys.path.insert(0, str(COVERAGE))
from inventory import ROOT, RELATIONS, check, read, sha, stop_if_needed

FIELDS = ('page source_pmid relation node group_size ref_sha256 note_status locator '
          'reference_doi source_doi_same direct_doi_ids broad_doi_ids').split()
DIGEST = 'b41f4ee49aca0ff279c18f6b300c12ae608753b3ecdc777c4c2adbba18eabc2e'
DOI = re.compile(r'10\.\d{4,9}/[-A-Za-z0-9._;/():]+')
H = re.compile('[0-9a-f]{64}')


def grouped():
    by_page = defaultdict(set)
    for r in read(COVERAGE / 'links.csv'):
        if not r['other_pmid']:
            by_page[r['page']].add((r['pmid'], r['relation']))
    return by_page


def extract(citation):
    pmid = citation.findtext('PMID')
    for pos, rel in enumerate(citation.findall('CommentsCorrectionsList/CommentsCorrections'), 1):
        kind = rel.get('RefType')
        if kind not in RELATIONS or rel.findtext('PMID'):
            continue
        source = rel.findtext('RefSource') or ''
        note = rel.findtext('Note') or ''
        check(source.strip(), f'Empty citation for {pmid} node {pos}')
        refs = DOI.findall(source)
        check(len(refs) <= 1 and not DOI.search(note), f'Review DOI fields for {pmid}')
        doi = refs[0].rstrip('.').lower() if refs else ''
        status = 'other' if note else 'none'
        lower = note.lower()
        if 'dosage error' in lower:
            where = [s for s in ('abstract', 'article text') if s in lower]
            check(where, f'Check location of dosage note for {pmid}')
            status = 'dosage_' + '_and_'.join(s.split()[0] for s in where)
        yield pmid, kind, str(pos), source, status, doi


def original(cache, groups, stop):
    for p in read(COVERAGE / 'pages.csv'):
        page = p['page']
        if page not in groups:
            continue
        stop_if_needed(stop)
        raw = gzip.decompress((cache / f'{int(page):05d}.xml.gz').read_bytes())
        check(sha(raw) == p['xml_sha256'], f'XML changed for page {page}')
        root = ET.fromstring(raw)
        check(root.tag == 'PubmedArticleSet', 'Unexpected root')
        found = []
        for item in root:
            citation = item.find('MedlineCitation')
            if citation is None:
                citation = item.find('BookDocument')
            check(citation is not None, 'Unrecognized record')
            found.extend(extract(citation))
        counts = Counter((a, b) for a, b, *_ in found)
        check(set(counts) == groups[page], f'Links changed for page {page}')
        for pmid, kind, pos, source, status, doi in found:
            n = counts[pmid, kind]
            locator = source if n > 1 or status.startswith('dosage_') else ''
            yield dict(zip(FIELDS, (page, pmid, kind, pos, str(n),
                                    sha(source.encode('utf-8')), status, locator, doi)))


def annotate(rows):
    dois = {r['reference_doi'] for r in rows if r['reference_doi']}
    source_ids = {r['source_pmid'] for r in rows}
    indexed = {}
    for scope in ('direct', 'broad'):
        matches = defaultdict(set)
        for path in sorted((ROOT / 'data' / scope).glob('index-*.csv')):
            with path.open(encoding='utf-8', newline='') as f:
                reader = csv.reader(f, strict=True)
                check(next(reader)[:3] == ['source', 'id', 'doi'], 'Changed index schema')
                for fields in reader:
                    db, acc, value = fields[:3]
                    doi = value.strip().lower()
                    if doi in dois:
                        matches[doi].add(db + ':' + acc)
                    if db == 'MED' and acc in source_ids:
                        check(scope == 'broad' and acc not in indexed, 'Unexpected source record')
                        indexed[acc] = doi
        for r in rows:
            r[scope + '_doi_ids'] = '|'.join(sorted(matches[r['reference_doi']]))
    check(set(indexed) == source_ids, 'Source missing in broad index')
    for r in rows:
        source = indexed[r['source_pmid']]
        doi = r['reference_doi']
        r['source_doi_same'] = '' if not doi else (
            'unknown' if not source else 'yes' if doi == source else 'no')


def encode(rows):
    buf = io.StringIO(newline='')
    w = csv.DictWriter(buf, FIELDS, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode('utf-8')


def validate(rows, groups):
    expected = {(p, a, b) for p in groups for a, b in groups[p]}
    counts = Counter((r['page'], r['source_pmid'], r['relation']) for r in rows)
    check(set(counts) == expected, 'Missing or extra source and relation')
    nodes = set()
    for r in rows:
        p, a, b, n = (r[k] for k in FIELDS[:4])
        check(n.isdigit() and int(n) >= 1 and (p, a, n) not in nodes, 'Bad node position')
        nodes.add((p, a, n))
        check(str(counts[p, a, b]) == r['group_size'], 'Wrong multiplicity')
        check(H.fullmatch(r['ref_sha256']), 'Invalid citation hash')
        check(r['note_status'] in ('other', 'none', 'dosage_article', 'dosage_abstract',
                                   'dosage_abstract_and_article'), 'Unknown note status')
        show = counts[p, a, b] > 1 or r['note_status'].startswith('dosage_')
        check(bool(r['locator']) == show, 'Unexpected locator')
        if show:
            check(sha(r['locator'].encode('utf-8')) == r['ref_sha256'], 'Changed citation')
        check(not r['reference_doi'] or DOI.fullmatch(r['reference_doi']), 'Invalid DOI')
    annotate(rows)
    return encode(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--xml', type=Path, help='Directory of numbered PubMed .xml.gz batches')
    ap.add_argument('--stop', type=Path, help='Stop between XML batches if this file exists')
    ap.add_argument('--out', type=Path, help='Write replay to a new CSV instead of comparing files')
    args = ap.parse_args()
    check(not args.out or args.xml, '--out requires --xml')
    groups = grouped()
    ledger = HERE / 'references.csv'
    rows = list(original(args.xml, groups, args.stop)) if args.xml else list(read(ledger))
    data = validate(rows, groups)
    check(sha(data) == DIGEST, 'Reconstructed ledger digest differs')
    if args.out:
        with args.out.open('xb') as handle:
            handle.write(data)
    else:
        check(data == ledger.read_bytes(), 'Published ledger differs from reconstruction')
    print(len(groups), 'batches,', sum(map(len, groups.values())), 'source-relation pairs,',
          len(rows), 'references')
    print(dict(Counter(r['relation'] for r in rows)))
    print(dict(Counter(r['note_status'] for r in rows)))
    direct = list(read(HERE.parents[1] / 'relations/unkeyed/references.csv'))
    prior = {sha(r['reference'].encode('utf-8')) for r in direct}
    hits = [r['ref_sha256'] for r in rows if r['ref_sha256'] in prior]
    check(not ({r['target'] for r in direct} & {'MED:' + r['source_pmid'] for r in rows}),
          'Shared original publication')
    print(len(hits), 'entries share', len(set(hits)), 'citation strings with direct search')


if __name__ == '__main__':
    main()
