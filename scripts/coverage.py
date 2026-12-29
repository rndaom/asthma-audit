"""Count overlapping search records and link interval flags to case notes."""
import csv,json,re
from pathlib import Path
from collections import Counter,defaultdict
def rows(path):
    with path.open(encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)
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
    lines=['# Literature search progress','',f"Latest direct search page received {d['latest_page_utc'][:19].replace('T',' ')} UTC. The inventory records screening coverage. It does not count fully reviewed studies.",'',
           '| Search | Distinct identifiers | Initial hits | Repeated rows | Cursor exhausted |','|---|---:|---:|---:|---|']
    for k,s in descriptions.items():
        lines.append(f"| {k.capitalize()} | {s['unique_records']:,} | {s['first_total']:,} | {s['repeated_rows']} | {'yes' if s['cursor_exhausted'] else 'no'} |")
    lines+=['',f"The two searches overlap on {len(pools['broad']&pools['direct']):,} source and identifier pairs. There are **{len(pools['direct']|pools['broad']):,} unique records** across these two inventories. Preprints and journal versions can still describe the same study.",'',
            '## What the direct search covered','',
            f"Of {categories['records']:,} direct records, {categories['abstracts']:,} had abstract text and {categories['with_ratios']:,} yielded at least one extractable ratio and interval. The inventory includes {categories['patents']:,} patent records. An indexed record is not necessarily a medical paper.",'',
            f"The archive screen can attempt {categories['pmc_oa']:,} records marked open access with a valid PMC identifier. A record can share an archive identifier with another entry. See [version 1 retrieval attempts](research/fulltext/direct/files.csv), [numerical checks](research/fulltext/README.md), [alternate versions](research/recovery/README.md) and [supplement checks](research/supplements/README.md).",'',
            f"Of {d['counts']['extracted']:,} ratio estimates extracted from abstracts, {len(hits)} in {len(all_ids)} records triggered the numerical check. Notes mention {len(linked)} flagged record IDs. {len(all_ids-linked)} have no linked note. The [checklist](research/intervals/queue.csv) links each candidate by identifier. A linked note can still describe a false match, a different disease or an unresolved result.",'',
            'The [search protocol](data/README.md) describes eligibility, rounding and known gaps. Registrations, datasets and notice records have separate denominators. They cannot be added to this count.','']
    Path('COVERAGE.md').write_text('\n'.join(lines))
if __name__=='__main__':coverage()
