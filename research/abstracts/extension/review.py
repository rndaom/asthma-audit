"""Reconcile the publication and notice queues and export aggregate numerical flags."""
import argparse
import csv
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from fetch import HERE, MESH, groups, queues, read
from checks import FAMILIES, calculate

TRIAL=re.compile(r'\b(?:randomized controlled trial|clinical trial|controlled clinical trial)\b',re.I)
ACTION=re.compile(r'erratum|concern|retract|corrected|republished|withdraw|partialretraction',re.I)
AS=re.compile(r'(?<![a-z])asthma',re.I)
NCT=re.compile(r'\bNCT[ -]?(\d{8})\b',re.I)


def mention(s):
    return int(bool(AS.search(s)))


def writer(cols,handle):
    w=csv.writer(handle,lineterminator='\n')
    w.writerow(cols.split())
    return w


def run(scope,queue,dest,source):
    counts=Counter()
    totals=Counter()
    linked=defaultdict(set)
    for r in read(MESH/'retractions.csv'):
        if r['notice_pmid']:
            linked[r['notice_pmid']].add(r['pmid'])
    dest.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=dest) as tmpdir:
        tmp=Path(tmpdir)
        with (tmp/'records.csv').open('w',newline='') as doc, (tmp/'flags.csv').open('w',newline='') as flag, \
             (tmp/'batches.csv').open('w',newline='') as b, (tmp/'links.csv').open('w',newline='') as edges:
            columns='pmid batch status pmcid year language title_term abstract_term subject_term trial action nct_ids '+' '.join(FAMILIES)+' flags'
            if scope=='subject':
                columns+=' query_type doi pub_types mesh expected_targets matched_targets'
            w=writer(columns,doc)
            f=writer('pmid family locator rule values',flag)
            index=writer('batch utc requested found sha256',b)
            links=writer('pmid relation linked_pmid',edges)
            for i,packet in enumerate(source):
                index.writerow([i,packet['utc'],len(packet['requested']),len(packet['records']),packet['sha256']])
                for pmid in packet['requested']:
                    r=packet['records'].get(pmid,{})
                    status='not_returned' if not r else 'abstract' if r['abstract'] else 'no_abstract'
                    s=r.get('abstract','')
                    title=r.get('title','')
                    pt='|'.join(r.get('pt',[]))
                    expected=linked[pmid] if queue[pmid]=='linked_notice' else set()
                    matched=set()
                    action=int(bool(ACTION.search(pt)))
                    for kind,target in r.get('links',[]):
                        if scope=='subject' or ACTION.search(kind):
                            links.writerow([pmid,kind,target])
                        if kind=='RetractionOf' and target in expected:
                            matched.add(target)
                        if ACTION.search(kind):
                            action=1
                    ncts=set(r.get('accessions',[]))|{'NCT'+m.upper() for m in NCT.findall(s+' '+title)}
                    methods,issues=calculate(title,s)
                    for family,pos,rule,*numbers in issues:
                        if not methods[family]:
                            raise ValueError(f'No test for flag {pmid} {family}')
                        f.writerow([pmid,family,pos,rule,'|'.join(map(str,numbers))])
                    values=[pmid,i,status,r.get('pmcid',''),r.get('year',''),r.get('language',''),mention(title),mention(s),
                        int(bool(r.get('subject'))),int(bool(TRIAL.search(pt))),action,'|'.join(sorted(ncts)),
                        *(methods[method] for method in FAMILIES),len(issues)]
                    if scope=='subject':
                        values.extend([queue[pmid],r.get('doi',''),pt,'|'.join(r.get('subject',[])),
                                       '|'.join(sorted(expected)),'|'.join(sorted(matched))])
                    w.writerow(values)
                    totals.update(methods)
                    counts[status]+=1
                    counts['records']+=1
                    counts['has_test']+=int(bool(sum(methods.values())))
                    counts['has_action_link_or_type']+=action
                    counts['has_trial_id']+=int(bool(ncts))
                    counts['has_flag']+=int(bool(issues))
                    counts['flags']+=len(issues)
        if counts['records']!=len(queue):
            raise ValueError('Incomplete coverage')
        summary=dict(scope=scope,records=dict(counts),tests={k:totals[k] for k in FAMILIES})
        (tmp/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
        for file in tmp.iterdir():
            file.replace(dest/file.name)
        print(summary)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('scope',choices=('subject','broad'))
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    q=queues()[args.scope]
    run(args.scope,q,args.out or HERE/args.scope,groups(args.scope,q))
