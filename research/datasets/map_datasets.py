"""Rebuild the DataCite title screen from public metadata, without opening files."""
import csv
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'scratch'
QUERY = ('https://api.datacite.org/dois?query=titles.title:asthma&resource-type-id=dataset'
         '&page%5Bsize%5D=1000&fields%5Bdois%5D=doi,titles,publisher,version,'
         'publicationYear,relatedIdentifiers,created,updated,state,url')
VERSIONS = {'HasVersion', 'IsVersionOf', 'IsNewVersionOf', 'IsPreviousVersionOf', 'IsIdenticalTo'}
PAPERS = {'IsSupplementTo', 'IsPublishedIn', 'IsDocumentedBy', 'IsDescribedBy'}
SIGNALS = re.compile(r'\b(retract\w*|withdraw\w*|withdrawn|correct(?:ion|ed)|corrigendum|erratum|removed|deprecated|superseded)\b', re.I)


def fetch():
    CACHE.mkdir(exist_ok=True)
    records = {}
    url = QUERY
    page = 0
    while url:
        page += 1
        path = CACHE / f'all{page}'
        if path.exists():
            response = json.loads(path.read_bytes())
        else:
            with urlopen(url, timeout=150) as stream:
                response = json.load(stream)
            path.write_text(json.dumps(response))
        if response['links']['self'] != url or response['meta']['page'] != page:
            raise ValueError('Unexpected page. Start with an empty cache.')
        if page == 1:
            total = response['meta']['total']
        for item in response['data']:
            record = item['attributes']
            records[record['doi'].lower()] = record
        url = response['links'].get('next')
    if len(records) != total:
        raise ValueError('DataCite totals changed or duplicate pages encountered.')
    return records


def write(name, columns, rows):
    with (ROOT / name).open('w', encoding='utf-8', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(sorted(rows))


def main():
    data = fetch()
    groups = {d: d for d in data}

    def leader(doi):
        while groups[doi] != doi:
            doi = groups[doi]
        return doi

    links = set()
    versions = set()
    for doi, a in data.items():
        # Keep the parent and each release visible even if they share metadata.
        host = urlsplit(a['url']).hostname
        if host == 'figshare.com' or host.endswith('.figshare.com'):
            base = re.sub(r'\.v\d+$', '', doi)
            if base != doi and base in data:
                versions.add((doi, 'FigshareSuffix', base))
        for r in a['relatedIdentifiers']:
            rel = r['relationType']
            kind = r['relatedIdentifierType']
            value = r['relatedIdentifier'].strip()
            if kind in {'DOI', 'URL'} and re.match(r'https?://(dx\.)?doi\.org/10\.', value, re.I):
                kind, value = 'DOI', value.split('/', 3)[3]
            if kind == 'PMID' and value.endswith('.0') and value[:-2].isdigit():
                value = value[:-2]
            if kind == 'DOI':
                value = value.lower()
                if rel in VERSIONS:
                    versions.add((doi, rel, value))
            if rel in PAPERS and kind in {'DOI', 'PMID'}:
                links.add((doi, rel, kind, value))

    for doi, _, other in sorted(versions):
        if other in groups:
            a, b = sorted((leader(doi), leader(other)))
            groups[b] = a
    linked = {x[0] for x in links}
    family_links = {leader(x) for x in linked}
    rows = []
    for doi, a in data.items():
        title = ' '.join(t['title'] for t in a['titles'])
        hit = SIGNALS.search(title)
        status = 'direct' if doi in linked else 'family only' if leader(doi) in family_links else 'unresolved'
        rows.append((doi, leader(doi), urlsplit(a['url']).hostname, a['publicationYear'],
                     a['created'][:10], a['updated'][:10], a['state'], a['version'] or '',
                     status, hit.group().lower() if hit else '', 'https://api.datacite.org/dois/' + doi))
    write('datasets.csv', 'doi family_key host year created updated state version paper_candidate title_signal source', rows)
    write('paper-links.csv', 'dataset_doi relation target_type target_id', links)
    write('versions.csv', 'dataset_doi relation related_doi', versions)
    print(len(rows), 'DOIs,', len(set(map(leader, data))), 'families,', len(linked),
          'directly linked DOIs,', len(family_links), 'linked families,', len(links), 'links')


if __name__ == '__main__':
    main()
