"""Build the 4a49bab list from the original local inventory ."""
import csv, hashlib
from pathlib import Path

def load(path,signature):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=signature:
        raise ValueError('Use 4a49bab inputs or the frozen CSV')
    return list(csv.DictReader(open(path)))

all_files=load('../objects.csv','e43af44ec64e6a7155f442e4d6bec3d31df6cd3dbdf1af7797b1e40704079796')
old=load('../content/candidates.csv','5e6578f43ec7ed9d6136b08c1219969094c9d60f6d86e1c31a3bbe28b1d58da8')
excluded={row['key'] for row in old}
tables=[row for row in all_files if row['type']=='table' and row['key'] not in excluded]
pending={row['pmcid'] for row in tables}
assert (len(tables),len(pending))==(490,195)

with open('batch.csv','x',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('item pmcid key bytes modified_utc'.split())
    for i,r in enumerate(tables,1):
        w.writerow([i,r['pmcid'],r['key'],r['bytes'],r['modified_utc']])
