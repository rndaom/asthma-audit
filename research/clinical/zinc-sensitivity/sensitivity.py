#!/usr/bin/env python3
"""Independent statistical stress-test of Ghaffari et al. (2021) (PMC8223044, PMID:34221271).

Citation:
  Ghaffari J, Alizadeh-navaei R, Dabaghzadeh A, Ghaffari N.
  "Serum zinc level and children's asthma: A systematic and meta-analysis review article."
  Caspian J Intern Med. 2021;12(3):236-242. doi:10.22088/cjim.12.3.236.

Pure Python 3 standard library implementation (no third-party packages required).
Generates:
  - primary_inputs_audit.csv
  - sensitivity_grid.csv
  - downstream_citations.csv
"""

from __future__ import annotations

import csv
import itertools
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
Z_975 = 1.959963984540054


# ---------------------------------------------------------------------------
# Pure Python 3 stdlib special functions & exact Student-t / chi-square p-values
# ---------------------------------------------------------------------------
def _betacf(a: float, b: float, x: float) -> float:
    max_it = 300
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_it + 1):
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


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = (
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def gammainc_reg_q(a: float, x: float) -> float:
    """Upper regularized incomplete gamma Q(a, x) = P(Chi2 >= 2x) for df = 2a."""
    if x <= 0.0:
        return 1.0
    if x < a + 1.0:
        # Series for P(a, x)
        ap = a
        total = 1.0 / a
        delta = total
        for _ in range(300):
            ap += 1.0
            delta *= x / ap
            total += delta
            if abs(delta) < abs(total) * 1.0e-14:
                break
        p_val = total * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return max(0.0, min(1.0, 1.0 - p_val))
    # Lentz continued fraction for Q(a, x)
    fpmin = 1.0e-300
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / b if abs(b) >= fpmin else 1.0 / fpmin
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
        if abs(delta - 1.0) < 1.0e-14:
            break
    return max(0.0, min(1.0, math.exp(-x + a * math.log(x) - math.lgamma(a)) * h))


def chi2_sf(q: float, df: int) -> float:
    if df <= 0 or q <= 0.0:
        return 1.0
    return gammainc_reg_q(df / 2.0, q / 2.0)


def norm_p_two_sided(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def t_p_two_sided(t_stat: float, df: float) -> float:
    if df <= 0:
        return float("nan")
    x = df / (df + t_stat * t_stat)
    return betainc(df / 2.0, 0.5, x)


def t_crit_975(df: float) -> float:
    """Two-sided 95% Student-t critical value (upper 0.025 tail) via bisection."""
    if df > 1e6:
        return Z_975
    lo, hi = 1.95, 15.0
    if df < 2.0:
        hi = 100.0
    if df < 1.05:
        hi = 20.0
    while t_p_two_sided(hi, df) > 0.05:
        hi *= 2.0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if t_p_two_sided(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def self_check_stats() -> None:
    """Verify exact Student-t critical values and chi-square SF against textbook constants."""
    expected = {
        1: 12.7062047,
        2: 4.3026527,
        5: 2.5705818,
        10: 2.2281389,
        12: 2.1788128,
        13: 2.1603687,
        14: 2.1447867,
        30: 2.0422725,
    }
    for df, ref in expected.items():
        got = t_crit_975(df)
        assert abs(got - ref) < 1e-5, f"t_crit_975({df}): got {got}, expected {ref}"
    assert abs(chi2_sf(3.8414588, 1) - 0.05) < 1e-5
    assert abs(norm_p_two_sided(Z_975) - 0.05) < 1e-7


# ---------------------------------------------------------------------------
# Effect size calculations
# ---------------------------------------------------------------------------
def exact_j(df: int) -> float:
    return math.exp(
        math.lgamma(df / 2.0)
        - math.log(math.sqrt(df / 2.0))
        - math.lgamma((df - 1.0) / 2.0)
    )


def approx_j(df: int) -> float:
    return 1.0 - 3.0 / (4.0 * df - 1.0)


def compute_effect(
    m1: float, s1: float, n1: int, m2: float, s2: float, n2: int, metric: str
) -> Tuple[float, float]:
    """Return (effect, sampling_variance) for case (1) minus control (2)."""
    if metric == "md":
        return m1 - m2, (s1 * s1) / n1 + (s2 * s2) / n2
    df = n1 + n2 - 2
    sp = math.sqrt(((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df)
    d = (m1 - m2) / sp
    vd = (n1 + n2) / (n1 * n2) + (d * d) / (2.0 * (n1 + n2))
    if metric == "cohen_d":
        return d, vd
    if metric == "hedges_g_approx":
        j = approx_j(df)
        return d * j, j * j * vd
    if metric == "hedges_g_exact":
        j = exact_j(df)
        return d * j, j * j * vd
    raise ValueError(f"Unknown metric: {metric}")


def effect_from_printed_ci(est: float, lo: float, hi: float) -> Tuple[float, float]:
    se = (hi - lo) / (2.0 * Z_975)
    return est, se * se


# ---------------------------------------------------------------------------
# Meta-analysis estimators (FE, DL, REML, PM, raw & modified HKSJ, 95% PI)
# ---------------------------------------------------------------------------
def _q_stat(ys: List[float], vs: List[float], tau2: float = 0.0) -> Tuple[float, float]:
    ws = [1.0 / (v + tau2) for v in vs]
    sw = sum(ws)
    mu = sum(w * y for w, y in zip(ws, ys)) / sw
    q = sum(w * (y - mu) ** 2 for w, y in zip(ws, ys))
    return q, mu


def _reml_loglik(ys: List[float], vs: List[float], tau2: float) -> float:
    ws = [1.0 / (v + tau2) for v in vs]
    sw = sum(ws)
    mu = sum(w * y for w, y in zip(ws, ys)) / sw
    return -0.5 * (
        sum(math.log(v + tau2) for v in vs)
        + math.log(sw)
        + sum(w * (y - mu) ** 2 for w, y in zip(ws, ys))
    )


def tau2_dl(ys: List[float], vs: List[float]) -> Tuple[float, float, float]:
    k = len(ys)
    ws = [1.0 / v for v in vs]
    sw = sum(ws)
    sw2 = sum(w * w for w in ws)
    q, _ = _q_stat(ys, vs, 0.0)
    df = k - 1
    c = sw - sw2 / sw
    t2 = max(0.0, (q - df) / c) if c > 0 else 0.0
    i2 = max(0.0, (q - df) / q) * 100.0 if q > 0 and df > 0 else 0.0
    return t2, q, i2


def tau2_reml(ys: List[float], vs: List[float]) -> float:
    if len(ys) < 2:
        return 0.0
    # Grid search to avoid local extrema, then refine with golden-section on [0, upper]
    t2_dl, _, _ = tau2_dl(ys, vs)
    var_y = max(1e-6, sum((y - sum(ys) / len(ys)) ** 2 for y in ys) / max(1, len(ys) - 1))
    upper = max(5.0, 20.0 * max(t2_dl, var_y, max(vs)))
    best_t = 0.0
    best_ll = _reml_loglik(ys, vs, 0.0)
    steps = 400
    for i in range(1, steps + 1):
        # Log-spaced grid plus linear coverage
        t = upper * ((i / steps) ** 2.5)
        ll = _reml_loglik(ys, vs, t)
        if ll > best_ll:
            best_ll = ll
            best_t = t
    # Check derivative at 0 via small step
    if best_t == 0.0:
        eps = 1e-8
        if _reml_loglik(ys, vs, eps) <= best_ll:
            return 0.0
        lo, hi = 0.0, upper * (1.0 / steps) ** 2.5
    else:
        idx_hi = min(upper, best_t * 1.5 + 1e-4)
        idx_lo = max(0.0, best_t * 0.5 - 1e-4)
        lo, hi = idx_lo, idx_hi
    phi = (math.sqrt(5.0) - 1.0) / 2.0
    x1 = hi - phi * (hi - lo)
    x2 = lo + phi * (hi - lo)
    f1 = _reml_loglik(ys, vs, x1)
    f2 = _reml_loglik(ys, vs, x2)
    for _ in range(90):
        if f1 < f2:
            lo = x1
            x1 = x2
            f1 = f2
            x2 = lo + phi * (hi - lo)
            f2 = _reml_loglik(ys, vs, x2)
        else:
            hi = x2
            x2 = x1
            f2 = f1
            x1 = hi - phi * (hi - lo)
            f1 = _reml_loglik(ys, vs, x1)
    t_opt = 0.5 * (lo + hi)
    if _reml_loglik(ys, vs, 0.0) >= _reml_loglik(ys, vs, t_opt):
        return 0.0
    return t_opt


def tau2_pm(ys: List[float], vs: List[float]) -> float:
    k = len(ys)
    if k < 2:
        return 0.0
    df = float(k - 1)
    q0, _ = _q_stat(ys, vs, 0.0)
    if q0 <= df:
        return 0.0
    lo, hi = 0.0, max(1.0, max(vs))
    while _q_stat(ys, vs, hi)[0] > df and hi < 1e9:
        hi *= 2.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if _q_stat(ys, vs, mid)[0] > df:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def pool_all(ys: List[float], vs: List[float]) -> Dict[str, Dict[str, Optional[float]]]:
    k = len(ys)
    t2_dl, q, i2 = tau2_dl(ys, vs)
    q_p = chi2_sf(q, k - 1) if k >= 2 else 1.0
    if k == 1:
        y0, se0 = ys[0], math.sqrt(vs[0])
        base = {
            "est": y0,
            "se": se0,
            "ci_lo": y0 - Z_975 * se0,
            "ci_hi": y0 + Z_975 * se0,
            "p": norm_p_two_sided(y0 / se0),
            "tau2": 0.0,
            "q": 0.0,
            "q_p": 1.0,
            "i2": 0.0,
            "pi_lo": None,
            "pi_hi": None,
            "hk_q": None,
        }
        return {"FE": dict(base)}

    t2_reml = tau2_reml(ys, vs)
    t2_pm = tau2_pm(ys, vs)
    out: Dict[str, Dict[str, Optional[float]]] = {}

    def _wald(t2: float) -> Dict[str, Optional[float]]:
        ws = [1.0 / (v + t2) for v in vs]
        sw = sum(ws)
        mu = sum(w * y for w, y in zip(ws, ys)) / sw
        se = math.sqrt(1.0 / sw)
        pi_lo = pi_hi = None
        if k >= 3:
            t_pi = t_crit_975(k - 2)
            se_pi = math.sqrt(t2 + se * se)
            pi_lo = mu - t_pi * se_pi
            pi_hi = mu + t_pi * se_pi
        return {
            "est": mu,
            "se": se,
            "ci_lo": mu - Z_975 * se,
            "ci_hi": mu + Z_975 * se,
            "p": norm_p_two_sided(mu / se),
            "tau2": t2,
            "q": q,
            "q_p": q_p,
            "i2": i2,
            "pi_lo": pi_lo,
            "pi_hi": pi_hi,
            "hk_q": None,
        }

    def _hksj(t2: float, modified: bool) -> Dict[str, Optional[float]]:
        ws = [1.0 / (v + t2) for v in vs]
        sw = sum(ws)
        mu = sum(w * y for w, y in zip(ws, ys)) / sw
        q_hk = sum(w * (y - mu) ** 2 for w, y in zip(ws, ys)) / (k - 1)
        q_use = max(1.0, q_hk) if modified else q_hk
        se_hk = math.sqrt(q_use / sw)
        tc = t_crit_975(k - 1)
        t_stat = mu / se_hk if se_hk > 0 else float("inf")
        pi_lo = pi_hi = None
        if k >= 3:
            t_pi = t_crit_975(k - 2)
            se_re = math.sqrt(1.0 / sw)
            se_pi = math.sqrt(t2 + se_re * se_re)
            pi_lo = mu - t_pi * se_pi
            pi_hi = mu + t_pi * se_pi
        return {
            "est": mu,
            "se": se_hk,
            "ci_lo": mu - tc * se_hk,
            "ci_hi": mu + tc * se_hk,
            "p": t_p_two_sided(t_stat, k - 1),
            "tau2": t2,
            "q": q,
            "q_p": q_p,
            "i2": i2,
            "pi_lo": pi_lo,
            "pi_hi": pi_hi,
            "hk_q": q_hk,
        }

    out["FE"] = _wald(0.0)
    out["DL"] = _wald(t2_dl)
    out["DL_HKSJ_raw"] = _hksj(t2_dl, False)
    out["DL_HKSJ_mod"] = _hksj(t2_dl, True)
    out["REML"] = _wald(t2_reml)
    out["REML_HKSJ_raw"] = _hksj(t2_reml, False)
    out["REML_HKSJ_mod"] = _hksj(t2_reml, True)
    out["PM"] = _wald(t2_pm)
    out["PM_HKSJ_raw"] = _hksj(t2_pm, False)
    out["PM_HKSJ_mod"] = _hksj(t2_pm, True)
    return out


# ---------------------------------------------------------------------------
# Primary dataset (verified directly from primary PDFs, PMC XMLs, PubMed XMLs)
# ---------------------------------------------------------------------------
# Factor to convert study native unit -> ug/dL:
#   ug/dL -> * 1.0
#   ug/L  -> * 0.1
#   mg/L  -> * 100.0
#   umol/L -> * 6.538  (Zn molar mass = 65.38 g/mol; 1 umol/L = 65.38 ug/L = 6.538 ug/dL)

SERUM_PRINTED_FIG1 = [
    ("Di Toro (1987)", 0.00, -0.61, 0.61),
    ("el-Kholy (1990)", -1.45, -2.04, -0.85),
    ("Kocyigit (2004)", -0.07, -0.54, 0.40),
    ("Ermis (2004)", -0.89, -1.38, -0.39),
    ("Behmanesh (2010)", 0.16, -0.15, 0.47),
    ("Kakarash (2012)", -1.49, -1.93, -1.05),
    ("Ghaffari (2013)", -0.06, -0.27, 0.16),
    ("Bilan (2014)", 1.87, 1.40, 2.35),
    ("Khanbabaee (2014)", -0.51, -0.76, -0.25),
    ("Uysalol (2014)", -0.21, -0.63, 0.20),
    ("Soliman (2014)", -4.87, -5.76, -3.98),
    ("Ariaee (2016)", -0.67, -1.17, -0.17),
    ("Wagdy (2017)", 1.19, 0.57, 1.80),
    ("AbdulWahab (2018)", -0.02, -0.46, 0.41),
    ("Andino (2019)", 11.48, 9.07, 13.89),
]

# Prior-audit (pediatric-reviews) inputs for exact comparison
PRIOR_AUDIT_T1 = {
    "Di Toro (1987)": (22, 16.2, 0.5, 19, 16.2, 0.8),
    "el-Kholy (1990)": (40, 70.3, 13.2, 20, 88.4, 11.0),
    "Kocyigit (2004)": (42, 765.72, 167.16, 30, 775.74, 106.38),
    "Ermis (2004)": (41, 70.6, 8.3, 30, 78.3, 9.2),
    "Behmanesh (2010)": (80, 97.18, 23.59, 80, 93.3, 25.58),  # left swapped in prior audit
    "Ghaffari (2013)": (175, 83.08, 44.96, 165, 85.06, 20.35),
    "Bilan (2014)": (50, 20.12, 10.14, 50, 25.20, 8.95),
    "Khanbabaee (2014)": (150, 70.5, 22.6, 100, 80.9, 16.9),  # left n=150 in prior audit
    "Uysalol (2014)": (46, 0.70, 0.13, 43, 0.73, 0.15),
    "Soliman (2014)": (50, 49.1, 8.5, 30, 95.0, 10.8),
    "Ariaee (2016)": (49, 831.0, 120.0, 24, 910.0, 116.0),
    "Wagdy (2017)": (38, 249.63, 93.97, 17, 148.47, 60.924),
    "AbdulWahab (2018)": (40, 12.69, 1.80, 40, 13.0, 1.52),
}

# Independently verified primary inputs: (n1, m1, s1, n2, m2, s2, unit_factor_to_ug_dl)
# Note: Kakarash (2012) SDs come from secondary table in Xue et al. 2024 (PMC10764583), NOT primary PDF (HTTP 403).
INDEP_SERUM = {
    "Di Toro (1987)": (22, 16.2, 0.5, 19, 16.2, 0.8, 6.538),         # umol/L -> ug/dL (suspected SEM!)
    "el-Kholy (1990)": (22, 70.3, 13.2, 20, 88.4, 11.0, 1.0),        # ug/dL (primary abstract n=22 asthma)
    "Kocyigit (2004)": (42, 765.72, 167.16, 30, 775.74, 106.38, 0.1),# ug/L -> ug/dL (Xue 2024 lists n=44/32)
    "Ermis (2004)": (41, 70.6, 8.3, 30, 78.3, 9.2, 1.0),             # ug/dL (primary PDF Table 2 verified)
    "Behmanesh (2010)": (80, 93.93, 25.58, 80, 97.18, 23.59, 1.0),   # abstract says mg/dL (typo for ug/dL); FIXED ARM SWAP
    "Kakarash (2012)": (50, 70.02, 7.78, 50, 84.04, 10.08, 1.0),     # secondary SDs from Xue 2024 (primary PDF 403)
    "Ghaffari (2013)": (175, 83.08, 44.96, 165, 85.06, 20.35, 1.0),  # primary PDF Table 2 mixes ug/L & ug/dL, N=75/65 vs 175/165
    "Bilan (2014)": (50, 20.12, 10.14, 50, 25.20, 8.95, 1.0),        # primary PDF omits units; values 3-4x below normal
    "Khanbabaee (2014)": (100, 70.5, 22.6, 100, 80.9, 16.9, 1.0),    # ug/dL; primary abstract n=100 asthma (control n=100 via Xue 2024)
    "Uysalol (2014)": (73, 0.70, 0.13, 75, 0.73, 0.15, 100.0),       # wheezing toddlers; primary PMC4286924 n=73/75; unit omitted (mg/L=100x)
    "Soliman (2014)": (50, 49.1, 8.5, 30, 95.0, 10.8, 1.0),          # ug/dL; paywalled MJMR; extreme SMD=-4.87
    "Ariaee (2016)": (49, 831.0, 120.0, 24, 910.0, 116.0, 0.1),      # ug/L -> ug/dL; primary PMC5214679 mean age 35.6 yr (ADULT!)
    "Wagdy (2017)": (38, 249.63, 93.97, 17, 148.47, 60.924, 1.0),    # ug/dL; ZUMJ HTTP 429; abstract says "full-term newborn infants"; 249.63 unphys. high
    "AbdulWahab (2018)": (40, 12.69, 1.80, 40, 13.0, 1.52, 6.538),   # umol/L -> ug/dL; primary PMC5867501 Table 1 (abstract prints 12.78)
}

# Hair zinc (Figure 2)
HAIR_PRINTED_FIG2 = [
    ("Di Toro (1987)", -5.54, -6.92, -4.17),
    ("el-Kholy (1990)", -1.25, -1.83, -0.66),
    ("Razi (2012)", -0.65, -1.05, -0.25),
]
INDEP_HAIR = {
    "Di Toro (1987)": (22, 100.0, 8.0, 19, 147.0, 9.0),
    "el-Kholy (1990)": (22, 167.5, 23.0, 20, 194.5, 18.6),
    "Razi (2012)": (65, 162.43, 91.52, 65, 236.38, 126.44),
}


def fmt(x: Optional[float], digits: int = 4) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return ""
    return f"{x:.{digits}f}"


def crosses_zero(lo: Optional[float], hi: Optional[float]) -> bool:
    return lo is not None and hi is not None and lo <= 0.0 <= hi


def is_sig(p: Optional[float]) -> bool:
    return p is not None and not math.isnan(p) and p < 0.05


def write_primary_inputs_audit() -> int:
    cols = [
        "section", "study_label", "ref_num_pmc8223044", "identifiers", "design",
        "population_age", "eligibility_flag", "primary_access_status", "primary_locator",
        "parametric_format", "sd_vs_se_flag", "unit_primary", "unit_pmc8223044",
        "n_case_primary", "n_ctrl_primary", "val_case_primary", "val_ctrl_primary",
        "n_case_pmc8223044", "n_ctrl_pmc8223044", "val_case_pmc8223044", "val_ctrl_pmc8223044",
        "fig_smd_printed", "prior_audit_entered", "indep_cohen_d", "indep_hedges_g_exact",
        "discrepancy_summary", "source_url",
    ]
    rows = [
        ["Fig1_Serum", "Di Toro (1987)", "20", "PMID:3630679; DOI:10.1111/j.1651-2227.1987.tb10530.x",
         "Case-control", "2-14 yr (43 atopic: 22 asthma + 21 eczema; 19 healthy)", "ok_asthma_subgroup_unverified_in_abstract",
         "abstract_only_paywalled", "PubMed abstract (full text paywalled)", "mean_plus_minus_error",
         "suspected_sem_as_sd (0.5/0.8 umol/L too small; Xue 2024 lists SD 0.11/0.23 mg/L = 1.68/3.52 umol/L)",
         "not_in_abstract (umol/L in Table 1)", "umol/L",
         "22", "19", "NS (no diff in abstract)", "NS (no diff in abstract)",
         "22", "19", "16.2+/-0.5", "16.2+/-0.8", "0.00 (-0.61, 0.61)", "22/19: 16.2+/-0.5 vs 16.2+/-0.8",
         "0.0000", "0.0000", "Serum zinc matches null; suspected SEM entered as SD (if SEM, SE->SD gives wider CI).",
         "https://pubmed.ncbi.nlm.nih.gov/3630679/"],
        ["Fig1_Serum", "el-Kholy (1990)", "16", "PMID:2134100",
         "Case-control", "2-12 yr (22 asthma + 18 atopic dermatitis; 20 healthy)", "ok_asthma_subgroup",
         "abstract_verified_fulltext_unavailable", "PubMed abstract", "mean_plus_minus_sd",
         "appears_sd (abstract t=-4.80, p<0.001 matches)", "ug/100 mL (= ug/dL)", "ug/dL",
         "22", "20", "70.3+/-13.2", "88.4+/-11.0",
         "40", "20", "70.3+/-13.2", "88.4+/-11.0", "-1.45 (-2.04, -0.85)", "fixed n=22/20",
         "-1.4781", "-1.4502", "PMC8223044 inflated asthma n from 22 to 40 (total allergic incl. 18 atopic dermatitis).",
         "https://pubmed.ncbi.nlm.nih.gov/2134100/"],
        ["Fig1_Serum", "Kocyigit (2004)", "15", "PMID:14742898; DOI:10.1385/BTER:97:1:31",
         "Case-control", "2-14 yr (childhood asthma)", "ok_pediatric_asthma",
         "abstract_only_paywalled", "PubMed abstract (no numbers in abstract); Xue 2024 Table 1", "mean_plus_minus_sd",
         "appears_sd (consistent with p>0.05)", "plasma Zn (not in abstract)", "ug/L",
         "42 (44 in Xue 2024)", "30 (32 in Xue 2024)", "unverified_paywalled (Xue: 76.57+/-16.72 ug/dL)", "unverified_paywalled (Xue: 77.55+/-10.64 ug/dL)",
         "42", "30", "765.72+/-167.16", "775.74+/-106.38", "-0.07 (-0.54, 0.40)", "42/30: 765.72+/-167.16 vs 775.74+/-106.38",
         "-0.0691", "-0.0683", "Paywalled primary; plasma vs serum; Xue 2024 lists n=44/32 and 76.57 vs 77.55 ug/dL (10x unit scaling; d=-0.068 unchanged).",
         "https://pubmed.ncbi.nlm.nih.gov/14742898/"],
        ["Fig1_Serum", "Ermis (2004)", "18", "DOI:10.29333/ejgm/81766",
         "Case-control", "Mean 7.6+/-1.8 yr (stable bronchial asthma)", "ok_pediatric_asthma",
         "fulltext_pdf_verified", "EJGM PDF p.5 Table 2", "mean_plus_minus_sd",
         "confirmed_sd (Table 2 header 'mean (SD)')", "ug/dL", "ug/dL",
         "41", "30", "70.6+/-8.3", "78.3+/-9.2",
         "41", "30", "70.6+/-8.3", "78.3+/-9.2", "-0.89 (-1.38, -0.39)", "41/30: 70.6+/-8.3 vs 78.3+/-9.2",
         "-0.8861", "-0.8764", "Exact match on serum zinc. Note: Mg row in primary Table 2 prints p<0.01 while abstract states NS.",
         "https://www.ejgm.co.uk/download/trace-elements-status-in-children-with-bronchial-asthma-6449.pdf"],
        ["Fig1_Serum", "Behmanesh (2010)", "25", "DOI:10.22038/mjms.2010.5371",
         "Case-control", "Mean 6.1 vs 5.3 yr (pediatric asthma)", "ok_pediatric_asthma",
         "fulltext_pdf_verified", "MJMS PDF p.242 Table 3 & Persian/English Abstract", "mean_plus_minus_sd",
         "confirmed_sd", "mg/dl (typo for ug/dL)", "ug/dL",
         "80", "80", "93.93+/-25.58 (abs); 93.3+/-25.58 (Table 3)", "97.18+/-23.59",
         "80", "80", "97.18+/-23.59", "93.3+/-25.58", "+0.16 (-0.15, 0.47)", "80/80: 97.18+/-23.59 vs 93.3+/-25.58 (SWAPPED!)",
         "-0.1321", "-0.1315", "NEW ERROR: PMC8223044 SWAPPED asthma and control arms (+0.16 vs true -0.132 abstract / -0.158 Table 3). Abstract 93.93 matches printed p=0.406 (t=-0.835, p=0.4035).",
         "https://mjms.mums.ac.ir/article_5371_78719f11fa2df9917de3110133506521.pdf"],
        ["Fig1_Serum", "Kakarash (2012)", "22", "Iraqi Postgrad Med J 2012;11(Suppl):698-703",
         "Case-control", "1-12 yr (bronchial asthma)", "ok_pediatric_asthma",
         "abstract_only_pdf_403", "IPMJ landing page (PDF 403); SDs from Xue 2024 Table 1", "mean_plus_minus_sd_unverified",
         "unverified_primary (Xue 2024 SDs: 7.78/10.08 imply t=-7.79)", "unverified_primary (ug/dL in Table 1)", "ug/dL",
         "50", "50", "70.02 (SD unverified; Xue: 7.78)", "84.04 (SD unverified; Xue: 10.08)",
         "50", "50", "70.02 (no SD)", "84.04 (no SD)", "-1.49 (-1.93, -1.05)", "kept digitized -1.49",
         "-1.5571", "-1.5452", "Table 1 omits SDs; Fig 1 plots -1.49 (-1.93, -1.05) which differs slightly from Xue 2024 SDs (-1.557).",
         "https://www.ipmj.org/journal/vol11/iss0/16/"],
        ["Fig1_Serum", "Ghaffari (2013)", "21", "ZJRMS 2013;15(9):27-30 (e92851)",
         "Case-control", "3-19 yr (mild persistent asthma; mean 10.3/11.4 yr)", "ok_pediatric_asthma_primary_n_mismatch",
         "fulltext_pdf_verified", "ZJRMS PDF p.28 Tables 1-4", "mean_plus_minus_sd",
         "confirmed_sd_skewed (male asthma SD=72.01 vs female 15.44)", "Methods ug/L; Table 2 ug/dl", "ug/dL",
         "175 (Table 2 hdr N=75)", "165 (Table 2 hdr N=65)", "83.08+/-44.96", "85.06+/-20.35",
         "175", "165", "83.08+/-44.96", "85.06+/-20.35", "-0.06 (-0.27, 0.16)", "175/165: 83.08+/-44.96 vs 85.06+/-20.35",
         "-0.0563", "-0.0562", "Primary Table 2 hdr prints N=75/65 (Welch p=0.732 matches abstract p=0.732) vs Table 1 n=175/165 (p=0.597); Methods states ug/L while Table 2 prints ug/dl. Note: first author J. Ghaffari also authored this review (routine in SR/MAs; focus is on the verifiable N/unit discrepancies).",
         "https://brieflands.com/journals/zjrms/articles/92851.pdf"],
        ["Fig1_Serum", "Bilan (2014)", "17", "Int J Curr Res Aca Rev 2014;2(8):266-273",
         "Case-control", "Mean 5.68/5.12 yr (2-18 yr; asthma)", "ok_pediatric_asthma_unit_anomaly",
         "fulltext_pdf_verified", "IJCRAR PDF pp.266-270 + Fig II", "mean_plus_minus_sd",
         "confirmed_sd (Fig II 95% CI half-width ~2.88/2.54 matches SD 10.14/8.95)", "MISSING in entire PDF (values 20-25 ~3-4x low for ug/dL)", "ug/dL (unverified assumption)",
         "50", "50", "20.12+/-10.14", "25.20+/-8.95",
         "50", "50", "20.12+/-10.14", "25.20+/-8.95", "+1.87 (1.40, 2.35)", "fixed -> -0.531",
         "-0.5312", "-0.5271", "MAJOR ERROR: PMC8223044 Fig 1 plots +1.87 instead of -0.531. Wrong citation in PMC8223044 (Int J Curr Res Rev pp.266-173). Primary PDF has NO units.",
         "https://www.ijcrar.com/vol-2-8/Nemat%20Bilan,%20et%20al.pdf"],
        ["Fig1_Serum", "Khanbabaee (2014)", "19", "PMID:23312452; DOI:10.1016/j.aller.2012.07.008",
         "Case-control", "3-149 mo (pediatric asthma)", "ok_pediatric_asthma",
         "abstract_only_paywalled", "PubMed abstract (control n unstated; Xue 2024 lists n=100)", "mean_plus_minus_sd",
         "appears_sd (abstract t=-3.69, p<0.001 matches)", "ug/dL", "ug/dL",
         "100", "unverified (Xue 2024: 100)", "70.5+/-22.6", "80.9+/-16.9",
         "150", "100", "70.5+/-22.6", "80.9+/-16.9", "-0.51 (-0.76, -0.25)", "left n=150/100",
         "-0.5212", "-0.5192", "PMC8223044 inflated asthma n from 100 to 150 (Xue 2024 confirms 100/100). Control n needs paywalled full text.",
         "https://pubmed.ncbi.nlm.nih.gov/23312452/"],
        ["Fig1_Serum", "Uysalol (2014)", "27", "PMID:25318349; PMC4286924",
         "Cross-sectional", "3-24 mo (mean 17.5/18.1 mo; WHEEZING, not asthma)", "exclude_wheezing_toddlers",
         "fulltext_xml_verified", "PMC4286924 XML Tables 1-2", "mean_plus_minus_sd",
         "confirmed_sd", "MISSING in Table 2 (0.70/0.73 = mg/L = 70/73 ug/dL)", "MISSING in Table 1",
         "73", "75", "0.70+/-0.13", "0.73+/-0.15",
         "46", "43", "0.70+/-0.13", "0.73+/-0.15", "-0.21 (-0.63, 0.20)", "fixed n=73/75",
         "-0.2135", "-0.2124", "PMC8223044 copied MALE counts (46/43) from Table 1 instead of total N (73/75). Discussion calls p=0.07 'significantly lower'. Toddlers with wheezing, not confirmed asthma.",
         "https://pmc.ncbi.nlm.nih.gov/articles/PMC4286924/"],
        ["Fig1_Serum", "Soliman (2014)", "24", "MJMR 2014;25:132-140",
         "Case-control", "3-12 yr (bronchial asthma)", "ok_pediatric_asthma_extreme_outlier",
         "unverified_not_online", "No OA/PubMed/CrossRef record retrieved", "unverified",
         "extreme_outlier (SMD=-4.87, t=-21.1; suspected SEM/error/selection)", "unverified (ug/dL in Table 1)", "ug/dL",
         "unverified", "unverified", "unverified", "unverified",
         "50", "30", "49.1+/-8.5", "95.0+/-10.8", "-4.87 (-5.76, -3.98)", "50/30: 49.1+/-8.5 vs 95.0+/-10.8",
         "-4.8708", "-4.8235", "Extreme -4.87 SD gap (almost zero group overlap). Unverifiable without MJMR PDF. Excluded from Xue 2024.",
         "https://pmc.ncbi.nlm.nih.gov/articles/PMC8223044/"],
        ["Fig1_Serum", "Ariaee (2016)", "4", "PMID:28070530; PMC5214679",
         "Case-control", "10-50 yr (mean 35.6+/-10 vs 37.3+/-11 yr — ADULTS)", "exclude_adult_cohort",
         "fulltext_html_verified", "PMC5214679 HTML Tables 1-2 & Results", "mean_plus_minus_sd",
         "confirmed_sd", "ug/L", "ug/L",
         "49", "24", "831+/-120", "910+/-116",
         "49", "24", "831+/-120", "910+/-116", "-0.67 (-1.17, -0.17)", "excluded as mixed 10-50 yr",
         "-0.6656", "-0.6585", "Adult cohort (mean ~36 yr) pooled in pediatric MA. Primary Table 1 swaps F counts across cols; Zn text pastes Cu values (1001.9/993.7); PMC8223044 Table 1 prints p=0.001 vs actual t=-2.67, p=0.009.",
         "https://pmc.ncbi.nlm.nih.gov/articles/PMC5214679/"],
        ["Fig1_Serum", "Wagdy / Elsayed (2017)", "23", "DOI:10.21608/zumj.2017.4688",
         "Case-control", "Table 1: 24-101 mo; OpenAlex abs: '38 full-term newborn infants'", "exclude_age_and_unit_anomaly",
         "abstract_only_pdf_429", "OpenAlex abstract (ZUMJ PDF returned HTTP 429)", "unverified_primary",
         "unverified_primary (249.63 ug/dL is 2.5-3x normal; Non-AAS per Xue 2024)", "unverified_primary (ug/dL in Table 1)", "ug/dL",
         "38", "17", "unverified_pdf_429", "unverified_pdf_429",
         "38", "17", "249.63+/-93.97", "148.47+/-60.924", "+1.19 (0.57, 1.80)", "38/17: 249.63+/-93.97 vs 148.47+/-60.924",
         "+1.1869", "+1.1700", "Extreme positive outlier (+1.19); values 2.5-3x normal serum Zn (70-100 ug/dL); abstract states 'full-term newborn infants' vs Table 1 '24-101 months'.",
         "https://doi.org/10.21608/zumj.2017.4688"],
        ["Fig1_Serum", "AbdulWahab (2018)", "14", "PMID:29547507; PMC5867501; DOI:10.3390/children5030042",
         "Cross-sectional", "7-14 yr (school children, Qatar)", "ok_pediatric_asthma",
         "fulltext_xml_verified", "PMC5867501 XML Table 1 & Abstract", "mean_plus_minus_sd",
         "confirmed_sd", "umol/L (non-fasting)", "umol/L",
         "40", "40", "12.69+/-1.80 (Table 1); 12.78+/-1.8 (abs)", "13.0+/-1.52",
         "40", "40", "12.69+/-1.80", "13.0+/-1.52", "-0.02 (-0.46, 0.41)", "fixed -> -0.186 (Table 1)",
         "-0.1861", "-0.1843", "Fig 1 plots -0.02 (matches typo 12.96 transposed from 12.69) vs true -0.186 (Table 1) / -0.132 (Abstract 12.78). PubMed record has wrong DOI (10.1136/pgmj.52.605.148). Primary abs also prints uncontrolled Zn '3.62' (missing leading '1').",
         "https://pmc.ncbi.nlm.nih.gov/articles/PMC5867501/"],
        ["Fig1_Serum", "Andino (2019)", "26", "PMID:30380955; DOI:10.1080/02770903.2018.1531992",
         "Cross-sectional case-control", "8-18 yr (moderate-severe asthma; N=24 TOTAL)", "exclude_median_only_and_n_error",
         "abstract_only_paywalled", "PubMed abstract", "MEDIAN_NOT_MEAN (no IQR/SD in abstract)",
         "no_sd_reported (Xue 2024 imputed SD = mean/3)", "not_in_abstract (ug/L in Table 1)", "ug/L",
         "24 TOTAL enrolled", "subset of 24 (exact split paywalled)", "median lower (p=0.0111)", "median higher",
         "24", "2", "759 (no SD)", "910 (no SD)", "+11.48 (9.07, 13.89)", "dropped",
         "NA (median/no SD)", "NA (median/no SD)", "MAJOR ERROR: sign flip (759<910), implausible +11.48 SMD, total N=24 confused with asthma n=24 and control n=2, and MEDIAN pooled as mean/SD.",
         "https://pubmed.ncbi.nlm.nih.gov/30380955/"],
        ["Fig2_Hair", "Di Toro (1987)", "20", "PMID:3630679; DOI:10.1111/j.1651-2227.1987.tb10530.x",
         "Case-control", "2-14 yr (43 atopic: 22 asthma + 21 eczema; 19 healthy)", "ok_asthma_subgroup_unverified",
         "abstract_only_paywalled", "PubMed abstract", "mean_plus_minus_error",
         "HIGH_PROB_SEM_AS_SD (as SD t=-17.7, p=3.8e-70 vs printed p<0.05; as SEM t=-3.92, p=9e-5)", "ug/g", "ug/g",
         "43 allergic (22 asthma)", "19", "99+/-6 (allergic; Table 2: 100+/-8)", "147+/-9",
         "22", "19", "100+/-8", "147+/-9", "-5.54 (-6.92, -4.17)", "dropped",
         "-5.5449 (if SD) / -1.2265 (if SEM)", "-5.4376 (if SD) / -1.2028 (if SEM)", "Suspected SEM entered as SD. Converting 8/9 as SEM -> SD=37.5/39.2 changes SMD from -5.54 to -1.23.",
         "https://pubmed.ncbi.nlm.nih.gov/3630679/"],
        ["Fig2_Hair", "el-Kholy (1990)", "16", "PMID:2134100",
         "Case-control", "2-12 yr (22 asthma; 20 healthy)", "ok_pediatric_asthma",
         "abstract_verified_fulltext_unavailable", "PubMed abstract", "mean_plus_minus_sd",
         "appears_sd", "ug/g", "ug/gm",
         "22", "20", "167.5+/-23.0", "194.5+/-18.6",
         "40", "20", "167.5+/-23.0", "194.5+/-18.6", "-1.25 (-1.83, -0.66)", "fixed n=22/20",
         "-1.2810", "-1.2568", "PMC8223044 inflated asthma n from 22 to 40 (included 18 atopic dermatitis).",
         "https://pubmed.ncbi.nlm.nih.gov/2134100/"],
        ["Fig2_Hair", "Razi (2012)", "29", "PMID:22949381; DOI:10.1002/ppul.22628",
         "Case-control", "Mean 35.5+/-16.3 mo (RECURRENT WHEEZING, not asthma)", "exclude_wheezing_not_asthma",
         "abstract_only_paywalled", "PubMed abstract", "mean_plus_minus_sd",
         "appears_sd (wide SD reflects possible skewness)", "ug/g", "ug/gr",
         "65", "65", "162.43+/-91.52", "236.38+/-126.44",
         "65", "65", "162.43+/-91.52", "236.38+/-126.44", "-0.65 (-1.05, -0.25)", "kept in k=2 hair",
         "-0.6698", "-0.6658", "Exact numeric match, but population is recurrent wheezing (~3 yr), not confirmed asthma; SD/mean ratio >0.53 suggests right-skew.",
         "https://pubmed.ncbi.nlm.nih.gov/22949381/"],
        ["Table2_NotPooled", "Carneiro (2011) [Nail]", "28", "PMID:21607705; DOI:10.1007/s12011-011-9080-3",
         "Cross-sectional", "12-18 yr (nail Zn; N=165 total)", "not_pooled",
         "abstract_only_paywalled", "PubMed abstract", "proportion_above_cutoff",
         "not_applicable", "ug/g", "ug/gr",
         "40", "125", "unverified_in_abstract", "unverified_in_abstract",
         "40", "125", ">143.71 in 82%", ">143.71 in 95.2%", "not_pooled", "not_pooled",
         "NA", "NA", "Omitted from forest plot (binary threshold reported, not mean/SD).",
         "https://pubmed.ncbi.nlm.nih.gov/21607705/"],
        ["Table2_NotPooled", "Tahan (2006) [Hair]", "30", "PMID:16703575; DOI:10.1002/ppul.20413",
         "Case-control", "1-3 yr (INFANTILE WHEEZING)", "not_pooled_wheezing",
         "abstract_only_paywalled", "PubMed abstract", "RANGE_ONLY (no mean/SD/median)",
         "not_applicable", "ug/g", "ug/gr",
         "34", "14", "lower (p<0.001)", "higher",
         "34", "14", "4-85 (range)", "111-175 (range)", "not_pooled", "not_pooled",
         "NA", "NA", "Range-only non-parametric format; properly omitted from Fig 2.",
         "https://pubmed.ncbi.nlm.nih.gov/16703575/"],
        ["Text_NotPooled", "Arik Yilmaz (2011) [RBC]", "8", "PMID:21815275; DOI:10.1002/ppul.21501",
         "Case-control", "8-164 mo (erythrocyte Zn)", "not_pooled",
         "abstract_only_paywalled", "PubMed abstract", "mean_plus_minus_sd",
         "appears_sd", "ug/dL", "ug/dL",
         "67", "45", "1215.8+/-145.1", "1206.9+/-119.5",
         "67", "45", "1215.8+/-145.1", "1206.9+/-119.5", "not_pooled", "not_pooled",
         "+0.0658", "+0.0653", "Exact match; null overall (p=0.472), lower only in hospitalized attack subgroup.",
         "https://pubmed.ncbi.nlm.nih.gov/21815275/"],
        ["Table3_Supp", "Ghaffari (2014)", "9", "PMID:24960516 (EMHJ 2014;20(6):391-396)",
         "RCT (double-blind, placebo)", "5-15 yr (on inhaled steroids; Zn-deficient baseline)", "analyzed_n_mismatch",
         "abstract_verified_emhj_404", "PubMed abstract", "mean_plus_minus_sd",
         "confirmed_sd", "ug/dL", "ug/dL",
         "144", "140", "baseline 61.8+/-7.3; post 129+/-20.4", "baseline 60.9+/-4.3; post 63+/-8.6",
         "155", "145", "50 mg/day x 8 wk", "only asthma tx", "not_pooled", "not_pooled",
         "NA", "NA", "Table 3 lists n=155/145 (300) vs abstract n=144/140 (284 analyzed); omits 'placebo' label in Table 3. Note: first author J. Ghaffari also authored this review (routine in SR/MAs; focus is on the verifiable denominator discrepancy).",
         "https://pubmed.ncbi.nlm.nih.gov/24960516/"],
        ["Table3_Supp", "Rerksuppaphol (2016)", "31", "PMID:28058103; PMC5178847",
         "RCT (double-blind, placebo)", "2-16 yr (hospitalized acute asthma)", "ok_acute_exacerbation",
         "fulltext_xml_verified", "PMC5178847 XML Abstract & Table 3", "mean_plus_minus_sd",
         "confirmed_sd", "mg/dL (typo for ug/dL)", "unspecified",
         "21", "21", "30 mg/d elem Zn; PRAM 24h p=0.015, 48h p=0.042, 96h p=0.693", "placebo",
         "21", "21", "30 mg/d; Zn 63.8+/-17.4", "placebo (Pv=0.693)", "not_pooled", "not_pooled",
         "NA", "NA", "PMC8223044 lists overall admission Zn (63.8+/-17.4) inside Intervention column and prints only the 96h null p=0.693 (when n fell to 15 vs 14).",
         "https://pmc.ncbi.nlm.nih.gov/articles/PMC5178847/"],
        ["Table3_Supp", "Biltagi (2009) [RETRACTED]", "32", "PMID:19154523; retracted PMID:22970440",
         "RCT (crossover, multi-supplement)", "7-10 yr (moderate persistent asthma)", "RETRACTED_2012_UNFLAGGED",
         "abstract_verified_retracted", "PubMed abstract + retraction notice PMID:22970440", "unknown_retracted",
         "retracted_trial", "not_stated", "not_stated",
         "60", "self-controlled", "omega-3 + VitC + Zn (single & combined); p<0.001", "placebo phase",
         "76", "asthma control group", "15 mg/day Zn", "asthma control group", "not_pooled", "not_pooled",
         "NA", "NA", "RETRACTED in Acta Paediatr 2012;101(8):891 (9 yr before PMC8223044) with zero disclosure. Table 3 also lists n=76 vs abstract n=60 completed.",
         "https://pubmed.ncbi.nlm.nih.gov/22970440/"],
    ]
    out_path = HERE / "primary_inputs_audit.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
    return len(rows)


def build_data(
    src: Dict[str, Tuple[float, ...]],
    include: List[str],
    metric: str,
    overrides: Optional[Dict[str, Tuple[float, ...]]] = None,
) -> Tuple[List[str], List[float], List[float], int]:
    overrides = overrides or {}
    labels, ys, vs = [], [], []
    total_n = 0
    for lbl in include:
        tup = overrides.get(lbl, src[lbl])
        if len(tup) == 6:
            n1, m1, s1, n2, m2, s2 = tup
            factor = 1.0
        else:
            n1, m1, s1, n2, m2, s2, factor = tup
        n1_i, n2_i = int(n1), int(n2)
        if metric == "md":
            y, v = compute_effect(m1 * factor, s1 * factor, n1_i, m2 * factor, s2 * factor, n2_i, "md")
        else:
            y, v = compute_effect(m1, s1, n1_i, m2, s2, n2_i, metric)
        labels.append(lbl)
        ys.append(y)
        vs.append(v)
        total_n += n1_i + n2_i
    return labels, ys, vs, total_n


def write_sensitivity_grid() -> Tuple[int, List[Dict[str, str]]]:
    cols = [
        "group", "scenario_id", "scenario_label", "metric", "k", "total_n",
        "estimator", "est", "se", "ci_lo", "ci_hi", "p_value",
        "tau2", "q", "q_p", "i2_pct", "hk_q", "pi_lo", "pi_hi",
        "crosses_zero", "dl_sig_but_this_crosses_zero", "dl_sig_but_pi_crosses_zero", "notes",
    ]
    all_rows: List[Dict[str, str]] = []

    def add_scenario(
        group: str, sid: str, slabel: str, metric: str,
        ys: List[float], vs: List[float], total_n: Optional[int], note: str
    ) -> None:
        res = pool_all(ys, vs)
        dl_sig = is_sig(res["DL"]["p"]) if "DL" in res else False
        for est_name, d in res.items():
            cz = crosses_zero(d["ci_lo"], d["ci_hi"])
            pi_cz = crosses_zero(d["pi_lo"], d["pi_hi"])
            row = {
                "group": group,
                "scenario_id": sid,
                "scenario_label": slabel,
                "metric": metric,
                "k": str(len(ys)),
                "total_n": "" if total_n is None else str(total_n),
                "estimator": est_name,
                "est": fmt(d["est"], 4),
                "se": fmt(d["se"], 4),
                "ci_lo": fmt(d["ci_lo"], 4),
                "ci_hi": fmt(d["ci_hi"], 4),
                "p_value": f"{d['p']:.5g}" if d["p"] is not None else "",
                "tau2": fmt(d["tau2"], 4),
                "q": fmt(d["q"], 3),
                "q_p": f"{d['q_p']:.4g}" if d["q_p"] is not None else "",
                "i2_pct": fmt(d["i2"], 1),
                "hk_q": fmt(d["hk_q"], 4),
                "pi_lo": fmt(d["pi_lo"], 4),
                "pi_hi": fmt(d["pi_hi"], 4),
                "crosses_zero": "YES" if cz else "NO",
                "dl_sig_but_this_crosses_zero": "YES" if (dl_sig and cz) else "NO",
                "dl_sig_but_pi_crosses_zero": "YES" if (dl_sig and pi_cz) else "NO",
                "notes": note,
            }
            all_rows.append(row)

    # 1. As-printed Figure 1 (digitized)
    y_pr = [x[1] for x in SERUM_PRINTED_FIG1]
    v_pr = [effect_from_printed_ci(x[1], x[2], x[3])[1] for x in SERUM_PRINTED_FIG1]
    add_scenario("serum_printed", "S01_as_printed_fig1", "As-printed PMC8223044 Fig 1 (15 studies, digitized CIs)",
                 "printed_smd", y_pr, v_pr, None, "Reproduces printed DL -0.09 (-0.66, 0.48), I2=96.1%")

    # 2. Prior-audit replication scenarios (Cohen's d, with Behmanesh still swapped & Khanbabaee n=150)
    prior_order_13 = [k for k in PRIOR_AUDIT_T1.keys()]
    kak_y, kak_v = effect_from_printed_ci(-1.49, -1.93, -1.05)

    def prior_set(ov=None, excl=()):
        _, ys, vs, tn = build_data(PRIOR_AUDIT_T1, [k for k in prior_order_13 if k not in excl], "cohen_d", ov)
        if "Kakarash (2012)" not in excl:
            ys.append(kak_y); vs.append(kak_v); tn += 100
        return ys, vs, tn

    ys, vs, tn = prior_set()
    add_scenario("prior_audit_repl", "S02_prior_fix_bilan_drop_andino", "Prior audit: fix Bilan+AbdulWahab, drop Andino (Behmanesh swapped, k=14)",
                 "cohen_d", ys, vs, tn, "Reproduces prior headline DL -0.628, p=0.0034")
    ov_prior = {"el-Kholy (1990)": (22, 70.3, 13.2, 20, 88.4, 11.0), "Uysalol (2014)": (73, 0.70, 0.13, 75, 0.73, 0.15)}
    ys, vs, tn = prior_set(ov_prior)
    add_scenario("prior_audit_repl", "S03_prior_fix_denom", "Prior audit: + fix el-Kholy & Uysalol n (k=14)",
                 "cohen_d", ys, vs, tn, "Reproduces prior DL -0.625, p=0.0029")
    ys, vs, tn = prior_set(ov_prior, ("Ariaee (2016)",))
    add_scenario("prior_audit_repl", "S04_prior_drop_ariaee", "Prior audit: - Ariaee adult cohort (k=13)",
                 "cohen_d", ys, vs, tn, "Reproduces prior DL -0.625, p=0.0050")
    ys, vs, tn = prior_set(ov_prior, ("Ariaee (2016)", "Soliman (2014)", "Wagdy (2017)", "Kakarash (2012)"))
    add_scenario("prior_audit_repl", "S05_prior_drop_sol_wag_kak", "Prior audit: - Ariaee, Soliman, Wagdy, Kakarash (k=10)",
                 "cohen_d", ys, vs, tn, "Reproduces prior headline DL -0.330, p=0.0061")

    # 3. Independent full correction scenarios across Cohen's d, Hedges' g (approx & exact)
    indep_all_14 = list(INDEP_SERUM.keys())
    indep_no_ariaee_13 = [k for k in indep_all_14 if k != "Ariaee (2016)"]
    indep_ped_asthma_12 = [k for k in indep_no_ariaee_13 if k != "Uysalol (2014)"]
    indep_no_kak_11 = [k for k in indep_ped_asthma_12 if k != "Kakarash (2012)"]
    indep_no_sol_wag_kak_9 = [k for k in indep_no_kak_11 if k not in ("Soliman (2014)", "Wagdy (2017)")]
    indep_no_bilan_8 = [k for k in indep_no_sol_wag_kak_9 if k != "Bilan (2014)"]
    indep_no_ditoro_11 = [k for k in indep_ped_asthma_12 if k != "Di Toro (1987)"]
    indep_verified_abs_7 = [
        "el-Kholy (1990)", "Ermis (2004)", "Behmanesh (2010)",
        "Ghaffari (2013)", "Bilan (2014)", "Khanbabaee (2014)", "AbdulWahab (2018)",
    ]
    indep_verified_abs_no_bilan_6 = [k for k in indep_verified_abs_7 if k != "Bilan (2014)"]
    indep_verified_abs_no_khan_6 = [k for k in indep_verified_abs_7 if k != "Khanbabaee (2014)"]
    indep_oa_fulltext_5 = ["Ermis (2004)", "Behmanesh (2010)", "Ghaffari (2013)", "Bilan (2014)", "AbdulWahab (2018)"]
    indep_oa_fulltext_no_bilan_4 = [k for k in indep_oa_fulltext_5 if k != "Bilan (2014)"]
    indep_no_selfcite_8 = [k for k in indep_no_sol_wag_kak_9 if k != "Ghaffari (2013)"]
    indep_no_selfcite_no_bilan_7 = [k for k in indep_no_bilan_8 if k != "Ghaffari (2013)"]
    indep_no_ditoro_no_sol_wag_kak_8 = [k for k in indep_no_sol_wag_kak_9 if k != "Di Toro (1987)"]
    indep_strict_no_bilan_no_ditoro_7 = [k for k in indep_no_bilan_8 if k != "Di Toro (1987)"]
    indep_verified_clean_k5 = ["el-Kholy (1990)", "Ermis (2004)", "Behmanesh (2010)", "Ghaffari (2013)", "AbdulWahab (2018)"]
    indep_verified_clean_k4 = ["Ermis (2004)", "Behmanesh (2010)", "Ghaffari (2013)", "AbdulWahab (2018)"]

    core_specs = [
        ("S06_indep_all_k14", "Independent corr (fix Behmanesh swap + Khanbabaee n=100; drop Andino; k=14)", indep_all_14, None, "All 14 w/ SD; Kakarash via Xue 2024"),
        ("S07_indep_excl_ariaee_k13", "Independent corr minus Ariaee adults (k=13)", indep_no_ariaee_13, None, "Includes wheezing toddlers Uysalol"),
        ("S08_indep_ped_asthma_only_k12", "Independent corr: pediatric asthma only (minus Ariaee & Uysalol; k=12)", indep_ped_asthma_12, None, "Primary target subset incl. outliers & Kakarash"),
        ("S09_indep_no_kakarash_k11", "S08 minus unverified Kakarash (k=11)", indep_no_kak_11, None, "Drops HTTP-403 secondary-SD study"),
        ("S10_indep_no_sol_wag_kak_k9", "S09 minus Soliman (-4.87) & Wagdy (+1.19) (k=9)", indep_no_sol_wag_kak_9, None, "Comparable to prior k=10 after Behmanesh/Khanbabaee/Uysalol fixes"),
        ("S11_indep_no_bilan_k8", "S10 minus Bilan (no unit, 20-25 range) (k=8)", indep_no_bilan_8, None, "Drops unit-missing outlier"),
        ("S12_verified_abs_k7", "Primary abs/PDF verified pediatric asthma incl. Bilan & Khanbabaee (k=7)", indep_verified_abs_7, None, "Excl. Soliman, Wagdy, Kakarash, Di Toro, Ariaee, Uysalol, Andino"),
        ("S12b_verified_abs_no_bilan_k6", "S12 minus Bilan (k=6)", indep_verified_abs_no_bilan_6, None, "Primary abs/PDF verified, no unit-missing Bilan"),
        ("S12c_verified_abs_no_khan_k6", "S12 minus Khanbabaee (control n unverified) (k=6)", indep_verified_abs_no_khan_6, None, "Strictly primary-verified arms only"),
        ("S13_oa_fulltext_k5", "OA full-text PDF/XML verified pediatric asthma (k=5)", indep_oa_fulltext_5, None, "Ermis, Behmanesh, Ghaffari2013, Bilan, AbdulWahab"),
        ("S13b_oa_fulltext_no_bilan_k4", "OA full-text verified minus unit-missing Bilan (k=4)", indep_oa_fulltext_no_bilan_4, None, "STRICTEST: 4 full-text OA studies with confirmed arms & units (excl. Bilan)"),
        ("S14_excl_ditoro_k11", "S08 minus Di Toro serum (suspected SEM) (k=11)", indep_no_ditoro_11, None, "Check Di Toro impact"),
        ("S14b_ditoro_sem_to_sd_k12", "S08 converting Di Toro serum 0.5/0.8 as SEM->SD (k=12)", indep_ped_asthma_12,
         {"Di Toro (1987)": (22, 16.2, 0.5 * math.sqrt(22), 19, 16.2, 0.8 * math.sqrt(19), 6.538)}, "Di Toro SD inflated by sqrt(n)"),
        ("S14c_no_ditoro_no_sol_wag_kak_k8", "S10 minus Di Toro serum (k=8)", indep_no_ditoro_no_sol_wag_kak_8, None, "Drops all suspected SEM/paywalled outliers"),
        ("S14d_strict_no_bilan_no_ditoro_k7", "S11 minus Di Toro serum (k=7)", indep_strict_no_bilan_no_ditoro_7, None, "Drops Soliman, Wagdy, Kakarash, Bilan, Di Toro"),
        ("S16_abdulwahab_1278_k9", "S10 with AbdulWahab abstract 12.78 vs Table 1 12.69 (k=9)", indep_no_sol_wag_kak_9,
         {"AbdulWahab (2018)": (40, 12.78, 1.80, 40, 13.0, 1.52, 6.538)}, "Checks primary Table 1 vs Abstract discrepancy"),
        ("S17_behmanesh_933_k9", "S10 with Behmanesh Table 3 93.3 vs Abstract 93.93 (k=9)", indep_no_sol_wag_kak_9,
         {"Behmanesh (2010)": (80, 93.3, 25.58, 80, 97.18, 23.59, 1.0)}, "Checks primary Table 3 vs Abstract discrepancy"),
        ("S18_ghaffari2013_n75_65_k9", "S10 with Ghaffari 2013 Table 2 header n=75/65 (k=9)", indep_no_sol_wag_kak_9,
         {"Ghaffari (2013)": (75, 83.08, 44.96, 65, 85.06, 20.35, 1.0)}, "Matches Ghaffari 2013 abstract p=0.732"),
        ("S19_excl_ghaffari2013_k8", "S10 excluding Ghaffari 2013 (author-overlap / internal-N sensitivity; k=8)", indep_no_selfcite_8, None, "Sensitivity excluding Ghaffari 2013 (N=175/165 vs 75/65 internal discrepancy)"),
        ("S19b_excl_ghaffari2013_no_bilan_k7", "S11 excluding Ghaffari 2013 & Bilan (k=7)", indep_no_selfcite_no_bilan_7, None, "Sensitivity excluding Ghaffari 2013 and unit-missing Bilan"),
        ("S20_verified_clean_k5", "Clean verified units incl. el-Kholy (k=5)", indep_verified_clean_k5, None, "el-Kholy, Ermis, Behmanesh, Ghaffari2013, AbdulWahab"),
        ("S20b_verified_clean_k4", "Clean verified units excl. el-Kholy (k=4)", indep_verified_clean_k4, None, "Same as S13b"),
    ]

    for sid, slabel, inc, ov, note in core_specs:
        for metric in ("cohen_d", "hedges_g_approx", "hedges_g_exact"):
            _, ys, vs, tn = build_data(INDEP_SERUM, inc, metric, ov)
            add_scenario("indep_core", sid, slabel, metric, ys, vs, tn, note)

    # 4. Median-vs-Mean stress-test: adding Andino 2019 (median-only, N=24 total) using illustrative assumed split 12/12 & SD=mean/3
    andino_ov = dict(INDEP_SERUM)
    # 759 ug/L = 75.9 ug/dL; 910 ug/L = 91.0 ug/dL; illustrative SD=mean/3 (as in Xue 2024)
    andino_src = dict(INDEP_SERUM)
    andino_src["Andino (2019)"] = (12, 759.0, 253.0, 12, 910.0, 303.3, 0.1)
    _, ys, vs, tn = build_data(andino_src, indep_ped_asthma_12 + ["Andino (2019)"], "hedges_g_exact")
    add_scenario("median_stress", "S15a_add_andino_assumed_sd_k13", "ILLUSTRATIVE: S08 + Andino (n=12/12, SD=mean/3) (k=13)",
                 "hedges_g_exact", ys, vs, tn, "NOT valid pooling: Andino reports MEDIAN without IQR/SD")
    _, ys, vs, tn = build_data(andino_src, indep_no_sol_wag_kak_9 + ["Andino (2019)"], "hedges_g_exact")
    add_scenario("median_stress", "S15b_s10_add_andino_assumed_sd_k10", "ILLUSTRATIVE: S10 + Andino (n=12/12, SD=mean/3) (k=10)",
                 "hedges_g_exact", ys, vs, tn, "NOT valid pooling: tests sensitivity to missing Andino SD/IQR")

    # 5. Raw Mean Difference (MD) in harmonized ug/dL
    md_specs = [
        ("MD01_all_assumed_ugdl_k12", "MD (ug/dL): S08 all 12 ped asthma (assumed units for Bilan/Behm/Ghaff13/Kak/Sol/Wag)", indep_ped_asthma_12, None, "Includes unit-ambiguous & extreme outliers"),
        ("MD02_no_sol_wag_kak_k9", "MD (ug/dL): S10 minus Soliman, Wagdy, Kakarash (k=9)", indep_no_sol_wag_kak_9, None, "Units partly assumed (Bilan/Behmanesh/Ghaffari 2013)"),
        ("MD03_no_bilan_k8", "MD (ug/dL): S11 minus unit-missing Bilan (k=8)", indep_no_bilan_8, None, "Drops Bilan 20-25 anomaly"),
        ("MD04_verified_abs_no_bilan_k6", "MD (ug/dL): S12b primary abs/PDF verified excl. Bilan (k=6)", indep_verified_abs_no_bilan_6, None, "Harmonized ug/dL (umol/L*6.538)"),
        ("MD05_oa_fulltext_no_bilan_k4", "MD (ug/dL): S13b OA full-text verified excl. Bilan (k=4)", indep_oa_fulltext_no_bilan_4, None, "Ermis, Behmanesh, Ghaffari2013, AbdulWahab"),
        ("MD06_strict_known_units_k3", "MD (ug/dL): ONLY unambiguous ug/dL or umol/L (Ermis, el-Kholy, AbdulWahab; k=3)", ["Ermis (2004)", "el-Kholy (1990)", "AbdulWahab (2018)"], None, "Zero unit ambiguity"),
    ]
    for sid, slabel, inc, ov, note in md_specs:
        _, ys, vs, tn = build_data(INDEP_SERUM, inc, "md", ov)
        add_scenario("md_ug_dl", sid, slabel, "md", ys, vs, tn, note)

    # 6. Leave-one-out from S08 (k=12 -> 11) using exact Hedges' g
    for drop in indep_ped_asthma_12:
        sub = [k for k in indep_ped_asthma_12 if k != drop]
        _, ys, vs, tn = build_data(INDEP_SERUM, sub, "hedges_g_exact")
        add_scenario("loo_from_s08", f"LOO_{drop.replace(' ', '_')}", f"S08 leave-out {drop} (k=11)",
                     "hedges_g_exact", ys, vs, tn, f"Dropped: {drop}")

    # 7. Leave-two-out from S08 (C(12,2)=66 -> k=10) using exact Hedges' g
    for d1, d2 in itertools.combinations(indep_ped_asthma_12, 2):
        sub = [k for k in indep_ped_asthma_12 if k not in (d1, d2)]
        _, ys, vs, tn = build_data(INDEP_SERUM, sub, "hedges_g_exact")
        add_scenario("l2o_from_s08", f"L2O_{d1.split()[0]}_{d2.split()[0]}", f"S08 leave-out {d1} + {d2} (k=10)",
                     "hedges_g_exact", ys, vs, tn, f"Dropped: {d1}; {d2}")

    # 8. Hair Zinc (Figure 2)
    yh_pr = [x[1] for x in HAIR_PRINTED_FIG2]
    vh_pr = [effect_from_printed_ci(x[1], x[2], x[3])[1] for x in HAIR_PRINTED_FIG2]
    add_scenario("hair_fig2", "H01_as_printed_k3", "Hair Zn as-printed Fig 2 (3 studies, digitized CIs)",
                 "printed_smd", yh_pr, vh_pr, None, "Reproduces printed DL -2.32 (-4.12, -0.51), I2=95.6%")

    for metric in ("cohen_d", "hedges_g_exact"):
        _, ys, vs, tn = build_data(INDEP_HAIR, ["Di Toro (1987)", "el-Kholy (1990)", "Razi (2012)"], metric)
        add_scenario("hair_fig2", "H02_fix_elkholy_ditoro_sd_k3", "Hair Zn fix el-Kholy n=22, Di Toro as SD (k=3)",
                     metric, ys, vs, tn, "Di Toro SD=8/9 likely SEM")
        _, ys, vs, tn = build_data(
            INDEP_HAIR, ["Di Toro (1987)", "el-Kholy (1990)", "Razi (2012)"], metric,
            {"Di Toro (1987)": (22, 100.0, 8.0 * math.sqrt(22), 19, 147.0, 9.0 * math.sqrt(19))}
        )
        add_scenario("hair_fig2", "H03_fix_elkholy_ditoro_sem_k3", "Hair Zn fix el-Kholy n=22, Di Toro 8/9 as SEM->SD (k=3)",
                     metric, ys, vs, tn, "Converts suspected SEM to SD (Di Toro SMD -5.54 -> -1.23)")
        _, ys, vs, tn = build_data(INDEP_HAIR, ["el-Kholy (1990)", "Razi (2012)"], metric)
        add_scenario("hair_fig2", "H04_drop_ditoro_k2", "Hair Zn drop Di Toro, keep el-Kholy n=22 + Razi wheezing (k=2)",
                     metric, ys, vs, tn, "CAUTION: k=2 gives HKSJ df=1 (t_crit=12.71); Razi is wheezing, not asthma")
        _, ys, vs, tn = build_data(INDEP_HAIR, ["el-Kholy (1990)"], metric)
        add_scenario("hair_fig2", "H05_strict_asthma_only_k1", "Hair Zn confirmed pediatric asthma only: el-Kholy (k=1)",
                     metric, ys, vs, tn, "Single 1990 study (n=22 vs 20); cannot meta-analyze")

    out_path = HERE / "sensitivity_grid.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(all_rows)
    return len(all_rows), all_rows


def write_downstream_citations() -> int:
    cols = [
        "idx", "year", "article_type", "journal", "title", "doi", "pmid", "pmcid",
        "in_openalex", "in_epmc", "in_pubmed_citedin", "access_checked",
        "repeats_serum_null", "repeats_hair_low", "repeats_table3_supp_or_biltagi",
        "misstates_serum_direction", "clinical_guideline", "citation_context_summary",
    ]
    rows = [
        ["1", "2022", "review", "J Asthma Allergy", "Dietary Factors Associated with Asthma Development: A Narrative Review and Summary of Current Guidelines and Recommendations",
         "10.2147/jaa.s364964", "36046721", "PMC9420923", "YES", "YES", "YES", "fulltext_xml",
         "YES", "NO", "NO", "NO", "NO", "Ref 121: repeats null serum Zn SMD ('no significant difference'). Summarizes guidelines separately; does not alter guidelines."],
        ["2", "2022", "article", "Eur J Pediatr", "Association of serum zinc levels and symptom control of asthma in children and adolescents - a prospective observational study",
         "10.1007/s00431-022-04656-9", "36229694", "PMC9560878", "YES", "YES", "NO", "fulltext_xml",
         "NO", "NO", "NO", "NO", "NO", "Ref 21: generic citation noting other matrices (hair/nail/RBC) may reflect zinc status alongside serum."],
        ["3", "2022", "book-chapter", "Elsevier eBooks", "Diet and asthma",
         "10.1016/b978-0-323-85419-1.00007-4", "", "", "YES", "NO", "NO", "paywalled_metadata_only",
         "UNKNOWN", "UNKNOWN", "UNKNOWN", "UNKNOWN", "NO", "Paywalled book chapter; no abstract or full text accessible."],
        ["4", "2022", "article", "Indonesian J Pharma Sci", "Hubungan Kadar Kalsium, Zink Dan Besi Serum Penderita Asma Dan Non Asma",
         "", "", "", "YES", "NO", "NO", "abstract_only_pdf_403",
         "UNKNOWN", "UNKNOWN", "UNKNOWN", "UNKNOWN", "NO", "Primary Indonesian journal returned HTTP 403; exact citation sentence unresolved."],
        ["5", "2023", "article", "Cell Rep", "Annexin A1 is a cell-intrinsic metalloregulator of zinc in human ILC2s",
         "10.1016/j.celrep.2023.112610", "37294636", "", "YES", "YES", "NO", "abstract_only_non_oa_xml",
         "UNKNOWN", "UNKNOWN", "UNKNOWN", "UNKNOWN", "NO", "Basic mechanistic ILC2 study; full text PDF not extracted."],
        ["6", "2024", "meta-analysis", "Biol Trace Elem Res", "Association Between Circulating Zinc and Risk for Childhood Asthma and Wheezing: A Meta-analysis on 21 Articles and 2205 Children",
         "10.1007/s12011-023-03690-4", "37145255", "PMC10764583", "YES", "YES", "YES", "fulltext_xml",
         "YES", "NO", "NO", "NO", "NO", "Ref 33: explicitly cites Ghaffari 2021 as having 'failed to support the association of serum zinc with asthma in children', motivating re-analysis (Xue et al. 2024 pooled SMD=-0.38 [-0.60, -0.17], I2=82.6%). Note: Xue 2024 also introduces unit/label quirks ('0.41 ug/dL' for SMD -0.41; imputed SD=mean/3 for Andino; excluded Soliman)."],
        ["7", "2024", "editorial", "World J Clin Pediatr", "Unveiling childhood asthma: Exploring biomarkers, zinc, and beyond",
         "10.5409/wjcp.v13.i2.91699", "38947994", "PMC11212756", "YES", "YES", "YES", "fulltext_xml",
         "YES", "NO", "NO", "NO", "NO", "Ref 3: repeats Ghaffari 2021 null serum zinc finding ('no significant difference between the standard mean differences in zinc levels')."],
        ["8", "2024", "review", "Antioxidants (Basel)", "Oxidative Stress and Antioxidants in Pediatric Asthma's Evolution and Management",
         "10.3390/antiox13111331", "39594473", "PMC11590961", "YES", "YES", "NO", "fulltext_xml",
         "NO", "NO", "NO", "YES", "NO", "Ref 117: MISSTATES Ghaffari 2021 as demonstrating 'lower serum levels of Zn' in asthmatic patients (opposite of Ghaffari 2021's printed null conclusion)."],
        ["9", "2025", "review", "Nutrients", "The Role of Zinc in Pediatric Asthma and Allergic Rhinitis: Mechanisms and Clinical Implications",
         "10.3390/nu17162660", "40871688", "PMC12389496", "YES", "YES", "YES", "fulltext_xml",
         "YES", "YES", "YES", "NO", "NO", "Ref 33 & summary table: propagates ALL THREE Ghaffari 2021 claims — (a) null serum Zn (I2=96.1%), (b) lower hair Zn (I2=95.6%), and (c) 'all three intervention studies found that zinc administration improved clinical symptoms and pulmonary function' (unflagged propagation of retracted Biltagi 2009)."],
        ["10", "2025", "review", "Pediatr Respirol Crit Care Med", "Zinc Deficiency in the Pediatric Population and Its Impact on Respiratory Health: A Review",
         "10.4103/prcm.prcm_4_25", "", "", "YES", "NO", "NO", "crossref_metadata_only",
         "UNKNOWN", "UNKNOWN", "UNKNOWN", "UNKNOWN", "NO", "Confirmed Ghaffari 2021 in CrossRef reference list (CIT0046); full text not in PMC."],
        ["11", "2025", "article", "Gene Reports", "Independent and interactive effect of trace elements imbalance and TNF-alpha promoter variants as risk modifiers in pediatric asthma",
         "10.1016/j.genrep.2025.102179", "", "", "YES", "NO", "NO", "paywalled_metadata_only",
         "UNKNOWN", "UNKNOWN", "UNKNOWN", "UNKNOWN", "NO", "Paywalled genetic association study; no full text accessible."],
        ["12", "2025", "review/article", "Clin Exp Med", "Enhancing antioxidant capacity and reducing asthma risk: the impact of zinc and iron on molecular pathways",
         "10.1007/s10238-025-02017-y", "41467944", "PMC12769524", "YES", "YES", "YES", "fulltext_xml",
         "NO", "NO", "NO", "YES", "NO", "Ref 21: MISSTATES Ghaffari 2021 as showing 'patients with lower serum zinc levels tend to experience more severe symptoms' (opposite of Ghaffari 2021's printed null severity conclusion)."],
        ["13", "2026", "review", "Curr Allergy Asthma Rep", "The Modern Environment and Childhood Asthma: The Role of Air Pollution and Heavy Metal Exposure",
         "10.1007/s11882-026-01285-2", "42287544", "", "YES", "YES", "YES", "abstract_only_paywalled",
         "UNKNOWN", "UNKNOWN", "UNKNOWN", "UNKNOWN", "NO", "Paywalled narrative review; PubMed abstract accessible, full text unavailable."],
        ["14", "2026", "preprint", "Research Square", "Effectiveness of Zinc as an Adjuvant to Standard Therapy Versus Standard Therapy Alone in Children (5-10 Years) with Moderate Persistent Asthma",
         "10.21203/rs.3.rs-10595741/v1", "", "", "YES", "NO", "NO", "fulltext_pdf",
         "YES", "NO", "NO", "NO", "NO", "Ref 16: repeats sentence from Xue 2024 noting Ghaffari et al. pooled 15 studies and 'failed to support the association of serum zinc with asthma in children'. Also separately cites Ghaffari 2014 RCT (Ref 15)."],
        ["15", "2026", "article", "Diagnostics (Basel)", "Serum Zinc Concentration in Relation to Asthma Control and Treatment-Step-Based Severity in Adults: A Retrospective Cross-Sectional Study",
         "10.3390/diagnostics16213673", "43028544", "PMC13762352", "YES", "YES", "YES", "fulltext_xml",
         "YES", "NO", "NO", "NO", "NO", "Ref 20: repeats null finding ('detected neither a difference in mean zinc between children with and without asthma nor an association with asthma severity')."],
        ["G1", "2019-2026", "guideline_check", "Major Asthma Guidelines", "GINA 2026, NAEPP 2020, NICE/BTS/SIGN NG245 (2024), SIGN 158 (2019), CTS 2021, ERS/ATS 2014/2020",
         "", "", "", "NO", "NO", "NO", "checked_zero_citations",
         "NO", "NO", "NO", "NO", "YES", "0 citations to Ghaffari 2021 (DOI 10.22088/cjim.12.3.236 / PMID 34221271 / PMC8223044) across audited guideline reference lists and OpenAlex citing set (15/15 records checked)."],
    ]
    out_path = HERE / "downstream_citations.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
    return len(rows)


def print_summary(grid: List[Dict[str, str]]) -> None:
    print("=== Key Stress-Test Summary (Selected Scenarios) ===")
    watch = [
        "S01_as_printed_fig1",
        "S02_prior_fix_bilan_drop_andino",
        "S05_prior_drop_sol_wag_kak",
        "S06_indep_all_k14",
        "S07_indep_excl_ariaee_k13",
        "S08_indep_ped_asthma_only_k12",
        "S09_indep_no_kakarash_k11",
        "S10_indep_no_sol_wag_kak_k9",
        "S11_indep_no_bilan_k8",
        "S12_verified_abs_k7",
        "S12b_verified_abs_no_bilan_k6",
        "S13_oa_fulltext_k5",
        "S13b_oa_fulltext_no_bilan_k4",
        "S14_excl_ditoro_k11",
        "S14b_ditoro_sem_to_sd_k12",
        "S19_excl_ghaffari2013_k8",
        "S19b_excl_ghaffari2013_no_bilan_k7",
        "MD02_no_sol_wag_kak_k9",
        "MD04_verified_abs_no_bilan_k6",
        "MD05_oa_fulltext_no_bilan_k4",
        "MD06_strict_known_units_k3",
        "H01_as_printed_k3",
        "H03_fix_elkholy_ditoro_sem_k3",
        "H04_drop_ditoro_k2",
    ]
    by_key = {(r["scenario_id"], r["metric"], r["estimator"]): r for r in grid}
    for sid in watch:
        for m in ("printed_smd", "cohen_d", "hedges_g_exact", "md"):
            if (sid, m, "DL") not in by_key:
                continue
            dl = by_key[(sid, m, "DL")]
            rm = by_key[(sid, m, "REML")]
            rh = by_key[(sid, m, "REML_HKSJ_mod")]
            ph = by_key[(sid, m, "PM_HKSJ_mod")]
            print(
                f"{sid} [{m}] k={dl['k']} I2={dl['i2_pct']}% | "
                f"DL={dl['est']} [{dl['ci_lo']},{dl['ci_hi']}] p={dl['p_value']} | "
                f"REML={rm['est']} [{rm['ci_lo']},{rm['ci_hi']}] p={rm['p_value']} | "
                f"REML-mHKSJ=[{rh['ci_lo']},{rh['ci_hi']}] p={rh['p_value']} | "
                f"PI=[{rh['pi_lo']},{rh['pi_hi']}]"
            )
            if m == "hedges_g_exact":
                print(f"    (PM-mHKSJ=[{ph['ci_lo']},{ph['ci_hi']}] p={ph['p_value']})")

    # Count L2O flips
    l2o_dl = [r for r in grid if r["group"] == "l2o_from_s08" and r["estimator"] == "DL"]
    l2o_rm = [r for r in grid if r["group"] == "l2o_from_s08" and r["estimator"] == "REML"]
    l2o_rh = [r for r in grid if r["group"] == "l2o_from_s08" and r["estimator"] == "REML_HKSJ_mod"]
    print("\n=== Leave-Two-Out from S08 (66 pairs, exact Hedges' g) ===")
    print(f"  DL crosses zero:          {sum(1 for r in l2o_dl if r['crosses_zero']=='YES')} / {len(l2o_dl)}")
    print(f"  REML Wald crosses zero:   {sum(1 for r in l2o_rm if r['crosses_zero']=='YES')} / {len(l2o_rm)}")
    print(f"  REML-mHKSJ crosses zero:  {sum(1 for r in l2o_rh if r['crosses_zero']=='YES')} / {len(l2o_rh)}")
    print(f"  REML-mHKSJ PI crosses 0:  {sum(1 for r in l2o_rh if r['pi_lo'] and float(r['pi_lo'])<=0<=float(r['pi_hi']))} / {len(l2o_rh)}")


def main() -> None:
    self_check_stats()
    n_inp = write_primary_inputs_audit()
    n_grid, grid = write_sensitivity_grid()
    n_cit = write_downstream_citations()
    print(f"Wrote {n_inp} rows to primary_inputs_audit.csv")
    print(f"Wrote {n_grid} rows to sensitivity_grid.csv")
    print(f"Wrote {n_cit} rows to downstream_citations.csv")
    print_summary(grid)


if __name__ == "__main__":
    main()
