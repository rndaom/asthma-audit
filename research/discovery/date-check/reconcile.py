"""Reconcile frozen Europe PMC identifier sets and check the difference list."""
import argparse
from collections import Counter
import csv
from datetime import date, timedelta
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def rows(path):
    with path.open(newline='') as source:
        yield from csv.DictReader(source, strict=True)


def key(row):
    return row['source'], row['id']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_archive(eligible, online):
    files = list(rows(HERE / 'archive.csv'))
    require(len(files) == len(eligible) and {r['pmcid'] for r in files} == eligible,
            'Archive coverage mismatch')
    if online:
        sys.path.insert(0, str(ROOT / 'research' / 'fulltext'))
        import collect
        pace = collect.Pace(0.5)
    for r in files:
        pmc = r['pmcid']
        require(r['version'] == '1' and r['status'] == 'parsed' and
                re.fullmatch('[0-9a-f]{64}', r['sha256']), pmc)
        if online:
            result = collect.fetch((pmc, 0, 1), pace)
            require(result and result.get('sha256') == r['sha256'] and
                    result['status'] == r['status'] and not result.get('errors'), pmc)
            counts = result['checks'].copy()
            if 'pairs' in result:
                counts['t_pairs'] = len(result['pairs'])
            counts['flags'] = len(result['flags']) + sum(x[-1] for x in result.get('pairs', []))
            counts['tables'] = result['tables']
            counts['mentions'] = '|'.join(result['mentions'])
            require(all(r[k] == str(counts.get(k, '')) for k in list(r)[5:]), pmc)
    methods = ('aggregate_counts', 'intervals', 'regression', 'scales', 't_pairs')
    print('Archive files, with tables, with comparisons, flags:', len(files),
          sum(int(r['tables']) > 0 for r in files),
          sum(any(int(r[k] or 0) for k in methods) for r in files),
          sum(int(r['flags']) for r in files))


def reconcile(online):
    diff = {key(r): r for r in rows(HERE / 'differences.csv')}
    metadata = {key(r): r for r in rows(HERE / 'lookup.csv')}
    require(len(diff) == len(list(rows(HERE / 'differences.csv'))) ==
            len(list(rows(HERE / 'lookup.csv'))) and diff.keys() == metadata.keys(),
            'Duplicate or unmatched identifier')
    extra = {k for k, r in diff.items() if r['direct'] == r['broad'] == '0'}
    pmcs = {metadata[k]['pmcid'] for k in extra} - {''}
    dois = {metadata[k]['doi'].lower() for k in extra} - {''}
    known = {}
    for feed in ('direct', 'broad'):
        known[feed] = set()
        for path in sorted((ROOT / 'data' / feed).glob('index-*.csv')):
            for r in rows(path):
                known[feed].add(key(r))
                require(r['pmcid'] not in pmcs and r['doi'].lower() not in dois,
                        'An additional identifier shares a fixed PMCID or DOI')
        require(known[feed] & diff.keys() == {k for k, r in diff.items() if r[feed] == '1'},
                'Fixed membership mismatch')
    direct, broad = known['direct'], known['broad']
    require(direct - broad <= diff.keys(), 'Missing direct-only identifier')
    windows = list(rows(HERE / 'windows.csv'))
    leaves = sorted((r for r in windows if r['disposition'] != 'subdivided'),
                    key=lambda r: r['first'])
    start = date(1000, 1, 1)
    for r in leaves:
        require(r['first'] == start.isoformat() and r['first'] <= r['last'], 'Date gap or overlap')
        start = date.fromisoformat(r['last']) + timedelta(days=1)
        require(int(r['rows']) - int(r['repeated']) == int(r['unique']), 'Row count mismatch')
        if r['disposition'] == 'matched':
            require(r['rows'] == r['first_reported'] == r['last_reported'] == r['unique'],
                    'Unmatched totals')
        else:
            require(r['disposition'] == 'unstable_day' and r['first'] == r['last'], 'Bad window')
    require(start == date(2026, 12, 29), 'Unexpected search cutoff')
    # Outside the difference list, fixed broad records belong to both date sets.
    sets = [(broad - diff.keys()) | {k for k, r in diff.items() if r[field] == '1'}
            for field in ('any_date_window', 'final_date_window')]
    any_date, final = sets
    require(final <= any_date and (broad ^ final) | (direct - broad) | (any_date - final)
            == diff.keys(), 'Invalid difference list')
    counts = dict(fixed_direct=len(direct), fixed_broad=len(broad),
                  final_windows=len(final), unfiltered_windows=len(any_date),
                  only_in_superseded_windows=len(any_date - final),
                  broad_absent_from_final=len(broad - final),
                  new_against_both=len(any_date - (direct | broad)),
                  union_all=len(any_date | direct | broad),
                  keys_multiple_windows=sum(int(r['unique']) for r in leaves) - len(final))
    require(counts == json.loads((HERE / 'counts.json').read_text()), 'Count mismatch')
    access = Counter()
    for k, r in metadata.items():
        require(r['open_access'] in ('Y', 'N') and
                (not r['pmcid'] or re.fullmatch('PMC[0-9]+', r['pmcid'])), 'Bad archive fields')
        require(any(w['first'] <= r['first_index_date'] <= w['last'] for w in leaves), 'Bad date')
        if k in extra:
            access['no PMCID' if not r['pmcid'] else r['open_access']] += 1
    check_archive({metadata[k]['pmcid'] for k in extra
                   if metadata[k]['open_access'] == 'Y' and metadata[k]['pmcid']}, online)
    print(counts)
    print('Additional identifiers by archive status', dict(access))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--online', action='store_true', help='retrieve and check the archived XML')
    reconcile(parser.parse_args().online)
