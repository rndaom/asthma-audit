"""Retrieve PubMed asthma descriptors and publication-type subsets by PMID interval."""
import csv
import datetime as dt
import email.utils
import json
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
BASE = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi'
TERM = 'Asthma[MeSH Terms]'
CACHE = HERE / 'scratch'
CACHE.mkdir(exist_ok=True)
LOG = HERE / 'queries.csv'
used = set()
subsets = {
    'retracted': 'Retracted Publication[pt]',
    'retraction_notice': '(hasretractionof OR "Retraction Notice"[pt])',
    'linked_retraction': 'hasretractionin',
    'concern': '"Expression of Concern"[pt]',
    'trial': 'Clinical Trial[pt]',
    'exercise': '"Asthma, Exercise-Induced"[mh]',
    'occupational': '"Asthma, Occupational"[mh]',
    'descendant_only': 'NOT "Asthma"[mh:noexp]',
}


def query(name, term, limit=9999):
    path = CACHE / (name + '.json')
    used.add(path)
    if path.exists():
        data = json.loads(path.read_text())
        if data['term'] != term:
            raise ValueError('Cached query differs ' + name)
        return data
    url = BASE + '?' + urlencode(dict(db='pubmed', term=term, retmode='json', retmax=limit))
    for attempt in range(3):
        time.sleep(1.1)
        try:
            with urlopen(url, timeout=35) as response:
                result = json.load(response)['esearchresult']
            if 'errorlist' in result or 'ERROR' in result or result.get('warninglist', {}).get('phrasesignored'):
                raise ValueError(str(result.get('errorlist') or result.get('ERROR') or result.get('warninglist')))
            data = dict(term=term, count=int(result['count']), ids=result['idlist'],
                        translation=result['querytranslation'], utc=dt.datetime.now(dt.timezone.utc).isoformat())
            path.write_text(json.dumps(data, separators=(',', ':')))
            print(name, data['count'], flush=True)
            return data
        except (OSError, ValueError, KeyError) as e:
            print(name, str(e)[:320], flush=True)
            if attempt == 2 or isinstance(e, ValueError):
                raise
            delay = 5 * (attempt + 1)
            if isinstance(e, HTTPError) and e.code in (429, 503):
                after = e.headers.get('Retry-After', '60')
                delay = max(60, float(after) if after.isdigit() else email.utils.parsedate_to_datetime(after).timestamp() - time.time())
            time.sleep(delay)


def interval(name, term, start, end):
    data = query(f'{name}-{start}-{end}', f'({term}) AND {start}:{end}[uid]')
    if data['count'] > 9999:
        middle = (start + end) // 2
        yield from interval(name, term, start, middle)
        yield from interval(name, term, middle + 1, end)
    else:
        if len(data['ids']) != data['count']:
            raise ValueError(f'Incomplete interval {start}-{end}')
        yield from data['ids']


def fetch(name, term, step):
    data = query(name, term, 0 if name == 'mesh' else 9999)
    ids = data['ids']
    if len(ids) != data['count']:
        ids = [i for lo in range(1, 45000001, step) for i in interval(name, term, lo, min(45000000, lo + step - 1))]
    if len(ids) != len(set(ids)) or len(ids) != data['count']:
        raise ValueError(f'{name} coverage differs from unbounded count')
    return set(ids)


if __name__ == '__main__':
    mesh = fetch('mesh', TERM, 1500000)
    groups = {}
    for name, clause in subsets.items():
        term = TERM + (' ' if clause.startswith('NOT ') else ' AND ') + clause
        groups[name] = fetch(name, term, 10000000)
        if not groups[name] <= mesh:
            raise ValueError(f'{name} has records outside parent query')
    with (HERE / 'pubmed.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['pmid', *groups])
        for pmid in sorted(mesh, key=int):
            out.writerow([pmid, *('1' if pmid in g else '' for g in groups.values())])
    with LOG.open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['name', 'utc', 'query', 'translation', 'hits', 'returned'])
        for path in sorted(used):
            data = json.loads(path.read_text())
            out.writerow([path.stem, data['utc'], data['term'], data['translation'], data['count'], len(data['ids'])])
