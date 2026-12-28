"""Two-sided conditional p-values for the Bio/BT subgroup comparisons."""
from math import comb
from fractions import Fraction
from itertools import combinations


def exact(a,n,b,m):
    k=a+b
    weights={x:comb(n,x)*comb(m,k-x) for x in range(max(0,k-m),min(n,k)+1)}
    return Fraction(sum(w for w in weights.values() if w<=weights[a]),sum(weights.values()))


def contrasts(counts):
    return [float(exact(*a,*b)) for a,b in combinations(zip(counts,[92,9,6]),2)]
