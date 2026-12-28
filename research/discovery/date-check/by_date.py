"""Check a completed broad Europe PMC inventory against disjoint indexing dates."""
import argparse
from collections import Counter
import csv
from datetime import date, datetime, timedelta, timezone
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = ROOT/'.local/date-check'
sys.path.insert(0, str(ROOT/'scripts'))
import inventory

DAY = timedelta(days=1)
TERMS = inventory.TERMS.split(' AND FIRST_IDATE:')[0]
LIMIT = date(2026,12,28)


def windows():
    # Start with the most recent periods where indexing changes are most likely.
    end = LIMIT
    for year in range(2026, 2009, -1):
        for month in (10, 7, 4, 1):
            start = date(year,month,1)
            yield start,end
            end = start-DAY
    for year in range(2009,1994,-1):
        start = date(year,1,1)
        yield start,end
        end = start-DAY
    yield date(1000,1,1),end


def search(start,end):
    name = f'{start}_{end}'
    folder = CACHE/name
    folder.mkdir(exist_ok=True)
    query = TERMS+f' AND FIRST_IDATE:[{start} TO {end}]'
    cursor = '*'
    hits = set()
    totals = []
    obtained = []
    raw = 0
    for page in range(2000):
        path = folder/f'{page:04d}.json'
        if path.exists():
            r=json.loads(path.read_text())
            if r['query']!=query or r['cursor']!=cursor:
                raise ValueError(f'Stale page {path}')
        else:
            if (ROOT/'.local/stop').exists():
                raise InterruptedError('Stop requested')
            p=inventory.fetch(query,'idlist',cursor)
            keys=[(v['source'],v['id']) for v in p['resultList']['result']]
            r=dict(query=query,cursor=cursor,next=p.get('nextCursorMark'),total=p['hitCount'],
                   utc=datetime.now(timezone.utc).isoformat(timespec='seconds'),keys=keys)
            path.with_suffix('.part').write_text(json.dumps(r,separators=(',',':')))
            path.with_suffix('.part').replace(path)
        totals.append(r['total'])
        obtained.append(r['utc'])
        raw+=len(r['keys'])
        hits.update(map(tuple,r['keys']))
        if len(r['keys'])<1000 or not r['next'] or cursor==r['next']:
            break
        cursor=r['next']
    else:
        raise ValueError('Page limit reached')
    complete = min(totals)==max(totals)==len(hits)==raw
    split = not complete and start<end
    checksum=sha256(''.join(f'{s}\t{i}\n' for s,i in sorted(hits)).encode()).hexdigest()
    yield (start,end,obtained[0],obtained[-1],len(totals),totals[0],totals[-1],raw,
           len(hits),raw-len(hits),('subdivided' if split else 'matched' if complete else 'unstable_day'),checksum),hits
    if split:
        midpoint = start+(end-start)//2
        yield from search(start,midpoint)
        yield from search(midpoint+DAY,end)


def existing(feed):
    folder=ROOT/'data'/feed
    info=json.loads((folder/'summary.json').read_text())
    if not info['cursor_exhausted']:
        raise ValueError(f'Incomplete {feed}')
    out=set()
    for path in sorted(folder.glob('index-*.csv')):
        with path.open(newline='') as f:
            out.update((r['source'],r['id']) for r in csv.DictReader(f))
    if len(out)!=info['unique_records']:
        raise ValueError(f'Wrong coverage of {feed}')
    return out


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[]
    final=set()
    all_hits=set()
    counts=Counter()
    for lo,hi in windows():
        for row,keys in search(lo,hi):
            rows.append(row)
            all_hits.update(keys)
            if row[-2]!='subdivided':
                counts['keys_multiple_windows']+=len(final & keys)
                final.update(keys)
            print(row[0],row[1],row[8],row[-2],len(final),flush=True)
    direct=existing('direct')
    broad=existing('broad')
    counts.update({'fixed_direct':len(direct),'fixed_broad':len(broad),
                   'final_windows':len(final),'unfiltered_windows':len(all_hits),
                   'only_in_superseded_windows':len(all_hits-final),'broad_absent_from_final':len(broad-final),
                   'new_against_both':len(all_hits-(direct|broad)),
                   'union_all':len(all_hits|direct|broad)})
    leaves=sorted((r[0],r[1]) for r in rows if r[-2]!='subdivided')
    if leaves[0][0]!=date(1000,1,1) or leaves[-1][1]!=LIMIT or any(a[1]+DAY!=b[0] for a,b in zip(leaves,leaves[1:])):
        raise ValueError('Missing or overlapping dates')
    with (out/'windows.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('first last first_utc last_utc pages first_reported last_reported rows unique repeated disposition sorted_keys_sha256'.split())
        w.writerows(rows)
    with (out/'differences.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['source','id','direct','broad','any_date_window','final_date_window'])
        for k in sorted((all_hits-broad)|(broad-final)|(direct-broad)|(all_hits-final)):
            w.writerow([*k,int(k in direct),int(k in broad),int(k in all_hits),int(k in final)])
    (out/'counts.json').write_text(json.dumps(dict(counts),indent=2,sort_keys=True)+'\n')
    print(dict(counts),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,default=HERE)
    args=ap.parse_args()
    CACHE.mkdir(exist_ok=True)
    with (CACHE/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        run(args.out)
