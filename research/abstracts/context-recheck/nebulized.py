"""Replay Figures 3–6 of PMID 38561891 using plotted summary data."""
from math import erfc, exp, log, sqrt


def show(center, se, weights, ratio=False):
    z = abs(center)/se
    transform = exp if ratio else float
    result = tuple(round(transform(center+t*se), 2) for t in (0, -1.96, 1.96))
    shares = [round(100*w/sum(weights), 1) for w in weights]
    print(result, shares, 'Z', round(z, 2), 'P', round(erfc(z/sqrt(2)), 7))
    return result, shares, round(z, 2)


def difference(rows, random):
    # Group mean, SD and total on each side.
    effects = [x-y for x,s,n,y,t,m in rows]
    v = [s*s/n+t*t/m for x,s,n,y,t,m in rows]
    w = [1/a for a in v]
    mean = sum(a*b for a,b in zip(effects,w))/sum(w)
    q = sum(b*(a-mean)**2 for a,b in zip(effects,w))
    if random:
        tau2 = max(0, (q-len(rows)+1)/(sum(w)-sum(b*b for b in w)/sum(w)))
        w = [1/(a+tau2) for a in v]
        mean = sum(a*b for a,b in zip(effects,w))/sum(w)
    return show(mean, 1/sqrt(sum(w)), w)


def risk(rows):
    # Fixed Mantel-Haenszel RR, events and total on each side.
    left = right = variance = 0
    weights = []
    for a,n,b,m in rows:
        total = n+m
        left += a*m/total
        right += b*n/total
        variance += ((a+b)*n*m-a*b*total)/total**2
        weights.append(b*n/total)
    return show(log(left/right), sqrt(variance/(left*right)), weights, True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    oxygen = [(90.48,7.5,60,91.36,1.44,55), (92.45,4.2,30,88.9,5.3,30),
              (97.2,2.9,25,94.3,3.3,25)]
    breathing = [(30.3,4,60,32.5,5.3,55), (20.5,4.1,25,21.4,4.1,25)]
    severity = [(11,60,36,55), (4,30,13,30)]
    readmission = [(2,30,3,30), (261,332,281,358)]
    print('Oxygen saturation')
    o = difference(oxygen, True)
    print('Respiratory rate')
    r = difference(breathing, False)
    print('Clinical severity')
    s = risk(severity)
    print('Readmission')
    a = risk(readmission)
    assert o == ((1.82,-.89,4.53), [33.9,30.9,35.2], 1.32)
    assert r == ((-1.72,-3.10,-.35), [63.4,36.6], 2.46)
    assert s == ((.29,.18,.47), [74.3,25.7], 4.95)
    assert a == ((1,.92,1.08), [1.1,98.9], .05)
    assert [(n-x,m-y) for x,n,y,m in severity] == [(49,19), (26,17)]
    print('Side effects, crude RR')
    assert risk([(52,332,36,358)])[0] == (1.56,1.05,2.32)
    print('ED admissions, crude RR and OR')
    assert risk([(5,30,13,30)])[0] == (.38,.16,.94)
    odds = (5/25)/(13/17)
    se = sqrt(1/5+1/25+1/13+1/17)
    limits = tuple(round(odds*exp(z*se), 3) for z in (-1.96,1.96))
    assert round(odds,2) == .26 and limits == (.079,.870)
    print(round(odds, 2), limits)
    print('Seven-day admission totals and subsequent admissions')
    assert (254+6+1, 278+3+0) == (261,281)
    subsequent = [readmission[0], (15,332,7,358)]
    assert risk(subsequent) == ((1.80,.84,3.87), [30.8,69.2], 1.51)
