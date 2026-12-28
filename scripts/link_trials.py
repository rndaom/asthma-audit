"""Extract NCT mentions, without inferring any relationship to trial results."""
from inventory import text
import csv,gzip,json,re
from pathlib import Path
def extract(rows):
    for r in rows:
        for field in ('title','abstractText'):
            for code in sorted(set(re.findall(r'\bNCT[\s:-]*(\d{8})\b',text(r.get(field)),re.I))):
                yield ('NCT'+code,r['source'],r['id'],r.get('pmid',''),r.get('doi','').lower(),field)
if __name__=='__main__':
    results=set()
    keys=set()
    folder=Path('.local/links')
    for m in sorted(folder.glob('*.meta')):
        with gzip.open(m.with_suffix('.gz')) as f:
            rows=json.load(f)
        for r in rows:
            k=(r['source'],r['id'])
            assert k not in keys
            keys.add(k)
        results.update(extract(rows))
    temp=Path('data/nct-links.part')
    with temp.open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(('nct','source','id','pmid','doi','field'))
        w.writerows(sorted(results))
    temp.replace('data/nct-links.csv')
    print('records',len(keys),'mentions',len(results),'unique codes',len(set(r[0] for r in results)),'with match',len(set(r[1:3] for r in results)), 'end of cursor', (folder/'complete').exists())
