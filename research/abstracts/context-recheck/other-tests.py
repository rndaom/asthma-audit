"""Check selected displayed probabilities under the log-Wald assumption."""
from math import erfc, exp, log, sqrt

# PMCID, contrast, ratio and reported limits
ROWS = [
    ('PMC12186600', 'all', 1.93, 1.24, 3.03),
    ('PMC12186600', 'cross-sectional', 2.23, 1.04, 4.77),
    ('PMC4341334', 'TT vs CC', .408, .163, 1.021),
    ('PMC4341334', 'TT vs TC+CC', .950, .570, 1.583),
    ('PMC7662709', 'respiratory infections', 1.30, 1.06, 1.60),
]

if __name__ == '__main__':
    for paper, contrast, ratio, lo, hi in ROWS:
        se = log(hi/lo)/3.92
        p = erfc(abs(log(ratio))/(se*sqrt(2)))
        print(paper, contrast, f'{p:.6g}')
    # For three studies the upper tail at Q is exp(-Q/2).
    q = 2/(1-.3333)
    print('Recessive comparison, heterogeneity', q, exp(-q/2))
    print('Respiratory infections, Z = 2.54', erfc(2.54/sqrt(2)))
