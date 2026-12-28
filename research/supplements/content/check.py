"""Bounded public aggregate check for the files in candidates.csv."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import random
import statistics

from download import ALLOWED
from fisher import contrasts
from static_cells import modern, legacy

# Only manually selected summary tables. Pin the version before parsing.
DIGEST = {
    'apa-12-e13-s001.xls': 'dd70f439acdb7a15c3b7cf676d8ad205d20af032951c0168886b402f8c39e765',
    'apa-12-e13-s002.xls': 'babae9a42e3928d1a81d237c2ab3986413886b20704fa1f66a41e44344d30deb',
    'jmir_v27i1e62944_app4.xlsx': 'b6f4cbfc7135abbdc34043baf9dceec4bd791c623c07a468289e43f49f6f3b04',
    'aair-10-648-s001.xls': 'd3de975e1bb152ce0f2dc1a357b249318c70239598972ca13c8a24d551d3364c',
}


def scope(row):
    if row['key'] in ALLOWED:
        return 'aggregate'
    pid=row['pmcid'][3:]
    if pid in '11968350 11358516 11223352 10960495 9543640 10730871 9613325 8714803 7057532 6382865 5244706 7010776 6435236 4996540'.split():
        return 'genetics_or_omics_scope'
    if pid in '11223391 11894483'.split():
        return 'reagents_or_codes'
    if pid in '12157093 8648122 8264121 7351199 5834173 5600400 6023216'.split():
        return 'raw_or_case_data_risk'
    return 'aggregate_scope_unconfirmed'


def scan(grid):
    windows=[]
    for axis in (0,1):
        for pos,value in grid.items():
            if not isinstance(value,(float,int)):
                continue
            values=[]
            for j in range(30):
                item=grid.get((pos[0]+j*(axis==0),pos[1]+j*(axis==1)))
                if not isinstance(item,(float,int)):
                    break
                values.append(item)
            if len(set(values[:8]))>=6:
                windows.append((pos,axis,values))
    return windows


def seeded(values):
    out=[]
    if len(values)>=30:
        for seed in [42,99,77,55,23,31]:
            generator=random.Random(seed)
            r=statistics.correlation(values[:30],[generator.random() for _ in range(30)])
            if abs(r)>.95:
                out.append(seed)
    return out


def header(grid):
    for row in range(1,4):
        parts=[(c,' '.join(v.casefold().split())) for (r,c),v in sorted(grid.items()) if r==row and isinstance(v,str)]
        if len(parts)>=3:
            return tuple(parts)
    return ()


def checks(d):
    # From the Bio/BT+ column in article Tables 1 and 2, in supplement row order.
    totals={3:7,5:5,8:8,11:14,13:10,15:7,16:6,18:3,21:6}
    for row,total in totals.items():
        cells=[d[row,col] for col in (2,3,4)]
        counts=[int(v.split()[0]) for v in cells]
        p=[d[row,col] for col in (5,6,7)]
        yield [row,d[row,1],*counts,total,sum(counts[1:]),*p,*[f'{x:.9g}' for x in contrasts(counts)]]


def save(name,columns,rows):
    with open(name,'w',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(rows)


if __name__=='__main__':
    found=defaultdict(list)
    headers=defaultdict(list)
    screened=[]
    comparisons=[]
    with open('candidates.csv') as src:
        for i,row in enumerate(csv.DictReader(src),1):
            category=scope(row)
            stats=['']*6
            if category=='aggregate':
                name=Path(row['key']).name
                raw=(Path('scratch')/name).read_bytes()
                if sha256(raw).hexdigest()!=DIGEST[name]:
                    raise ValueError('Unreviewed file version')
                tables=(modern if name.endswith('.xlsx') else legacy)(raw)
                if name=='apa-12-e13-s001.xls':
                    comparisons=list(checks(tables[1]))
                numeric=short=long=matches=0
                for sheet,grid in tables.items():
                    head=header(grid)
                    if head:headers[head].append((i,sheet))
                    numeric+=sum(isinstance(x,(float,int)) for x in grid.values())
                    for pos,axis,v in scan(grid):
                        short+=1
                        found[tuple(v[:8])].append((i,sheet,pos,axis))
                        long+=int(len(v)>=30)
                        matches+=len(seeded(v))
                if name=='aair-10-648-s001.xls':
                    examined=0
                    grid=tables[1]
                    for r in range(4,11):
                        total=grid[r,2]
                        for c in [3,5,7,9]:
                            if (r,c) not in grid:continue
                            count,shown=grid[r,c].split()
                            estimate=int(count)*100/total
                            if abs(estimate-float(shown.strip('()')))>.05001:
                                print('Review pollen percentage',r,c)
                            if c==3:total=int(count)
                            examined+=1
                    print('Pollen counts checked',examined)
                stats=[DIGEST[name],len(tables),numeric,short,long,matches]
            screened.append([i,row['pmcid'],category,*stats])
    save('triage.csv','id pmcid status sha256 sheets numeric_cells runs_8 runs_30 seed_matches',screened)
    save('subgroup-checks.csv','row outcome neither bio bt combined_article combined_sheet A_reported B_reported C_reported A_exact B_exact C_exact',comparisons)
    print(Counter(v[2] for v in screened))
    print('Repeated header groups',sum(len(x)>1 for x in headers.values()),
          'repeated numeric groups',sum(len(x)>1 for x in found.values()))
    for label,v in [('row 3 complement both treated groups',[27,1,6]),('row 16 use 6/9',[22,6,0])]:
        print(label,contrasts(v))
