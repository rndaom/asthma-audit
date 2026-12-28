"""Check public file coverage and reproduce the aggregate exports from pinned inputs."""
from context import *
from review import cases
from checks import Checks
from alignment import main as align

def read(path):
    with open(path) as f:return list(csv.DictReader(f))

def validate():
    rows=read('decisions.csv')
    assert len(rows)==len(items) and set(int(r['item']) for r in rows)==set(items)
    for r in rows:
        i=int(r['item'])
        assert items[i]['key']==r['key'] and r['reason'].strip()
        assert (r['decision']=='eligible')==(i in cases)
    selected=read('pins.csv')
    assert len(selected)==len(cases)
    assert set(int(r['item']) for r in selected)==set(cases)
    for r in selected:
        i=int(r['item'])
        assert items[i]['key']==r['key']
        assert hashlib.sha256((scratch/f'{i}.bin').read_bytes()).hexdigest()==r['sha256']
    counts=read('counts.csv')
    assert {int(r['item']) for r in counts}==set(cases)
    assert all(int(r['n'])>0 for r in counts)
    paths=[Path(n+'.csv') for n in ('counts','pins','flags','alignment')]
    before=[p.read_bytes() for p in paths]
    Checks().run()
    align()
    assert before==[p.read_bytes() for p in paths]
    print('All decisions, workbook hashes and regenerated exports agree.')

if __name__=='__main__':validate()
