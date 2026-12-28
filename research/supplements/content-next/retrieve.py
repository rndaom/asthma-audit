"""Fetch only positively identified group summary tables at fixed keys."""
from pathlib import Path
from hashlib import sha256
import time
import csv
import urllib.request
import sys

DATA=Path('batch.csv')
if sha256(DATA.read_bytes()).hexdigest()!='9a60b10d40441294746b3d6744dd7956b4046979f0e7b3edb04819ab1ff6f884':
    raise ValueError('Unexpected input')
with DATA.open() as stream:
    rows={int(r['item']):r for r in csv.DictReader(stream)}
base='https://pmc-oa-opendata.s3.amazonaws.com/'
selected=[152,78,79,80,81,82,83,84,85,21,23,24,191,192,240,246,247,98,99,176,177,178,179,255,258,259,260,262,263,265,429,432,438,447,465,466,467,468,469,76,86,200,75,426]
def get(i):
    if i not in selected:
        raise ValueError('Needs manual aggregate scope review')
    row=rows[i]
    path=Path('scratch')/Path(row['key']).name
    if not path.exists():
        time.sleep(1.6)
        with urllib.request.urlopen(base+row['key'],timeout=18) as stream:
            blob=stream.read(100001)
        if len(blob)>100000 or len(blob)!=int(row['bytes']):
            raise ValueError('Check version or file size')
        path.write_bytes(blob)
    return path
if __name__=='__main__':
    Path('scratch').mkdir(exist_ok=True)
    for i in selected:
        try:print(i,sha256(get(i).read_bytes()).hexdigest(),flush=True)
        except Exception as e: print(i,type(e).__name__,flush=True)
