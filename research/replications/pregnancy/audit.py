"""Aggregate diagnostics for Tables 1, 2 and S2–S4 of PMID 39155741."""
import csv
from decimal import Decimal
from math import erfc, exp, log, pi, sqrt
from pathlib import Path
from statistics import NormalDist

HERE=Path(__file__).resolve().parent
GROUPS={'age':['20s','30s','40s'],'year':['2012','2013','2014','2015'],
        'season':['spring','summer','autumn','winter'],'parity':['multi','first'],
        'fetuses':['single','multiple'],'visits':['under1','1to2','2to3','3plus']}
Z=NormalDist().inv_cdf(.975)


def read():
    data={}
    with (HERE/'input.csv').open(newline='') as f:
        for row in csv.DictReader(f,strict=True):
            block=data.setdefault(row['table'],{})
            if row['group'] in block or None in row or None in row.values():
                raise ValueError('Duplicate or missing value')
            for k in ['listed_total','cases','controls']:
                if row[k]:
                    row[k]=int(row[k])
            block[row['group']]=row
    return data


def write(name,columns,rows):
    with (HERE/(name+'.csv')).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(columns.split())
        for row in rows:
            assert len(row)==len(columns.split()),row
            out.writerow(row)


def cells(row):
    return row['cases'],row['controls']


def complement(row,total):
    return tuple(t-v for t,v in zip(cells(total),cells(row)))


def odds(a,b,c,d):
    q=a*d/(b*c)
    se=sqrt(1/a+1/b+1/c+1/d)
    return q,exp(log(q)-Z*se),exp(log(q)+Z*se)


def chi(rows):
    a,b=map(sum,zip(*rows))
    return sum((x*b-y*a)**2/(a*b*(x+y)) for x,y in rows)


def tail(x,df):
    if df==1:
        return erfc(sqrt(x/2))
    if df==2:
        return exp(-x/2)
    if df==3:
        return erfc(sqrt(x/2))+sqrt(2*x/pi)*exp(-x/2)
    raise ValueError('Unsupported degrees of freedom')


def matches(value,printed):
    if printed.startswith('<'):
        return value<float(printed.lstrip('< '))
    return abs(value-float(printed))<=.5*10**Decimal(printed).as_tuple().exponent+1e-12


def reference(table,key):
    for label,names in GROUPS.items():
        if key in names:
            return names[1] if label=='parity' and table=='S4' else names[0]
    return None


def contrasts(data):
    for table in ('T1','T2','S4'):
        block=data[table]
        for key,r in block.items():
            if not r['lo']:
                continue
            ref=reference(table,key)
            x=cells(r)
            y=cells(block[ref]) if ref else complement(r,block['total'])
            raw=odds(*x,*y)
            inv=odds(*y,*x)
            printed=[r[k] for k in ('or','lo','hi')]
            point,low,high=map(float,printed)
            offsets=[float(q)-v for q,v in zip(printed,raw)]
            adj=[r[k] for k in ('adj','adj_lo','adj_hi')]
            shifts=[Decimal(v)-Decimal(u) for v,u in zip(adj,printed)] if adj[0] else []
            equal_shift=len(set(shifts))==1 if shifts else ''
            flag=lambda expected:all(matches(v,p) for v,p in zip(expected,printed))
            yield [table,r['row'],key,ref or 'complement',*x,*y,*printed,
                   *(round(v,9) for v in raw),*(round(v,9) for v in inv),
                   flag(raw),flag(inv),low<=point<=high,*(round(v,7) for v in offsets),
                   max(abs(v-round(v)) for v in offsets)<=.001 and any(round(v) for v in offsets),
                   *(shifts or ['','','']),equal_shift]


def group_tests(data):
    for table,block in data.items():
        for key,row in block.items():
            p=row['p_group']
            if not p:
                continue
            labels=next((g for g,vs in GROUPS.items() if key in vs),None)
            if labels:
                names=GROUPS[labels] if table!='S3' or labels!='visits' else ['under1','1to2','2plus']
                rows=[cells(block[n]) for n in names]
            else:
                rows=[cells(row),complement(row,block['total'])]
            x=chi(rows)
            d=len(rows)-1
            calc=tail(x,d)
            discrepancy=''
            if not p.startswith('<') and 0<float(p)<1 and d==1:
                discrepancy=round(x/NormalDist().inv_cdf(1-float(p)/2)**2,4)
            yield [table,row['row'],labels or key,*map(sum,zip(*rows)),d,p,round(x,7),
                   format(calc,'.8g') if calc>1e-300 else '<1e-300',matches(calc,p),discrepancy]


def differences(data):
    for table,block in data.items():
        for key,r in block.items():
            if r['listed_total']!='':
                n=sum(cells(r))
                yield [table,key,'case_plus_control',n,r['listed_total'],n-r['listed_total']]
        if table=='T2':
            continue
        for group,names in GROUPS.items():
            if table=='S3' and group=='visits':
                names=['under1','1to2','2plus']
            parent='rhinitis' if group=='visits' and table!='S3' else 'total'
            for col in ('cases','controls','listed_total'):
                expected=block[parent][col]
                if expected=='':
                    continue
                observed=sum(block[n][col] for n in names)
                yield [table,group,'sum_'+col,observed,expected,observed-expected]


def subset(data):
    for key,r in data['S4'].items():
        for col in ('cases','controls','listed_total'):
            ref=data['T1'][key][col]
            yield [key,col,ref,r[col],ref-r[col],r[col]>ref]


def matching(data):
    for t in ['S2','S3']:
        block=data[t]
        keys=['total',*GROUPS['age'],*GROUPS['year'],*GROUPS['season']]
        if t=='S3':
            keys+=['under1','1to2','2plus']
        for key in keys:
            a,b=cells(block[key])
            yield [t,key,a,b,3*a,b-3*a]


def run():
    data=read()
    write('comparisons','table row term reference cases controls ref_cases ref_controls printed lo hi crude wald_lo wald_hi inverse inverse_lo inverse_hi matches_crude matches_inverse point_inside delta_point delta_lo delta_hi near_nonzero_integer_offsets adjusted_shift lower_shift upper_shift identical_shift',contrasts(data))
    write('pearson','table row term n_cases n_controls df printed_p chi_square computed_p matches_rounding required_variance_factor_df1',group_tests(data))
    write('balance','table group comparison observed expected delta',differences(data))
    write('subset','category column all_deliveries first_or_only remainder subset_larger',subset(data))
    write('matched','table group cases controls three_times_cases controls_minus_three_times_cases',matching(data))


if __name__=='__main__':
    run()
