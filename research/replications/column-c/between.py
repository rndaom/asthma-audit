"""Independent checks of DOI 10.12998/wjcc.v11.i31.7610, Tables 2–8.
Python 3.9+ standard library. Run in a fresh directory to write child-asthma-check.csv.
Source https://pmc.ncbi.nlm.nih.gov/articles/PMC10698450/#T2
Rows follow the published order. Only independent between-arm comparisons
are assessed. Within-arm changes require paired data.
"""
import csv
import math
from decimal import Decimal as D, getcontext

getcontext().prec = 65
n = 65
control = (30, 29, 6)
combination = (38, 25, 2)
assert sum(control) == sum(combination) == n
a, b = control[-1], combination[-1]
failures = a + b
chi = (a - b) ** 2 * (1 / failures + 1 / (2*n - failures))
chi3 = sum((x - y) ** 2 / (x + y) for x, y in zip(control, combination))
weights = [math.comb(n, k) * math.comb(n, failures - k) for k in range(failures + 1)]
fisher = sum(w for w in weights if w <= weights[b]) / sum(weights)
print("Table 2 reported chi-square 9.562, p=0.001")
print("Binary Pearson chi-square, df=1, p", chi, math.erfc(math.sqrt(chi/2)))
print("Two-sided Fisher exact p", fisher)
print("Three-category Pearson chi-square, df=2, p", chi3, math.exp(-chi3/2))


def pvalue(t):
    # Two-sided Student t probability by the finite integral for even df.
    df = 2*n - 2
    t = D(str(t))
    s = t / (df + t*t).sqrt()
    total = D(0)
    for j in reversed(range(0, df, 2)):
        total = 1 + total * (j+1) / (j+2) * (1-s*s)
    return float(1-s*total)


def halfunit(x):
    return 0.5 * 10 ** (-len(x.split('.')[1]))


# Table, measure, time, combination mean and SD, control mean and SD, printed t and p.
data = """\
3|Cough score|Pre|2.06|1.22|2.26|1.63|1.067|0.287
3|Cough score|Post|0.56|0.54|0.97|0.47|3.785|0.001
3|Nighttime coughs|Pre|3.16|2.01|3.28|1.06|1.892|0.092
3|Nighttime coughs|Post|1.03|0.25|2.89|0.98|7.894|0.012
4|MVV (L/min)|Pre|4.26|0.22|4.32|0.63|1.956|0.643
4|MVV (L/min)|Post|7.36|1.54|5.97|1.47|4.278|0.003
4|FEV1 (L)|Pre|1.16|0.21|1.28|0.66|1.537|0.291
4|FEV1 (L)|Post|3.43|1.25|1.89|0.98|2.089|0.014
4|FEV1/FVC (%)|Pre|64.6|5.34|65.4|4.65|0.958|0.452
4|FEV1/FVC (%)|Post|79.8|5.56|73.8|5.06|2.563|0.013
4|PEF (L/s)|Pre|2.23|0.56|2.08|0.58|1.071|0.749
4|PEF (L/s)|Post|3.56|0.78|3.05|0.54|2.417|0.021
5|IL-6 (ng/L)|Pre|25.78|5.18|25.32|4.63|2.132|0.097
5|IL-6 (ng/L)|Post|20.36|4.54|21.9|5.47|1.891|0.012
5|IL-4 (ng/L)|Pre|24.6|4.34|23.4|3.65|1.267|0.258
5|IL-4 (ng/L)|Post|20.8|5.56|22.8|5.06|1.673|0.018
5|TNF-α (μg/L)|Pre|1.27|0.32|1.28|0.63|1.879|0.784
5|TNF-α (μg/L)|Post|0.43|0.25|0.89|0.48|2.693|0.014
6|CD3+ (%)|Pre|44.6|6.34|44.7|7.32|1.785|0.562
6|CD3+ (%)|Post|67.4|4.65|58.8|5.63|2.165|0.024
6|CD4+ (%)|Pre|29.8|5.56|28.3|5.25|0.895|0.732
6|CD4+ (%)|Post|42.8|5.06|38.9|7.48|2.418|0.002
6|CD8+ (%)|Pre|33.2|5.21|32.7|6.18|0.794|0.001
6|CD8+ (%)|Post|25.6|4.89|28.5|5.12|0.947|0.003
7|IgA (g/L)|Pre|1.26|0.34|1.27|0.32|0.765|0.724
7|IgA (g/L)|Post|1.84|0.65|1.48|0.63|6.165|0.014
7|IgM (g/L)|Pre|9.08|1.56|9.03|1.25|0.655|0.751
7|IgM (g/L)|Post|11.8|1.06|10.9|1.48|2.418|0.012
8|Airway wall thickness(mm2)|Pre|2.16|0.46|2.27|0.22|1.762|0.425
8|Airway wall thickness(mm2)|Post|0.84|0.65|1.98|0.43|8.135|0.016
8|Total airway wall area(mm2)|Pre|7.08|0.56|7.03|0.25|0.398|0.216
8|Total airway wall area(mm2)|Post|3.28|1.26|4.39|1.68|4.468|0.016
"""
outside = []
with open("child-asthma-check.csv", "w", encoding="utf-8-sig", newline="") as f:
    out = csv.writer(f)
    out.writerow("Table,Measure,Time,Combination mean,Combination SD,Control mean,Control SD,Reported t,Reported p,Recalculated absolute t,Recalculated p,Minimum t,Maximum t,Minimum p,Maximum p,p from reported t,t outside rounding range".split(","))
    for line in data.splitlines():
        fields = line.split('|')
        m, s, k, z, reported = map(float, fields[3:8])
        dm, ds, dk, dz, dr = map(halfunit, fields[3:8])
        # Allow independent half-unit rounding in the last displayed place.
        t = abs(m-k) / math.sqrt((s*s + z*z)/n)
        lo = max(0, abs(m-k)-dm-dk) / math.sqrt(((s+ds)**2 + (z+dz)**2)/n)
        hi = (abs(m-k)+dm+dk) / math.sqrt(((s-ds)**2 + (z-dz)**2)/n)
        flag = reported+dr < lo or reported-dr > hi
        if flag:
            outside.append(fields[2])
        out.writerow(fields + [format(v, ".10g") for v in
                       (t, pvalue(t), lo, hi, pvalue(hi), pvalue(lo), pvalue(reported))] + [flag])
print("Reported t outside rounding bounds", len(outside), "of 32, including", outside.count('Post'), "of 16 after treatment")
