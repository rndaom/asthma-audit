#!/usr/bin/env python3
"""Phase 2 reproducible audit calculations for pediatric asthma systematic reviews.

Python 3.9+ standard library only. Self-contained: zero external file dependencies.
Covers:
  - PMC7607222  (PMID:31852314, doi:10.1177/0300060519889442) - FP/FORM vs FP/SAL
  - PMC8330866  (PMID:34377116, doi:10.5114/ada.2020.92519) - FP/FORM vs FP/SAL
  - PMC12519440 (PMID:41098501, doi:10.3389/fped.2025.1637284) - Probiotics NMA
  - PMC12812725 (PMID:41561940, doi:10.3389/fmed.2025.1730100) - Probiotics MA
  - PMC10364120 (PMID:37492220, doi:10.3389/fcell.2023.1213878) - Exercise MA
  - PMC10696880 (PMID:38053076, doi:10.1186/s12890-023-02721-z) - Montelukast+FP MA
  - PMC3549681  (PMID:23345983, doi:10.2147/JAA.S39034) - Macrolides MA
  - PMC12384798 (PMID:40868515, doi:10.3390/children12081064) - MgSO4 MA
  - PMC9990504  (PMID:36895494, doi:10.2147/JAA.S396088) - Under-5 MgSO4 MA
  - PMC9478312  (PMID:36123839, doi:10.1097/MD.0000000000030445) - Sanfu patching MA
  - PMC8898822  (PMID:35265563, doi:10.3389/fped.2022.817110) - Maternal fish oil MA
  - PMC10764583 (PMID:37145255, doi:10.1007/s12011-023-03690-4) - Zinc 2024 MA

Writes phase2_extraction_audit.csv and phase2_recalculated_effects.csv in the script directory.
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
Z975 = 1.959963984540054


def z_p_two_sided(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def t_crit_975(df: int) -> float:
    """Two-sided 95% Student t critical value via bisection on exact CDF integral."""
    def p_two(t_abs):
        if df % 2 == 0:
            s = t_abs / math.sqrt(df + t_abs * t_abs)
            c2 = 1.0 - s * s
            tot = 0.0
            for j in reversed(range(0, df, 2)):
                tot = 1.0 + tot * (j + 1) / (j + 2) * c2
            return max(0.0, 1.0 - s * tot)
        th = math.atan(t_abs / math.sqrt(df))
        if df == 1:
            return max(0.0, 1.0 - 2.0 * th / math.pi)
        tot = 0.0
        c2 = math.cos(th) ** 2
        for j in reversed(range(1, df, 2)):
            tot = 1.0 + tot * (j + 1) / (j + 2) * c2
        return max(0.0, 1.0 - 2.0 / math.pi * (th + math.sin(th) * math.cos(th) * tot))

    lo, hi = 1.0, 20.0
    if df == 1:
        hi = 20.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if p_two(mid) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def t_p_two_sided(t_abs: float, df: int) -> float:
    t_abs = abs(t_abs)
    if df % 2 == 0:
        s = t_abs / math.sqrt(df + t_abs * t_abs)
        c2 = 1.0 - s * s
        tot = 0.0
        for j in reversed(range(0, df, 2)):
            tot = 1.0 + tot * (j + 1) / (j + 2) * c2
        return max(0.0, 1.0 - s * tot)
    th = math.atan(t_abs / math.sqrt(df))
    if df == 1:
        return max(0.0, 1.0 - 2.0 * th / math.pi)
    tot = 0.0
    c2 = math.cos(th) ** 2
    for j in reversed(range(1, df, 2)):
        tot = 1.0 + tot * (j + 1) / (j + 2) * c2
    return max(0.0, 1.0 - 2.0 / math.pi * (th + math.sin(th) * math.cos(th) * tot))


def md_arm(m1, s1, n1, m2, s2, n2):
    return m1 - m2, (s1 * s1 / n1) + (s2 * s2 / n2)


def cohen_d_arm(m1, s1, n1, m2, s2, n2):
    df = n1 + n2 - 2
    sp = math.sqrt(((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df)
    d = (m1 - m2) / sp
    vd = (n1 + n2) / (n1 * n2) + d * d / (2.0 * (n1 + n2))
    return d, vd


def hedges_g_arm(m1, s1, n1, m2, s2, n2):
    df = n1 + n2 - 2
    sp = math.sqrt(((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df)
    d = (m1 - m2) / sp
    j = 1.0 - 3.0 / (4.0 * df - 1.0)
    g = j * d
    vg = j * j * ((n1 + n2) / (n1 * n2) + d * d / (2.0 * df))
    return g, vg


def log_rr_arm(e1, n1, e2, n2):
    if e1 == 0 or e2 == 0 or e1 == n1 or e2 == n2:
        e1, n1, e2, n2 = e1 + 0.5, n1 + 1.0, e2 + 0.5, n2 + 1.0
    p1, p2 = e1 / n1, e2 / n2
    return math.log(p1 / p2), (1.0 / e1 - 1.0 / n1) + (1.0 / e2 - 1.0 / n2)


def log_or_arm(e1, n1, e2, n2):
    a, b, c, d = e1, n1 - e1, e2, n2 - e2
    if min(a, b, c, d) == 0:
        a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
    return math.log((a * d) / (b * c)), 1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d


def meta_fe(yi, vi):
    w = [1.0 / v for v in vi]
    sw = sum(w)
    mu = sum(wi * y for wi, y in zip(w, yi)) / sw
    se = math.sqrt(1.0 / sw)
    q = sum(wi * (y - mu) ** 2 for wi, y in zip(w, yi))
    df = len(yi) - 1
    i2 = max(0.0, (q - df) / q * 100.0) if q > 0 and df > 0 else 0.0
    return {"est": mu, "se": se, "lo": mu - Z975 * se, "hi": mu + Z975 * se,
            "z": mu / se, "p": z_p_two_sided(mu / se), "Q": q, "df": df, "I2": i2, "tau2": 0.0}


def meta_dl(yi, vi):
    fe = meta_fe(yi, vi)
    w = [1.0 / v for v in vi]
    sw = sum(w)
    c = sw - sum(wi * wi for wi in w) / sw
    t2 = max(0.0, (fe["Q"] - fe["df"]) / c) if c > 0 else 0.0
    wr = [1.0 / (v + t2) for v in vi]
    swr = sum(wr)
    mu = sum(wi * y for wi, y in zip(wr, yi)) / swr
    se = math.sqrt(1.0 / swr)
    return {"est": mu, "se": se, "lo": mu - Z975 * se, "hi": mu + Z975 * se,
            "z": mu / se, "p": z_p_two_sided(mu / se), "Q": fe["Q"], "df": fe["df"], "I2": fe["I2"], "tau2": t2}


def meta_reml(yi, vi):
    fe = meta_fe(yi, vi)
    def neg_reml(t2):
        w = [1.0 / (v + t2) for v in vi]
        sw = sum(w)
        mu = sum(wi * y for wi, y in zip(w, yi)) / sw
        return 0.5 * (sum(math.log(v + t2) for v in vi) + math.log(sw) + sum(wi * (y - mu) ** 2 for wi, y in zip(w, yi)))

    hi = max(1.0, fe["Q"] / max(1, fe["df"]) * max(vi) * 5.0, 20.0)
    grid = [hi * (i / 200.0) ** 2 for i in range(201)]
    bi = min(range(len(grid)), key=lambda i: neg_reml(grid[i]))
    a, b = grid[max(0, bi - 1)], grid[min(len(grid) - 1, bi + 1)]
    phi = (math.sqrt(5) - 1) / 2
    for _ in range(80):
        c, d = b - phi * (b - a), a + phi * (b - a)
        if neg_reml(c) < neg_reml(d):
            b = d
        else:
            a = c
    t2 = 0.0 if neg_reml(0.0) <= neg_reml(0.5 * (a + b)) else 0.5 * (a + b)
    wr = [1.0 / (v + t2) for v in vi]
    swr = sum(wr)
    mu = sum(wi * y for wi, y in zip(wr, yi)) / swr
    se = math.sqrt(1.0 / swr)
    return {"est": mu, "se": se, "lo": mu - Z975 * se, "hi": mu + Z975 * se,
            "z": mu / se, "p": z_p_two_sided(mu / se), "Q": fe["Q"], "df": fe["df"], "I2": fe["I2"], "tau2": t2}


def meta_hksj(yi, vi, tau2, truncate=True):
    """Hartung-Knapp-Sidik-Jonkman CI using given tau2."""
    k = len(yi)
    df = k - 1
    w = [1.0 / (v + tau2) for v in vi]
    sw = sum(w)
    mu = sum(wi * y for wi, y in zip(w, yi)) / sw
    q_hksj = sum(wi * (y - mu) ** 2 for wi, y in zip(w, yi)) / df
    scale = max(1.0, q_hksj) if truncate else q_hksj
    se = math.sqrt(scale / sw)
    tc = t_crit_975(df)
    return {"est": mu, "se": se, "lo": mu - tc * se, "hi": mu + tc * se,
            "t": mu / se, "p": t_p_two_sided(mu / se, df), "tau2": tau2}


def combine_groups(arms):
    """Cochrane Handbook Table 6.5.a sequential combination of multiple intervention arms."""
    n, m, s = arms[0]
    for n2, m2, s2 in arms[1:]:
        nt = n + n2
        mt = (n * m + n2 * m2) / nt
        vt = ((n - 1) * s * s + (n2 - 1) * s2 * s2 + (n * n2 / nt) * (m - m2) ** 2) / (nt - 1)
        n, m, s = nt, mt, math.sqrt(vt)
    return n, m, s


def main():
    audit_rows = []
    recalc_rows = []

    def add_recalc(pmc, loc, scenario, est_name, k, total_n, r, exp_scale=False, note=""):
        if exp_scale:
            est, lo, hi = math.exp(r["est"]), math.exp(r["lo"]), math.exp(r["hi"])
        else:
            est, lo, hi = r["est"], r["lo"], r["hi"]
        i2 = f"{r['I2']:.1f}%" if "I2" in r else ""
        recalc_rows.append([pmc, loc, scenario, est_name, k, total_n,
                            f"{est:.4f}", f"{lo:.4f}", f"{hi:.4f}", i2, f"{r['p']:.4g}",
                            f"tau2={r['tau2']:.4f}; {note}"])

    # =========================================================================
    # 1. PMC7607222 (2020, J Int Med Res, FP/FORM vs FP/SAL)
    #    Independently verified vs Emeryk 2016 (PMC5933684 T2/T3) &
    #    Ploszczuk 2018 (PMC5985608 T2/T3 & text/Fig 5/Fig 7).
    # =========================================================================
    from statistics import NormalDist
    e1, e2, p1, p2 = 106, 105, 167, 168
    z_9535 = NormalDist().inv_cdf(0.97675)  # Emeryk Table 2 reports 95.35% CI

    # Fig 3(a) Predose FEV1 change (L): as-plotted vs diagnostic SE vs adjusted contrasts
    yr_3a, vr_3a = zip(*(md_arm(*a) for a in [(0.182, 0.028, e1, 0.212, 0.027, e2), (0.13, 0.02, p1, 0.16, 0.02, p2)]))
    r_3a_raw = meta_fe(yr_3a, vr_3a)
    yc_3a, vc_3a = zip(*(md_arm(*a) for a in [(0.182, 0.028 * math.sqrt(e1), e1, 0.212, 0.027 * math.sqrt(e2), e2),
                                              (0.13, 0.02 * math.sqrt(p1), p1, 0.16, 0.02 * math.sqrt(p2), p2)]))
    r_3a_se = meta_fe(yc_3a, vc_3a)
    # Adjusted predose contrasts: Emeryk -0.031 (-0.093, 0.031) [95.35% CI, n=102/99 PP]; Ploszczuk predose -0.02 (-0.06, 0.02)
    r_3a_adj = meta_fe([-0.031, -0.02], [(0.062 / z_9535) ** 2, (0.04 / Z975) ** 2])
    # Fig 3(b) 2h post-dose FEV1 change (L): separate from predose!
    yr_3b, vr_3b = zip(*(md_arm(*a) for a in [(0.308, 0.033, e1, 0.325, 0.032, e2), (0.22, 0.02, p1, 0.22, 0.02, p2)]))
    r_3b_raw = meta_dl(yr_3b, vr_3b)
    # Adjusted 2h post-dose contrasts: Emeryk -0.017 (-0.089, 0.055); Ploszczuk 2h post-dose 0.00 (-0.04, 0.04)
    r_3b_adj = meta_fe([-0.017, 0.0], [(0.072 / Z975) ** 2, (0.04 / Z975) ** 2])
    # Fig 3(c) PEFR (L/min): primary change-score uncertainties uncertain!
    yr_3c, vr_3c = zip(*(md_arm(*a) for a in [(64.36, 4.43, e1, 63.56, 4.78, e2), (43.59, 3.69, p1, 41.33, 3.34, p2)]))
    r_3c_raw = meta_dl(yr_3c, vr_3c)
    r_3c_pl_only = meta_dl([0.8, 2.26], [(4.43 * 4.43 / e1 + 4.78 * 4.78 / e2), (3.6939 ** 2 + 3.7143 ** 2)])
    r_3c_all_se = meta_dl([0.8, 2.26], [(4.43 ** 2 + 4.78 ** 2), (3.69 ** 2 + 3.34 ** 2)])
    # Fig 5(a) 2h FVC change (L)
    yr_5a, vr_5a = zip(*(md_arm(*a) for a in [(0.223, 0.037, e1, 0.227, 0.036, e2), (0.195, 0.242, p1, 0.196, 0.254, p2)]))
    r_5a_raw = meta_fe(yr_5a, vr_5a)
    yc_5a, vc_5a = zip(*(md_arm(*a) for a in [(0.223, 0.037 * math.sqrt(e1), e1, 0.227, 0.036 * math.sqrt(e2), e2),
                                              (0.195, 0.2417, 146, 0.196, 0.2544, 153)]))
    r_5a_se = meta_fe(yc_5a, vc_5a)

    print("=== PMC7607222 Revised Primary-Verified Checks ===")
    print(f"  Fig 3(a) predose raw: {r_3a_raw['est']:.4f} [{r_3a_raw['lo']:.4f}, {r_3a_raw['hi']:.4f}] p={r_3a_raw['p']:.3g}")
    print(f"  Fig 3(a) predose diag SE: {r_3a_se['est']:.4f} [{r_3a_se['lo']:.4f}, {r_3a_se['hi']:.4f}] p={r_3a_se['p']:.4g}")
    print(f"  Fig 3(a) predose adjusted contrasts: {r_3a_adj['est']:.4f} [{r_3a_adj['lo']:.4f}, {r_3a_adj['hi']:.4f}] p={r_3a_adj['p']:.4g}")
    print(f"  Fig 3(b) 2h post-dose adjusted contrasts: {r_3b_adj['est']:.4f} [{r_3b_adj['lo']:.4f}, {r_3b_adj['hi']:.4f}] p={r_3b_adj['p']:.4g}")
    print(f"  Fig 3(c) PEFR (uncertain) raw={r_3c_raw['est']:.3f} p={r_3c_raw['p']:.4g}; Pl-SE-only={r_3c_pl_only['est']:.3f} p={r_3c_pl_only['p']:.4g}; all-SE={r_3c_all_se['est']:.3f} p={r_3c_all_se['p']:.4g}")
    print(f"  Fig 5(b)/(c) symptom & sleep: INCOMPATIBLE MEASURES (no pooled corrected estimate reported)")

    add_recalc("PMC7607222", "Fig 3(a)", "Predose FEV1 change (L) (as-printed SE-as-SD)", "FE", 2, 546, r_3a_raw, note="Z=15.85; prints [-0.03, -0.03]")
    add_recalc("PMC7607222", "Fig 3(a)", "Predose FEV1 change (L) (diagnostic independent-arm SE)", "FE", 2, 546, r_3a_se, note="treats printed SD entries as independent arm SEs")
    add_recalc("PMC7607222", "Fig 3(a)", "Predose FEV1 change (L) (adjusted contrasts: Emeryk 95.35% CI + Ploszczuk predose)", "FE", 2, 532, r_3a_adj, note="Emeryk -0.031 (-0.093, 0.031) n=102/99 PP; Ploszczuk predose -0.02 (-0.06, 0.02) n=166/165 EU CTR")
    add_recalc("PMC7607222", "Fig 3(b)", "2h post-dose FEV1 change (L) (as-printed SE-as-SD)", "DL", 2, 546, r_3b_raw, note="I2=91%; printed [-0.02, 0.01]")
    add_recalc("PMC7607222", "Fig 3(b)", "2h post-dose FEV1 change (L) (adjusted contrasts: Emeryk + Ploszczuk 2h post-dose)", "FE", 2, 532, r_3b_adj, note="Emeryk -0.017 (-0.089, 0.055); Ploszczuk 2h post-dose 0.00 (-0.04, 0.04)")
    add_recalc("PMC7607222", "Fig 3(c)", "PEFR change (L/min) (as-printed, primary SEs uncertain)", "DL", 2, 546, r_3c_raw, note="printed 1.62 [0.20, 3.04], Z=2.23, P=0.03")
    add_recalc("PMC7607222", "Fig 3(c)", "PEFR exploratory: Ploszczuk Fig 7 SEs (3.69/3.71) only", "DL", 2, 546, r_3c_pl_only, note="uncertain: Emeryk Fig 6 does not report change-score SEs 4.43/4.78")
    add_recalc("PMC7607222", "Fig 3(c)", "PEFR exploratory: all four entries treated as SE", "DL", 2, 546, r_3c_all_se, note="uncertain exploratory bound; model contrasts needed")
    add_recalc("PMC7607222", "Fig 5(a)", "2h FVC change (L) (as-printed SE-as-SD)", "FE", 2, 546, r_5a_raw, note="Emeryk wt=96.7%; already inconclusive")
    add_recalc("PMC7607222", "Fig 5(a)", "2h FVC change (L) (diagnostic SE + Ploszczuk T2 n=146/153)", "FE", 2, 510, r_5a_se, note="Ploszczuk Table 2 SD 0.2417/0.2544, n=146/153")

    audit_rows.append(["PMC7607222", "31852314", "10.1177/0300060519889442", "Fig 3(a)", "Predose FEV1 change (L)",
                       "MD=-0.03 [-0.03, -0.03], Z=15.85, P<0.00001; n=106/105 & 167/168",
                       f"Adjusted predose contrasts FE MD={r_3a_adj['est']:.4f} [{r_3a_adj['lo']:.4f}, {r_3a_adj['hi']:.4f}], p={r_3a_adj['p']:.4g}; diag SE MD={r_3a_se['est']:.4f} [{r_3a_se['lo']:.4f}, {r_3a_se['hi']:.4f}], p={r_3a_se['p']:.4g}",
                       "confirmed_se_as_sd_swap",
                       "Emeryk Table 2 (n=102/99 PP) reports 95.35% CI (-0.093, 0.031) for -0.031 L; Ploszczuk predose contrast is -0.02 (-0.06, 0.02), distinct from 2h post-dose 0.00 (-0.04, 0.04)."])
    audit_rows.append(["PMC7607222", "31852314", "10.1177/0300060519889442", "Fig 3(b)", "2h post-dose FEV1 change (L)",
                       "MD=-0.01 [-0.02, 0.01], Z=0.95, P=0.34, I2=91%",
                       f"Adjusted 2h post-dose contrasts FE MD={r_3b_adj['est']:.4f} [{r_3b_adj['lo']:.4f}, {r_3b_adj['hi']:.4f}], p={r_3b_adj['p']:.4g}, I2=0%",
                       "confirmed_se_as_sd_swap",
                       "Separates 2h post-dose contrasts (Emeryk -0.017, Ploszczuk 0.00) from predose; both inconclusive."])
    audit_rows.append(["PMC7607222", "31852314", "10.1177/0300060519889442", "Fig 3(c)", "PEFR change (L/min)",
                       "MD=1.62 [0.20, 3.04], Z=2.23, P=0.03, I2=74%; SDs listed as 4.43/4.78 & 3.69/3.34",
                       f"Exploratory Ploszczuk-SE p={r_3c_pl_only['p']:.4g}; all-SE p={r_3c_all_se['p']:.4g} (primary Emeryk uncertainties unconfirmed)",
                       "uncertain_pefr_se_mismatch",
                       "Ploszczuk Fig 7 implies SEs 3.69 and 3.71 (not 3.34); Emeryk Fig 6 shows visit levels rather than change-score uncertainties 4.43/4.78. Model contrasts needed; no firm reversal claimed."])
    audit_rows.append(["PMC7607222", "31852314", "10.1177/0300060519889442", "Fig 5(a)", "2h FVC change (L)",
                       "MD=-0.00 [-0.01, 0.01], Z=0.79, P=0.43 (Emeryk wt=96.7%)",
                       f"Diagnostic FE MD={r_5a_se['est']:.4f} [{r_5a_se['lo']:.4f}, {r_5a_se['hi']:.4f}], p={r_5a_se['p']:.4g}",
                       "confirmed_se_as_sd_swap",
                       "Emeryk Table 3 arm SEs (0.037/0.036) entered as SD; Ploszczuk Table 2 has n=146/153 (not 167/168). Endpoint already inconclusive."])
    audit_rows.append(["PMC7607222", "31852314", "10.1177/0300060519889442", "Fig 5(b)", "Asthma symptom score (incompatible measures)",
                       "Emeryk plotted -0.11+/-0.03 vs -0.14+/-0.03 (wt=99.6%); Ploszczuk -0.69+/-0.56 vs -0.67+/-0.61; MD=0.03 [0.02, 0.04], Z=7.23",
                       "Emeryk Table 3 (PMC5933684) gives positive treatment-period Mean+/-SE: 0.11+/-0.03 vs 0.14+/-0.03 (diff -0.03 [-0.11, 0.05], p=0.440)",
                       "incompatible_measures_negated_se_as_sd",
                       "No pooled corrected estimate reported: negated adjusted treatment-period levels (lower on FP/FORM) mixed with Ploszczuk baseline-change scores (n=164/164, not 167/168)."])
    audit_rows.append(["PMC7607222", "31852314", "10.1177/0300060519889442", "Fig 5(c)", "Sleep disturbance score (incompatible measures)",
                       "Emeryk plotted -0.04+/-0.02 vs -0.10+/-0.02 (wt=99.7%); Ploszczuk -0.53+/-0.46 vs -0.60+/-0.51; MD=0.06 [0.05, 0.07], Z=21.83",
                       "Emeryk Table 3 (PMC5933684) gives positive treatment-period Mean+/-SE: 0.04+/-0.02 vs 0.10+/-0.02 (diff -0.06 [-0.11, 0.00], p=0.064); Ploszczuk T3 change is -0.52 (0.458) vs -0.60 (0.512), n=164/164",
                       "incompatible_measures_negated_se_as_sd",
                       "Prior pooled sleep sensitivity retracted: negated Emeryk levels cannot be pooled with Ploszczuk baseline-change scores (-0.52 vs plotted -0.53). No corrected pooled effect established."])

    # =========================================================================
    # 2. PMC8330866 (2021, Postepy Dermatol Alergol, FP/FORM vs FP/SAL)
    # =========================================================================
    # Direct verification: Emeryk 2016 primary LS mean diff = -0.031 L (95% CI -0.093, 0.031) -> SE=0.03163 L
    se_em_fev = (0.031 - (-0.093)) / (2 * Z975)
    audit_rows.append(["PMC8330866", "34377116", "10.5114/ada.2020.92519", "Fig 2 (FEV1)", "Emeryk 2016 raw MD in SMD plot",
                       "Printed Std. MD = -0.031, SE = 0.0316 (pooled -0.01 [-0.04, 0.03])",
                       f"Primary PMID:27185164 LS mean diff=-0.031 L (-0.093, 0.031) => SE={se_em_fev:.4f} L (raw units)",
                       "confirmed_md_in_smd_plot",
                       "Raw LS mean difference (L) entered directly as unitless standardized mean difference."])
    audit_rows.append(["PMC8330866", "34377116", "10.5114/ada.2020.92519", "Fig 3 (FVC) & Fig 7 (Symptom)", "Scale mixing (raw MD/SE vs unitless SMD)",
                       "Fig 3: Emeryk SE=0.032 (92.9% wt) vs Ploszczuk SE=0.1157 (7.1% wt); Fig 7: Emeryk -0.03 SE=0.0408 (88.0% wt) vs Ploszczuk -0.034 SE=0.1104 (12.0% wt)",
                       "Ploszczuk Table 2/3 unitless SMDs have SE ~0.110-0.116; Emeryk entries are raw-scale MD/SE",
                       "confirmed_scale_mixing",
                       "Mixing raw-unit differences with unitless SMDs distorts inverse-variance weights (88-93% to Emeryk)."])
    d_fef25, _ = cohen_d_arm(0.941, 0.8069, 146, 0.891, 0.7790, 153)
    audit_rows.append(["PMC8330866", "34377116", "10.5114/ada.2020.92519", "Fig 4 (FEF25)", "Emeryk -5.4 (SE=3.2654) vs Ploszczuk SMD=0.0628",
                       "Pooled Std. MD = -1.69 [-6.69, 3.31], I2=64%, tau2=9.58",
                       f"Emeryk Table 3 MEF25 (%) LS diff=-5.4 (-11.8, 1.0) => SE=3.2653%; Ploszczuk Table 2 L/s Cohen d={d_fef25:.4f}",
                       "confirmed_scale_mixing",
                       "Unstandardized Emeryk entry dominates scale and inflates CI width to 10 SD units."])

    # =========================================================================
    # 3. PMC12519440 (2025, Front Pediatr, Probiotics NMA)
    # =========================================================================
    # Primary Huang 2018 (PMC6265750) Table 4 IgE month 3:
    h_lp = (38, 482.42, 371.68)
    h_lf = (38, 496.40, 622.51)
    h_comb_arm = (36, 377.29, 268.51)
    h_pbo = (35, 577.81, 705.94)
    n_h_all, m_h_all, s_h_all = combine_groups([h_lp, h_lf, h_comb_arm])
    d_h_all, vd_h_all = cohen_d_arm(m_h_all, s_h_all, n_h_all, h_pbo[1], h_pbo[2], h_pbo[0])
    # Naive 3-arm sharing same placebo n=35
    naive_arms = [cohen_d_arm(a[1], a[2], a[0], h_pbo[1], h_pbo[2], h_pbo[0]) for a in (h_lp, h_lf, h_comb_arm)]
    r_naive = meta_dl([x[0] for x in naive_arms], [x[1] for x in naive_arms])
    audit_rows.append(["PMC12519440", "41098501", "10.3389/fped.2025.1637284", "Table 1 & Fig 4H", "Huang 2018 triple-counted placebo (n=35 x 3)",
                       "Table 1 enters Huang 2018-1 (38/35), -2 (38/35), -3 (36/35) separately; Fig 4H enters all 3 sharing n=35 placebo (105 vs 35)",
                       f"Combined arm (112 vs 35): Cohen d={d_h_all:.3f} (SE={math.sqrt(vd_h_all):.3f}); naive 3-entry gives effective SE={r_naive['se']:.3f} (~1.42x narrower)",
                       "confirmed_shared_control_triple_counting",
                       "Also Table 1 prints placebo age 7.68+/-2.50 (primary 7.86+/-2.50) and arm 1 SD 2.1 (primary 2.21)."])
    audit_rows.append(["PMC12519440", "41098501", "10.3389/fped.2025.1637284", "Fig 4 caption (H)", "Outcome mislabel: IgG vs IgE",
                       "Fig 4 caption reads '(H) IgG'",
                       "Results text says 'Four studies reported IgE... I2=95.2%'; Huang 2018 (PMC6265750 T4) measured IgE",
                       "confirmed_label_mismatch",
                       "Panel H plots serum IgE, not IgG."])
    add_recalc("PMC12519440", "Fig 4H (Huang subset)", "Huang 2018 naive 3 entries sharing placebo (n=105)", "DL", 3, 217, r_naive, note="triple-counted placebo")
    r_single = {"est": d_h_all, "se": math.sqrt(vd_h_all), "lo": d_h_all - Z975 * math.sqrt(vd_h_all),
                "hi": d_h_all + Z975 * math.sqrt(vd_h_all), "p": z_p_two_sided(d_h_all / math.sqrt(vd_h_all)), "I2": 0.0, "tau2": 0.0}
    add_recalc("PMC12519440", "Fig 4H (Huang subset)", "Huang 2018 combined single entry (112 vs 35)", "Cohen_d", 1, 147, r_single, note="properly combined per Cochrane Table 6.5.a")

    # =========================================================================
    # 4. PMC12812725 (2025, Front Med, Probiotics MA)
    # =========================================================================
    pef_3 = [md_arm(222.98, 61.92, 49, 238.45, 54.17, 56),
             md_arm(75.48, 8.32, 46, 70.65, 7.29, 46),
             md_arm(288.0, 42.0, 94, 216.0, 24.0, 90)]
    pef_2 = [pef_3[0], pef_3[2]]
    pef_smd_3 = [cohen_d_arm(222.98, 61.92, 49, 238.45, 54.17, 56),
                 cohen_d_arm(75.48, 8.32, 46, 70.65, 7.29, 46),
                 cohen_d_arm(288.0, 42.0, 94, 216.0, 24.0, 90)]
    rp3 = meta_dl(*zip(*pef_3))
    rp2 = meta_dl(*zip(*pef_2))
    rps = meta_dl(*zip(*pef_smd_3))
    print(f"\n=== PMC12812725 Fig 4C PEF ===\n  Printed 3-study MD: {rp3['est']:.2f} [{rp3['lo']:.2f}, {rp3['hi']:.2f}], I2={rp3['I2']:.1f}%")
    print(f"  Drop Xia 2022 (L/min only, 2-study MD): {rp2['est']:.2f} [{rp2['lo']:.2f}, {rp2['hi']:.2f}], I2={rp2['I2']:.1f}%")
    print(f"  3-study SMD: {rps['est']:.3f} [{rps['lo']:.3f}, {rps['hi']:.3f}], I2={rps['I2']:.1f}%")
    add_recalc("PMC12812725", "Fig 4C", "PEF as-printed 3 studies (MD, mixed units)", "DL", 3, 381, rp3, note="matches printed 21.01 [-29.40, 71.42], I2=99%")
    add_recalc("PMC12812725", "Fig 4C", "PEF L/min only (drop Xia 2022 75.48 vs 70.65)", "DL", 2, 289, rp2, note="homogeneous units; opposite directions")
    add_recalc("PMC12812725", "Fig 4C", "PEF 3 studies on SMD scale", "DL", 3, 381, rps, note="unit-invariant check")
    audit_rows.append(["PMC12812725", "41561940", "10.3389/fmed.2025.1730100", "Fig 4C (PEF)", "Mixed PEF units in raw MD plot",
                       "Chen 2010 (222.98 vs 238.45), Zhang 2017 (288 vs 216), Xia 2022 (75.48+/-8.32 vs 70.65+/-7.29); MD=21.01 [-29.40, 71.42], I2=99%",
                       f"Drop Xia 2022: MD={rp2['est']:.2f} [{rp2['lo']:.2f}, {rp2['hi']:.2f}], I2={rp2['I2']:.1f}%; 3-study SMD={rps['est']:.3f} [{rps['lo']:.3f}, {rps['hi']:.3f}]",
                       "confirmed_unit_mixing_md",
                       "Xia 2022 values (~75+/-8) are consistent with % predicted, not L/min; full Chinese PDF needed to confirm."])
    audit_rows.append(["PMC12812725", "41561940", "10.3389/fmed.2025.1730100", "Table 2 (GRADE)", "TNF-alpha, IL-4, IFN-gamma labeled MD instead of SMD",
                       "Table 2 header 'MD (95% CI)' lists TNF-a -1.21, IL-4 -0.66, IFN-g 1.78",
                       "Fig 5A-C compute SMD (not MD); Huang 2018 primary Table 4 prints ng/uL and SD>2x mean",
                       "confirmed_label_mismatch_and_skew",
                       "Note: PMC12812725 properly combined Huang 2018's 3 arms (n=112 vs 35), unlike PMC12519440."])

    # =========================================================================
    # 5. PMC10364120 (2023, Front Cell Dev Biol, Exercise MA)
    # =========================================================================
    for loc, item, printed, expected, note in [
        ("Results / Table 3", "HIIT BMI MD & CI", "MD=-0.06, 95% CI=-5.58, -0.66; p=0.96",
         "Point estimate -0.06 lies outside [-5.58, -0.66]", "CI copy-pasted from Aerobic exercise (-3.12 [-5.58, -0.66])."),
        ("Table 3", "Overall BMI MD & CI", "MD=-2.42 (-4.40, 0.44), p=0.02",
         "Symmetric CI around -2.42 is (-4.40, -0.44)", "Dropped minus sign on upper bound."),
        ("Table 4", "HIIT FEV1 & <8 wk FEV1 & PEF CIs", "HIIT: -0.95 (5.83, 3.92); <8wk: 0.85 (1.45, 3.15); PEF: 1.84 (V2.83, 6.51)",
         "(-5.83, 3.92), (-1.45, 3.15), (-2.83, 6.51)", "Dropped minus signs and OCR/typo 'V' for minus."),
    ]:
        audit_rows.append(["PMC10364120", "37492220", "10.3389/fcell.2023.1213878", loc, item, printed, expected, "confirmed_reporting_ci_error", note])

    # =========================================================================
    # 6. PMC10696880 (2023, BMC Pulm Med, Montelukast+FP vs FP)
    # =========================================================================
    # Verify Fig 4A (Cough symptom score, I2=92%) under DL vs REML-HKSJ
    fig4a = [md_arm(0.9, 0.7, 80, 0.9, 0.8, 80),
             md_arm(1.3, 0.6, 35, 1.3, 0.6, 35),
             md_arm(0.8, 0.32, 50, 1.68, 0.41, 50),
             md_arm(0.22, 0.42, 43, 0.64, 0.57, 42),
             md_arm(1.54, 0.75, 45, 2.09, 0.64, 45),
             md_arm(1.1, 0.8, 40, 1.2, 0.7, 40)]
    y4, v4 = zip(*fig4a)
    r4_dl = meta_dl(y4, v4)
    r4_reml = meta_reml(y4, v4)
    r4_hksj = meta_hksj(y4, v4, r4_reml["tau2"])
    add_recalc("PMC10696880", "Fig 4A", "Cough symptom score (6 studies)", "DL", 6, 585, r4_dl, note="matches printed -0.33 [-0.67, 0.00], I2=92%")
    add_recalc("PMC10696880", "Fig 4A", "Cough symptom score (6 studies)", "REML-HKSJ", 6, 585, r4_hksj, note="HKSJ uncertainty check")
    audit_rows.append(["PMC10696880", "38053076", "10.1186/s12890-023-02721-z", "Fig 3A & Fig 5A-B", "Inverted forest-plot axis labels",
                       "Left labeled 'Favours [experimental]', right 'Favours [control]' for RR=1.30 (efficacy) and FEV1% +2.65 / PEF% +3.64",
                       "Higher RR/FEV1%/PEF% favours experimental (right side)",
                       "confirmed_axis_label_inversion",
                       "Visual direction labels reversed; numerical estimates unaffected."])

    # =========================================================================
    # 7. PMC3549681 (2013, J Asthma Allergy, Macrolides)
    # =========================================================================
    audit_rows.append(["PMC3549681", "23345983", "10.2147/JAA.S39034", "Table 2 & Table 3", "Pre-post unpaired SEM pooling (n=40 FEV1, 28 OCS)",
                       "Pools pre vs post means +/- SEM from 6 small studies (n=3 to 12; I2=89.8% FEV1, 82.5% OCS)",
                       "Requires paired change SDs or parallel RCT arm differences; mixes 1979-1993 TAO with azithromycin/roxithromycin",
                       "unit_of_analysis_prepost_sem",
                       "Small-sample pre-post comparisons with SEM cannot establish RCT efficacy."])

    # =========================================================================
    # 8. PMC12384798 (2025, Children, MgSO4) - verify HKSJ math & caveats
    # =========================================================================
    hosp = [(1, 191, 1, 174), (11, 15, 16, 16), (8, 16, 14, 14), (10, 19, 15, 19),
            (42, 65, 63, 66), (215, 231, 238, 245), (178, 409, 194, 407), (6, 50, 6, 50)]
    yh, vh = zip(*(log_rr_arm(*a) for a in hosp))
    rh_dl = meta_dl(yh, vh)
    rh_hk = meta_hksj(yh, vh, rh_dl["tau2"])
    # Nebulized-only sensitivity (exclude IV Ciarallo 1996 & 2000)
    neb_hosp = [hosp[0], hosp[3], hosp[4], hosp[5], hosp[6], hosp[7]]
    yn, vn = zip(*(log_rr_arm(*a) for a in neb_hosp))
    rn_dl = meta_dl(yn, vn)
    rn_hk = meta_hksj(yn, vn, rn_dl["tau2"])
    add_recalc("PMC12384798", "Fig 5", "Hospitalization (all 8: 2 IV + 6 neb)", "DL-HKSJ", 8, 1987, rh_hk, exp_scale=True, note="matches printed 0.79 [0.67, 0.94], I2=69%")
    add_recalc("PMC12384798", "Fig 5", "Hospitalization (nebulized only, 6 studies)", "DL-HKSJ", 6, 1926, rn_hk, exp_scale=True, note="excludes IV Ciarallo 1996/2000")
    audit_rows.append(["PMC12384798", "40868515", "10.3390/children12081064", "Fig 5 (Hospitalization)", "Route mixing (IV + nebulized) & outliers",
                       "Pooled 8 studies RR=0.79 [0.67, 0.94] (HKSJ, I2=69%); Fig 4 Gurkan 1999 SMD=-2.87 (n=10/10); Fig 6 Devi 1997 SMD=-2.07",
                       f"Nebulized-only (6 studies) DL-HKSJ RR={math.exp(rn_hk['est']):.3f} [{math.exp(rn_hk['lo']):.3f}, {math.exp(rn_hk['hi']):.3f}], p={rn_hk['p']:.4g}",
                       "verified_math_clinical_caveat",
                       "HKSJ calculation replicates accurately; separating IV vs nebulized crosses null under HKSJ."])

    # =========================================================================
    # 9. PMC9990504 (2023, J Asthma Allergy, MgSO4 under-5)
    # =========================================================================
    rr_event = (2 / 17) / (3 / 16)
    rr_nonevent = (15 / 17) / (13 / 16)
    rr_sae = (8 / 661) / (26 / 662)
    audit_rows.append(["PMC9990504", "36895494", "10.2147/JAA.S396088", "Results / Fig 2", "IV MgSO4 RR=1.09 direction (non-event vs event)",
                       "2/17 vs 3/16 mechanical ventilation; printed 'not associated with improved respiratory function (RR=1.09, 95%CI: 0.81-1.45)'",
                       f"Non-event RR (no ventilation)={rr_nonevent:.4f}; event RR (ventilation)={rr_event:.4f}; SAE RR (8/661 vs 26/662)={rr_sae:.4f}",
                       "verified_consistent_non_event_framing",
                       "RR=1.09 accurately reflects probability of avoiding mechanical ventilation (15/17 vs 13/16)."])

    # =========================================================================
    # 10. PMC9478312 (2022, Medicine, Sanfu acupoint patching)
    # =========================================================================
    audit_rows.append(["PMC9478312", "36123839", "10.1097/MD.0000000000030445", "Abstract / Results (Fig 4)", "FEV1 MD=1.72 [0.89, 2.65] unit/magnitude anomaly",
                       "Reports FEV1 MD=1.72 (95% CI 0.89-2.65, P<0.001) across 8 pediatric studies (n=800), no unit given",
                       "Typical pediatric FEV1 ~1.3-1.8 L total; +1.72 L impossible (plausibly % predicted or mixed units)",
                       "unresolved_unit_ambiguity",
                       "Forest plot images not hosted in PMC HTML; unit cannot be confirmed without publisher PDF."])

    # =========================================================================
    # 11. PMC8898822 (2022, Front Pediatr, Maternal fish oil) - Good practice check
    # =========================================================================
    fish = [(2, 40, 6, 43), (7, 54, 8, 65), (50, 420, 45, 414), (21, 115, 16, 126), (11, 46, 7, 37),
            (9, 31, 3, 13), (4, 26, 4, 14), (57, 346, 79, 349), (31, 266, 28, 136), (38, 290, 38, 276), (75, 278, 72, 291)]
    yf, vf = zip(*(log_or_arm(*a) for a in fish))
    rf = meta_dl(yf, vf)
    add_recalc("PMC8898822", "Fig 2", "Asthma/wheeze (11 datasets, Berman split)", "DL", 11, 3676, rf, exp_scale=True, note="matches printed OR=0.91 [0.72, 1.14], I2=28%")
    audit_rows.append(["PMC8898822", "35265563", "10.3389/fped.2022.817110", "Fig 2", "3-arm Berman 2016 control split",
                       "Berman 2016a (9/31 vs 3/13) and Berman 2016b (4/26 vs 4/14); total OR=0.91 [0.72, 1.14], I2=28%",
                       f"Recomputed DL OR={math.exp(rf['est']):.3f} [{math.exp(rf['lo']):.3f}, {math.exp(rf['hi']):.3f}], I2={rf['I2']:.1f}%",
                       "verified_consistent_best_practice",
                       "Control arm properly split (13+14=27) without double counting."])

    # =========================================================================
    # 12. PMC10764583 (2024, Biol Trace Elem Res, Zinc MA) - Contrast to PMC8223044
    # =========================================================================
    audit_rows.append(["PMC10764583", "37145255", "10.1007/s12011-023-03690-4", "Fig 2", "Comparison vs PMC8223044 (21 zinc studies)",
                       "Overall SMD=-0.38 [-0.60, -0.17], I2=82.6%; excludes Biltagi 2009 & Ariaee 2016; Andino=-0.52, Bilan=-0.53, AbdulWahab=-0.19, el-Kholy=-1.48",
                       "Independent confirmation of PMC8223044 errors on Andino, Bilan, AbdulWahab, and el-Kholy n=22; minor note: plots Uysalol 2014 as 0.00 (-0.32, 0.32) vs d=-0.214",
                       "verified_consistent_minor_note",
                       "Corroborates Phase 1 PMC8223044 extraction findings; minor Uysalol discrepancy noted."])

    # Write CSVs
    with open(os.path.join(HERE, "phase2_extraction_audit.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pmcid", "pmid", "doi", "locator", "item", "reported", "recomputed_or_primary", "status", "notes"])
        w.writerows(audit_rows)

    with open(os.path.join(HERE, "phase2_recalculated_effects.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pmcid", "locator", "scenario", "estimator", "k_studies", "total_n", "estimate", "ci_low", "ci_high", "I2", "p_value", "notes"])
        w.writerows(recalc_rows)

    print(f"\nWrote {len(audit_rows)} rows to phase2_extraction_audit.csv and {len(recalc_rows)} rows to phase2_recalculated_effects.csv.")


if __name__ == "__main__":
    main()
