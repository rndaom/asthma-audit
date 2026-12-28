"""Conditional check of Kim et al., Table 3, doi 10.21037/jtd-24-1531."""
import csv
from math import log, sqrt, erfc
from pathlib import Path
from statistics import NormalDist

base = Path(__file__).resolve().parent
n1, n0 = 1642766, 1474022
z95 = NormalDist().inv_cdf(.975)
floor = 4 / sqrt(n1+n0)
rows = []
with (base/'table3.csv').open() as f:
    for row in csv.DictReader(f):
        a, c = int(row['asthma_cases']), int(row['control_cases'])
        b, d = n1-a, n0-c
        lower, upper = float(row['lower'])-.0005, float(row['upper'])+.0005
        max_se = log(upper/lower)/(2*z95)
        cells_floor = sqrt(1/a + 1/b + 1/c + 1/d)
        flag = 'sample' if max_se < floor else 'cells' if max_se < cells_floor else ''
        rows.append([row['condition'],round(max_se,8),round(floor,8),round(cells_floor,8),flag])
        if row['condition']=='T1DM':
            se = log(float(row['upper'])/float(row['lower']))/(2*z95)
            p = erfc(abs(log(float(row['adjusted_OR'])))/se/sqrt(2))
            chi = (a*d-b*c)**2 * (n1+n0)/(n1*n0*(a+c)*(b+d))
            print('T1DM p, implied Wald and crude Pearson',p,erfc(sqrt(chi/2)))
with (base/'bounds.csv').open('w', newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['condition','max_log_SE','total_n_floor','four_cell_floor','below_floor'])
    writer.writerows(rows)
print('Rows',len(rows),'total n flags',sum(r[-1]=='sample' for r in rows),'additional cell flags',sum(r[-1]=='cells' for r in rows))
