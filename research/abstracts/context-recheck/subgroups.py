"""Check aggregate comparisons in Tables 1 and 2 of PMC10715742."""
import csv
from pathlib import Path
from math import exp, log, sqrt
from pollen import upper

# Table 1 order. CC, CT and TT totals for cases, then controls.
COUNTS = [
    (13,33,4,11,37,2), (67,41,12,97,12,11), (400,85,6,353,143,9),
    (450,187,15,527,208,17), (285,84,15,288,80,16), (20,51,16,41,43,10),
    (195,107,21,116,53,3), (89,60,18,114,49,9), (186,119,20,227,98,11),
    (48,42,13,80,38,7), (144,43,6,148,50,6),
]
GROUPS = {
    'all': range(1,12), 'east': (3,4,5,9,10,11), 'south': (2,7), 'west': (1,8),
    'region subtotal': (1,2,3,4,5,7,8,9,10,11),
    'adult': (1,2,6,7), 'children': (3,4,5,9,10), 'age subtotal': (1,2,3,4,5,6,7,9,10),
}


def contrasts(cc, ct, tt):
    return [(ct, cc), (tt, cc), (2*tt+ct, 2*cc+ct), (tt, cc+ct), (ct+tt, cc)]


def pool(cells, random=None):
    r = s = pr = ps_qr = qs = 0
    data = []
    for a,b,c,d in cells:
        n = a+b+c+d
        u, v = a*d/n, b*c/n
        r += u
        s += v
        pr += (a+d)*u/n
        ps_qr += ((a+d)*v+(b+c)*u)/n
        qs += (b+c)*v/n
        data.append((log(a*d/(b*c)), 1/a+1/b+1/c+1/d))
    center = log(r/s)
    se = sqrt((pr/r**2+ps_qr/(r*s)+qs/s**2)/2)
    q = sum((y-center)**2/v for y,v in data)
    df = len(cells)-1
    p = upper(q, df)
    i2 = 100*max(0, 1-df/q)
    if random is None:
        random = p <= .1 or i2 > 50
    if random:
        w = sum(1/v for y,v in data)
        tau2 = max(0, (q-df)/(w-sum(1/v**2 for y,v in data)/w))
        total = sum(1/(v+tau2) for y,v in data)
        center = sum(y/(v+tau2) for y,v in data)/total
        se = 1/sqrt(total)
    return [exp(center+k*se) for k in (0,-1.959964,1.959964)] + [q, i2, p]


def inputs(group, contrast):
    cells = []
    for i in GROUPS[group]:
        row = COUNTS[i-1]
        cells.append(contrasts(*row[:3])[contrast]+contrasts(*row[3:])[contrast])
    return cells


def compare():
    with Path(__file__).with_suffix('.csv').open() as f:
        printed = {(r['group'], r['contrast']): tuple(float(r[k]) for k in ('estimate', 'lower', 'upper'))
                   for r in csv.DictReader(f)}
    assert len(printed) == 40
    totals = [0, 0]
    for group, subset in GROUPS.items():
        block = ('all' if group == 'all' else
                 'region subtotal' if group in ('east','west','south','region subtotal') else 'age subtotal')
        print(group, 'cases', sum(sum(COUNTS[i-1][:3]) for i in subset),
              'controls', sum(sum(COUNTS[i-1][3:]) for i in subset))
        for j, label in enumerate(['CT', 'TT', 'T vs C', 'recessive', 'dominant']):
            cells = inputs(group, j)
            local = pool(cells)
            q, i2, p = pool(inputs(block, j))[3:]
            shared = pool(cells, p <= .1 or i2 > 50)
            for i, values in enumerate((local, shared)):
                error = max(abs(x-y) for x,y in zip(printed[group,label], values[:3]))
                if error < .005:
                    totals[i] += 1
                else:
                    print(label, ('cell','block')[i], *(f'{n:.6g}' for n in values))
    assert totals == [32, 36]
    print('Triples within half a hundredth, by cell and by block', totals)
    (a,b,c,d), other = inputs('south', 4)
    print('Diagnostic reversal of first row only',
          *(f'{n:.6g}' for n in pool([(b,a,d,c), other])))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    compare()
