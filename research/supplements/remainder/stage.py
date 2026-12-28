"""Rebuild only from pinned aggregate files after validating the item list."""
import csv
from context import *
from review import cases

def fetch():
    with open('pins.csv') as f: pins={int(r['item']):r for r in csv.DictReader(f)}
    assert set(pins)==set(cases)
    scratch.mkdir(exist_ok=True)
    for i,pin in pins.items():
        record=items[i]
        assert pin['key']==record['key']
        path=scratch/f'{i}.bin'
        blob=path.read_bytes() if path.exists() else get(record['key'],int(record['bytes']))
        if hashlib.sha256(blob).hexdigest()!=pin['sha256']:raise ValueError(f'Check version for {i}')
        if not path.exists():path.write_bytes(blob)

if __name__=='__main__':fetch()
