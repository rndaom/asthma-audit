"""Test Table 2 conversions and Table 1 subgroup identities for PMID 37757780."""
from pathlib import Path
from math import exp, log, erfc, sqrt
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'clinical/adult-reviews'))
from meta_calc import betainc

# Table 2 in row order. The last field is the separate number in Results.
MODELS = [
    ('eosinophils, unadjusted', .09, 1.91, 1.0350, 1.1581, '<0.001', 1.91),
    ('eosinophils, adjusted', .11, 1.53, 1.0316, 1.2117, '<0.001', 1.51),
    ('age', .03, 1.03, .9370, 1.1250, '.57', ''),
    ('BMI', -.02, .98, .8644, 1.1012, '.66', ''),
    ('female', -1.87, .15, .0102, 2.3209, '.16', ''),
    ('CRS', -.03, .97, .0832, 11.3974, '.98', ''),
    ('NP', .98, 2.65, .1388, 50.7771, '.52', ''),
    ('alternative biologics available', -1.56, .04, .0010, 2.2429, '.09', '')
]

# Table 1. Means and reported dispersions, total then continued then switched, followed by p.
SAMPLE = {
    'age': '44.6 13.04 45.1 13.3 42.8 12.2 0.41',
    'BMI': '32.27 9.27 32.75 9.78 30.37 6.71 0.18',
    'IgE': '523.8 55.7 519 62 544 125 0.86',
    'blood eosinophils one year before': '415.7 31.6 391 33 410 81 0.27',
    'blood eosinophils': '518.9 71 500 93 567 93 0.61',
    'FeNO': '24.15 3.68 23.3 4.1 28.7 9.3 0.61',
    'sputum eosinophils': '16.1 3.19 7.42 1.7 39.3 7.6 0.002',
    'sputum neutrophils': '50.84 4.82 54.7 6 41.4 7.3 0.17',
    'FEV1': '59.58 1.68 61.8 1.9 51.3 3.3 0.009',
    'ACT': '13.044 0.45 13.59 0.51 10.91 0.87 0.01',
}


def write(name, rows):
    with (HERE/name).open('w', newline='') as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k: format(v, '.10g') if isinstance(v, float) else v for k,v in row.items()})


def rounded(token):
    x = float(token)
    width = .5 * 10**-len(token.partition('.')[2])
    return x-width, x+width


def scale_range(b, ratio):
    k = [log(r)/v for r in (ratio-.005,ratio+.005) for v in (b-.005,b+.005)]
    return min(k), max(k)


def models():
    rows = []
    for term, b, ratio, low, high, p, narrative in MODELS:
        middle = sqrt(low*high)
        se = log(high/low)/(2*1.959963984540054)
        k1, k2 = scale_range(b, ratio)
        rows.append(dict(term=term, coefficient=b, odds_ratio=ratio, ci_low=low, ci_high=high,
                         printed_p=p, results_ratio=narrative, exp_b=exp(b),
                         exp_b_low=exp(b-.005), exp_b_high=exp(b+.005),
                         ratio_rounding_possible=k1<=1<=k2, reported_inside=low<=ratio<=high,
                         geometric_center=middle, p_if_log_wald=erfc(abs(log(middle)/se)/sqrt(2)),
                         implied_step_low=k1, implied_step_high=k2))
    return rows


def compatible(bounds, n, m, sem):
    # Enclose all possible pooled means and SDs including half a last printed unit.
    (u,v),(s,t),(a,b),(c,d),(e,f),(g,h),_ = bounds
    x, y = n/(n+m), m/(n+m)
    # Difference D = switched mean - continued mean. Project the three mean constraints.
    lo = max(e-b, (u-b)/y, (e-v)/x)
    hi = min(f-a, (v-a)/y, (f-u)/x)
    if lo > hi+1e-10:
        return False, False
    small = 0 if lo <= 0 <= hi else min(abs(lo),abs(hi))
    large = max(abs(lo),abs(hi))
    def pool(sd1, sd2, delta):
        ss = ((n-1)*sd1**2*(n if sem else 1) + (m-1)*sd2**2*(m if sem else 1)
              + n*m/(n+m)*delta**2)
        return sqrt(ss/(n+m-1)/((n+m) if sem else 1))
    return True, pool(c,g,small)<=t+1e-10 and pool(d,h,large)>=s-1e-10


def summary_row(name, data, sem):
    bounds = list(map(rounded, data.split()))
    total, spread, a, sa, b, sb, p = map(float, data.split())
    n, m = 90, 26
    mean = (n*a+m*b)/(n+m)
    var1, var2 = sa**2*(n if sem else 1), sb**2*(m if sem else 1)
    ss = (n-1)*var1+(m-1)*var2
    pooled = sqrt((ss+n*m/(n+m)*(b-a)**2)/(n+m-1)/((n+m) if sem else 1))
    def pvalue(se2, df):
        return betainc(df/2, .5, df/(df+(b-a)**2/se2))
    q, r = var1/n, var2/m
    p_welch = pvalue(q+r, (q+r)**2/(q*q/(n-1)+r*r/(m-1)))
    p_t = pvalue(ss/(n+m-2)*(1/n+1/m), n+m-2)
    mean_ok, both_ok = compatible(bounds,n,m,sem)
    pairs = [(i,j) for i in range(2,n+1) for j in range(2,m+1) if compatible(bounds,i,j,sem)[1]]
    return dict(measure=name, interpretation='SE' if sem else 'SD', total_mean=total, total_spread=spread,
                continued_mean=a, continued_spread=sa, switched_mean=b, switched_spread=sb, printed_p=p,
                complete_mean=mean, complete_spread=pooled, complete_mean_possible=mean_ok,
                complete_mean_and_spread_possible=both_ok, possible_group_sizes=len(pairs),
                largest_compatible_n=max((i+j for i,j in pairs),default=''),
                only_compatible_pair=(f'{pairs[0][0]}+{pairs[0][1]}' if len(pairs)==1 else ''),
                complete_welch_p=p_welch, complete_equal_variance_p=p_t)


def sputum_example():
    # An illustrative set of subgroup summaries within the displayed rounding intervals.
    n, m, a, b, sa, sb = 32, 12, 7.42, 39.3, 1.66, 7.64
    total = n+m
    mean = (n*a+m*b)/total
    sem = sqrt(((n-1)*n*sa**2 + (m-1)*m*sb**2 + n*m*(b-a)**2/total)/(total*(total-1)))
    df = (sa**2+sb**2)**2/(sa**4/(n-1)+sb**4/(m-1))
    p = betainc(df/2, .5, df/(df+(b-a)**2/(sa**2+sb**2)))
    for value, token in zip((mean,sem,a,sa,b,sb,p), SAMPLE['sputum eosinophils'].split()):
        lo, hi = rounded(token)
        if not lo <= value <= hi:
            raise ValueError('Example does not reproduce Table 1')
    print('Conditional example', n, m, 'mean', mean, 'SE', sem, 'Welch p', p)


if __name__ == '__main__':
    sputum_example()
    write('table2.csv', models())
    write('table1.csv', [summary_row(name, data, sem) for name,data in SAMPLE.items() for sem in (False,True)])
