"""Use public PMC search flags at PMCID level, never as version-level labels."""
import csv
from datetime import datetime, timezone
import json
import time
from urllib.parse import urlencode
from urllib.request import urlopen
from inventory import destination, LOCAL, targets

API = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi'
QUERIES = {
    'retraction_link': ('hasretractionin', [5, 8, 10, 12, 15]),
    'manuscript': ('"author manuscript"[filter] AND asthma*', [3, 4, 5, 6, 7, 8, 10, 12, 15]),
    'both_filters': ('"author manuscript"[filter] AND "open access"[filter] AND asthma*', []),
}
log = []


def fetch(label, term):
    path = LOCAL / (label + '.json')
    if not path.exists():
        time.sleep(1.25)
        url = API + '?' + urlencode(dict(db='pmc', term=term, retmode='json', retmax=9999))
        with urlopen(url, timeout=40) as f:
            result = json.load(f)['esearchresult']
        if 'errorlist' in result or 'ERROR' in result or result.get('warninglist', {}).get('phrasesignored'):
            raise ValueError('Query rejected ' + term)
        value = dict(utc=datetime.now(timezone.utc).isoformat(), query=term, count=int(result['count']),
                     translation=result['querytranslation'], ids=result['idlist'])
        path.write_text(json.dumps(value))
    data = json.loads(path.read_text())
    if data['query'] != term:
        raise ValueError('Cached query differs ' + label)
    print(label, data['count'], flush=True)
    log.append([label, data['utc'], term, data['translation'], data['count'], len(data['ids'])])
    return data


def window(label, term, start, end):
    d = fetch(f'{label}-{start}-{end}', f'({term}) AND {start}:{end}[uid]')
    if d['count'] > 9999:
        mid = (start + end) // 2
        yield from window(label, term, start, mid)
        yield from window(label, term, mid+1, end)
    elif d['count'] == len(d['ids']):
        yield from d['ids']
    else:
        raise ValueError('Incomplete ESearch result')


def group(label, term, bounds):
    d = fetch(label, term)
    ids = d['ids']
    if d['count'] > 9999:
        ids = [v for low, high in zip([0]+bounds, bounds)
               for v in window(label, term, low*1000000+1, high*1000000)]
    result = {'PMC' + i for i in ids}
    if len(result) != d['count'] or len(result) != len(ids):
        raise ValueError('Discrepancy between parent query and UID intervals')
    return result


if __name__ == '__main__':
    HERE = destination()
    known = targets()
    groups = {k: group(k, *v) & known.keys() for k,v in QUERIES.items()}
    if not groups['both_filters'] <= groups['manuscript']:
        raise ValueError('Inconsistent PMC filters')
    with (HERE/'filters.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['pmcid', *groups])
        for pmc in sorted(set.union(*groups.values())):
            out.writerow([pmc, *('1' if pmc in g else '' for g in groups.values())])
    with (HERE/'queries.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['name','utc','query','translation','hits','returned'])
        out.writerows(log)
