"""Stream NLM's public PMC version inventory and retain matching keys only."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
LOCAL = HERE / '.local'
LOCAL.mkdir(exist_ok=True)
DATA = HERE.parents[2] / 'data'
S3 = 'https://pmc-oa-opendata.s3.amazonaws.com/'
PREFIX = 'inventory-reports/pmc-oa-opendata/metadata/'
SNAP = '2026-12-28T01-00Z'


def destination():
    label = sys.argv[1] if len(sys.argv)>1 else '0275'
    if len(sys.argv)>2 or not re.fullmatch(r'\d{4}', label) or int(label)%25:
        raise ValueError('Expected final broad shard, e.g. 0275')
    path = LOCAL / label
    path.mkdir(exist_ok=True)
    return path


def targets():
    records = {}
    for kind in ('direct', 'broad'):
        cutoff = 200 if kind == 'direct' else int(destination().name)
        files = [DATA / kind / f'index-{i:04d}.csv' for i in range(0,cutoff+1,25)]
        print(kind, files[-1].stem)
        for path in files:
            with path.open(newline='') as f:
                for row in csv.DictReader(f):
                    pmc = row['pmcid']
                    if re.fullmatch('PMC[0-9]+', pmc):
                        records.setdefault(pmc, set()).add((kind, row['open_access']))
    return records


def cache(key, dest, size=None):
    if not dest.exists():
        temp = dest.with_suffix('.part')
        time.sleep(1.1)
        with urlopen(S3 + key, timeout=60) as src, temp.open('wb') as out:
            total = 0
            while block := src.read(256*1024):
                total += len(block)
                if total > (size or 1000000):
                    raise ValueError('Oversized response')
                out.write(block)
        if size and total != size:
            raise ValueError('Incomplete shard')
        temp.replace(dest)


def scan(snapshot, pmcs):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}-\d{2}Z', snapshot):
        raise ValueError('Expected YYYY-MM-DDTHH-MMZ')
    manifest = LOCAL / (snapshot + '.json')
    cache(PREFIX + snapshot + '/manifest.json', manifest)
    data = json.loads(manifest.read_text())
    if data['fileSchema'] != 'Bucket, Key, LastModifiedDate, ETag':
        raise ValueError('Unexpected inventory schema')
    if sum(f['size'] for f in data['files']) > 1_000_000_000 or len(data['files']) > 50:
        raise ValueError('Inventory exceeds download limits')
    found = {}
    wanted = {pmc.encode() for pmc in pmcs}
    for item in data['files']:
        key = item['key']
        if not key.startswith(PREFIX + 'data/') or not key.endswith('.csv.gz'):
            raise ValueError('Unexpected key')
        path = LOCAL / Path(key).name
        cache(key, path, item['size'])
        md5 = hashlib.md5(usedforsecurity=False)
        with path.open('rb') as fp:
            for block in iter(lambda: fp.read(262144), b''):
                md5.update(block)
        if md5.hexdigest() != item['MD5checksum']:
            raise ValueError(f'Checksum failed on {path.name}')
        rows = 0
        with gzip.open(path, 'rb') as fp:
            for line in fp:
                rows += 1
                if not line.startswith(b'"pmc-oa-opendata","metadata/PMC'):
                    raise ValueError('Unexpected inventory row')
                pmc, _, rest = line[28:].partition(b'.')
                if pmc in wanted:
                    version, _, suffix = rest.partition(b'.')
                    if not version.isdigit() or not suffix.startswith(b'json",'):
                        raise ValueError('Unexpected key')
                    found.setdefault(pmc.decode(), set()).add(int(version))
        print(path.name, rows, len(found), flush=True)
    return found


if __name__ == '__main__':
    folder = destination()
    records = targets()
    found = scan(SNAP, records)
    with (folder / 'paths.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['pmcid', 'version', 'xml_url'])
        for pmc, versions in sorted(found.items()):
            for v in sorted(versions):
                out.writerow([pmc, v, f'{S3}{pmc}.{v}/{pmc}.{v}.xml'])
    with (folder / 'versions.csv').open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['pmcid', 'direct', 'broad', 'versions'])
        for pmc, origin in sorted(records.items()):
            flags = [''.join(sorted({oa for source, oa in origin if source == kind})) for kind in ('direct','broad')]
            out.writerow([pmc, *flags, '|'.join(map(str, sorted(found.get(pmc, []))))])
    print('targets', len(records), 'listed', len(found))
