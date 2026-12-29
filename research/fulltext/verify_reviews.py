"""Match numerical source checks to the frozen article, method, position and values."""
import argparse
from collections import Counter
import csv
from datetime import date
from itertools import islice
from pathlib import Path
import re

from export import withhold

ROOT = Path(__file__).resolve().parent


def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f, strict=True):
            if None in row or None in row.values():
                raise ValueError(f'Malformed row in {path}')
            yield row


def verify(scope, start, stop, folder):
    source = ROOT/scope
    files = {(r['pmcid'],r['version']):r['sha256']
             for r in islice(rows(source/'files.csv'),start,stop)}
    if not 0 <= start < stop or len(files)!=stop-start:
        raise ValueError('Incomplete source range')
    expected,actual=Counter(),Counter()
    for r in rows(source/'candidates.csv'):
        key=r['pmcid'],r['version']
        if key in files:
            if withhold(key[0], r['rule']) and (r['numbers'] != '[withheld]' or r['qualifier']):
                raise ValueError('Unmasked candidate')
            expected[key+(r['table'],r['row'],r['col'],r['method'],r['rule'],r['numbers'])]+=1
    ids=set()
    status=Counter()
    for r in rows(folder/'adjudications.csv'):
        label=r['review_id']
        if not label or label in ids:
            raise ValueError(f'Duplicate or empty ID {label}')
        ids.add(label)
        key=r['pmcid'],r['version']
        if key not in files or not re.fullmatch(r'[a-f0-9]{64}',r['sha256']) or r['sha256']!=files[key]:
            raise ValueError(f'Source mismatch at {label}')
        loc=r['table_num'],r['row_num'],r['col_num']
        actual[key+loc+(r['method'],r['rule'],r['flagged_numbers'])]+=1
        for field in ('verdict','short_paraphrase','evidence_limit','asthma_relevance','source_xml_url'):
            if not r[field].strip():
                raise ValueError(f'{label} needs {field}')
        date.fromisoformat(r['checked_date'])
        if r['sha256_verified'].lower()!='true' and not r['verdict'].startswith(('indeterminate','unverified','access_limited')):
            raise ValueError(f'{label} needs a verified source or explicit limitation')
        status[r['verdict']]+=1
    if actual!=expected:
        raise ValueError('Candidate mismatch at ' + str([k[:-1] for k in (actual-expected) | (expected-actual)][:3]))
    print(scope,start+1,stop,len(ids),'flags',len({k[:2] for k in expected}),'documents',dict(status))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('scope')
    parser.add_argument('start',type=int,help='zero-based start, inclusive')
    parser.add_argument('stop',type=int,help='zero-based end, exclusive')
    parser.add_argument('folder',type=Path)
    options=parser.parse_args()
    verify(options.scope,options.start,options.stop,ROOT/options.folder)
