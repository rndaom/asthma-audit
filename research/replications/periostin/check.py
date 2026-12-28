"""Aggregate checks for PMID 35923761. No participant records or network calls."""
from itertools import combinations, product
from math import erf, erfc, exp, lgamma, log, pi, sqrt

# AC, asthma, both, control (Table 4). Entries are means and sample SDs.
groups = [[(22.88,10.01),(26.05,10.71),(22.23,10.82),(17.51,3.17)],
          [(19.56,13.65),(16.04,9.91),(22.79,13.49),(8.83,1.84)]]
# Table 3. Each column here is a genotype.
counts = [(19,8,0),(14,9,4),(19,6,2),(15,12,1)]
dominant = [(19,8),(11,16),(19,8),(15,12)]
alleles = [(8,46),(17,37),(10,44),(13,41)]
# Table 5. Each pair of rows gives periostin then IL-13.
panels = [
    [[(21.07,9.34),(24.41,10.39),(20.79,6.93)],
     [(16.56,6.20),(16.19,10.94),(22.19,11.68)]],
    [[(20.79,8.90),(24.48,10.24)],[(16.83,12.39),(16.78,11.27)]],
    [[(22.93,9.22),(21.94,9.72)],[(15.96,10.75),(17.05,10.15)]],
]

def pool(rows, ns):
    assert len(rows)==len(ns)
    n=sum(ns)
    avg=sum(m*k for (m,s),k in zip(rows,ns))/n
    ss=sum((k-1)*s*s+k*(m-avg)**2 for (m,s),k in zip(rows,ns))
    return avg,sqrt(ss/(n-1))

def pearson(rows):
    n=sum(map(sum,rows))
    return sum((x-e)**2/e for r in rows for x,c in zip(r,zip(*rows))
               for e in [sum(r)*sum(c)/n])

def integral(f,a,b,n=240):
    # Composite Simpson rule on even grids.
    h=(b-a)/n
    return h/3*sum(f(a+i*h)*(1 if i in (0,n) else 2 if i%2==0 else 4)
                   for i in range(n+1))

def corr_p(r,n):
    density=lambda x: (1-x*x)**((n-4)/2)
    return integral(density,r,1)/integral(density,0,1)

def tukey(q,steps):
    # CDF of the range of four independent standard normals,
    # averaged over sqrt(chi-square(104)/104).
    def cdf(s):
        def density(x):
            mass=(erf((x+q*s)/sqrt(2))-erf(x/sqrt(2)))/2
            return 4*exp(-x*x/2)/sqrt(2*pi)*mass**3
        weight=exp(log(2)+52*log(52)-lgamma(52)+103*log(s)-52*s*s)
        return weight*integral(density,-10,10,steps)
    return 1-integral(cdf,.15,2,steps)

def anova(rows):
    m=sum(x for x,_ in rows)/4
    mse=sum(s*s for _,s in rows)/4
    f=9*sum((x-m)**2 for x,_ in rows)/mse
    # F(3,104) transformed to Beta(3/2,52), with x=sin(theta)^2.
    from math import atan,cos,sin
    h=lambda t: sin(t)**2*cos(t)**103
    return f,integral(h,atan(sqrt(3*f/104)),pi/2)/integral(h,0,pi/2)

def compatible(panel,n,target):
    # Every nonempty cell with a reported sample SD needs at least two observations.
    def splits():
        if len(panel[0])==2:
            yield from ((i,n-i) for i in range(2,n-1))
        else:
            yield from ((i,j,n-i-j) for i in range(2,n) for j in range(2,n-i-1))
    return [ns for ns in splits() if all(abs(pool(row,ns)[0]-m)<=.010000001
                                         for row,m in zip(panel,target))]

if __name__=="__main__":
    for k in (3,4):
        totals=[pool(row[:k],[27]*k) for row in groups]
        print("Table 4",k*27,totals)
        for i,(panel,ns) in enumerate(zip(panels,[(52,23,6),(49,32),(35,127)])):
            if k==3:
                print("Table 5, printed case counts",ns,[pool(row,ns) for row in panel])
            fits=compatible(panel,k*27*(1+(i==2)),[m for m,s in totals])
            print("Compatible counts",i,fits)
            if k==3 or i==1:
                assert not fits
            if k==4 and i==0:
                assert fits==[(65,36,7)]
                print("Implied moments",[pool(row,fits[0]) for row in panel])
    for row in groups:
        print("ANOVA",anova(row))
        endpoints=[anova([(m+x*.005,s+y*.005) for (m,s),x in zip(row,signs)])[0]
                   for signs in product((-1,1),repeat=4) for y in (-1,1)]
        print("Corner F values",min(endpoints),max(endpoints))
        for x,s in row[:3]:
            q=abs(x-row[3][0])/sqrt(sum(sd**2 for _,sd in row)/108)
            p=tukey(q,240)
            assert abs(p-tukey(q,160))<1e-8
            print("Tukey vs controls",q,p)
    for n in (81,108):
        print("Figure 2",n,[corr_p(r,n) for r in (.3515,.352,.3525)])
    assert corr_p(.3525,81)>.001>corr_p(.3515,108)
    for rows in (counts,dominant,alleles,[(a,b+c) for a,b,c in counts[:3]]+[(15,12)]):
        print("Table 3 Pearson",pearson(rows))
    print("Table 3, six df, printed chi-square",exp(-7.053/2)*(1+7.053/2+7.053**2/8))
    print("Table 5 two-df and normal tails",[exp(-h/2) for h in (3.671,1.175)],
          [erfc(z/sqrt(2)) for z in (2.398,.554,.038,1.016)])
    print("Control AG sensitivity",pearson(counts[:3]+[(15,11,1)]))
    for panel,ns in zip(panels,[(67,34,7),(64,44),(48,168)]):
        print("All participants sensitivity",ns,[pool(row,ns) for row in panel])
    print("Figure 2 threshold n",next(n for n in range(81,109) if corr_p(.352,n)<.001))
    # A generous bound on retained cases if only Table 5 loses observations.
    # Ignore the between-stratum SS and the excluded group's within-group SS.
    m,s=pool(groups[1][:3],[27]*3)
    biggest=max(pool([(x+i*.005,y+.005) for (x,y),i in zip(groups[1][:3],signs)],
                     [27]*3)[1] for signs in product((-1,1),repeat=3))
    def possible(a,b):
        k=a+b
        gap=m-.005-(a*16.835+b*16.785)/k
        within=(a-1)*12.385**2+(b-1)*11.265**2
        return within+81*k/(81-k)*gap**2 <= 80*biggest**2
    for limits in [(49,32),(52,29),(79,79)]:
        kept=max(a+b for a in range(2,limits[0]+1) for b in range(2,limits[1]+1)
                 if a+b<81 and possible(a,b))
        print("Dominant limits, minimum missing",limits,81-kept)
        assert 81-kept=={(49,32):12,(52,29):13,(79,79):11}[limits]
