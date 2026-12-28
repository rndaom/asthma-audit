"""Fetch only manually scoped, public summary tables into the local scratch cache."""
from pathlib import Path
import csv, urllib.request, time, hashlib

BASE = 'https://pmc-oa-opendata.s3.amazonaws.com/'
ALLOWED = {
    'PMC9066086.1/apa-12-e13-s001.xls': 'Comparisons of clinical groups',
    'PMC9066086.1/apa-12-e13-s002.xls': 'Factors associated with introduction of biologics',
    'PMC6182195.1/aair-10-648-s001.xls': 'Food frequencies by pollen type',
    'PMC11811667.1/jmir_v27i1e62944_app4.xlsx': 'Quality assessment of published studies',
}
if __name__ == '__main__':
    cache=Path('scratch')
    cache.mkdir(exist_ok=True)
    for row in csv.DictReader(open('candidates.csv')):
        key=row['key']
        if key not in ALLOWED:
            continue
        path = cache / Path(key).name
        if not path.exists():
            time.sleep(1.5)
            with urllib.request.urlopen(BASE+key,timeout=20) as stream:
                raw=stream.read(100001)
            if len(raw)!=int(row['bytes']) or len(raw)>100000:
                raise ValueError("Check file size or version")
            path.write_bytes(raw)
        print(path, len(path.read_bytes()),hashlib.sha256(path.read_bytes()).hexdigest())
