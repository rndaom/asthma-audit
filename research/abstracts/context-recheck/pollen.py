"""Check Figures 2–6 of PMC12229992 from rounded forest plot inputs."""
from math import erfc, sqrt, log, exp, pi
# Estimate, limits and percent weight in plot order.

PLOTS = {
    '2': [(3.36,1.71,6.60,.17),(1.69,1.08,2.64,1.57),(1.34,1.19,1.51,14.98),
          (1.07,1.02,1.12,22.66),(1.23,1.21,1.25,23.77),(2,1.10,3.64,.62),
          (1.76,1.02,3.04,.96),(1.08,1.06,1.10,23.77),(1.50,1.30,1.73,11.50)],
    '3': [(2.28,1.23,4.23,9.75),(1.96,1.73,2.22,29.39),(1,1,1.01,31.10),
          (1.50,1.30,1.73,29.76)],
    '4': [(1.69,1.08,2.64,.52),(1.10,1,1.21,17.24),(1.02,1.01,1.03,42.35),
          (1.76,1.02,3.04,.31),(1.08,1.05,1.10,39.58)],
    '5A': [(1.34,1.19,1.51,29.11),(1.69,1.08,2.64,3.42),(1.23,1.21,1.25,43.11),
           (2,1.10,3.64,1.36),(1.50,1.30,1.73,23.00)],
    '5B': [(3.36,1.71,6.60,.01),(1.07,1.02,1.12,13.79),(1.76,1.02,3.04,.03),
           (1.08,1.06,1.10,86.17)],
    '6A': [(2,1.10,3.64,25.20),(1.08,1.06,1.10,74.80)],
    '6B': [(3.36,1.71,6.60,.73),(1.76,1.02,3.04,4.30),(1.50,1.30,1.73,94.96)]
}
CRITICAL = {1:12.706205,2:4.302653,3:3.182446,4:2.776445,8:2.306004}

def upper(q, df):
    x=q/2
    if df % 2:
        p = erfc(sqrt(x))
        term = 2*sqrt(x/pi)*exp(-x)
        for i in range(1, df, 2):
            p += term
            term *= 2*x/(i+2)
        return p
    p = term = exp(-x)
    for i in range(2, df, 2):
        term *= 2*x/i
        p += term
    return p


def fit(panel, logs, dl=None):
    axis=log if logs else float
    inv=exp if logs else float
    y=[axis(m) for m,l,h,w in panel]
    v=[((axis(h)-axis(l))/3.92)**2 for m,l,h,w in panel]
    df=len(y)-1
    def combine(tau):
        w=[1/(a+tau) for a in v]
        m=sum(i*j for i,j in zip(w,y))/sum(w)
        q=sum(i*(j-m)**2 for i,j in zip(w,y))
        return m,w,q
    m,w,q=combine(0)
    i2=max(0,1-df/q)*100
    p=upper(q,df)
    if dl is None:
        dl=i2>50 and p<.1
    if dl:
        tau=(q-df)/(sum(w)-sum(i*i for i in w)/sum(w))
        m,w,resid=combine(max(0,tau))
    else:
        resid=q
    se=1/sqrt(sum(w))
    # Modified Knapp–Hartung interval, using the same fitted weights.
    half=CRITICAL[df]*se*sqrt(max(1,resid/df))
    wt=max(abs(100*i/sum(w)-r[3]) for i,r in zip(w,panel))
    return (inv(m),inv(m-1.96*se),inv(m+1.96*se),i2,p,wt,inv(m-half),inv(m+half))


def main():
    published = {
        '2': (1.23, 1.13, 1.33, 94.4), '3': (1.56, .99, 2.12, 96.4),
        '4': (1.06, 1.01, 1.12, 84.4), '5A': (1.35, 1.20, 1.50, 61.6),
        '5B': (1.08, 1.06, 1.10, 42.6), '6A': (1.31, .53, 2.09, 50.4),
        '6B': (1.52, 1.32, 1.73, 17.5),
    }
    print('Panel, scale, estimate, normal limits, I², Q probability, max weight difference, modified KH limits')
    for f, data in PLOTS.items():
        random = f not in ('5B', '6B')
        raw = fit(data, False, random)
        target = published[f]
        assert raw[5] < .005 and abs(raw[3]-target[3]) < .05
        assert all(abs(x-y) < .005 for x, y in zip(raw[:3], target[:3]))
        for scale, result in [('as plotted', raw), ('log with selection rule', fit(data, True))]:
            print(f, scale, *(f'{v:.5g}' for v in result))
        if f in ('5B', '6B'):
            print(f, 'log fixed', *(f'{v:.5g}' for v in fit(data, True, False)))
        if f == '6A':
            print(f, 'original scale with selection rule', *(f'{v:.5g}' for v in fit(data, False)))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    main()
