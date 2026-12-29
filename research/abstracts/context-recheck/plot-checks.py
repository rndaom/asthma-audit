"""Check selected aggregate results in seven published forest plots."""
from math import exp, log, sqrt, erfc
from pollen import upper


def pool(values, variances, tau2=None, ratio=True, null=0):
    """Inverse variance pooling with DL unless a variance is specified."""
    def fit(t):
        w = [1/(v+t) for v in variances]
        m = sum(a*b for a, b in zip(values, w, strict=True))/sum(w)
        q = sum(b*(a-m)**2 for a, b in zip(values, w))
        return w, m, q
    w, m, q = fit(0)
    df = len(values)-1
    if tau2 is None:
        tau2 = max(0, (q-df)/(sum(w)-sum(b*b for b in w)/sum(w)))
    w, m, resid = fit(tau2)
    se = 1/sqrt(sum(w))
    z = abs(m-null)/se
    inv = exp if ratio else float
    triple = (inv(m), inv(m-1.96*se), inv(m+1.96*se))
    print('Estimate and interval', *(round(a, 5) for a in triple),
          'Z', round(z, 5), 'P', round(erfc(z/sqrt(2)), 6),
          'I²', round(100*max(0, 1-df/q), 3), 'Q probability', round(upper(q, df), 6))
    return triple, [100*b/sum(w) for b in w], se*sqrt(max(1, resid/df))


def check(result, target, weights=None, tolerance=.005):
    triple, actual, _ = result
    assert all(abs(a-b) < .005 for a, b in zip(triple, target, strict=True))
    if weights is not None:
        assert all(abs(a-b) < tolerance for a, b in zip(actual, weights, strict=True))


def counts(rows, odds=False, tau2=None):
    # First group events and total, then second group events and total.
    estimates, variances = [], []
    for a, n, b, k in rows:
        if a == b == 0:
            continue
        if min(a,b) == 0:
            a, n, b, k = a+.5, n+1, b+.5, k+1
        if odds:
            estimates.append(log(a*(k-b)/(b*(n-a))))
            variances.append(1/a+1/b+1/(n-a)+1/(k-b))
        else:
            estimates.append(log(a*k/(n*b)))
            variances.append(1/a+1/b-1/n-1/k)
    return pool(estimates, variances, tau2)


def widths(rows, logs=True):
    f = log if logs else float
    return pool([f(x) for x,l,h in rows],
                [((f(h)-f(l))/3.92)**2 for x,l,h in rows], ratio=logs, null=0 if logs else 1)


def main():
    print('PMC11575415 Figure 2')
    act = [(19.5,.6,4,17,1.7,4), (23.13,1.86,29,20.81,4.09,26)]
    means = pool([a-b for a,s,n,b,t,k in act], [s*s/n+t*t/k for a,s,n,b,t,k in act],
                 tau2=0, ratio=False)
    check(means, (2.41,1.18,3.64), [48.4,51.6], .05)

    print('PMC13110661 Figure 4B(i)')
    control = [(68,101,37,105),(39,102,10,98),(195,400,163,416),(54,80,42,70),(28,42,17,42)]
    assert list(map(sum, zip(*control))) == [384,725,269,731]
    check(counts(control, odds=True), (2.51,1.45,4.35), [21.05,17.89,25.60,19.50,15.97])

    print('PMC9300755 Figure 4B')
    exacerbations = [(4,24,11,24),(28,201,45,207),(14,50,30,50),(50,108,47,114),
                     (9,40,21,40),(0,15,2,15),(4,28,7,28)]
    common = (sum(a*k/(n+k) for a,n,b,k in exacerbations) /
              sum(b*n/(n+k) for a,n,b,k in exacerbations))
    print('Common RR', common)
    assert round(common,2) == .69
    check(counts(exacerbations, tau2=.1348), (.60,.41,.88), [9.8,21,19.2,24.3,15.8,1.6,8.4], .05)

    print('PMC8213339 Figure 2, first subtotal from rounded rows')
    check(widths([(.91,.67,1.25),(.96,.79,1.17),(.44,.21,.94),(.64,.44,.95)]),
          (.80,.61,1.03))

    print('PMC12234711 Figure 3b')
    check(widths([(2.93,1.63,5.25),(1.15,.71,1.86)]), (1.81,.72,4.52), [48.36,51.64])

    print('PMC6923200 Figure 2, days 1–5 as shown, then shared control once')
    early = [(4,61,1,56),(7,29,4,23),(6,29,4,23),(0,30,0,30)]
    assert list(map(sum, zip(*early))) == [17,149,9,132]
    check(counts(early), (1.46,.69,3.07))
    check(counts([early[0],(13,58,4,23),early[-1]]), (1.56,.62,3.89))

    print('PMC9602204 Figure 2, linear then log scale')
    studies = [(.59,.20,1.79),(.85,.62,1.17),(.66,.47,.91),(.36,.08,1.67),
               (.59,.11,3.11),(1.11,.72,1.70),(.13,.03,.60)]
    check(widths(studies, False), (.62,.34,.91), [8.68,21.10,22.69,8.68,3.20,14.83,20.80])
    logfit = widths(studies)
    check(logfit, (.72,.53,1.00))
    triple, weights, se = logfit
    limits = [triple[0]*exp(sign*2.446912*se) for sign in (-1,1)]
    print('Modified KH', limits, 'last weight', weights[-1])
    assert [round(a,3) for a in limits] == [.464,1.131]


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
