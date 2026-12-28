"""Resolve the publication-level retraction links that a notice-only MeSH query misses."""
from collect import BASE, HERE, dt, csv, json, time, urlencode, urlopen

with (HERE / 'pubmed.csv').open() as f:
    ids = [row['pmid'] for row in csv.DictReader(f) if row['retracted'] or row['linked_retraction']]
rows = []
for offset in range(0, len(ids), 100):
    batch = ids[offset:offset+100]
    time.sleep(1.1)
    url = BASE.replace('esearch', 'esummary') + '?' + urlencode(dict(db='pubmed', id=','.join(batch), retmode='json'))
    with urlopen(url, timeout=35) as res:
        data = json.load(res)['result']
    date = dt.datetime.now(dt.timezone.utc).date().isoformat()
    for pmid in batch:
        links = [v for v in data[pmid].get('references', []) if v['reftype'] == 'Retraction in']
        if not links:
            rows.append([pmid, '', date, 'missing link'])
        for link in links:
            rows.append([pmid, link['pmid'], date, link.get('note', '')])
with (HERE / 'retractions.csv').open('w') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['pmid', 'notice_pmid', 'date_utc', 'scope_note'])
    out.writerows(rows)
