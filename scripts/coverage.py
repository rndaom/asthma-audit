"""Count overlapping search records and link interval flags to case notes."""
import csv,json,re
from pathlib import Path
from collections import Counter,defaultdict
def rows(path):
    with path.open(encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)
def broad_text():
    base=Path('research/abstracts')
    keys={r['record'] for r in rows(base/'broad-number-overlap/streams.csv')}
    for path in ('broad-extra-overlap/coverage.csv','broad-extra-90000/added.csv','broad-extra-94000/coverage.csv'):
        keys.update(r['record'] for r in rows(base/path) if r['origin']=='broad' and r['abstract']=='1')
    for batch in rows(base/'pubmed-overlap/batches.csv'):
        path=base/'pubmed-overlap'/batch['through']/'coverage.csv'
        keys.update(r['record'] for r in rows(path) if r['abstract']=='1')
    for path in ('pubmed-other/fields.csv','pubmed-recheck-overlap/secondary.csv'):
        keys.update(r['record'] for r in rows(base/path) if r['status']=='prose')
    keys.update(r['record'] for r in rows(base/'nonmed-overlap/coverage.csv')
                if r['origin']=='broad_only' and r['stream']=='new')
    keys.update(r['record'] for r in rows(base/'pubmed-recheck-overlap/coverage.csv') if r['abstract']=='1')
    return keys

def coverage():
    files=Path('research/intervals')
    notes=defaultdict(list)
    for f in sorted(files.glob('*.md')):
        for code in set(re.findall(r'\b(?:PPR\d+|\d{7,9})\b',f.read_text())):
            notes[code].append(f.name)
    hits=[]
    pools={}
    descriptions={}
    for name in ('direct','broad'):
        folder=Path('data')/name
        pools[name]=set((r['source'],r['id']) for f in folder.glob('index-*.csv') for r in rows(f))
        desc=json.loads((folder/'summary.json').read_text())
        assert len(pools[name])==desc['unique_records']
        descriptions[name]=desc
    for path in sorted(Path('data/direct').glob('ratios-*.csv')):
        for row in rows(path):
            if row['check']=='in_range_or_rounding':continue
            key=row['source'],row['id']
            assert key in pools['direct']
            reports=notes.get(key[1],[])
            hits.append([*key,row['position'],row['measure'],row['estimate'],row['lower'],row['upper'],row['check'],f'https://europepmc.org/article/{key[0]}/{key[1]}',' | '.join(reports)])
    assert len(hits)==descriptions['direct']['counts']['flags']
    with (files/'queue.csv').open('w') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['source','id','position','measure','estimate','lower','upper','flag','record','related_notes'])
        w.writerows(hits)
    linked=set(tuple(r[:2]) for r in hits if r[-1])
    all_ids=set(tuple(r[:2]) for r in hits)
    d=descriptions['direct']
    categories=Counter()
    for record in (r for path in Path('data/direct').glob('index-*.csv') for r in rows(path)):
        categories['records']+=1
        categories['abstracts']+=int(record['abstract'])
        categories['with_ratios']+=bool(int(record['ratios']))
        categories['pmc_oa']+=record['open_access']=='Y' and bool(re.fullmatch(r'PMC[0-9]+',record['pmcid']))
        categories['patents']+=record['source']=='PAT'
    assert categories['records']==len(pools['direct'])
    assert categories['with_ratios']<=categories['abstracts']
    recovery=Path('research/abstracts/markup-recovery')
    added=list(rows(recovery/'added.csv'))
    flags={(r['source'],r['id'],r['position']) for r in added if r['check']!='in_range_or_rounding'}
    assert flags=={(r['source'],r['id'],r['position']) for r in rows(recovery/'review.csv')}
    revised=all_ids | {(source,code) for source,code,_ in flags}
    broad_only={f'{source}:{code}' for source,code in pools['broad']-pools['direct']}
    covered=broad_text()
    assert covered<=broad_only
    lines=['# Literature search progress','',f"Latest direct search page received {d['latest_page_utc'][:19].replace('T',' ')} UTC. The inventory records screening coverage. It does not count fully reviewed studies.",'',
           '| Search | Distinct identifiers | Initial hits | Repeated rows | Cursor exhausted |','|---|---:|---:|---:|---|']
    for k,s in descriptions.items():
        lines.append(f"| {k.capitalize()} | {s['unique_records']:,} | {s['first_total']:,} | {s['repeated_rows']} | {'yes' if s['cursor_exhausted'] else 'no'} |")
    lines+=['',f"The two searches overlap on {len(pools['broad']&pools['direct']):,} source and identifier pairs. There are **{len(pools['direct']|pools['broad']):,} unique records** across these two inventories. Preprints and journal versions can still describe the same study.",'',
            '## What the direct search covered','',
            f"Of {categories['records']:,} direct records, {categories['abstracts']:,} had abstract text and {categories['with_ratios']:,} yielded a ratio and interval in the original screen. The inventory includes {categories['patents']:,} patent records. An indexed record is not necessarily a medical paper.",'',
            f"The archive screen attempted {categories['pmc_oa']:,} records marked open access with a valid PMC identifier. A record can share an archive identifier with another entry. See [version 1 retrieval attempts](research/fulltext/direct/files.csv), [numerical checks](research/fulltext/README.md), [alternate versions](research/recovery/README.md) and [supplement checks](research/supplements/README.md).",'',
            f"Of {d['counts']['extracted']:,} original ratio estimates, {len(hits)} in {len(all_ids)} records triggered the numerical check. Notes mention {len(linked)} of those record IDs. The [checklist](research/intervals/queue.csv) links each candidate by identifier. A linked note can still describe a false match, a different disease or an unresolved result.",'',
            f"The [second extraction](research/abstracts/markup-recovery/README.md) recovered {len(added):,} estimates lost during text cleanup. It retained every original comparison and added {len(flags)} flags. The revised total is **{len(hits)+len(flags)} flags in {len(revised)} records** across {d['counts']['extracted']+len(added):,} estimates. The [additional checks](research/abstracts/markup-recovery/review.csv) are separate from the original checklist.",'',
            '## Records found only in the broader search','',
            f"The [abstract and secondary text checks](research/abstracts/pubmed-recheck-overlap/README.md) retained text for **{len(covered):,} of {len(broad_only):,} identifiers**. For {len(broad_only-covered):,} identifiers these sources supplied no retained text. A full article can still be available. The [PubMed request counts](research/abstracts/pubmed-coverage/README.md) and [earlier records rechecked](research/abstracts/pubmed-recheck/README.md) distinguish missing responses from records without a main abstract.",'',
            'The [broader full-text screen](research/fulltext/broad/summary.json) counts file requests. The [review ledger](research/fulltext/broad/reviewed.csv) covers batches whose flagged entries were checked against the sources. [Additional file versions](research/fulltext/listed.md) can repeat those entries.','',
            'The [search protocol](data/README.md) describes eligibility, rounding and known gaps. Registrations, datasets and notice records have separate denominators. They cannot be added to this count.','']
    Path('COVERAGE.md').write_text('\n'.join(lines))
if __name__=='__main__':coverage()
