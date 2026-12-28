"""Aggregate table checks. No participant-level data are used."""
from math import comb, erfc, exp, log, sqrt

def two_sided(z):
    return erfc(abs(z)/sqrt(2))

def four_cells(a,b,c,d):
    # Cases with/without exposure, then controls with/without exposure.
    odds = a*d/(b*c)
    se = sqrt(1/a+1/b+1/c+1/d)
    n = a+b+c+d
    scale = sqrt(n/((a+b)*(c+d)*(a+c)*(b+d)))
    cross = abs(a*d-b*c)
    # Fisher's two-sided probability ordering, conditional on the margins.
    numerators = {k:comb(a+c,k)*comb(b+d,a+b-k)
                  for k in range(max(0,a-d), min(a+b,a+c)+1)}
    exact = sum(m for m in numerators.values() if m <= numerators[a])/sum(numerators.values())
    return (odds, odds*exp(-1.96*se), odds*exp(1.96*se),
            two_sided(log(odds)/se), two_sided(cross*scale),
            two_sided(max(0,cross-n/2)*scale), exact)

def checks():
    for label, exposed, comparison in [
        ('20153575 AR',11+29,45+195), ('20153575 P',3+18,22+88),
        ('20153575 DA',3+13,19+76), ('20153575 AD',9+21,46+140),
        ('20153575 FHA',9+25,53+183),
        ('20153575 FHA by severity',34,20+136+17+27+16+50),
        ('20153575 CU',11+19,43+174), ('20153575 FA/I',8+18,34+127),
        ('20153575 severe',28,84)]:
        yield label, four_cells(exposed,46-exposed,comparison,319-comparison)
    yield '23101184 CC', four_cells(7,12,9+4,47+27)
    yield '16141015 hypothetical', four_cells(21,19,12,28)
    yield '30615668', four_cells(14,376-14,963-14,15699-376-963+14)
    yield '40877155', four_cells(15,71,17,174)

if __name__ == '__main__':
    print('Identifier,OR,lower,upper,Wald,Pearson,Yates,Fisher')
    for label, values in checks():
        print(label, *(round(v,6) for v in values),sep=',')
    rr = (28/46)/(84/319)
    margin = 1.96*sqrt(1/28-1/46+1/84-1/319)
    print('25855099 Sabry RR',rr,rr*exp(-margin),rr*exp(margin))
    print('16136455 hypothetical McNemar', two_sided((7-1)/sqrt(8)), 2*(1+8)/2**8)
    print('24600208 Wald', two_sided(.968/1.520))
