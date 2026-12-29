"""Reconcile selected ledger changes. Optionally check archived XML and index entries."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent.parent
ACTION = 'genuine_previously_missed_action'
UNKNOWN = 'unknown_or_access_limited'
UNCLASSIFIED = 'unknown_erratum_or_notice'
MINOR = 'minor_erratum'
SUBSTANTIVE = 'substantive_erratum'
FALSE = 'false_positive_notice_flag'


def ledger(filename, key, total):
    with (HERE / filename).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    data = {r[key]:r for r in rows}
    assert len(rows) == len(data) == total
    return data


def check(data, expected):
    groups = Counter(r['disposition_group'] for r in data.values())
    types = Counter(r['notice_subtype'] for r in data.values() if r['disposition_group'] == ACTION)
    actual = (groups[ACTION], groups[UNKNOWN], groups[FALSE], types[MINOR], types[SUBSTANTIVE], types[UNCLASSIFIED])
    assert actual == expected
    print(len(data), actual)


def apply(row, pmcid, before, after):
    assert row['pmcid'] == 'PMC' + pmcid
    assert (row['disposition_group'], row['notice_subtype']) == before
    row['disposition_group'], row['notice_subtype'] = after


def inspect(root, path, row, digest, cues):
    xml = ET.parse(root / 'research/notices' / path)
    article, = [a for a in xml.iter('article')
                if a.findtext('front/article-meta/article-id[@pub-id-type="pmcid"]') == row['pmcid']]
    assert article.get('article-type') == 'correction' and article.find('body') is None
    meta = article.find('front/article-meta')
    assert meta.findtext('article-id[@pub-id-type="doi"]').lower() == row['doi'].lower()
    link, = meta.findall('related-article[@related-article-type="corrected-article"]')
    assert 'MED:' + link.findtext('pub-id[@pub-id-type="pmid"]') == row['target_or_related_id']
    assert link.findtext('pub-id[@pub-id-type="doi"]').lower() == row['target_or_related_doi'].lower()
    p, = article.findall('back/ack/p')
    s = ' '.join(''.join(p.itertext()).split())
    assert hashlib.sha256(s.encode()).hexdigest() == digest
    assert all(cue in s for cue in cues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path)
    root = parser.parse_args().cache
    broad = ledger('broad-0250/broad_0250_dispositions.csv', 'b250_id', 208)
    ext = ledger('extension/extension_dispositions.csv', 'ext_id', 277)
    other = ledger('broad-0300/broad_0300_dispositions.csv', 'b300_id', 317)
    check(broad, (157,30,21,30,20,3))
    apply(broad['B250P2-049'], '9755480', (UNKNOWN,UNCLASSIFIED), (ACTION,MINOR))
    check(broad, (158,29,21,31,20,3))
    check(ext, (164,56,56,14,44,11))
    apply(ext['EXTB1-020'], '7816113', (FALSE,'not_a_notice'), (UNKNOWN,UNCLASSIFIED))
    apply(ext['EXB3-061'], '8593551', (ACTION,UNCLASSIFIED), (ACTION,MINOR))
    check(ext, (164,57,55,15,44,10))
    apply(ext['EXTB2-067'], '11222916', (UNKNOWN,UNCLASSIFIED), (ACTION,SUBSTANTIVE))
    check(ext, (165,56,55,15,45,10))
    row = other['B300-P1-027']
    assert (row['pmcid'],row['notice_subtype']) == ('PMC4891461',UNCLASSIFIED)
    if root:
        inspect(root, 'broad-0250/scratch/part2/pmc_PMC9755480.xml', broad['B250P2-049'],
                '9b14402dc861a62c433319fa87a2cd69988632d9b8406b7b7161b1de31df8553',
                ['affiliation','Sept 23, 2021'])
        inspect(root, 'extension/scratch/broad-2/pmc_batch_2.xml', ext['EXTB2-067'],
                'd4a1f5b49e112976ef241b1c05896ed5683603490f3717985fed48417b0f9e6b',
                ['weighting error','Northern Ireland','tables 1 and 2','unchanged','March 21, 2024'])
        notice = ET.parse(root / 'research/notices/broad-0300/scratch/p1/pmc_PMC4891461.xml')
        with gzip.open(root / '.local/direct/00081.json.gz') as f:
            record, = [r for r in json.load(f) if r['source']=='MED' and r['id']=='26328010']
        assert any(r.get('id') == '27347356' and r['type'] == 'Erratum in'
                   for r in record['commentCorrectionList']['commentCorrection'])
        abstract = ' '.join(''.join(notice.find('.//article-meta/abstract').itertext()).split())
        original = record['abstractText']
        assert original[326] == '-' and original[:326]+original[327:] == abstract
        print('Verified two corrections and one repeated abstract')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
