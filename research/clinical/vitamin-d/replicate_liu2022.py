#!/usr/bin/env python3
"""Replicate and audit Liu et al. (2022) Frontiers in Nutrition (doi:10.3389/fnut.2022.860628).

Pure Python 3 standard library implementation of:
- Inverse-variance fixed effect (IV-FE)
- Mantel-Haenszel fixed effect risk ratio (MH-FE)
- Peto fixed-effect odds ratio (Peto OR)
- DerSimonian-Laird random effects (DL)
- Restricted maximum likelihood random effects (REML)
- Paule-Mandel random effects (PM)
- Hartung-Knapp-Sidik-Jonkman (HKSJ) CIs on top of REML (both truncated and raw q)
- Hedges' g continuous SMD pooling (DL, REML)
- Exact 2x2 checks for Musharraf (2017) Table 2 and Liu (2022) Table 3 GRADE ARD

Access date for primary inputs: 2026-12-28.
Sources:
- Liu et al. 2022 (PMID 35873428, PMC9300755, doi:10.3389/fnut.2022.860628), Figs 4A-D, 6A-B, Table 3
- Castro et al. 2014 VIDA (PMID 24838406, PMC4217655, doi:10.1001/jama.2014.5052), Table 2
- Forno et al. 2020 VDKA (PMID 32840597, PMC7448830, doi:10.1001/jama.2020.12384, NCT02687815), Abstract/Results
- Musharraf et al. 2017 (J Postgrad Med Inst 31(3):310-3; jpmi.org.pk/index.php/jpmi/article/view/2111), Table 2
- Dodamani et al. 2019 (PMID 30561849, doi:10.1111/myc.12879, NCT03133299), Abstract
- Martineau et al. 2015 ViDiAs (PMID 25724847, doi:10.1136/thoraxjnl-2014-206449, NCT00978315)
- Majak et al. 2011 (PMID 21315433, doi:10.1016/j.jaci.2010.12.016)
- Yadav & Mittal 2014 (PMID 24193954, doi:10.1007/s12098-013-1268-4)
- Thakur et al. 2021 ViDASTA (PMID 33522698, doi:10.1002/ppul.25287)
"""

import csv
import math
import os
from math import comb, erfc, exp, lgamma, log, pi, sqrt

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


# --- Special functions (Student-t CDF and quantile, chi-square upper tail) ---

def _betacf(a, b, x):
    """Continued fraction for regularized incomplete beta function."""
    maxit = 200
    eps = 3.0e-12
    fpmin = 1.0e-30
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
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
    bt = exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * log(x) + b * log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t_stat, df):
    if df <= 0:
        return float("nan")
    x = df / (df + t_stat * t_stat)
    return betainc(df / 2.0, 0.5, x)


def t_crit_95(df):
    if df <= 0:
        return float("nan")
    lo, hi = 0.0, 100.0
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if t_two_sided_p(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def gammaincc(a, x):
    """Upper regularized incomplete gamma Q(a, x)."""
    if x <= 0.0:
        return 1.0
    if x < a + 1.0:
        # Series for P(a, x)
        ap = a
        s = 1.0 / a
        delta = s
        for _ in range(300):
            ap += 1.0
            delta *= x / ap
            s += delta
            if abs(delta) < abs(s) * 1e-13:
                break
        p = s * exp(-x + a * log(x) - lgamma(a))
        return max(0.0, min(1.0, 1.0 - p))
    # Lentz continued fraction for Q(a, x)
    fpmin = 1e-30
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / b
    h = d
    for i in range(1, 300):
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
        if abs(delta - 1.0) < 1e-13:
            break
    q = exp(-x + a * log(x) - lgamma(a)) * h
    return max(0.0, min(1.0, q))


def chi2_p(stat, df):
    if stat < 0:
        return 1.0
    return gammaincc(df / 2.0, stat / 2.0)


def norm_p(z):
    return erfc(abs(z) / sqrt(2.0))


# --- Effect extraction and pooling estimators ---

def rr_log_effects(trials, cc=0.5):
    """Return list of (log_rr, var_log_rr) with continuity correction for zero cells."""
    y, v = [], []
    for a, n1, c, n2 in trials.values():
        aa, nn1, cc_e, nn2 = float(a), float(n1), float(c), float(n2)
        if aa == 0 or cc_e == 0 or aa == nn1 or cc_e == nn2:
            aa += cc
            nn1 += 2.0 * cc
            cc_e += cc
            nn2 += 2.0 * cc
        y.append(log((aa / nn1) / (cc_e / nn2)))
        v.append(1.0 / aa - 1.0 / nn1 + 1.0 / cc_e - 1.0 / nn2)
    return y, v


def pool_iv_fe(y, v):
    w = [1.0 / vi for vi in v]
    sw = sum(w)
    mu = sum(wi * yi for wi, yi in zip(w, y)) / sw
    se = sqrt(1.0 / sw)
    q = sum(wi * (yi - mu) ** 2 for wi, yi in zip(w, y))
    df = len(y) - 1
    i2 = max(0.0, (q - df) / q * 100.0) if (df > 0 and q > 0) else 0.0
    q_p = chi2_p(q, df) if df > 0 else 1.0
    return {
        "est": mu, "se": se,
        "lo": mu - 1.959963984540054 * se,
        "hi": mu + 1.959963984540054 * se,
        "p": norm_p(mu / se),
        "tau2": 0.0, "Q": q, "Q_p": q_p, "I2": i2,
    }


def pool_dl(y, v):
    k = len(y)
    if k == 1:
        return pool_iv_fe(y, v)
    fe = pool_iv_fe(y, v)
    w0 = [1.0 / vi for vi in v]
    sw0 = sum(w0)
    c = sw0 - sum(wi * wi for wi in w0) / sw0
    tau2 = max(0.0, (fe["Q"] - (k - 1)) / c)
    w = [1.0 / (vi + tau2) for vi in v]
    sw = sum(w)
    mu = sum(wi * yi for wi, yi in zip(w, y)) / sw
    se = sqrt(1.0 / sw)
    return {
        "est": mu, "se": se,
        "lo": mu - 1.959963984540054 * se,
        "hi": mu + 1.959963984540054 * se,
        "p": norm_p(mu / se),
        "tau2": tau2, "Q": fe["Q"], "Q_p": fe["Q_p"], "I2": fe["I2"],
    }


def pool_reml(y, v):
    k = len(y)
    if k == 1:
        return pool_iv_fe(y, v)
    fe = pool_iv_fe(y, v)

    def score(t2):
        w = [1.0 / (vi + t2) for vi in v]
        sw = sum(w)
        mu = sum(wi * yi for wi, yi in zip(w, y)) / sw
        return sum(wi * wi * ((yi - mu) ** 2 + 1.0 / sw) - wi for wi, yi in zip(w, y))

    if score(0.0) <= 0.0:
        tau2 = 0.0
    else:
        lo, hi = 0.0, max(10.0, max(v) * 10.0)
        while score(hi) > 0.0 and hi < 1e6:
            hi *= 2.0
        for _ in range(100):
            mid = (lo + hi) / 2.0
            if score(mid) > 0.0:
                lo = mid
            else:
                hi = mid
        tau2 = (lo + hi) / 2.0

    w = [1.0 / (vi + tau2) for vi in v]
    sw = sum(w)
    mu = sum(wi * yi for wi, yi in zip(w, y)) / sw
    se = sqrt(1.0 / sw)
    return {
        "est": mu, "se": se,
        "lo": mu - 1.959963984540054 * se,
        "hi": mu + 1.959963984540054 * se,
        "p": norm_p(mu / se),
        "tau2": tau2, "Q": fe["Q"], "Q_p": fe["Q_p"], "I2": fe["I2"],
    }


def pool_pm(y, v):
    """Paule-Mandel estimator for tau^2 (solves Q(tau^2) = k - 1)."""
    k = len(y)
    if k == 1:
        return pool_iv_fe(y, v)
    fe = pool_iv_fe(y, v)

    def q_of(t2):
        w = [1.0 / (vi + t2) for vi in v]
        sw = sum(w)
        mu = sum(wi * yi for wi, yi in zip(w, y)) / sw
        return sum(wi * (yi - mu) ** 2 for wi, yi in zip(w, y)) - (k - 1)

    if q_of(0.0) <= 0.0:
        tau2 = 0.0
    else:
        lo, hi = 0.0, max(10.0, max(v) * 10.0)
        while q_of(hi) > 0.0 and hi < 1e6:
            hi *= 2.0
        for _ in range(100):
            mid = (lo + hi) / 2.0
            if q_of(mid) > 0.0:
                lo = mid
            else:
                hi = mid
        tau2 = (lo + hi) / 2.0

    w = [1.0 / (vi + tau2) for vi in v]
    sw = sum(w)
    mu = sum(wi * yi for wi, yi in zip(w, y)) / sw
    se = sqrt(1.0 / sw)
    return {
        "est": mu, "se": se,
        "lo": mu - 1.959963984540054 * se,
        "hi": mu + 1.959963984540054 * se,
        "p": norm_p(mu / se),
        "tau2": tau2, "Q": fe["Q"], "Q_p": fe["Q_p"], "I2": fe["I2"],
    }


def pool_hksj(y, v, base="reml", truncate=True):
    """Hartung-Knapp-Sidik-Jonkman CI on top of REML or DL tau^2."""
    k = len(y)
    if k == 1:
        return pool_iv_fe(y, v)
    res = pool_reml(y, v) if base == "reml" else pool_dl(y, v)
    tau2 = res["tau2"]
    w = [1.0 / (vi + tau2) for vi in v]
    sw = sum(w)
    mu = sum(wi * yi for wi, yi in zip(w, y)) / sw
    q_hk = sum(wi * (yi - mu) ** 2 for wi, yi in zip(w, y)) / (k - 1)
    q_star = max(1.0, q_hk) if truncate else q_hk
    se_hk = sqrt(q_star / sw)
    tc = t_crit_95(k - 1)
    return {
        "est": mu, "se": se_hk,
        "lo": mu - tc * se_hk,
        "hi": mu + tc * se_hk,
        "p": t_two_sided_p(mu / se_hk, k - 1),
        "tau2": tau2, "Q": res["Q"], "Q_p": res["Q_p"], "I2": res["I2"],
        "q_hk": q_hk,
    }


def pool_mh_rr(trials):
    """Mantel-Haenszel fixed-effect Risk Ratio with Greenland-Robins (1985) variance."""
    num = 0.0
    den = 0.0
    v_num = 0.0
    for a, n1, c, n2 in trials.values():
        b = n1 - a
        d = n2 - c
        n = n1 + n2
        num += a * n2 / n
        den += c * n1 / n
        # Greenland-Robins variance term
        v_num += (n1 * n2 * (a + c) - a * c * n) / (n * n)
    rr = num / den
    var_log_rr = v_num / (num * den)
    se = sqrt(var_log_rr)
    mu = log(rr)
    return {
        "measure": "RR",
        "est": rr,
        "lo": exp(mu - 1.959963984540054 * se),
        "hi": exp(mu + 1.959963984540054 * se),
        "p": norm_p(mu / se),
        "tau2": 0.0,
    }


def pool_peto_or(trials):
    """Peto fixed-effect Odds Ratio (Yusuf et al. 1985)."""
    sum_om = 0.0
    sum_v = 0.0
    for a, n1, c, n2 in trials.values():
        r = a + c
        n = n1 + n2
        if n <= 1:
            continue
        e = n1 * r / n
        v = n1 * n2 * r * (n - r) / (n * n * (n - 1))
        sum_om += a - e
        sum_v += v
    log_or = sum_om / sum_v
    se = sqrt(1.0 / sum_v)
    return {
        "measure": "OR",
        "est": exp(log_or),
        "lo": exp(log_or - 1.959963984540054 * se),
        "hi": exp(log_or + 1.959963984540054 * se),
        "p": norm_p(log_or / se),
        "tau2": 0.0,
    }


def hedges_g(n1, m1, s1, n2, m2, s2):
    df = n1 + n2 - 2
    sp = sqrt(((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df)
    d = (m1 - m2) / sp
    j = 1.0 - 3.0 / (4.0 * df - 1.0)
    g = j * d
    v = (n1 + n2) / (n1 * n2) + (g * g) / (2.0 * (n1 + n2))
    return g, v


def rate_ratio_log(e1, py1, e2, py2):
    return log((e1 / py1) / (e2 / py2)), 1.0 / e1 + 1.0 / e2


# --- Primary trial data (verified 2026-12-28) ---

PEDIATRIC_AS_PLOTTED = {
    "Majak_2011": (4, 24, 11, 24),   # PMID 21315433; non-SCS ARI-triggered exacerbations; Cochrane 2023 confirmed 0 SCS events
    "Yadav_2014": (14, 50, 30, 50),  # PMID 24193954; undefined exacerbations; Cochrane 2023 high RoB
    "Thakur_2021": (4, 28, 7, 28),   # PMID 33522698; 30/30 randomized, 28/28 analyzed in Liu Fig 4B
}

ORIGINAL_FIG4B = {
    **PEDIATRIC_AS_PLOTTED,
    "Castro_2014": (28, 201, 45, 207),     # PMC4217655 Table 2: OVERALL (total) events, NOT first-event participants
    "Martineau_2015": (50, 108, 47, 114),  # PMID 25724847; 125/125 randomized; analyzed denominator 108/114 in Liu Fig 4B
    "Musharraf_2017": (9, 40, 21, 40),     # JPMI 31(3):310-3 Table 2; open-label, no placebo, no registration
    "Dodamani_2019": (0, 15, 2, 15),       # PMID 30561849; ABPA complicating asthma on prednisolone taper; open-label
}

CASTRO_FIRST = {"Castro_2014": (28, 201, 37, 207)}        # PMC4217655 Table 2: first exacerbation participants
MARTINEAU_RAND = {"Martineau_2015": (50, 125, 47, 125)}   # Randomized N=125/arm sensitivity
THAKUR_RAND = {"Thakur_2021": (4, 30, 7, 30)}             # Randomized N=30/arm sensitivity
VDKA_FORNO = {"Forno_2020": (36, 96, 33, 96)}             # PMC7448830 / NCT02687815; severe exacerbations, 48 wk

# Continuous outcomes in Liu 2022 Fig 4A (ACT), 4C (FeNO), 4D (FEV1)
ACT_FIG4A = {
    "Martineau_2015": (125, 20.40, 4.0000, 125, 20.40, 4.2000),
    "Jat_2021": (112, 24.10, 2.9000, 108, 23.80, 3.5000),
    "Thakur_2021": (28, 25.00, 1.6000, 28, 25.00, 1.5600),
}
FENO_FIG4C = {
    "deGroot_2015": (22, 22.67, 9.5100, 22, 32.33, 38.8300),
    "Martineau_2015": (125, 37.50, 26.9000, 125, 38.50, 36.9000),
    "Thakur_2021": (28, 16.83, 11.3300, 28, 13.37, 10.5500),
}
FEV1_FIG4D = {
    "Majak_2011": (24, 99.00, 11.1000, 24, 103.10, 12.1000),
    "deGroot_2015": (22, 97.40, 15.7000, 22, 94.00, 17.1000),
    "Martineau_2015": (125, 81.60, 18.5000, 125, 80.10, 22.8000),
    "Shabana_2019": (42, 78.18, 11.3500, 37, 68.03, 9.9000),
    "Jat_2021": (90, 97.80, 19.1000, 84, 103.30, 19.5000),
    "Thakur_2021": (28, 97.30, 14.4000, 28, 103.30, 20.6000),
}


def run_binary_scenarios():
    scenarios = [
        ("Castro_2014 as plotted (total 28/201 vs 45/207)", {"Castro_2014": ORIGINAL_FIG4B["Castro_2014"]}),
        ("Castro_2014 first events (28/201 vs 37/207)", CASTRO_FIRST),
        ("Children as plotted (Fig 6A: Majak+Yadav+Thakur)", PEDIATRIC_AS_PLOTTED),
        ("Children + VDKA (Forno 2020)", {**PEDIATRIC_AS_PLOTTED, **VDKA_FORNO}),
        ("Children + VDKA, excl Yadav (high RoB)", {"Majak_2011": PEDIATRIC_AS_PLOTTED["Majak_2011"], "Thakur_2021": PEDIATRIC_AS_PLOTTED["Thakur_2021"], **VDKA_FORNO}),
        ("Adults as plotted (Fig 6A: Castro+Martineau+Musharraf+Dodamani)", {k: ORIGINAL_FIG4B[k] for k in ["Castro_2014", "Martineau_2015", "Musharraf_2017", "Dodamani_2019"]}),
        ("Adults with Castro first events", {"Castro_2014": CASTRO_FIRST["Castro_2014"], "Martineau_2015": ORIGINAL_FIG4B["Martineau_2015"], "Musharraf_2017": ORIGINAL_FIG4B["Musharraf_2017"], "Dodamani_2019": ORIGINAL_FIG4B["Dodamani_2019"]}),
        ("Follow-up <6 mo as plotted (Fig 6B)", {k: ORIGINAL_FIG4B[k] for k in ["Majak_2011", "Yadav_2014", "Musharraf_2017", "Dodamani_2019", "Thakur_2021"]}),
        ("Follow-up >6 mo as plotted (Fig 6B)", {"Castro_2014": ORIGINAL_FIG4B["Castro_2014"], "Martineau_2015": ORIGINAL_FIG4B["Martineau_2015"]}),
        ("Follow-up >6 mo with Castro first events + VDKA", {**CASTRO_FIRST, "Martineau_2015": ORIGINAL_FIG4B["Martineau_2015"], **VDKA_FORNO}),
        ("Full as plotted (Fig 4B: 7 trials)", ORIGINAL_FIG4B),
        ("Full + Castro first events", {**ORIGINAL_FIG4B, **CASTRO_FIRST}),
        ("Full + Martineau rand N=125/125", {**ORIGINAL_FIG4B, **MARTINEAU_RAND}),
        ("Full + Thakur rand N=30/30", {**ORIGINAL_FIG4B, **THAKUR_RAND}),
        ("Full + Castro first + VDKA (8 trials)", {**ORIGINAL_FIG4B, **CASTRO_FIRST, **VDKA_FORNO}),
        ("Full + Castro first + VDKA, excl Dodamani (ABPA)", {k: v for k, v in {**ORIGINAL_FIG4B, **CASTRO_FIRST, **VDKA_FORNO}.items() if k != "Dodamani_2019"}),
        ("Full + Castro first + VDKA, excl Musharraf (open-label)", {k: v for k, v in {**ORIGINAL_FIG4B, **CASTRO_FIRST, **VDKA_FORNO}.items() if k != "Musharraf_2017"}),
        ("Full + Castro first + VDKA, excl Yadav (high RoB)", {k: v for k, v in {**ORIGINAL_FIG4B, **CASTRO_FIRST, **VDKA_FORNO}.items() if k != "Yadav_2014"}),
        ("Double-blind asthma-only strict subset (Majak+Castro_first+Martineau+Thakur+Forno)", {"Majak_2011": ORIGINAL_FIG4B["Majak_2011"], **CASTRO_FIRST, "Martineau_2015": ORIGINAL_FIG4B["Martineau_2015"], "Thakur_2021": ORIGINAL_FIG4B["Thakur_2021"], **VDKA_FORNO}),
        ("SCS-only double-blind subset (excl Majak 2011, 0 SCS events)", {**CASTRO_FIRST, "Martineau_2015": ORIGINAL_FIG4B["Martineau_2015"], "Thakur_2021": ORIGINAL_FIG4B["Thakur_2021"], **VDKA_FORNO}),
    ]
    # Leave-one-out for Fig 4B
    for drop in ORIGINAL_FIG4B:
        sub = {k: v for k, v in ORIGINAL_FIG4B.items() if k != drop}
        scenarios.append((f"LOO Fig 4B excl {drop}", sub))

    rows = []
    for label, trials in scenarios:
        k = len(trials)
        y, v = rr_log_effects(trials)
        e_iv = sum(a for a, _, _, _ in trials.values())
        n_iv = sum(n1 for _, n1, _, _ in trials.values())
        e_ct = sum(c for _, _, c, _ in trials.values())
        n_ct = sum(n2 for _, _, _, n2 in trials.values())
        estimators = [
            ("IV-FE", "RR", pool_iv_fe(y, v), True),
            ("DL", "RR", pool_dl(y, v), True),
            ("REML", "RR", pool_reml(y, v), True),
            ("PM", "RR", pool_pm(y, v), True),
            ("REML-HKSJ-trunc", "RR", pool_hksj(y, v, "reml", True), True),
            ("REML-HKSJ-raw", "RR", pool_hksj(y, v, "reml", False), True),
        ]
        for est_name, meas, r, exp_flag in estimators:
            rows.append({
                "review": "Liu_2022_PMC9300755",
                "outcome": "Asthma_exacerbations",
                "scenario": label,
                "k": k,
                "events_vitd": e_iv,
                "total_vitd": n_iv,
                "events_ctrl": e_ct,
                "total_ctrl": n_ct,
                "estimator": est_name,
                "measure": meas,
                "estimate": f"{exp(r['est']):.6f}",
                "ci_low": f"{exp(r['lo']):.6f}",
                "ci_high": f"{exp(r['hi']):.6f}",
                "p_value": f"{r['p']:.6g}",
                "tau2": f"{r['tau2']:.6f}",
                "I2_pct": f"{r['I2']:.2f}",
                "Q": f"{r['Q']:.4f}",
                "Q_p": f"{r['Q_p']:.6g}",
            })
        # MH-FE RR
        mh = pool_mh_rr(trials)
        rows.append({
            "review": "Liu_2022_PMC9300755",
            "outcome": "Asthma_exacerbations",
            "scenario": label,
            "k": k, "events_vitd": e_iv, "total_vitd": n_iv, "events_ctrl": e_ct, "total_ctrl": n_ct,
            "estimator": "MH-FE", "measure": "RR",
            "estimate": f"{mh['est']:.6f}", "ci_low": f"{mh['lo']:.6f}", "ci_high": f"{mh['hi']:.6f}",
            "p_value": f"{mh['p']:.6g}", "tau2": "0.000000", "I2_pct": f"{pool_iv_fe(y, v)['I2']:.2f}",
            "Q": f"{pool_iv_fe(y, v)['Q']:.4f}", "Q_p": f"{pool_iv_fe(y, v)['Q_p']:.6g}",
        })
        # Peto OR
        peto = pool_peto_or(trials)
        rows.append({
            "review": "Liu_2022_PMC9300755",
            "outcome": "Asthma_exacerbations",
            "scenario": label,
            "k": k, "events_vitd": e_iv, "total_vitd": n_iv, "events_ctrl": e_ct, "total_ctrl": n_ct,
            "estimator": "Peto-FE", "measure": "OR",
            "estimate": f"{peto['est']:.6f}", "ci_low": f"{peto['lo']:.6f}", "ci_high": f"{peto['hi']:.6f}",
            "p_value": f"{peto['p']:.6g}", "tau2": "0.000000", "I2_pct": "", "Q": "", "Q_p": "",
        })
    return rows


def run_continuous_scenarios():
    rows = []
    specs = [
        ("ACT_score_Fig4A", "All 3 studies as plotted", ACT_FIG4A),
        ("FeNO_Fig4C", "All 3 studies as plotted", FENO_FIG4C),
        ("FEV1_Fig4D", "All 6 studies as plotted", FEV1_FIG4D),
        ("FEV1_Fig4D", "Children (Majak+Jat+Thakur)", {k: FEV1_FIG4D[k] for k in ["Majak_2011", "Jat_2021", "Thakur_2021"]}),
        ("FEV1_Fig4D", "Adults (deGroot+Martineau+Shabana)", {k: FEV1_FIG4D[k] for k in ["deGroot_2015", "Martineau_2015", "Shabana_2019"]}),
        ("FEV1_Fig4D", "Excl Shabana_2019 (baseline <70% outlier)", {k: v for k, v in FEV1_FIG4D.items() if k != "Shabana_2019"}),
    ]
    for outcome, label, data in specs:
        g_list, v_list = [], []
        n1_tot = n2_tot = 0
        for n1, m1, s1, n2, m2, s2 in data.values():
            g, v = hedges_g(n1, m1, s1, n2, m2, s2)
            g_list.append(g)
            v_list.append(v)
            n1_tot += n1
            n2_tot += n2
        for est_name, fn in [("IV-FE", pool_iv_fe), ("DL", pool_dl), ("REML", pool_reml), ("PM", pool_pm), ("REML-HKSJ-trunc", lambda y, v: pool_hksj(y, v, "reml", True))]:
            r = fn(g_list, v_list)
            rows.append({
                "review": "Liu_2022_PMC9300755",
                "outcome": outcome,
                "scenario": label,
                "k": len(data), "events_vitd": "", "total_vitd": n1_tot, "events_ctrl": "", "total_ctrl": n2_tot,
                "estimator": est_name, "measure": "SMD_Hedges_g",
                "estimate": f"{r['est']:.6f}", "ci_low": f"{r['lo']:.6f}", "ci_high": f"{r['hi']:.6f}",
                "p_value": f"{r['p']:.6g}", "tau2": f"{r['tau2']:.6f}", "I2_pct": f"{r['I2']:.2f}",
                "Q": f"{r['Q']:.4f}", "Q_p": f"{r['Q_p']:.6g}",
            })
    return rows


def check_musharraf_and_castro_rate():
    # Musharraf 2017 Table 2: 9/40 vs 21/40 exacerbated (31/40 vs 19/40 prevented)
    a, b, c, d = 9, 31, 21, 19
    n1, n2, r1, r2, n = a + b, c + d, a + c, b + d, a + b + c + d
    chi2 = n * (a * d - b * c) ** 2 / (n1 * n2 * r1 * r2)
    chi2_yates = n * (max(0, abs(a * d - b * c) - n / 2)) ** 2 / (n1 * n2 * r1 * r2)
    exp_cells = [n1 * r1 / n, n1 * r2 / n, n2 * r1 / n, n2 * r2 / n]
    obs_cells = [a, b, c, d]
    g2 = 2.0 * sum(o * log(o / e) for o, e in zip(obs_cells, exp_cells))
    def hyp(k):
        return comb(n1, k) * comb(n2, r1 - k) / comb(n, r1)
    p_obs = hyp(a)
    p_fish_2 = sum(hyp(k) for k in range(max(0, r1 - n2), min(n1, r1) + 1) if hyp(k) <= p_obs + 1e-12)
    p_fish_1 = sum(hyp(k) for k in range(0, a + 1))

    # Castro 2014 Table 2 person-year rate ratio (28/103.9 vs 45/106.4)
    lrr, vrr = rate_ratio_log(28, 103.9, 45, 106.4)
    se_rr = sqrt(vrr)

    return {
        "musharraf": {
            "pearson_chi2": chi2, "pearson_p": chi2_p(chi2, 1),
            "yates_chi2": chi2_yates, "yates_p": chi2_p(chi2_yates, 1),
            "lr_g2": g2, "lr_p": chi2_p(g2, 1),
            "fisher_2sided_p": p_fish_2, "fisher_1sided_p": p_fish_1,
            "paper_reported_p": 0.003,
        },
        "castro_rate_ratio": {
            "rate_ratio": exp(lrr),
            "lo": exp(lrr - 1.959963984540054 * se_rr),
            "hi": exp(lrr + 1.959963984540054 * se_rr),
            "p": norm_p(lrr / se_rr),
            "reported_adj_hr": "0.63 (0.39-1.01), P=0.05",
            "reported_unadj_hr": "0.6 (0.4-1.0), P=0.06",
        },
    }


def main():
    rows = run_binary_scenarios() + run_continuous_scenarios()
    out_csv = os.path.join(OUT_DIR, "liu2022_recalculations.csv")
    fieldnames = [
        "review", "outcome", "scenario", "k",
        "events_vitd", "total_vitd", "events_ctrl", "total_ctrl",
        "estimator", "measure", "estimate", "ci_low", "ci_high",
        "p_value", "tau2", "I2_pct", "Q", "Q_p",
    ]
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    checks = check_musharraf_and_castro_rate()
    print(f"Wrote {len(rows)} rows to {out_csv}")
    print("\n=== Key Liu 2022 Replication Summary (REML / DL / MH-FE / REML-HKSJ-trunc) ===")
    key_scenarios = [
        "Castro_2014 as plotted (total 28/201 vs 45/207)",
        "Castro_2014 first events (28/201 vs 37/207)",
        "Children as plotted (Fig 6A: Majak+Yadav+Thakur)",
        "Children + VDKA (Forno 2020)",
        "Full as plotted (Fig 4B: 7 trials)",
        "Full + Castro first events",
        "Full + Castro first + VDKA (8 trials)",
        "Double-blind asthma-only strict subset (Majak+Castro_first+Martineau+Thakur+Forno)",
    ]
    for sc in key_scenarios:
        print(f"\n[{sc}]")
        for r in rows:
            if r["scenario"] == sc and r["estimator"] in ("MH-FE", "DL", "REML", "PM", "REML-HKSJ-trunc", "Peto-FE"):
                print(f"  {r['estimator']:16s} {r['measure']:3s} = {r['estimate']} [{r['ci_low']}, {r['ci_high']}] p={r['p_value']} tau2={r['tau2']} I2={r['I2_pct']}%")

    print("\n=== Continuous Outcomes (REML vs DL) ===")
    for r in rows:
        if r["outcome"] != "Asthma_exacerbations" and r["estimator"] in ("DL", "REML"):
            print(f"  {r['outcome']:16s} | {r['scenario'][:40]:40s} | {r['estimator']:4s} g={r['estimate']} [{r['ci_low']}, {r['ci_high']}] p={r['p_value']} I2={r['I2_pct']}% tau2={r['tau2']}")

    print("\n=== Musharraf 2017 Table 2 Exact 2x2 Tests ===")
    for k, val in checks["musharraf"].items():
        print(f"  {k:18s}: {val:.6f}" if isinstance(val, float) else f"  {k:18s}: {val}")
    print("\n=== Castro 2014 (VIDA) Table 2 Person-Year Rate Ratio ===")
    print(" ", checks["castro_rate_ratio"])

    print("\n=== Liu 2022 Table 3 GRADE ARD check (CR = 163/478 = 34.10%) ===")
    cr = 163 / 478
    for rr in (0.59, 0.39, 0.89):
        print(f"  RR={rr}: {(rr - 1) * cr * 1000:.1f} per 1,000 (paper printed: 140 fewer, 208 fewer to 38 MORE)")


if __name__ == "__main__":
    main()
