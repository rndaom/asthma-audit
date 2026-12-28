#!/usr/bin/env python3
"""Self-contained Python 3 stdlib meta-analysis engine for clinical audit recalculations.

Implements:
- Inverse-variance fixed-effect (FE-IV)
- Mantel-Haenszel fixed-effect RR and OR (FE-MH)
- DerSimonian-Laird random-effects (RE-DL)
- Restricted maximum likelihood random-effects (RE-REML)
- Paule-Mandel random-effects (RE-PM)
- Hartung-Knapp-Sidik-Jonkman (HKSJ) CI adjustment
- Cochran Q, I^2, tau^2, two-sided p-value (normal & Student-t approximations)
- Binary effects: log Risk Ratio (RR), log Odds Ratio (OR), continuity correction 0.5
- Generic inverse-variance effects (e.g., log Rate Ratio, MD, SMD/Hedges' g)
- Proportions: raw proportion & logit-transformed proportion
"""
import math


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def norm_p_two_sided(z):
    return 2.0 * (1.0 - norm_cdf(abs(z)))


def _beta_inc_cf(a, b, x):
    max_iter = 200
    eps = 1e-12
    fpmin = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _beta_inc_cf(a, b, x) / a
    return 1.0 - bt * _beta_inc_cf(b, a, 1.0 - x) / b


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * betainc(df / 2.0, 0.5, x)
    return 1.0 - p if t >= 0 else p


def t_crit_975(df):
    lo, hi = 1.9, 13.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < 0.975:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def chi2_p_upper(q, df):
    if df <= 0 or q <= 0:
        return 1.0
    # Regularized upper incomplete gamma via series/continued fraction
    a = df / 2.0
    x = q / 2.0
    if x < a + 1.0:
        ap = a
        s = 1.0 / a
        delta = s
        for _ in range(200):
            ap += 1.0
            delta *= x / ap
            s += delta
            if abs(delta) < abs(s) * 1e-12:
                break
        p_low = s * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return max(0.0, min(1.0, 1.0 - p_low))
    # Lentz CF for Q(a,x)
    fpmin = 1e-300
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / (b if abs(b) > fpmin else fpmin)
    h = d
    for i in range(1, 200):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < fpmin:
            d = fpmin
        c = b + an / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return max(0.0, min(1.0, math.exp(-x + a * math.log(x) - math.lgamma(a)) * h))


def pool_iv(yi, vi, method="REML", hksj=False):
    """Pool generic effect sizes yi with sampling variances vi.

    method: 'FE', 'DL', 'REML', 'PM'
    Returns dict with est, se, ci_lo, ci_hi, z_or_t, p, tau2, q, df, q_p, i2, weights_pct.
    """
    k = len(yi)
    if k == 0:
        raise ValueError("Empty study list")
    wi_fe = [1.0 / v for v in vi]
    sw_fe = sum(wi_fe)
    mu_fe = sum(w * y for w, y in zip(wi_fe, yi)) / sw_fe
    q = sum(w * (y - mu_fe) ** 2 for w, y in zip(wi_fe, yi))
    df = k - 1
    q_p = chi2_p_upper(q, df) if df > 0 else 1.0
    i2 = max(0.0, (q - df) / q * 100.0) if (df > 0 and q > 0) else 0.0

    if k == 1 or method == "FE":
        tau2 = 0.0
    elif method == "DL":
        c = sw_fe - sum(w * w for w in wi_fe) / sw_fe
        tau2 = max(0.0, (q - df) / c) if c > 0 else 0.0
    elif method == "PM":
        def f_pm(t2):
            ws = [1.0 / (v + t2) for v in vi]
            sw = sum(ws)
            mu = sum(w * y for w, y in zip(ws, yi)) / sw
            return sum(w * (y - mu) ** 2 for w, y in zip(ws, yi)) - df
        if f_pm(0.0) <= 0.0:
            tau2 = 0.0
        else:
            lo, hi = 0.0, max(1.0, sum((y - mu_fe) ** 2 for y in yi))
            while f_pm(hi) > 0.0 and hi < 1e6:
                hi *= 2.0
            for _ in range(100):
                mid = 0.5 * (lo + hi)
                if f_pm(mid) > 0.0:
                    lo = mid
                else:
                    hi = mid
            tau2 = 0.5 * (lo + hi)
    elif method == "REML":
        def neg2_reml(t2):
            ws = [1.0 / (v + t2) for v in vi]
            sw = sum(ws)
            mu = sum(w * y for w, y in zip(ws, yi)) / sw
            return (
                sum(math.log(v + t2) for v in vi)
                + math.log(sw)
                + sum(w * (y - mu) ** 2 for w, y in zip(ws, yi))
            )
        # Golden section search over [0, upper] plus check t2=0
        upper = max(10.0, 4.0 * (sum((y - mu_fe) ** 2 for y in yi) / max(1, df) + max(vi)))
        best_t2 = 0.0
        best_val = neg2_reml(0.0)
        # Coarse grid to catch interior minimum
        n_grid = 200
        for g in range(1, n_grid + 1):
            t2 = upper * (g / n_grid) ** 2
            val = neg2_reml(t2)
            if val < best_val:
                best_val = val
                best_t2 = t2
        lo = max(0.0, best_t2 - upper * 0.05)
        hi = min(upper, best_t2 + upper * 0.05)
        phi = (math.sqrt(5.0) - 1.0) / 2.0
        for _ in range(90):
            x1 = hi - phi * (hi - lo)
            x2 = lo + phi * (hi - lo)
            if neg2_reml(x1) < neg2_reml(x2):
                hi = x2
            else:
                lo = x1
        tau2 = 0.5 * (lo + hi)
        if neg2_reml(0.0) <= neg2_reml(tau2):
            tau2 = 0.0
        # Refine with Fisher scoring checks near optimum
        for _ in range(25):
            ws = [1.0 / (v + tau2) for v in vi]
            sw = sum(ws)
            sw2 = sum(w * w for w in ws)
            mu = sum(w * y for w, y in zip(ws, yi)) / sw
            grad = 0.5 * (sw - sw2 / sw - sum((w * (y - mu)) ** 2 for w, y in zip(ws, yi)))
            info = 0.5 * (sw2 - 2.0 * sum(w ** 3 for w in ws) / sw + (sw2 / sw) ** 2)
            if info <= 0:
                break
            step = grad / info
            nt2 = max(0.0, tau2 - step)
            if abs(nt2 - tau2) < 1e-12:
                tau2 = nt2
                break
            if neg2_reml(nt2) < neg2_reml(tau2):
                tau2 = nt2
            else:
                break
    else:
        raise ValueError(f"Unknown method: {method}")

    ws = [1.0 / (v + tau2) for v in vi]
    sw = sum(ws)
    est = sum(w * y for w, y in zip(ws, yi)) / sw
    se = math.sqrt(1.0 / sw)
    weights_pct = [100.0 * w / sw for w in ws]

    if hksj and k > 1:
        qh = sum(w * (y - est) ** 2 for w, y in zip(ws, yi))
        scale = max(1.0, qh / df)
        se_adj = se * math.sqrt(scale)
        tc = t_crit_975(df)
        ci_lo = est - tc * se_adj
        ci_hi = est + tc * se_adj
        stat = est / se_adj if se_adj > 0 else 0.0
        p = 2.0 * (1.0 - t_cdf(abs(stat), df))
        se_out = se_adj
    else:
        ci_lo = est - 1.959963984540054 * se
        ci_hi = est + 1.959963984540054 * se
        stat = est / se if se > 0 else 0.0
        p = norm_p_two_sided(stat)
        se_out = se

    return {
        "k": k, "method": method + ("-HKSJ" if (hksj and k > 1) else ""),
        "est": est, "se": se_out, "ci_lo": ci_lo, "ci_hi": ci_hi,
        "stat": stat, "p": p, "tau2": tau2, "q": q, "df": df,
        "q_p": q_p, "i2": i2, "weights_pct": weights_pct,
    }


def binary_rr_inputs(studies):
    """studies: list of (e1, n1, e2, n2). Returns (yi, vi) for log(RR) with 0.5 cc on zero cells."""
    yi, vi = [], []
    for e1, n1, e2, n2 in studies:
        a, b = e1, n1 - e1
        c, d = e2, n2 - e2
        if a == 0 or c == 0 or b == 0 or d == 0:
            a += 0.5; b += 0.5; c += 0.5; d += 0.5
        t1, t2 = a + b, c + d
        yi.append(math.log((a / t1) / (c / t2)))
        vi.append(1.0 / a - 1.0 / t1 + 1.0 / c - 1.0 / t2)
    return yi, vi


def binary_or_inputs(studies):
    """studies: list of (e1, n1, e2, n2). Returns (yi, vi) for log(OR) with 0.5 cc on zero cells."""
    yi, vi = [], []
    for e1, n1, e2, n2 in studies:
        a, b = e1, n1 - e1
        c, d = e2, n2 - e2
        if a == 0 or b == 0 or c == 0 or d == 0:
            a += 0.5; b += 0.5; c += 0.5; d += 0.5
        yi.append(math.log((a * d) / (b * c)))
        vi.append(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
    return yi, vi


def mh_rr(studies):
    """Mantel-Haenszel fixed-effect Risk Ratio (Greenland-Robins variance)."""
    num = sum(e1 * n2 / (n1 + n2) for e1, n1, e2, n2 in studies)
    den = sum(e2 * n1 / (n1 + n2) for e1, n1, e2, n2 in studies)
    rr = num / den
    var_num = sum(
        ((n1 * n2 * (e1 + e2) - e1 * e2 * (n1 + n2)) / ((n1 + n2) ** 2))
        for e1, n1, e2, n2 in studies
    )
    se_ln = math.sqrt(var_num / (num * den))
    ln_rr = math.log(rr)
    z = ln_rr / se_ln
    return {
        "method": "FE-MH-RR", "est": rr,
        "ci_lo": math.exp(ln_rr - 1.959963984540054 * se_ln),
        "ci_hi": math.exp(ln_rr + 1.959963984540054 * se_ln),
        "z": z, "p": norm_p_two_sided(z), "k": len(studies),
    }


def mh_or(studies):
    """Mantel-Haenszel fixed-effect Odds Ratio (Robins-Breslow-Greenland variance)."""
    num = sum(e1 * (n2 - e2) / (n1 + n2) for e1, n1, e2, n2 in studies)
    den = sum(e2 * (n1 - e1) / (n1 + n2) for e1, n1, e2, n2 in studies)
    or_val = num / den
    s1 = s2 = s3 = 0.0
    for e1, n1, e2, n2 in studies:
        n = n1 + n2
        p = (e1 + (n2 - e2)) / n
        q = (e2 + (n1 - e1)) / n
        r = e1 * (n2 - e2) / n
        s = e2 * (n1 - e1) / n
        s1 += p * r
        s2 += p * s + q * r
        s3 += q * s
    var_ln = s1 / (2 * num * num) + s2 / (2 * num * den) + s3 / (2 * den * den)
    se_ln = math.sqrt(var_ln)
    ln_or = math.log(or_val)
    z = ln_or / se_ln
    return {
        "method": "FE-MH-OR", "est": or_val,
        "ci_lo": math.exp(ln_or - 1.959963984540054 * se_ln),
        "ci_hi": math.exp(ln_or + 1.959963984540054 * se_ln),
        "z": z, "p": norm_p_two_sided(z), "k": len(studies),
    }


def md_inputs(studies):
    """studies: list of (m1, sd1, n1, m2, sd2, n2). Mean difference (grp1 - grp2)."""
    yi, vi = [], []
    for m1, sd1, n1, m2, sd2, n2 in studies:
        yi.append(m1 - m2)
        vi.append((sd1 ** 2) / n1 + (sd2 ** 2) / n2)
    return yi, vi


def smd_hedges_inputs(studies):
    """studies: list of (m1, sd1, n1, m2, sd2, n2). Hedges' g (grp1 - grp2)."""
    yi, vi = [], []
    for m1, sd1, n1, m2, sd2, n2 in studies:
        df = n1 + n2 - 2
        sp = math.sqrt(((n1 - 1) * sd1 ** 2 + (n2 - 1) * sd2 ** 2) / df)
        d = (m1 - m2) / sp
        j = 1.0 - 3.0 / (4.0 * df - 1.0)
        g = j * d
        vd = (n1 + n2) / (n1 * n2) + (d ** 2) / (2.0 * (n1 + n2))
        vg = (j ** 2) * vd
        yi.append(g)
        vi.append(vg)
    return yi, vi


def prop_raw_inputs(studies):
    """studies: list of (events, n). Raw proportion and binomial variance (0.5 cc on 0/n)."""
    yi, vi = [], []
    for e, n in studies:
        if e == 0 or e == n:
            p = (e + 0.5) / (n + 1.0)
            vi.append(p * (1.0 - p) / (n + 1.0))
        else:
            p = e / n
            vi.append(p * (1.0 - p) / n)
        yi.append(p)
    return yi, vi


def prop_logit_inputs(studies):
    """studies: list of (events, n). Logit-transformed proportion."""
    yi, vi = [], []
    for e, n in studies:
        if e == 0 or e == n:
            e += 0.5
            n += 1.0
        yi.append(math.log(e / (n - e)))
        vi.append(1.0 / e + 1.0 / (n - e))
    return yi, vi


def exp_res(res):
    out = dict(res)
    for k in ("est", "ci_lo", "ci_hi"):
        out[k] = math.exp(res[k])
    return out


def inv_logit_res(res):
    il = lambda x: 1.0 / (1.0 + math.exp(-x))
    out = dict(res)
    for k in ("est", "ci_lo", "ci_hi"):
        out[k] = il(res[k])
    return out


if __name__ == "__main__":
    # Sanity self-test on textbook binary RR dataset
    sample = [(10, 100, 20, 100), (15, 120, 25, 120), (8, 80, 18, 80)]
    yi, vi = binary_rr_inputs(sample)
    fe = exp_res(pool_iv(yi, vi, "FE"))
    dl = exp_res(pool_iv(yi, vi, "DL"))
    reml = exp_res(pool_iv(yi, vi, "REML"))
    mh = mh_rr(sample)
    print(f"FE-IV RR={fe['est']:.4f} [{fe['ci_lo']:.4f}, {fe['ci_hi']:.4f}] I2={fe['i2']:.1f}%")
    print(f"FE-MH RR={mh['est']:.4f} [{mh['ci_lo']:.4f}, {mh['ci_hi']:.4f}]")
    print(f"DL    RR={dl['est']:.4f} [{dl['ci_lo']:.4f}, {dl['ci_hi']:.4f}] tau2={dl['tau2']:.5f}")
    print(f"REML  RR={reml['est']:.4f} [{reml['ci_lo']:.4f}, {reml['ci_hi']:.4f}] tau2={reml['tau2']:.5f}")
