"""Summarize consecutive source reviews, counting papers separately from flags."""
from collections import Counter
import argparse
import csv
from itertools import islice
import json
import re

from verify_reviews import ROOT, rows, verify

VERDICTS = {
    'confirmed_numerical_or_table_error':'discrepancy',
    'benign_explanation_weighted_or_denominator_or_rounding':'explanation',
    'parser_false_positive_column_or_unit_mismatch':'parser',
    'indeterminate_requires_raw_data_or_source':'unresolved',
}


def summarize(scope, batches):
    all_items = []
    all_ids = set()
    start = 0
    ledger = []
    for folder, end in batches:
        verify(scope, start, end, ROOT/folder)
        data = list(rows(ROOT/folder/'adjudications.csv'))
        for r in data:
            if r['review_id'] in all_ids:
                raise ValueError('Repeated review ID')
            all_ids.add(r['review_id'])
        ledger.append(dict(folder=folder, first=start+1, last=end, **metrics(data)))
        all_items.extend(data)
        start = end
    if not ledger:
        raise ValueError('No reviewed batch')
    inventory = ROOT/scope
    count = Counter(r['pmcid'] for r in islice(rows(inventory/'files.csv'),start))
    if count and max(count.values())>1:
        raise ValueError('Multiple versions require deduplicated article totals')
    summary = json.loads((inventory/'summary.json').read_text())['summary']
    total = metrics(all_items)
    if (summary['files']==start and (total['flags']!=summary['flag_records']
            or total['flagged_articles']!=summary['flagged_documents'])):
        raise ValueError('Review total differs from the complete export')
    with (inventory/'reviewed.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,list(ledger[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(ledger)
    print('Through',start,'of',summary['files'],total)


def metrics(items):
    count = Counter(VERDICTS[r['verdict']] for r in items)
    issues = [r for r in items if VERDICTS[r['verdict']]=='discrepancy']
    return dict(flags=len(items), flagged_articles=len({r['pmcid'] for r in items}),
                **{k:count[k] for k in VERDICTS.values()},
                articles_with_discrepancies=len({r['pmcid'] for r in issues}),
                direct_asthma_with_discrepancies=len({r['pmcid'] for r in issues if r['asthma_relevance']=='direct_asthma'}))


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('scope', choices=['direct','broad'])
    ap.add_argument('--through',type=int,help='Last reviewed file number. Default to the existing reviewed.csv.')
    args = ap.parse_args()
    if args.through is None:
        batches = [(r['folder'],int(r['last'])) for r in rows(ROOT/args.scope/'reviewed.csv')]
    else:
        prefix = 'review-' if args.scope=='direct' else 'broad-review-'
        paths = [(int(d.name[len(prefix):]), d.name) for d in ROOT.glob(prefix+'*')
                 if re.fullmatch(prefix+r'\d+',d.name) and int(d.name[len(prefix):])<args.through]
        paths.sort()
        if not paths or paths[0][0] != 0:
            raise ValueError('Expected reviews starting at zero')
        batches = [(name,end) for (_,name),end in zip(paths,[p[0] for p in paths[1:]]+[args.through])]
    summarize(args.scope,batches)
