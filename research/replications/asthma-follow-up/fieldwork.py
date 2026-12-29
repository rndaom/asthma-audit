"""Unweighted asthma comparisons and weighted rounding bounds from Table 5."""
from math import exp, sqrt
if not __debug__:
    raise SystemExit("Enable assertions")

# Cases and group sizes, first and second trial arms, in deprivation column order.
parts = [(5, 64, 5, 65), (10, 87, 8, 79), (7, 42, 7, 55)]
total = tuple(map(sum, zip(*parts)))
assert total == (22, 193, 20, 199)
for a, n, b, m in [total, *parts]:
    odds = a * (m-b) / (b * (n-a))
    width = 1.96 * sqrt(1/a + 1/(n-a) + 1/b + 1/(m-b))
    print(a, n, b, m, 'OR and limits', *(round(odds*exp(x), 4) for x in (0, -width, width)))
    if n == 87:
        assert round(odds, 2) == 1.15 and round(odds*exp(-width), 2) == .43
        assert round(odds*exp(width), 2) == 3.08
a, n, b, m = total
p, q = a/n, b/m
width = 1.96 * sqrt(p*(1-p)/n + q*(1-q)/m)
print('Difference and limits (points)', *(round(100*(p-q+x), 4) for x in (0, -width, width)))
assert (n-a, m-b) == (171, 179)
assert round(100*(p-q), 2) == 1.35

# Sensitivity using the number without a diagnosis in the second arm.
q = b/(m-b)
width = 1.96 * sqrt(p*(1-p)/n + q*(1-q)/(m-b))
alternative = tuple(round(100*(p-q+x), 1) for x in (0, -width, width))
assert alternative == (0.2, -6.2, 6.7)
print('Sensitivity only, 22/193 vs 20/179', alternative)

# Allow all four rounded weighted counts to vary independently by half a unit.
low = 100 * (23.5/189.5 - 21.5/199.5)
high = 100 * (24.5/188.5 - 20.5/200.5)
assert 1.15 < low < high and (round(low, 2), round(high, 2)) == (1.62, 2.77)
print('Weighted difference and rounding bounds', 100*(24/189-21/200), low, high)
