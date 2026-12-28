"""Arithmetic checks of published aggregates in Tables 1–5, PMID 35923761."""
from math import sqrt
from statistics import mean
from distributions import tail


def weighted(means, sizes):
  assert len(means) == len(sizes)
  return sum(a*b for a,b in zip(means, sizes))/sum(sizes)


def equal_groups(means, sds, n):
  k = len(means)
  within = (n-1)*sum(s*s for s in sds)
  between = n*sum((x-mean(means))**2 for x in means)
  pooled = sqrt((within + between)/(n*k - 1))
  f = (between/(k-1))/(within/(k*(n-1)))
  return pooled, f, tail('F', f, k-1, k*(n-1))


def dominant_chi2(gg):
  rows = (gg, [27-x for x in gg])
  return sum((x-mean(row))**2/mean(row) for row in rows for x in row)


def main():
  age = [26.02,39.30,34.26]
  sd = [11.89,15.06,12.43]
  print('Table 2 cases age, mean and pooled sample SD',mean(age),equal_groups(age,sd,27)[0])
  print('SD lower bound, excluding between-group variability',sqrt(26*sum((s-.005)**2 for s in sd)/80))
  print('Table 2 age, all four groups, SD/F/P',equal_groups(age+[31.33],sd+[8.50],27))
  for gg in [[19,11,19,15],[19,14,19,15]]:
    print('Table 3 GG counts, dominant Pearson statistic',gg,dominant_chi2(gg))
  peri = [22.88,26.05,22.23,17.51]
  il = [19.56,16.04,22.79,8.83]
  for name,means,sds in [('periostin',peri,[10.01,10.71,10.82,3.17]),('IL13',il,[13.65,9.91,13.49,1.84])]:
    print('Table 4',name,'case mean, overall mean, overall SD/F/P',mean(means[:3]),mean(means),equal_groups(means,sds,27))
  genotype = [16.56,16.19,22.19]
  print('Table 5 IL13, cases by genotype',weighted(genotype,[52,23,6]))
  print('Table 5 IL13, sensitivity with controls and control AG=11',weighted(genotype,[67,34,7]))
  print('Table 5 IL13, sensitivity with controls by dominant groups',weighted([16.83,16.78],[64,44]))
  print('Table 5 periostin, AA+AG among cases',weighted([20.79,24.41],[6,23]))


if __name__ == '__main__':
  main()
