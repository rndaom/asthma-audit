"""Reconstruct Figure 4 of PMC7662709 from plotted aggregate events and totals."""
from subgroups import pool
from math import erfc, log, sqrt

# Citation, caesarean events and denominator, vaginal events and denominator.
ROWS = [
    (67,290,11746,2740,120308),
    (74,2425,68370,8624,252917),
    (73,251,5962,177,6677),
    (20,7807,124130,37630,666439),
    (89,23,178,132,1760),
    (89,12,289,28,1717),
    (68,380,4564,1918,31804),
    (81,3556,107560,5738,185883),
    (85,12,102,35,330),
    (88,75,551,252,2630),
    (86,50,247,312,2670),
    (70,45,795,216,4465),
]

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    totals = [sum(v) for v in list(zip(*ROWS))[1:]]
    print(totals)
    assert totals == [14926,324494,57802,1277600]
    assert ROWS[1][1:] == (461+1964, 12355+56015, 8624, 252917)
    assert ROWS[2][1:] == (111+92+14+34, 2369+2424+267+902, 177, 6677)
    assert ROWS[7][1:] == (1868+604+1084, 55499+17216+34845, 5738, 185883)
    # Table 2 in its own row order.
    sizes = [790569,132054,37171,6128,1385,321287,491590,498,2917,4779,2000,2026]
    assert sum(sizes) == 1792404
    cells = [(a,n-a,b,m-b) for _,a,n,b,m in ROWS]
    mid, lo, hi, q, i2, het = pool(cells, True)
    z = log(mid)*3.919928/log(hi/lo)
    print('OR, limits, Q, I², Z, P', mid, lo, hi, q, i2, z, erfc(abs(z)/sqrt(2)))
    assert [round(x,2) for x in (mid,lo,hi,q,z)] == [1.23,1.14,1.33,66.86,5.42]
    assert round(i2) == 84
