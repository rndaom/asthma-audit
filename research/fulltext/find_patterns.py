"""Find repeated sets of table numbers in a fixed article inventory."""
import argparse
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

import collect

HERE = Path(__file__).resolve().parent
COLUMNS = ('scope pmcid version result tables_checked signatures individual_cue long_table few_rows '
           'few_values low_diversity asthma_tables editorial_title linked_actions '
           'aggregate_sheet_cue excluded_sheet_cue unclear_sheet').split()
DETAILS = ('number_set_sha256 documents occurrences scope pmcid version table rows values '
           'distinct_values row_sequence_sha256 same_order_documents table_mentions_asthma').split()


def validated(row, original, recovered):
    key = original['pmcid'], original['version']
    if (row['pmcid'], int(row['version'])) != key or row['sha256'] != original.get('sha256',''):
        raise ValueError(f'Wrong article or hash for {key}')
    if row['status'] != original['status']:
        raise ValueError(f'Wrong source status for {key}')
    if row['status'] not in ('parsed', 'case_report_skipped', 'row_limit'):
        return row['status'], None
    if 'patterns' in original:
        data = original['patterns']
    elif key not in recovered:
        return 'not_yet_checked', None
    else:
        extra = recovered[key]
        if extra['source_hash'] != row['sha256']:
            raise ValueError(f'Original changed for {key}')
        if extra['status'] != 'matched':
            return extra['status'], None
        if extra.get('sha256') != row['sha256']:
            raise ValueError(f'Content changed for {key}')
        data = extra['patterns']
    limit = int(row['tables']) if row['status'] == 'parsed' else 0
    sigs = data['signatures']
    if (set(data['omitted']) - set(COLUMNS[6:11]) or
            sum(data['omitted'].values()) + len(sigs) != limit or data['screened'] != limit or
            any(not 1 <= i <= limit for i in data['table_terms']) or
            len(set(x[0] for x in sigs)) != len(sigs)):
        raise ValueError(f'Table accounting mismatch for {key}')
    for table, lines, n, d, ordered, bag in sigs:
        if (not 1 <= table <= limit or lines < 4 or n < 24 or not 16 <= d <= n or
                not all(re.fullmatch('[0-9a-f]{64}', v) for v in (ordered, bag))):
            raise ValueError(f'Invalid table fingerprint for {key}')
    return ('checked' if row['status'] == 'parsed' else row['status']), data


def groups(db):
    db.executescript('''
        CREATE INDEX by_content ON hits(bag,pmc);
        CREATE TEMP TABLE repeated AS SELECT bag,count(DISTINCT pmc) AS docs,count(*) AS copies
            FROM hits GROUP BY bag HAVING docs>1;
        CREATE TEMP TABLE by_sequence AS SELECT bag,seq,count(DISTINCT pmc) AS same_order
            FROM hits JOIN repeated USING (bag) GROUP BY bag,seq;
        CREATE INDEX by_order ON by_sequence(bag,seq);
    ''')
    yield from db.execute('''
        SELECT bag, docs, copies, scope, pmc, version, pos, lines, total, diversity, seq, same_order, term
          FROM repeated JOIN hits USING(bag) JOIN by_sequence USING(bag,seq)
          ORDER BY bag,seq,pmc,version,pos
    ''')


def screen(scopes, dest, cache=collect.CACHE, source=HERE):
    dest.mkdir(exist_ok=True, parents=True)
    counts = {}
    with TemporaryDirectory(dir=dest) as tmp, closing(sqlite3.connect(str(Path(tmp)/'index.db'))) as db:
        db.execute('CREATE TABLE hits(bag,seq,scope,pmc,version,pos,lines,total,diversity,term)')
        for scope in scopes:
            stats = Counter()
            local = collect.records(cache/(scope+'.jsonl'))
            recovered = {}
            for x in collect.records(cache/(scope+'-patterns.jsonl')):
                key = x['pmcid'], x['version']
                if key in recovered:
                    raise ValueError(f'Duplicate recovery for {key}')
                recovered[key] = x
            with (source/scope/'files.csv').open(newline='') as f, (Path(tmp)/(scope+'.csv')).open('w',newline='') as stream:
                w = csv.writer(stream,lineterminator='\n')
                w.writerow(COLUMNS)
                for row in csv.DictReader(f, strict=True):
                    result, data = validated(row, next(local), recovered)
                    stats[result] += 1
                    info = [scope,row['pmcid'],row['version'],result]
                    if data is None:
                        w.writerow(info+['']*(len(COLUMNS)-len(info)))
                        continue
                    stats['tables_checked'] += data['screened']
                    stats['tables_compared'] += len(data['signatures'])
                    stats['sources_with_signatures'] += bool(data['signatures'])
                    terms = set(data['table_terms'])
                    sheets = data['sheet_links']
                    w.writerow(info + [data['screened'],len(data['signatures'])] +
                               [data['omitted'].get(name,0) for name in COLUMNS[6:11]] +
                               [len(terms),int(data['editorial_title']),data['linked_actions']] +
                               [sheets.get(t,0) for t in ('aggregate_cue','excluded_cue','unclear')])
                    for pos, lines, n, d, seq, bag in data['signatures']:
                        db.execute('INSERT INTO hits VALUES (?,?,?,?,?,?,?,?,?,?)',
                                   (bag,seq,scope,row['pmcid'],int(row['version']),pos,lines,n,d,int(pos in terms)))
            counts[scope] = dict(stats)
        matched, articles, ordered = set(),set(),set()
        with (Path(tmp)/'matches.csv').open('w',newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(DETAILS)
            for row in groups(db):
                matched.add(row[0])
                articles.add(row[4])
                if row[-2] > 1:
                    ordered.add(row[0])
                w.writerow(row)
        counts['across_articles'] = dict(number_sets=len(matched),articles=len(articles),
                                           sets_with_ordered_matches=len(ordered))
        (Path(tmp)/'summary.json').write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n')
        for f in Path(tmp).glob('*.csv'):
            f.replace(dest/f.name)
        (Path(tmp)/'summary.json').replace(dest/'summary.json')
    return counts


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('scopes', nargs='+', choices=['direct','broad','additional'])
    ap.add_argument('--out',type=Path,default=HERE/'patterns')
    args = ap.parse_args()
    if len(args.scopes) != len(set(args.scopes)):
        ap.error('Use each article list only once')
    print(screen(args.scopes,args.out))
