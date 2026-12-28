"""Compare searchable fields and returned title indicators."""
import json
import time
from urllib.parse import urlencode
from urllib.request import urlopen

url = 'https://www.ebi.ac.uk/europepmc/webservices/rest/'
base = '(asthma OR asthmatic OR asthmatics OR TITLE_ABS:asthma*)'
cut = 'FIRST_IDATE:[1000-01-01 TO 2026-12-28]'


def get(q=None, n=3, kind='core', cursor='*'):
    params = dict(query=q, resultType=kind, pageSize=n, format='json', cursorMark=cursor)
    link = url + ('search?' + urlencode(params) if q else 'fields?format=json')
    try:
        with urlopen(link, timeout=130) as r:
            return json.load(r)
    finally:
        time.sleep(3.2)


if __name__ == '__main__':
    fields = get()['searchTermList']['searchTerms']
    print([x['term'] for x in fields if any(k in x['term'] for k in
           ('TITLE','TRANSLAT','ORIGINAL','VERNACULAR'))])
    for term in ['asthma AND LANG:spa', '"asma bronquial"', '哮喘', 'asthme', 'asma', 'asthma AND LANG:jpn']:
        response = get('TITLE:' + term + ' AND ' + cut)
        print(term, response['hitCount'])
        for item in response['resultList']['result']:
            title = item.get('title', '')
            print(item['id'], item.get('language'), title.startswith('['),
                  term.split(' AND ')[0].strip('"').casefold() in title.casefold(),
                  [k for k in item if any(s in k.lower() for s in ('title', 'translat', 'original'))])
