"""Freeze a bounded candidate list in original listing order."""
import sqlite3, json, csv, gzip
from pathlib import Path
here = Path(__file__).resolve().parent
conn = sqlite3.connect(f"file:{here.parent}/scratch/inventory.sqlite?mode=ro",uri=True)
candidates = []
for pid, data in conn.execute("select pmcid,files from checks where status='listed' order by rowid"):
    for kind,key,size,stamp in json.loads(data):
        if kind=='table':
            candidates.append((pid,key,size,stamp))
    if len(candidates)>=100:
        break
candidates=candidates[:100]
pending={v[0] for v in candidates}
titles={}
for f in sorted((here.parents[2]/'.local/direct').glob('*.json.gz')):
    if not pending:break
    with gzip.open(f) as stream:
        for row in json.load(stream):
            if row.get('pmcid') in pending:
                pid=row['pmcid']
                pending.remove(pid)
                titles[pid]=row['title']
if pending:
    raise RuntimeError('Missing article titles')
with (here/'candidates.csv').open('x',newline='') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['pmcid','key','bytes','modified_utc','title'])
    for entry in candidates:
        writer.writerow([*entry,titles[entry[0]]])
