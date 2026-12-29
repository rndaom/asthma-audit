"""Refit fixed-year regressions from the published county-year CSV, using Python 3.10+."""
import csv
from collections import defaultdict
from hashlib import sha256
from math import fsum, log, sqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DIGEST = '55970313c1333658ba0bebb06e0654c902c1a3c1b050935a743321aa339fa1eb'


def dot(x, y):
    return fsum(a*b for a, b in zip(x, y, strict=True))


def invert(matrix):
    n = len(matrix)
    a = [row + [float(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    for j in range(n):
        k = max(range(j, n), key=lambda i: abs(a[i][j]))
        a[k], a[j] = a[j], a[k]
        a[j] = [x/a[j][j] for x in a[j]]
        for i in range(n):
            if i != j:
                a[i] = [x - a[i][j]*v for x, v in zip(a[i], a[j])]
    return [row[n:] for row in a]


def fit(rows, fields, within=False):
    # Partial out the full set of year indicators before solving for the slopes.
    years = defaultdict(list)
    counties = defaultdict(list)
    for i, row in enumerate(rows):
        years[row['year']].append(i)
        counties[row['county']].append(i)

    def center(values):
        # Alternate projections for an unbalanced panel with two sets of effects.
        groups = (years, counties) if within else (years,)
        for _ in range(100):
            shift = 0.
            for group in groups:
                for indices in group.values():
                    avg = fsum(values[i] for i in indices)/len(indices)
                    shift = max(shift, abs(avg))
                    for i in indices:
                        values[i] -= avg
            if shift < 1e-12:
                return values
        raise ArithmeticError('Centering failed to converge')

    n, k, g = len(rows), len(years)+len(fields), len(counties)
    if within:
        k += g-1
    y = [log(float(r['asthma_rate'])) for r in rows]
    mean = fsum(y)/n
    total = fsum((v-mean)**2 for v in y)
    y = center(y)
    cols = [center([float(r[key])/step for r in rows]) for key, step in fields]
    inverse = invert([[dot(x, z) for z in cols] for x in cols])
    rhs = [dot(x, y) for x in cols]
    slopes = [dot(v, rhs) for v in inverse]
    design = list(zip(*cols))
    errors = [v-dot(row, slopes) for v, row in zip(y, design)]
    variance = dot(errors, errors)/(n-k)
    cr1 = g/(g-1)*(n-1)/(n-k)
    print(fields[0][0], n, 'rows,', g, 'counties,', n-k, 'residual df,',
          f'adjusted R² {1-variance*(n-1)/total:.6f}')
    for i, (key, step) in enumerate(fields):
        influence = [dot(inverse[i], row)*err for row, err in zip(design, errors)]
        ss = fsum(fsum(influence[t] for t in indices)**2 for indices in counties.values())
        yield [key, step, n, g, n-k, slopes[i]/step, sqrt(variance*inverse[i][i])/step,
               sqrt(cr1*ss)/step]


def refit(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Unexpected input bytes. Check the version and preserve line endings.')
    with path.open(encoding='utf-8', newline='') as f:
        data = [r for r in csv.DictReader(f) if int(r['year']) > 2004]
    assert len({(r['county'], r['year']) for r in data}) == len(data) == 670
    assert all(r['year'] == r['year_factor'] for r in data)
    rural = [r for r in data if r['D_Rural'] == '1']
    assert len(rural) == 480
    for subset in (data, rural):
        for name in ('py_well_density', 'm_income', 'perc_rw' if subset is rural
                     else 'perc_urban_pop', 'PM25'):
            values = [float(x[name]) for x in subset]
            complete = [float(x[name]) for x in subset if x['asthma_rate'] != 'NA']
            print(name, 'range before/after', min(values), max(values), min(complete), max(complete))
    pm = {(r['county'], int(r['year'])): r['PM25'] for r in rural}
    for r in rural:
        r['lag'] = pm.get((r['county'], int(r['year'])-1), 'NA')
    wells = [('py_well_density', .01), ('m_income', 1000)]
    for table, sample, fields in [
        ('1', data, wells+[('perc_urban_pop', 1), ('PM25', 1)]),
        ('2', rural, wells+[('perc_rw', 1), ('PM25', 1)]),
        ('S1', rural, [('PM25', 1)]), ('S2', rural, [('lag', 1)])
    ]:
        rows = [r for r in sample if r['asthma_rate'] != 'NA' and
                all(r[key] != 'NA' for key, _ in fields)]
        for stats in fit(rows, fields, within=False):
            yield [table, *stats]
        if table in ('1', '2'):
            if table == '1':
                assert len({(r['county'], r['perc_urban_pop']) for r in rows}) == 62
            varying = [(x, step) for x, step in fields if x != 'perc_urban_pop']
            yield [table+'C', *next(fit(rows, varying, within=True))]


if __name__ == '__main__':
    result = list(refit(Path(sys.argv[1])))
    with (HERE/'slopes.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('table,term,step,n,counties,df,beta,se,county_se'.split(','))
        writer.writerows(result)
