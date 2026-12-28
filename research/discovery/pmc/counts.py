"""Count distinct PMCIDs, keeping inventory paths separate from status indicators."""
import csv
from collections import Counter
from inventory import destination

HERE = destination()
counts = {}
filters = {}
with (HERE / 'filters.csv').open() as f:
    filters = {row['pmcid']: row for row in csv.DictReader(f)}
with (HERE / 'versions.csv').open() as f:
    for row in csv.DictReader(f):
        statuses = {row['direct'], row['broad']} - {''}
        tags = ['all', 'any_Y' if any('Y' in s for s in statuses) else 'N_only']
        tags += [k for k in ('direct', 'broad') if row[k]]
        tags += [k + '_N' for k in ('direct', 'broad') if row[k] == 'N']
        vs = row['versions'].split('|') if row['versions'] else []
        if vs and '1' not in vs:
            tags.append('requires_non_v1')
        if len(vs)>1:
            tags.append('multiple')
        flags = filters.get(row['pmcid'], {})
        for key in tags:
            c = counts.setdefault(key, Counter())
            c['ids'] += 1
            c['paths'] += len(vs)
            c['listed'] += bool(vs)
            c['unlisted'] += not vs
            c['requires_non_v1'] += bool(vs) and '1' not in vs
            c['multiple'] += len(vs)>1
            if vs:
                for flag in ['manuscript','both_filters','retraction_link']:
                    c[flag] += flags.get(flag) == '1'
with (HERE / 'counts.csv').open('w') as f:
    writer = csv.writer(f, lineterminator='\n')
    keys = list(counts['all'])
    writer.writerow(['subset', *keys])
    for key,c in counts.items():
        writer.writerow([key, *(c[k] for k in keys)])
