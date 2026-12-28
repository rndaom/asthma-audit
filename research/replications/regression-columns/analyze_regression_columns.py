#!/usr/bin/env python3
"""Standalone offline audit of regression table columns in PMC8339740.1 and PMC7027329.1.

Uses Python 3 standard library only. Runs with zero external file dependencies and
reproduces pmc8339740_tables3to5_audit.csv, pmc7027329_table5_audit.csv, and
regression_columns_summary.json in the script's directory.
"""

import csv
import json
import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

PMC8339740_META = {
    "pmcid": "PMC8339740",
    "version": "1",
    "pmid": "34422348",
    "doi": "10.21037/jtd-20-3314",
    "year": 2021,
    "journal": "Journal of Thoracic Disease",
    "title": (
        "The association between serum apolipoprotein B and fractional exhaled "
        "nitric oxide in bronchial asthma patients"
    ),
    "xml_sha256": "3de9c8aa2e6eaa7b35ae55072fa1734e4132c5b2f4382e9297ff97e51c931952",
    "xml_bytes": 135048,
    "n_total": 167,
    "n_pft_proven_asthma": 93,
    "pubmed_checked_date": "2026-12-28",
    "pubmed_notices": [],
    "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8339740/",
    "pubmed_url": "https://pubmed.ncbi.nlm.nih.gov/34422348/",
    "doi_url": "https://doi.org/10.21037/jtd-20-3314",
    "xml_url": "https://pmc-oa-opendata.s3.amazonaws.com/PMC8339740.1/PMC8339740.1.xml",
    "reference_rows_with_1_00": [
        {"table": 3, "outcome": "post-BD FVC (%)", "variable": "Smoking: Never (ref.)", "printed_se": "1.00"},
        {"table": 4, "outcome": "post-BD FEV1 (%)", "variable": "Smoking: Never (ref.)", "printed_se": "1.00"},
        {"table": 5, "outcome": "log (FeNO)", "variable": "Smoking: Never (ref.)", "printed_se": "1.00"},
    ],
    "footnotes": {
        3: "R2 = 0.07, P = 0.04. Footnote calls model 'logistic regression'; Methods states 'Multiple linear regression'.",
        4: "R2 = 0.11, P = 0.02. Footnote calls model 'logistic regression'; Methods states 'Multiple linear regression'.",
        5: "R2 = 0.46, P < 0.001. Footnote calls model 'logistic regression'; Methods states 'Multiple linear regression'.",
    },
    "prose_discrepancies": [
        "Results prose states Apo B multivariate P<0.001 for log(FeNO); Table 5 prints P=0.001.",
        "Results prose states PFT-proven asthma univariate P<0.01 for log(FeNO); Table 5 prints P<0.001.",
        "Methods specifies 'Multiple linear regression' (with R2=0.07, 0.11, 0.46), whereas all three table footnotes state 'logistic regression'.",
    ],
}

# Exact transcribed rows from PMC8339740.1 Tables 3, 4, and 5.
# Tuple: (table, outcome, model, variable, beta_str, se_str, p_str, b_dp, se_dp)
PMC8339740_ROWS = [
    # Table 3: post-BD FVC (%) — 11 univariate + 4 multivariate
    (3, "post-BD FVC (%)", "univariate", "Age", "-0.17", "1.06", "0.01", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Sex", "-2.74", "12.37", "0.28", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Statin", "-5.43", "16.16", "0.05", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Allergy", "-0.02", "11.01", "0.99", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Apo A", "0.00", "1.01", "0.69", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Apo B", "-0.07", "1.05", "0.15", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Ex-smoker", "-0.67", "220.37", "0.90", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Current smoker", "-2.79", "1.582.717.20", "0.85", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Dyslipidemia", "-5.12", "18.31", "0.08", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "PFT-proven asthma", "2.00", "10.49", "0.40", 2, 2),
    (3, "post-BD FVC (%)", "univariate", "Allergic rhinitis", "4.6", "9.53", "0.04", 1, 2),
    (3, "post-BD FVC (%)", "multivariate", "Age", "-0.13", "0.07", "0.06", 2, 2),
    (3, "post-BD FVC (%)", "multivariate", "Statin", "-1.75", "3.78", "0.64", 2, 2),
    (3, "post-BD FVC (%)", "multivariate", "Dyslipidemia", "-2.24", "3.83", "0.56", 2, 2),
    (3, "post-BD FVC (%)", "multivariate", "Allergic rhinitis", "2.09", "2.46", "0.40", 2, 2),
    # Table 4: post-BD FEV1 (%) — 11 univariate + 4 multivariate
    (4, "post-BD FEV1 (%)", "univariate", "Age", "-0.15", "1.08", "0.05", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Sex", "-5.10", "19.70", "0.09", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Statin", "-4.15", "28.32", "0.22", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Allergy", "5.83", "16.90", "0.04", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Apo A", "-0.01", "1.01", "0.51", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Apo B", "-0.12", "1.06", "0.06", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Ex-smoker", "-8.23", "439.40", "0.18", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Current smoker", "-15.98", "9,825,279.63", "0.33", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Dyslipidemia", "-2.18", "33.11", "0.54", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "PFT-proven asthma", "-4.15", "16.25", "0.14", 2, 2),
    (4, "post-BD FEV1 (%)", "univariate", "Allergic rhinitis", "3.03", "15.12", "0.27", 2, 2),
    (4, "post-BD FEV1 (%)", "multivariate", "Age", "-0.18", "0.08", "0.03", 2, 2),
    (4, "post-BD FEV1 (%)", "multivariate", "Sex", "-3.57", "3.31", "0.28", 2, 2),
    (4, "post-BD FEV1 (%)", "multivariate", "Allergy", "6.40", "3.07", "0.04", 2, 2),
    (4, "post-BD FEV1 (%)", "multivariate", "Apo B", "-0.11", "0.06", "0.10", 2, 2),
    # Table 5: log (FeNO) — 11 univariate + 5 multivariate
    (5, "log (FeNO)", "univariate", "Age", "-0.004", "1.01", "0.46", 3, 2),
    (5, "log (FeNO)", "univariate", "Sex", "0.05", "1.23", "0.80", 2, 2),
    (5, "log (FeNO)", "univariate", "Statin", "-0.15", "1.36", "0.62", 2, 2),
    (5, "log (FeNO)", "univariate", "Allergy", "-0.27", "1.23", "0.21", 2, 2),
    (5, "log (FeNO)", "univariate", "Apo A", "0.00", "1.00", "0.90", 2, 2),
    (5, "log (FeNO)", "univariate", "Apo B", "0.01", "1.00", "0.02", 2, 2),
    (5, "log (FeNO)", "univariate", "Ex-smoker", "0.54", "1.36", "0.08", 2, 2),
    (5, "log (FeNO)", "univariate", "Current smoker", "-1.12", "2.11", "0.14", 2, 2),
    (5, "log (FeNO)", "univariate", "Dyslipidemia", "-0.15", "1.38", "0.64", 2, 2),
    (5, "log (FeNO)", "univariate", "PFT-proven asthma", "0.74", "1.20", "<0.001", 2, 2),
    (5, "log (FeNO)", "univariate", "Allergic rhinitis", "0.14", "1.22", "0.50", 2, 2),
    (5, "log (FeNO)", "multivariate", "Apo B", "0.02", "0.01", "0.001", 2, 2),
    (5, "log (FeNO)", "multivariate", "Ex-smoker", "0.49", "0.25", "0.06", 2, 2),
    (5, "log (FeNO)", "multivariate", "Current smoker", "-1.74", "0.62", "0.01", 2, 2),
    (5, "log (FeNO)", "multivariate", "PFT-proven asthma", "0.60", "0.21", "0.01", 2, 2),
]

PMC7027329_META = {
    "pmcid": "PMC7027329",
    "version": "1",
    "pmid": "32104286",
    "doi": "10.3892/etm.2020.8414",
    "year": 2020,
    "journal": "Experimental and Therapeutic Medicine",
    "title": (
        "Expression of lncRNA MEG3 in asthma with different phenotypes and its "
        "relationship with course of disease"
    ),
    "xml_sha256": "5b9788dc60c15806c55ef942687d221b11a2e4d46a559acbc8d245d384aa5b11",
    "xml_bytes": 88015,
    "n_recurrence": 42,
    "n_non_recurrence": 77,
    "n_total": 119,
    "pubmed_checked_date": "2026-12-28",
    "pubmed_notices": [],
    "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7027329/",
    "pubmed_url": "https://pubmed.ncbi.nlm.nih.gov/32104286/",
    "doi_url": "https://doi.org/10.3892/etm.2020.8414",
    "xml_url": "https://pmc-oa-opendata.s3.amazonaws.com/PMC7027329.1/PMC7027329.1.xml",
    "notes": [
        "Table III BMI and Sex rows list identical counts (23/19 vs 45/32; chi2=0.150, P=0.698).",
        "Table III Inflammatory phenotype sums to 44 (recurrence) and 75 (non-recurrence) vs header n=42 and n=77.",
        "Results prose states SPSS Forward: LR was used and omits Smoking from non-independent narrative, while Table V lists all 7 predictors.",
    ],
}

# Exact transcribed rows from PMC7027329.1 Table V.
# Tuple: (factor, b, se, wald, p, exp_b, ci_lo, ci_hi, coding, df_sensitivity)
PMC7027329_TABLE5 = [
    ("Course of disease", 2.543, 0.043, 12.542, 0.012, 12.621, 12.162, 13.425, "<=2.42=0; >2.42=1", 1),
    ("Smoking", 0.007, 0.785, 1.242, 0.214, 1.241, -0.624, 2.572, "No=0; yes=1", 1),
    ("Living environment", 0.004, 0.852, 1.026, 0.128, 1.007, -0.715, 2.624, "Countryside=0; cities/towns=1", 1),
    ("History of respiratory disease", 0.248, 0.242, 4.162, 0.274, 1.624, 1.124, 2.128, "No=0; yes=1", 1),
    ("Working (learning) environment", 1.358, 0.776, 5.242, 0.324, 3.242, 1.135, 2.165, "Indoor=0; outdoor=1", 1),
    ("Inflammatory phenotype", 3.684, 0.097, 14.684, 0.011, 35.242, 34.162, 35.985, "0=pauci;1=eos;2=neutro;3=mixed", 3),
    ("MEG3", 1.492, 0.687, 4.732, 0.030, 7.862, 1.157, 16.527, "<=3.48=0; >3.48=1", 1),
]

# Exact 2x2 counts from PMC7027329.1 Table III (event=recurrence, exposed=coded 1 per Table IV).
# (factor, a_rec_exp, b_nonrec_exp, c_rec_unexp, d_nonrec_unexp, printed_chi2, printed_p)
PMC7027329_TABLE3_2X2 = [
    ("Course of disease", 27, 25, 15, 52, 11.180, "<0.001"),
    ("Smoking", 36, 39, 6, 38, 14.340, "<0.001"),
    ("Living environment", 33, 63, 9, 14, 0.184, "0.668"),
    ("History of respiratory disease", 20, 4, 22, 73, 30.380, "<0.001"),
    ("Working (learning) environment", 34, 45, 8, 32, 6.171, "0.013"),
    ("MEG3", 7, 48, 35, 29, 22.800, "<0.001"),
]

# Multi-level Table III Inflammatory phenotype (4 levels).
PMC7027329_PHENO_TABLE3 = [
    ("Eosinophilic asthma", 16, 33),
    ("Neutrophilic asthma", 10, 22),
    ("Mixed granulocytic asthma", 16, 10),
    ("Paucigranulocytic asthma", 2, 10),
]


# --- Pure stdlib statistical distribution helpers ---

def norm_sf_two_sided(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def _betacf(a, b, x):
    max_iter = 200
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


def betainc_reg(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_sf_two_sided(t_val, df):
    if df <= 0:
        return float("nan")
    x = df / (df + t_val * t_val)
    return betainc_reg(df / 2.0, 0.5, x)


def gammaincc_reg(a, x):
    if x <= 0.0:
        return 1.0
    gln = math.lgamma(a)
    if x < a + 1.0:
        ap = a
        term = 1.0 / a
        total = term
        for _ in range(200):
            ap += 1.0
            term *= x / ap
            total += term
            if abs(term) < abs(total) * 1.0e-12:
                break
        p_inc = total * math.exp(-x + a * math.log(x) - gln)
        return max(0.0, 1.0 - p_inc)
    b = x + 1.0 - a
    c = 1.0 / 1.0e-30
    d = 1.0 / b
    h = d
    for i in range(1, 200):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1.0e-30:
            d = 1.0e-30
        c = b + an / c
        if abs(c) < 1.0e-30:
            c = 1.0e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1.0e-12:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


def chi2_sf(x, df):
    if x <= 0.0:
        return 1.0
    return gammaincc_reg(df / 2.0, x / 2.0)


def parse_pmc8339740_se(s):
    if s == "1.582.717.20":
        return 1582717.20
    return float(s.replace(",", ""))


def parse_p_bounds(p_str):
    s = p_str.strip()
    if s.startswith("<"):
        return 0.0, float(s[1:])
    v = float(s)
    dp = len(s.split(".")[1]) if "." in s else 0
    half = 0.5 * (10.0 ** (-dp))
    return max(0.0, v - half), min(1.0, v + half)


def stat_abs_bounds(b_val, b_half, se_lo, se_hi):
    b_lo = b_val - b_half
    b_hi = b_val + b_half
    if b_lo <= 0.0 <= b_hi:
        abs_b_lo = 0.0
    else:
        abs_b_lo = min(abs(b_lo), abs(b_hi))
    abs_b_hi = max(abs(b_lo), abs(b_hi))
    t_lo = abs_b_lo / se_hi if se_hi > 0 else 0.0
    t_hi = abs_b_hi / se_lo if se_lo > 0 else float("inf")
    return t_lo, t_hi


def p_envelope(t_lo, t_hi, df=None):
    if df is None:
        p_lo = 0.0 if math.isinf(t_hi) else norm_sf_two_sided(t_hi)
        p_hi = norm_sf_two_sided(t_lo)
    else:
        p_lo = 0.0 if math.isinf(t_hi) else t_sf_two_sided(t_hi, df)
        p_hi = t_sf_two_sided(t_lo, df)
    return p_lo, p_hi


def intervals_overlap(a_lo, a_hi, b_lo, b_hi):
    return a_lo <= b_hi and b_lo <= a_hi


def fmt_p(p):
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.6f}"


def audit_pmc8339740():
    out_rows = []
    uni_total = uni_ln_ok_z = uni_ln_ok_t167 = uni_ln_ok_t93 = 0
    uni_lit_contradict_z = 0
    mv_total = mv_ok_z = mv_ok_t167 = mv_ok_t93 = 0

    for tbl, outcome, model, var, b_str, se_str, p_str, b_dp, se_dp in PMC8339740_ROWS:
        b = float(b_str)
        se_p = parse_pmc8339740_se(se_str)
        b_half = 0.5 * (10.0 ** (-b_dp))
        se_half = 0.5 * (10.0 ** (-se_dp))
        p_obs_lo, p_obs_hi = parse_p_bounds(p_str)

        # Literal test (using printed SE directly)
        z_lit = b / se_p
        p_lit_z = norm_sf_two_sided(z_lit)
        p_lit_t167 = t_sf_two_sided(z_lit, 165)
        p_lit_t93 = t_sf_two_sided(z_lit, 91)
        lit_lo, lit_hi = stat_abs_bounds(b, b_half, max(1e-12, se_p - se_half), se_p + se_half)
        lit_p_lo_z, lit_p_hi_z = p_envelope(lit_lo, lit_hi, df=None)
        lit_p_lo_t167, lit_p_hi_t167 = p_envelope(lit_lo, lit_hi, df=165)
        lit_p_lo_t93, lit_p_hi_t93 = p_envelope(lit_lo, lit_hi, df=91)
        lit_overlap_z = intervals_overlap(lit_p_lo_z, lit_p_hi_z, p_obs_lo, p_obs_hi)
        lit_overlap_t167 = intervals_overlap(lit_p_lo_t167, lit_p_hi_t167, p_obs_lo, p_obs_hi)
        lit_overlap_t93 = intervals_overlap(lit_p_lo_t93, lit_p_hi_t93, p_obs_lo, p_obs_hi)

        if model == "univariate":
            uni_total += 1
            if not lit_overlap_z:
                uni_lit_contradict_z += 1
            se_rec = math.log(se_p)
            se_rec_lo = max(1e-12, math.log(max(1.0 + 1e-12, se_p - se_half)))
            se_rec_hi = math.log(se_p + se_half)
            # For SE_printed == 1.00, true SE lies in (0, ln(1.005)).
            if se_p == 1.0:
                se_rec_lo = 1e-12
                se_rec_hi = math.log(1.005)
            z_rec = (b / se_rec) if se_rec > 0 else float("inf")
            r_lo, r_hi = stat_abs_bounds(b, b_half, se_rec_lo, se_rec_hi)
            rp_lo_z, rp_hi_z = p_envelope(r_lo, r_hi, df=None)
            rp_lo_t167, rp_hi_t167 = p_envelope(r_lo, r_hi, df=165)
            rp_lo_t93, rp_hi_t93 = p_envelope(r_lo, r_hi, df=91)
            ln_ok_z = intervals_overlap(rp_lo_z, rp_hi_z, p_obs_lo, p_obs_hi)
            ln_ok_t167 = intervals_overlap(rp_lo_t167, rp_hi_t167, p_obs_lo, p_obs_hi)
            ln_ok_t93 = intervals_overlap(rp_lo_t93, rp_hi_t93, p_obs_lo, p_obs_hi)
            uni_ln_ok_z += int(ln_ok_z)
            uni_ln_ok_t167 += int(ln_ok_t167)
            uni_ln_ok_t93 += int(ln_ok_t93)
            se_rec_str = f"{se_rec:.6f}"
            ln_rng_str = f"[{rp_lo_z:.4g}, {rp_hi_z:.4g}]"
            z_rec_str = "inf (SE_printed=1.00)" if se_p == 1.0 else f"{z_rec:.4f}"
            ln_ok_z_s = "true" if ln_ok_z else "false"
            ln_ok_t167_s = "true" if ln_ok_t167 else "false"
            ln_ok_t93_s = "true" if ln_ok_t93 else "false"
            assessment = "consistent_with_exp_SE" if ln_ok_z else "inconsistent"
        else:
            mv_total += 1
            df_mv_167 = 167 - 1 - (4 if tbl in (3, 4) else 5)
            df_mv_93 = 93 - 1 - (4 if tbl in (3, 4) else 5)
            mv_lo_t167, mv_hi_t167 = p_envelope(lit_lo, lit_hi, df=df_mv_167)
            mv_lo_t93, mv_hi_t93 = p_envelope(lit_lo, lit_hi, df=df_mv_93)
            mv_ov_t167 = intervals_overlap(mv_lo_t167, mv_hi_t167, p_obs_lo, p_obs_hi)
            mv_ov_t93 = intervals_overlap(mv_lo_t93, mv_hi_t93, p_obs_lo, p_obs_hi)
            mv_ok_z += int(lit_overlap_z)
            mv_ok_t167 += int(mv_ov_t167)
            mv_ok_t93 += int(mv_ov_t93)
            lit_overlap_t167 = mv_ov_t167
            lit_overlap_t93 = mv_ov_t93
            se_rec_str = "n/a"
            ln_rng_str = "n/a"
            z_rec_str = "n/a"
            ln_ok_z_s = "n/a"
            ln_ok_t167_s = "n/a"
            ln_ok_t93_s = "n/a"
            assessment = "raw_SE_consistent" if lit_overlap_z else "raw_SE_discrepant"

        out_rows.append({
            "table_num": tbl,
            "outcome": outcome,
            "model": model,
            "variable": var,
            "beta_printed": b_str,
            "se_printed": se_str,
            "p_printed": p_str,
            "stat_literal_beta_over_se": f"{z_lit:.6f}",
            "p_literal_z": fmt_p(p_lit_z),
            "p_literal_t_n167": fmt_p(p_lit_t167),
            "p_literal_t_n93": fmt_p(p_lit_t93),
            "literal_overlap_z": "true" if lit_overlap_z else "false",
            "literal_overlap_t_n167": "true" if lit_overlap_t167 else "false",
            "literal_overlap_t_n93": "true" if lit_overlap_t93 else "false",
            "se_recovered_ln": se_rec_str,
            "stat_from_ln_se": z_rec_str,
            "p_ln_se_z_envelope": ln_rng_str,
            "ln_se_overlap_z": ln_ok_z_s,
            "ln_se_overlap_t_n167": ln_ok_t167_s,
            "ln_se_overlap_t_n93": ln_ok_t93_s,
            "assessment": assessment,
        })

    csv_path = OUT_DIR / "pmc8339740_tables3to5_audit.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)

    return {
        "rows_written": len(out_rows),
        "univariate_nonref_total": uni_total,
        "univariate_literal_z_contradicts_p": uni_lit_contradict_z,
        "univariate_ln_se_overlap_z": uni_ln_ok_z,
        "univariate_ln_se_overlap_t_n167": uni_ln_ok_t167,
        "univariate_ln_se_overlap_t_n93": uni_ln_ok_t93,
        "multivariate_total": mv_total,
        "multivariate_raw_se_overlap_z": mv_ok_z,
        "multivariate_raw_se_overlap_t_n167": mv_ok_t167,
        "multivariate_raw_se_overlap_t_n93": mv_ok_t93,
        "reference_1_00_rows": len(PMC8339740_META["reference_rows_with_1_00"]),
        "csv_file": csv_path.name,
    }


def audit_pmc7027329():
    out_rows = []
    t3_map = {}
    for factor, a, b, c, d, p_chi2, p_str in PMC7027329_TABLE3_2X2:
        or_crude = (a * d) / (b * c)
        ln_or = math.log(or_crude)
        se_ln_or = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
        ci_lo = math.exp(ln_or - 1.96 * se_ln_or)
        ci_hi = math.exp(ln_or + 1.96 * se_ln_or)
        n = a + b + c + d
        denom = (a + b) * (c + d) * (a + c) * (b + d)
        chi2_calc = n * ((a * d - b * c) ** 2) / denom
        p_chi2_calc = chi2_sf(chi2_calc, 1)
        t3_map[factor] = {
            "counts": f"rec:{a}/{c},nonrec:{b}/{d}",
            "or_crude": or_crude,
            "ln_or": ln_or,
            "se_ln_or": se_ln_or,
            "ci_lo": ci_lo,
            "ci_hi": ci_hi,
            "chi2_calc": chi2_calc,
            "p_chi2_calc": p_chi2_calc,
            "printed_chi2": p_chi2,
            "printed_p": p_str,
        }

    # Multi-level Inflammatory phenotype chi-square check (sums to 44/75 vs header 42/77).
    rec_sum = sum(r for _, r, _ in PMC7027329_PHENO_TABLE3)
    non_sum = sum(nr for _, _, nr in PMC7027329_PHENO_TABLE3)
    tot_pheno = rec_sum + non_sum
    chi2_pheno = 0.0
    for _, r, nr in PMC7027329_PHENO_TABLE3:
        rt = r + nr
        er = rt * rec_sum / tot_pheno
        en = rt * non_sum / tot_pheno
        chi2_pheno += ((r - er) ** 2) / er + ((nr - en) ** 2) / en
    p_pheno = chi2_sf(chi2_pheno, 3)

    exp_b_mismatch = 0
    wald_mismatch = 0
    p_mismatch_df1 = 0
    ci_or_neg = 0
    est_outside_ci = 0
    ci_sig_conflict = 0

    for factor, b, se, wald_p, p_p, exp_b_p, ci_lo, ci_hi, coding, df_sens in PMC7027329_TABLE5:
        b_half = 0.0005
        se_half = 0.0005
        exp_b_calc = math.exp(b)
        exp_b_lo = math.exp(b - b_half)
        exp_b_hi = math.exp(b + b_half)
        exp_ok = (exp_b_lo - 0.0005) <= exp_b_p <= (exp_b_hi + 0.0005)
        if not exp_ok:
            exp_b_mismatch += 1

        wald_calc = (b / se) ** 2
        t_lo, t_hi = stat_abs_bounds(b, b_half, se - se_half, se + se_half)
        w_lo, w_hi = t_lo * t_lo, t_hi * t_hi
        wald_ok = (w_lo - 0.0005) <= wald_p <= (w_hi + 0.0005)
        if not wald_ok:
            wald_mismatch += 1

        p_from_b_se = chi2_sf(wald_calc, 1)
        p_from_wald_df1 = chi2_sf(wald_p, 1)
        p_from_wald_sens = chi2_sf(wald_p, df_sens)
        p_obs_lo, p_obs_hi = parse_p_bounds(f"{p_p:.3f}")
        p_df1_ok = intervals_overlap(
            chi2_sf(wald_p + 0.0005, 1), chi2_sf(max(0.0, wald_p - 0.0005), 1),
            p_obs_lo, p_obs_hi,
        )
        if not p_df1_ok:
            p_mismatch_df1 += 1

        or_ci_lo = math.exp(b - 1.96 * se)
        or_ci_hi = math.exp(b + 1.96 * se)
        lin_ci_lo = b - 1.96 * se
        lin_ci_hi = b + 1.96 * se

        neg_bound = (ci_lo < 0.0) or (ci_hi < 0.0)
        if neg_bound:
            ci_or_neg += 1
        outside_ci = not (ci_lo <= exp_b_p <= ci_hi)
        if outside_ci:
            est_outside_ci += 1
        ci_excl_1 = (ci_lo > 1.0) or (ci_hi < 1.0)
        sig_conflict = (ci_excl_1 and p_p >= 0.05) or ((not ci_excl_1) and p_p < 0.05)
        if sig_conflict:
            ci_sig_conflict += 1

        t3 = t3_map.get(factor)
        if t3:
            t3_or_s = f"{t3['or_crude']:.3f}"
            t3_lnor_s = f"{t3['ln_or']:.3f}"
            t3_se_s = f"{t3['se_ln_or']:.3f}"
            t3_chi2_p_s = f"{t3['chi2_calc']:.3f} / {fmt_p(t3['p_chi2_calc'])}"
        else:
            t3_or_s = "multi-level"
            t3_lnor_s = "multi-level"
            t3_se_s = "multi-level"
            t3_chi2_p_s = f"{chi2_pheno:.3f} / {fmt_p(p_pheno)} (df=3, sums 44/75)"

        issues = []
        if not exp_ok:
            issues.append("exp(B)!=Exp(B)")
        if not wald_ok:
            issues.append("Wald!=(B/SE)^2")
        if not p_df1_ok:
            issues.append("P!=chi2_1(Wald)")
        if neg_bound:
            issues.append("negative_OR_CI")
        if outside_ci:
            issues.append("Exp(B)_outside_CI")
        if sig_conflict:
            issues.append("CI_vs_P_conflict")
        if factor == "MEG3":
            issues.append("sign_reversed_vs_TableIII_and_prose")
        if factor == "Living environment":
            issues.append("TableIII_P=0.668_vs_prose_P<0.050")

        out_rows.append({
            "factor": factor,
            "coding_table4": coding,
            "b_printed": f"{b:.3f}",
            "se_printed": f"{se:.3f}",
            "wald_printed": f"{wald_p:.3f}",
            "p_printed": f"{p_p:.3f}",
            "exp_b_printed": f"{exp_b_p:.3f}",
            "ci_lo_printed": f"{ci_lo:.3f}",
            "ci_hi_printed": f"{ci_hi:.3f}",
            "exp_b_calc": f"{exp_b_calc:.3f}",
            "exp_b_round_match": "true" if exp_ok else "false",
            "wald_calc_b_over_se_sq": f"{wald_calc:.3f}",
            "wald_round_match": "true" if wald_ok else "false",
            "p_from_b_se_df1": fmt_p(p_from_b_se),
            "p_from_printed_wald_df1": fmt_p(p_from_wald_df1),
            "p_from_printed_wald_df_sens": fmt_p(p_from_wald_sens),
            "p_df1_match": "true" if p_df1_ok else "false",
            "wald_or_95ci_calc": f"{or_ci_lo:.3f} to {or_ci_hi:.3f}",
            "linear_95ci_calc": f"{lin_ci_lo:.3f} to {lin_ci_hi:.3f}",
            "t3_crude_or": t3_or_s,
            "t3_crude_ln_or": t3_lnor_s,
            "t3_crude_se_ln_or": t3_se_s,
            "t3_chi2_p_calc": t3_chi2_p_s,
            "falsification_issues": "; ".join(issues),
        })

    csv_path = OUT_DIR / "pmc7027329_table5_audit.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)

    return {
        "rows_written": len(out_rows),
        "exp_b_mismatch_count": exp_b_mismatch,
        "wald_mismatch_count": wald_mismatch,
        "p_mismatch_df1_count": p_mismatch_df1,
        "negative_or_ci_count": ci_or_neg,
        "exp_b_outside_own_ci_count": est_outside_ci,
        "ci_vs_p_conflict_count": ci_sig_conflict,
        "table3_living_env_chi2_p": {
            "chi2": round(t3_map["Living environment"]["chi2_calc"], 3),
            "p": round(t3_map["Living environment"]["p_chi2_calc"], 3),
        },
        "table3_meg3_crude": {
            "or": round(t3_map["MEG3"]["or_crude"], 3),
            "ln_or": round(t3_map["MEG3"]["ln_or"], 3),
            "se_ln_or": round(t3_map["MEG3"]["se_ln_or"], 3),
        },
        "table3_course_crude": {
            "or": round(t3_map["Course of disease"]["or_crude"], 3),
            "se_ln_or": round(t3_map["Course of disease"]["se_ln_or"], 3),
        },
        "table3_pheno_sums": {"recurrence_sum": rec_sum, "non_recurrence_sum": non_sum, "chi2": round(chi2_pheno, 3), "p": round(p_pheno, 4)},
        "csv_file": csv_path.name,
    }


def main():
    s1 = audit_pmc8339740()
    s2 = audit_pmc7027329()
    summary = {
        "checked_date": "2026-12-28",
        "scope": "direct_asthma observational biomarker/prognostic studies (not treatment trials)",
        "pmc8339740": {**PMC8339740_META, "audit_summary": s1},
        "pmc7027329": {**PMC7027329_META, "audit_summary": s2},
    }
    json_path = OUT_DIR / "regression_columns_summary.json"
    json_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {s1['csv_file']} ({s1['rows_written']} rows), {s2['csv_file']} ({s2['rows_written']} rows), {json_path.name}")
    print("PMC8339740:", json.dumps(s1))
    print("PMC7027329:", json.dumps(s2))


if __name__ == "__main__":
    main()
