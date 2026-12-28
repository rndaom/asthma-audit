"""Read the public directory in order and retain an audit trail of stable identifiers."""
from collections import Counter
import csv
from datetime import datetime,timezone
from hashlib import sha256
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE='https://paperflags.vercel.app/api/papers'
CACHE=ROOT/'.local/paperflags/pages'
LIMIT=100


def get(args,tag):
    path=CACHE/(tag+'.json')
    url=BASE+'?'+urlencode(args)
    if not path.is_file():
        if (ROOT/'.local/stop').exists():
            raise InterruptedError('Stopped locally')
        for attempt in range(4):
            time.sleep((1.15,6,18,50)[attempt])
            try:
                with urlopen(Request(url,headers={'User-Agent':'AsthmaLiteratureAudit/1.0'}),timeout=35) as r:
                    blob=r.read(6_000_001)
                if len(blob)>6_000_000:
                    raise ValueError('Response size limit')
                data=json.loads(blob)
                assert isinstance(data['total'],int) and 0<=len(data['items'])<=LIMIT
                packet=dict(url=url,utc=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                            sha256=sha256(blob).hexdigest(),total=data['total'],items=data['items'])
                tmp=path.with_suffix('.part')
                tmp.write_text(json.dumps(packet,separators=(',',':')))
                tmp.replace(path)
                break
            except HTTPError as e:
                if e.code<500 or attempt==3:
                    raise
            except (OSError,json.JSONDecodeError):
                if attempt==3:
                    raise
    data=json.loads(path.read_text())
    if data['url']!=url:
        raise ValueError('Unexpected cached query')
    return data


def pages(term=''):
    offset=0
    while True:
        query={'q':term} if term else {}
        query.update(limit=LIMIT,offset=offset)
        p=get(query,f'{term or "all"}-{offset:05d}')
        if not p['items'] and offset<p['total']:
            raise ValueError('Incomplete page')
        yield p
        offset+=len(p['items'])
        if offset>=p['total']:
            break


def main():
    CACHE.mkdir(parents=True,exist_ok=True)
    rows=[]
    for term in ('asthma',''):
        ids=set()
        for page in pages(term):
            for item in page['items']:
                if item['id'] in ids:
                    raise ValueError(f'Repeated directory record {item["id"]}, inspect pagination')
                ids.add(item['id'])
            rows.append([page['url'],page['utc'],page['total'],len(page['items']),page['sha256']])
            if len(ids)%2500==0:
                print(len(ids),page['total'],flush=True)
        if len(ids)!=page['total']:
            raise ValueError('Directory changed')
        print(term or 'all',len(ids),flush=True)
    with (HERE/'pages.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['url','utc','reported_total','records','sha256'])
        w.writerows(rows)


if __name__=='__main__':
    main()
