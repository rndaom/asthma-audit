"""Look up current versions for nonstandard entries in batches of at most 200."""
import csv
from datetime import datetime, timezone
import json
from urllib.request import urlopen
import time
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError
from inventory import destination, LOCAL

URL = 'https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/?versions=yes&format=json&ids='
directory = destination()
with (directory / 'versions.csv').open() as f:
    wanted = {r['pmcid']: r['versions'].split('|') for r in csv.DictReader(f) if r['versions'] not in ('', '1')}
cache = LOCAL / 'current.csv'
known = {}
if cache.exists():
    with cache.open() as f:
        for row in csv.reader(f):
            known[row[0]] = row[1:]
pending = sorted(wanted.keys() - known.keys())
for i in range(0, len(pending), 200):
    batch = pending[i:i+200]
    for attempt in range(2):
        time.sleep(5)
        try:
            with urlopen(URL + ','.join(batch), timeout=40) as response:
                data = json.load(response)
            break
        except HTTPError as error:
            if error.code not in (429, 503):
                raise
            after = error.headers.get('Retry-After', '90')
            seconds = float(after) if after.isdigit() else parsedate_to_datetime(after).timestamp() - time.time()
            time.sleep(max(90, seconds))
            if attempt:
                raise
    if data['status'] != 'ok':
        raise ValueError('PMC converter failure')
    date = datetime.now(timezone.utc).date().isoformat()
    entries = {r['requested-id']:r for r in data['records']}
    with cache.open('a') as f:
        out = csv.writer(f, lineterminator='\n')
        for pmc in batch:
            versions = entries.get(pmc, {}).get('versions', [])
            selected = [v['pmcid'] for v in versions if v.get('current') and v['pmcid'].startswith(pmc+'.')]
            if len(selected) != 1:
                continue
            known[pmc] = [selected[0].split('.')[1],date]
            out.writerow([pmc,*known[pmc]])
    print('checked', min(i+200, len(pending)), 'of', len(pending), flush=True)
with (directory/'current.csv').open('w') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['pmcid','current','listed_current','date_utc'])
    for pmc,versions in wanted.items():
        current, date = known.get(pmc, ('',''))
        out.writerow([pmc,current,int(current in versions) if current else '',date])
