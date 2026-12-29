"""Check citation accounting and, optionally, archived XML citations."""
import argparse
import csv
import hashlib
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

TARGET = re.compile(r'35305978|10\.1016/j\.jaci\.2022\.02\.029|prognostic factors for polyp recurrence|9378510', re.I)
GROUPS = {'PMC11505379': ('cit0039', 'cit0040'), 'PMC13824477': ('cit0008', 'cit0009')}


def check_xml(row, folder):
    key = row['xml_key']
    path = folder / (key + '.xml')
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == row['sha256'], key
    article = ET.fromstring(raw)
    ids = article.findall('front/article-meta/article-id')
    assert row['pmcid'][3:] in {a.text.removeprefix('PMC') for a in ids if a.text}, key
    refs = [r for r in article.findall('.//ref') if TARGET.search(' '.join(''.join(r.itertext()).split()))]
    assert len(refs) == 1 and refs[0].get('id') in row['locator'], key
    rid = refs[0].get('id')
    body = {i for x in article.findall('.//body//xref') for i in x.get('rid', '').split()}
    if row['pmcid'] in GROUPS:
        start, second = GROUPS[row['pmcid']]
        assert start in body and rid == second and rid not in body, key
    else:
        assert rid in body, key


def main(folder):
    with Path(__file__).with_name('citations.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r['doi'].lower() for r in rows}) == 132
    for field in ('pmid', 'pmcid', 'xml_key'):
        present = [r[field] for r in rows if r[field]]
        assert len(present) == len(set(present))
    keys = ('europe_pmc', 'pubmed_citedin', 'oc_doi', 'oc_pmid_only')
    for r in rows:
        assert None not in r and all(value is not None for value in r.values())
        assert r['locator'] and r['scope'] and r['url'].startswith('https://')
        assert re.fullmatch(r'10\.[0-9]+/\S+', r['doi'])
        assert all(r[k] in {'0', '1'} for k in keys) and any(r[k] == '1' for k in keys)
        assert r['oc_pmid_only'] == '0' or (r['oc_doi'] == '1' and r['pmid'].isdigit())
        if r['evidence'] == 'pmc_xml':
            assert r['level'] == 'context' and re.fullmatch(r'PMC\d+\.\d+', r['xml_key'])
            assert r['pmcid'] == r['xml_key'].split('.')[0] and re.fullmatch('[a-f0-9]{64}', r['sha256'])
            if folder:
                check_xml(r, folder)
        else:
            assert not r['xml_key'] and not r['sha256']
    ep, pm, oc, by_pmid = [{r['doi'] for r in rows if r[k] == '1'} for k in keys]
    assert (len(ep), len(pm), len(oc), len(by_pmid)) == (118, 77, 104, 13)
    assert (len(ep & pm), len((ep | pm) & oc), len(oc - ep - pm)) == (74, 93, 11)
    levels = Counter(r['level'] for r in rows)
    assert levels == {'context': 73, 'reference': 57, 'listing': 2}
    assert sum(r['evidence'] == 'pmc_xml' for r in rows) == 65
    assert {r['pmcid'] for r in rows if r['scope'].startswith('Grouped range')} == set(GROUPS)
    print(f'{len(ep | pm | oc)} DOI records, {dict(levels)}')
    print('65 XML digests, references and body links checked' if folder else 'Ledger only. XML sources were not reread.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--xml-dir', type=Path, help='Directory with the archived PMC version files')
    main(parser.parse_args().xml_dir)
