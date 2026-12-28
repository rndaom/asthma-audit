"""Local metadata triage. No attachment downloads."""
import gzip
from context import *

def previous():
    old = prior/'scratch'
    for p in sorted(old.glob('*.txt')):
        if not p.stem.isdigit():continue
        pmc=batch[int(p.stem)]['pmcid']
        if pmc not in groups:continue
        data=p.read_text().splitlines()
        for i in groups[pmc]:
            name=Path(items[i]['key']).name
            match = next((s.split('] ',1)[-1].strip() for s in data if name in s),None)
            if match is not None: yield i,match

def preview():
    path=scratch/'titles.json'
    if not path.exists():
        selected={items[i]['pmcid'] for i,_ in previous()}
        root=Path('../../../')
        titles={}
        for index in sorted((root/'data/direct').glob('index-*.csv')):
            if not selected:break
            start=int(index.stem.split('-')[1])
            with index.open() as f:
                pages={start+n//1000 for n,row in enumerate(csv.DictReader(f)) if row['pmcid'] in selected}
            for page in sorted(pages):
                with gzip.open(root/'.local/direct'/f'{page:05}.json.gz') as f:
                    for r in json.load(f):
                        pmc=r.get('pmcid')
                        if pmc in selected:
                            titles[pmc]=r['title']
                            selected.remove(pmc)
        path.write_text(json.dumps(titles))
    for pmc,t in json.loads(path.read_text()).items():print(groups[pmc][0],t[:86])

if __name__=='__main__':preview()
