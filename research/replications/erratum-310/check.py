"""Compare printed estimates and intervals with the aggregate refit."""
import csv
from decimal import Decimal
from functools import lru_cache
from math import atan, cos, expm1, fsum, log1p, pi, sqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def simpson(start, df, n):
    # Substitute t = sqrt(df) tan(angle) in the Student t density.
    step = (pi/2-start)/n
    return step/3*(cos(start)**(df-1) + fsum(
        (4 if j % 2 else 2)*cos(start+j*step)**(df-1) for j in range(1, n)))


def integral(start, df):
    return (16*simpson(start, df, 4096) - simpson(start, df, 2048))/15


@lru_cache(None)
def normalizer(df):
    return integral(0, df)


def pvalue(t, df):
    return integral(atan(abs(t)/sqrt(df)), df)/normalizer(df)


@lru_cache(None)
def critical(df):
    lo, hi = 1., 4.
    for _ in range(40):
        mid = (lo+hi)/2
        if pvalue(mid, df) > .05:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def bounds(display):
    x = Decimal(display)
    delta = Decimal(5).scaleb(x.as_tuple().exponent-1)
    return float(x-delta), float(x+delta)


def fits(x, display):
    if display.startswith('<'):
        return x < float(display[1:])
    lo, hi = bounds(display)
    return lo <= x <= hi


def triplet(b, se, z, inside, outside=1):
    return [100*outside*expm1(inside*(b+i*se)) for i in (0, -z, z)]


def log_center_ok(values, multiple):
    # Feasible point estimate from any pair of limits at printed precision.
    (a, b), (l, h), (u, v) = map(bounds, values)
    k = 100*multiple
    return max(a, sqrt((k+l)*(k+u))-k) <= min(b, sqrt((k+h)*(k+v))-k)


def compare():
    data = read('slopes.csv')
    reported = {(r['table'], r['term']): r for r in read('reported.csv')}
    assert len(data) == 12 and len(reported) == 10
    for m in data:
        table, term = m['table'], m['term']
        b, se, robust, step = (float(m[k]) for k in ('beta', 'se', 'county_se', 'step'))
        df, gdf = int(m['df']), int(m['counties'])-1
        p = pvalue(b/se, df)
        if table.endswith('C'):
            assert term == 'py_well_density'
            yield [table, term, *(['']*7), *triplet(b, se, 2, step),
                   *triplet(b, se, critical(df), step)[1:], p,
                   *triplet(b, robust, critical(gdf), step)[1:], pvalue(b/robust, gdf)]
            continue
        r = reported.pop((table, term))
        values = [r[k] for k in ('percent', 'low', 'high')]
        assert fits(b, r['script_beta']) and fits(se, r['script_se'])
        assert fits(p, r['p']), (table, term, p)
        source = triplet(float(r['script_beta']), float(r['script_se']), 2, 1, step)
        misses = [name for name, val, label in zip(('point', 'lower', 'upper'), source, values)
                  if not fits(val, label)]
        assert misses == {('1','PM25'): ['upper'], ('S1','PM25'): ['lower']}.get((table,term), [])
        point, low, high = map(float, values)
        naive_se = (log1p(high/100)-log1p(low/100))/3.92
        implied_p = pvalue(log1p(point/100)/naive_se, df)
        yield [table, term, *source, ' '.join(misses), log_center_ok(values, 1),
               log_center_ok(values, step), implied_p, *triplet(b, se, 2, step),
               *triplet(b, se, critical(df), step)[1:], p,
               *triplet(b, robust, critical(gdf), step)[1:], pvalue(b/robust, gdf)]

    assert not reported


def main():
    rows = list(compare())
    w = csv.writer(sys.stdout, lineterminator='\n')
    w.writerow(('table,term,script_percent,script_low,script_high,script_misses,'
                'center_possible,script_center_possible,p_if_log_span_3.92,'
                'step_percent,step_low_2se,step_high_2se,step_low_t,step_high_t,p_t,'
                'county_low_t,county_high_t,p_county').split(','))
    for row in rows:
        w.writerow([f'{x:.9g}' if isinstance(x, float) else x for x in row])


if __name__ == '__main__':
    main()
