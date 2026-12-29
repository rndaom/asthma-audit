"""Validate each archived file result and export reproducible tables."""
from collections import Counter
import argparse
import csv
from itertools import islice
import json
from pathlib import Path
import re

import collect

HERE = Path(__file__).resolve().parent
RULES = {
    'aggregate_counts': {'fraction_percent','partition_percent'},
    'intervals': {'ci_reversed','ci_outside','ci_includes_null','ci_excludes_null'},
    'regression': {'beta_stat','beta_wald_p','beta_exp'},
    'scales': {'paired_sd_pattern','correlation_range','p_range'},
}
HEADER = ('pmcid version shard utc sha256 status attempts tables mentions '
          'aggregate_counts intervals regression scales t_pairs flags t_flags errors article_type').split()
DETAIL = 'pmcid version table row col method rule numbers qualifier'.split()


def withhold(pmcid, rule):
    # Preserve the flag location without exporting nonaggregate values.
    return (pmcid, rule) in {
        ('PMC6600355', 'p_range'),
        ('PMC3137746', 'fraction_percent'),
        ('PMC7959453', 'fraction_percent'),
        ('PMC6258774', 'two_sided_bound'),
    }


def check(r):
    if not re.fullmatch('PMC[0-9]+',r['pmcid']) or not isinstance(r['version'],int) or r['version'] < 1:
        raise ValueError('Invalid file key')
    if not r['attempts'] or not all(re.fullmatch('[a-zA-Z_0-9]+',x) for x in r['attempts']):
        raise ValueError('Missing retrieval history')
    if (r['attempts'][-1]=='HTTP_200') != bool(re.fullmatch('[a-f0-9]{64}', r.get('sha256',''))):
        raise ValueError('Unmatched file hash')
    if r['status'] in ('parsed','case_report_skipped','row_limit') and 'sha256' not in r:
        raise ValueError('Missing article')
    counts, errors = r.get('checks',{}),r.get('errors',{})
    if set(counts)-RULES.keys() or set(errors)-(RULES.keys()|{'pairs'}):
        raise ValueError('Unexpected screen')
    if r['status']=='parsed' and r['tables']:
        if not all((k in counts) != (k in errors) for k in RULES):
            raise ValueError('Incomplete method accounting')
        if ('pairs' in r) == ('pairs' in errors):
            raise ValueError('Missing t checks')
    elif counts or r.get('pairs') or r.get('flags'):
        raise ValueError('Result placed on an unchecked file')
    for f in r.get('flags', []):
        m=f['method']
        if f['rule'] not in RULES[m] or not counts.get(m):
            raise ValueError('Invalid comparison')
        collect.verify_flags(counts[m],[{k:v for k,v in f.items() if k!='method'}],r['tables'])
    for i,a,b,d,t,p,limit,bad in r.get('pairs', []):
        if min(i,a,b)<1 or i>r['tables'] or d not in ('across','down'):
            raise ValueError('Invalid pair location')
        result=collect.tests.evaluate(t,p)
        if not result or (format(result[0],'.10g'),int(result[1]))!=(limit,bad):
            raise ValueError('Pair and decision disagree')


def export(scope, upto, last, out):
    actual=collect.records(collect.CACHE/(scope+'.jsonl'))
    expected=((pmc,part,1) for pmc,part in collect.candidates(scope,last))
    export_rows(scope, upto, out, actual, expected)


def export_rows(scope, upto, out, actual, expected):
    out.mkdir(parents=True,exist_ok=True)
    summary=Counter()
    methods=Counter()
    reasons=Counter()
    with (out/'files.csv').open('w', newline='') as files, (out/'candidates.csv').open('w',newline='') as flags:
        index=csv.writer(files,lineterminator='\n')
        detail=csv.writer(flags,lineterminator='\n')
        index.writerow(HEADER)
        detail.writerow(DETAIL)
        for ix,r in enumerate(islice(actual,upto),1):
            key=[r['pmcid'],r['version']]
            if (r['pmcid'],r['part'],r['version'])!=next(expected,None):
                raise ValueError(f'Unexpected article at {ix}')
            check(r)
            counts=r.get('checks',{})
            errors=r.get('errors',{})
            evidence=r.get('flags',[])
            pairs=r.get('pairs',[])
            matches=sum(x[-1] for x in pairs)
            summary['files']+=1
            reasons[r['status']]+=1
            summary['table_documents']+=bool(r.get('tables'))
            summary['compared_documents']+=bool(sum(counts.values()) or pairs)
            summary['flagged_documents']+=bool(matches or evidence)
            summary['flag_records']+=matches+len(evidence)
            summary['documents_with_failed_methods']+=bool(errors)
            methods.update(counts)
            methods['t_pairs']+=len(pairs)
            index.writerow(key+[f"{r['part']:04}",r['date'],r.get('sha256',''),r['status'],
                                 '|'.join(r['attempts']),r.get('tables',''),'|'.join(r.get('mentions',[])),
                                 *(counts.get(k,'') for k in RULES),len(pairs) if 'pairs' in r else '',
                                 len(evidence),matches,'|'.join(k+'='+v for k,v in sorted(errors.items())),
                                 r.get('article_type','')])
            for f in evidence:
                if withhold(r['pmcid'], f['rule']):
                    numbers, qualifier = '[withheld]', ''
                else:
                    numbers, qualifier = '|'.join(map(str,f['numbers'])), f.get('detail','')
                detail.writerow(key+[f['table'],f['row'],f['col'],f['method'],f['rule'],
                                     numbers,qualifier])
            for i,a,b,d,t,p,limit,bad in pairs:
                if bad:
                    if withhold(r['pmcid'], 'two_sided_bound'):
                        numbers, qualifier = '[withheld]', ''
                    else:
                        numbers, qualifier = '|'.join([t,p,limit]), d
                    detail.writerow(key+[i,a,b,'t_pairs','two_sided_bound',numbers,qualifier])
    if not summary['files'] or (upto and summary['files']!=upto):
        raise ValueError('Incomplete checkpoint')
    data={'scope':scope,'summary':summary,'statuses':reasons,'comparisons':methods,
          'remaining_eligible_in_supplied_index':sum(1 for _ in expected)}
    (out/'summary.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(data)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('scope',choices=['direct','broad'])
    p.add_argument('--last',type=int,default=375)
    p.add_argument('--upto',type=int)
    args=p.parse_args()
    export(args.scope,args.upto,args.last,HERE/args.scope)
