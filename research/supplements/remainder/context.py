"""Resolve fixed PMC supplement links. Save bibliographic descriptions in scratch only."""
from collections import defaultdict
import csv, hashlib, json, re, time
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from xml.etree import ElementTree as ET

base = 'https://pmc-oa-opendata.s3.amazonaws.com/'
scratch = Path('scratch')
prior = Path('../content-next')
def frozen(name,digest):
    path = prior/name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return {int(r['item']):r for r in csv.DictReader(f)}

batch = frozen('batch.csv','9a60b10d40441294746b3d6744dd7956b4046979f0e7b3edb04819ab1ff6f884')
status = frozen('status.csv','25cd3e06732f0696d2c289ec6d3e77b6154653d848f6fa2e179dce2ea9640d96')
items = {i:r for i,r in batch.items() if status[i]['workbook']=='unopened'}
assert len(items)==446
groups=defaultdict(list)
for i,r in items.items():
    groups[r['pmcid']].append(i)

def get(key,limit):
    stamp=scratch/'next'
    time.sleep(max(0,float(stamp.read_text())-time.time()) if stamp.exists() else 0)
    stamp.write_text(str(time.time()+2.08))
    try:
        with urlopen(base+key,timeout=14) as stream:
            data=stream.read(limit+1)
    except HTTPError as e:
        if e.code in (429,503):
            hint=e.headers.get('Retry-After','')
            stamp.write_text(str(time.time()+max(90,int(hint) if hint.isdigit() else 180)))
            raise SystemExit(f'HTTP {e.code}, pause collection')
        raise
    if len(data)>limit:raise ValueError('size limit')
    return data

def text(elem):
    return ' '.join(''.join(elem.itertext()).split()) if elem is not None else ''

def describe(pmc,ids):
    key=pmc+'.1/'+pmc+'.1.xml'
    raw=get(key,15000000)
    if b'<!ENTITY' in raw: raise ValueError('entity')
    root=ET.fromstring(raw)
    assert root.tag=='article'
    refs=defaultdict(list)
    for sec in root.iter('sec'):
        for p in sec.findall('./p'):
            for x in p.iter('xref'):
                if x.get('rid'):
                    refs[x.get('rid')].append(text(sec.find('./title'))[:90])
    captions={}
    for i in ids:
        name=items[i]['key'].split('/')[-1]
        cap=[]
        for block in root.iter('supplementary-material'):
            if any(c.get('{http://www.w3.org/1999/xlink}href')==name for c in block.iter()):
                cap.append([text(block)[:1400],refs[block.get('id')][:5]])
        captions[i]=cap
    return dict(title=text(root.find('.//article-title')),captions=captions,sha256=hashlib.sha256(raw).hexdigest())

def collect():
    scratch.mkdir(exist_ok=True)
    for pmc,ids in groups.items():
        target=scratch/(pmc+'.json')
        if target.exists():continue
        old=prior/'scratch'
        if any(all(items[i]['key'].split('/')[-1] in p.read_text() for i in ids)
               for p in old.glob('*.txt') if p.stem.isdigit() and batch[int(p.stem)]['pmcid']==pmc):
            continue
        try:
            target.write_text(json.dumps(describe(pmc,ids),ensure_ascii=False))
        except Exception as e:
            print(pmc,type(e).__name__,str(e)[:60],flush=True)

if __name__=='__main__':
    print(len(groups),'articles',flush=True)
    collect()
