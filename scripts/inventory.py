"""Resume a Europe PMC cursor search. Run from the project root."""
import csv, datetime, gzip, html, json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
import fcntl
BASE = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search'
TERMS = '(asthma OR asthmatic OR asthmatics OR TITLE_ABS:asthma*) AND FIRST_IDATE:[1000-01-01 TO 2026-12-28]'
QUERIES = {'broad': (TERMS,'lite'), 'links': (TERMS+' AND (ABSTRACT:NCT* OR TITLE:NCT*)','core'),
           'direct': ('TITLE_ABS:asthma* AND FIRST_IDATE:[1000-01-01 TO 2026-12-28]','core')}
def fetch(query, kind, cursor):
    params = dict(query=query, resultType=kind, pageSize=1000, cursorMark=cursor, format='json')
    uri = BASE + '?' + urllib.parse.urlencode(params)
    for count in range(7):
        try:
            start=time.monotonic()
            req=urllib.request.Request(uri,headers={'Accept-Encoding':'gzip','User-Agent':'AsthmaLiteratureAudit/1.0'})
            with urllib.request.urlopen(req,timeout=110) as response:
                raw=response.read()
                if response.headers.get('Content-Encoding')=='gzip':
                    raw=gzip.decompress(raw)
            page=json.loads(raw)
            assert page['request']['cursorMark']==cursor
            time.sleep(max(.25,1.2-(time.monotonic()-start)))
            return page
        except Exception as err:
            print('fetch failed',err,flush=True)
            if count==6: raise
            time.sleep(max(2**count, int(getattr(err,'headers',{}).get('Retry-After','0'))))
def text(s):
    return ' '.join(re.sub('<[^>]+>', ' ',html.unescape(s or '')).split())
def run(name):
    folder=Path('.local')/name
    folder.mkdir(exist_ok=True,parents=True)
    lock=(folder/'lock').open('w')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    query,kind=QUERIES[name]
    cursor='*'
    for n in range(10000):
        dest=folder/f'{n:05d}.json.gz'
        meta=dest.with_suffix('.meta')
        if meta.exists():
            info=json.loads(meta.read_text())
            assert info['query']==query and info['cursor']==cursor and dest.exists()
        else:
            page=fetch(query,kind,cursor)
            rows=page['resultList']['result']
            info=dict(query=query,cursor=cursor,next=page.get('nextCursorMark'),total=page['hitCount'],
                      observed=datetime.datetime.now(datetime.timezone.utc).isoformat(),n=len(rows))
            with gzip.open(dest.with_suffix('.part'),'wt',compresslevel=2) as out:
                json.dump(rows,out,ensure_ascii=False)
            dest.with_suffix('.part').replace(dest)
            meta.with_suffix('.tmp').write_text(json.dumps(info))
            meta.with_suffix('.tmp').replace(meta)
            print(name,n,info['n'],info['total'],info['observed'],flush=True)
        if not info['next'] or info['next']==cursor or not info['n']:
            (folder/'complete').write_text(str(n))
            return
        cursor=info['next']
if __name__=='__main__': run(sys.argv[1])
