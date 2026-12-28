from retrieve import *
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path('../content').resolve()))
from static_cells import legacy,modern

def read(i):
    if i not in selected:
        raise ValueError('Not an aggregate file')
    p=Path('scratch')/Path(rows[i]['key']).name
    blob=p.read_bytes()
    return (modern if blob.startswith(b'PK') else legacy)(blob)

def matrix(g):
    for r in sorted(set(a for a,b in g)):
        cells={b:v for (a,b),v in g.items() if a==r}
        yield r,[cells.get(j,'') for j in range(1,max(cells)+1)]

if __name__=='__main__':
    for i in map(int,sys.argv[1:]):
        try:
            for sheet,g in read(i).items():
                print('ITEM',i,sheet,len(g))
                for n,v in list(matrix(g))[:20]:print(n,'|'.join(map(str,v))[:170])
        except Exception as exc:print(i,type(exc).__name__,str(exc)[:55])
