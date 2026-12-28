"""Audit the grouped annual inhaler counts in Supplementary Table S1 of PMID 34734512."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from math import sqrt
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
HASH = 'f5e2649c3f752cf021903221933cba1d327514441b789fae94e59c92c13fd949'
MINIMUM = (0, 1, 2, 3, 7, 13)
RANK = tuple(range(6))
FIELDS = 'year total zero one two three_to_six seven_to_twelve thirteen_plus mean_all sd_all mean_users sd_users'.split()


def source(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != HASH:
        raise ValueError('The file differs from the reviewed supplement')
    sys.path[:0] = [str(HERE.parent/'pregnancy-challenge'), str(HERE.parents[1]/'supplements/content')]
    from check_pregnancy import read_xls_static
    from static_cells import legacy
    _, _, cells, formulas = read_xls_static(path)
    sheets = legacy(raw)
    if len(sheets) != 1 or formulas:
        raise ValueError('Expected one static sheet')
    other = next(iter(sheets.values()))
    for pos in ((r,c) for r in range(1,16) for c in range(1,12)):
        if cells.get(pos, '') != other.get(pos, ''):
            raise ValueError(f'Workbook readers disagree at {pos}')
    header = [cells[3,c] for c in range(4,10)]
    if header != [0,1,2,'3–6','7–12','≥ 13']:
        raise ValueError(header)
    for i in range(4,15):
        year, n = int(cells[i,1]), int(cells[i,2])
        counts = []
        for c in range(4,10):
            m = re.fullmatch(r'([\d,]+) \(([\d.]+)\)', cells[i,c])
            count = int(m[1].replace(',',''))
            if abs(Fraction(count*100,n)-Fraction(m[2])) > Fraction(1,20):
                raise ValueError(f'Percentage mismatch at {i} {c}')
            counts.append(count)
        yield [str(year),str(n),*map(str,counts),*cells[i,10].split(' ± '),*cells[i,11].split(' ± ')]


def moments(counts, scores):
    size = sum(counts)
    s1 = sum(n*x for n,x in zip(counts, scores, strict=True))
    s2 = sum(n*x*x for n,x in zip(counts, scores, strict=True))
    mean = Fraction(s1,size)
    ss = Fraction(s2,1)-s1*mean
    return s1, mean, ss/size, ss/(size-1)


def fits(value, printed, exponent=1):
    edge = Fraction(1,200)
    return (Fraction(printed)-edge)**exponent <= value <= (Fraction(printed)+edge)**exponent


def compare(rows):
    for i, data in enumerate(rows,4):
        y,n,*counts = map(int,data[:8])
        if i+1998 != y or len(counts)!=6 or min(counts)<=0 or sum(counts)!=n:
            raise ValueError(f'Unexpected count or year at row {i}')
        for label, start, pos in (('all',0,8), ('users',1,10)):
            freq = counts[start:]
            printed, sd = data[pos:pos+2]
            units, floor, popvar, var = moments(freq, MINIMUM[start:])
            _, score, popcode, codevar = moments(freq, RANK[start:])
            # An increase is possible only in bins whose lower limit is at least three.
            # When their minimum exceeds the pooled mean, any increase also raises variance.
            if floor >= 3:
                raise ValueError('Variance floor needs a separate calculation')
            upper = Fraction(printed)+Fraction(1,200)
            sd_upper = Fraction(sd)+Fraction(1,200)
            yield dict(year=y,cell=('J' if start==0 else 'K')+str(i),group=label,
                       denominator=sum(freq),users=sum(counts[1:]),at_least_three=sum(counts[3:]),
                       minimum_canisters=units,reported_mean=printed,minimum_mean=float(floor),
                       mean_below_bound=upper<floor,reported_sd=sd,minimum_population_sd=sqrt(popvar),
                       minimum_sample_sd=sqrt(var),sd_below_both_bounds=sd_upper**2<popvar,
                       code_mean=float(score),code_sample_sd=sqrt(codevar),code_population_sd=sqrt(popcode),
                       code_mean_matches=fits(score,printed),code_sample_sd_matches=fits(codevar,sd,2),
                       code_population_sd_matches=fits(popcode,sd,2),
                       minimum_gap_after_rounding=float(floor-upper))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--xls',type=Path,help='Optional original supplement for two static reader checks')
    args = ap.parse_args()
    with (HERE/'reported.csv').open(newline='') as f:
        hdr, *rows = csv.reader(f, strict=True)
    if hdr!=FIELDS or len(rows)!=11 or any(len(r)!=len(hdr) for r in rows):
        raise ValueError('Unexpected source dimensions')
    if args.xls and list(source(args.xls)) != rows:
        raise ValueError('Workbook and reported.csv differ')
    output = list(compare(rows))
    with (HERE/'bounds.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(output[0]),lineterminator='\n')
        w.writeheader()
        for r in output:
            w.writerow({k:format(v,'.10g') if isinstance(v,float) else v for k,v in r.items()})
    print('Counts out of',len(output))
    for key, value in output[0].items():
        if type(value) is bool:
            print(key, sum(row[key] for row in output))
    for label in ('all','users'):
        part = [r for r in output if r['group']==label]
        print(label, min(r['minimum_mean'] for r in part),max(r['minimum_mean'] for r in part),
              sum(r['minimum_canisters'] for r in part), sum(r['denominator'] for r in part))


if __name__=='__main__':
    main()
