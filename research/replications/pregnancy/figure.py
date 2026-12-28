"""Check all printed branches of Figure 2 and reassemble the cohort margins."""
import csv
from itertools import product
from math import ceil
import re
from audit import HERE, read, write, matches, odds


def records():
    with (HERE/'figure2.csv').open(newline='') as f:
        rows=list(csv.DictReader(f,strict=True))
    nodes={r['path']:(int(r['cases']),int(r['total']),r['percent']) for r in rows}
    layers=['OY','SM','HL','FR']
    expected={''.join(x) for k in range(1,5) for x in product(*layers[:k])}
    if set(nodes)!=expected or len(rows)!=len(expected):
        raise ValueError('Incomplete or duplicate branch')
    return nodes


def aggregate(nodes,pattern):
    selected=[r[:2] for path,r in nodes.items() if re.fullmatch(pattern,path)]
    if not selected:
        raise ValueError(pattern)
    return tuple(map(sum,zip(*selected)))


def checks(nodes):
    for key,(n,d,pct) in nodes.items():
        a,b=aggregate(nodes,key+'.') if len(key)<4 else (None,None)
        yield [key,n,d,pct,round(100*n/d,5),matches(100*n/d,pct),
               a if a is not None else '',b if b is not None else '',
               a-n if a is not None else '',b-d if b is not None else '']


def margins(nodes,main):
    for key,pattern in [('total','.'),('single','.S'),('multiple','.M'),
                        ('high_visits','..H'),('low_visits','..L'),('first','...F'),('multi','...R')]:
        if key=='high_visits':
            a,b=(sum(main[name][field] for name in ('2to3','3plus')) for field in ('cases','listed_total'))
        elif key=='low_visits':
            a,b=(main['total'][field]-sum(main[name][field] for name in ('2to3','3plus'))
                 for field in ('cases','listed_total'))
        else:
            a,b=main[key]['cases'],main[key]['listed_total']
        fil=pattern+'.'*(4-len(pattern))
        for source,(n,d) in [('first_available',aggregate(nodes,pattern)),('leaves',aggregate(nodes,fil))]:
            yield [key,source,n,d,a,b,n-a,d-b]


def risks(nodes,main):
    for label,one,two in [('table1',None,None),('figure2_parent','.M','.S'),
                          ('figure2_leaves','.M..','.S..'),('figure2_age34plus','OM','OS'),
                          ('figure2_below34','YM','YS')]:
        if one is None:
            (a,b),(c,d)=((main[g]['cases'],main[g]['listed_total']) for g in ('multiple','single'))
        else:
            (a,b),(c,d)=(aggregate(nodes,x) for x in (one,two))
        q,l,h=odds(a,b-a,c,d-c)
        yield [label,a,b,c,d,*(round(v,8) for v in [100*a/b,100*c/d,q,l,h])]


def headlines(nodes):
    for key,pattern,pct in [('older_multiple_first','OM.F','22.7'),('younger_multiple_first','YM.F','3.5'),
                            ('older_high_visits','O.H','23.0'),('younger_high_visits','Y.H','24.3')]:
        n,d=aggregate(nodes,pattern)
        # Include the upper rounding boundary to allow a conservative minimum.
        minimum=ceil(2000*n/(round(float(pct)*10)*2+1))
        yield [key,n,d,pct,round(100*n/d,5),matches(100*n/d,pct),minimum]


def proportions(nodes):
    for key,(_,n,_) in nodes.items():
        if key[-1] not in 'OMHF':
            continue
        parent=nodes[key[:-1]][1] if len(key)>1 else sum(nodes[k][1] for k in 'OY')
        rate={'O':24.0,'M':4.6,'H':13.0,'F':44.1}[key[-1]]
        projected=parent*rate/100
        yield [key,n,parent,round(100*n/parent,6),rate,round(projected,4),round(n-projected,4)]


def run():
    nodes=records()
    main=read()['T1']
    write('branch_fractions','path denominator parent_denominator observed_pct comparison_pct implied_denominator difference',proportions(nodes))
    write('branch_checks','path cases total printed_pct computed_pct rounds children_cases children_total excess_cases excess_total',checks(nodes))
    write('margins','group level figure_cases figure_total table_cases table_total difference_cases difference_total',margins(nodes,main))
    write('rates','source multiple_cases multiple_total single_cases single_total multiple_pct single_pct crude_odds_ratio lower upper',risks(nodes,main))
    write('text_checks','group cases total printed_pct computed_pct rounds minimum_denominator',headlines(nodes))


if __name__=='__main__':
    run()
