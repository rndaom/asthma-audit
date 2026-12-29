#!/usr/bin/env python3
"""Standalone replication and sensitivity calculations for PMC12133172."""

import csv
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent
Z95 = 1.959963984540054


# ---------------------------------------------------------------------------
# Pure stdlib Student-t quantile (bisection on regularized incomplete beta)
# ---------------------------------------------------------------------------
def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-12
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


def _betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_cdf(t: float, df: int) -> float:
    x = df / (df + t * t)
    p = 0.5 * _betainc(0.5 * df, 0.5, x)
    return 1.0 - p if t >= 0.0 else p


def t_crit(df: int, prob: float = 0.975) -> float:
    lo, hi = 0.0, 100.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < prob:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------
# Meta-analysis estimators (log scale; Stata metan SE convention)
# ---------------------------------------------------------------------------
def _to_yi_sei(rows):
    ys = [math.log(r["est"]) for r in rows]
    ses = [(math.log(r["hi"]) - math.log(r["lo"])) / (2.0 * Z95) for r in rows]
    return ys, ses


def _reml_tau2(ys, ses) -> float:
    k = len(ys)
    if k <= 1:
        return 0.0

    def neg2ll(tau2: float) -> float:
        ws = [1.0 / (s * s + tau2) for s in ses]
        sw = sum(ws)
        mu = sum(w * y for w, y in zip(ws, ys)) / sw
        return (
            sum(math.log(s * s + tau2) for s in ses)
            + math.log(sw)
            + sum(w * (y - mu) ** 2 for w, y in zip(ws, ys))
        )

    # Coarse grid then golden-section refinement on [0, 5]
    best_t, best_v = 0.0, neg2ll(0.0)
    grid = [i * 0.005 for i in range(1, 201)] + [1.0 + i * 0.05 for i in range(1, 81)]
    for t in grid:
        v = neg2ll(t)
        if v < best_v:
            best_v, best_t = v, t
    a = max(0.0, best_t - 0.05)
    b = best_t + 0.05
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = b - gr * (b - a)
    d = a + gr * (b - a)
    fc, fd = neg2ll(c), neg2ll(d)
    for _ in range(80):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = neg2ll(c)
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = neg2ll(d)
    t_opt = 0.5 * (a + b)
    if neg2ll(0.0) <= neg2ll(t_opt):
        return 0.0
    return t_opt


def compute_all(rows):
    k = len(rows)
    ys, ses = _to_yi_sei(rows)
    ws_fe = [1.0 / (s * s) for s in ses]
    sw_fe = sum(ws_fe)
    mu_fe = sum(w * y for w, y in zip(ws_fe, ys)) / sw_fe
    se_fe = math.sqrt(1.0 / sw_fe)
    q = sum(w * (y - mu_fe) ** 2 for w, y in zip(ws_fe, ys))
    df = k - 1
    i2 = max(0.0, (q - df) / q * 100.0) if (k >= 2 and q > 0.0) else 0.0

    # DL
    if k >= 2:
        c = sw_fe - sum(w * w for w in ws_fe) / sw_fe
        tau2_dl = max(0.0, (q - df) / c) if c > 0.0 else 0.0
    else:
        tau2_dl = 0.0
    ws_dl = [1.0 / (s * s + tau2_dl) for s in ses]
    sw_dl = sum(ws_dl)
    mu_dl = sum(w * y for w, y in zip(ws_dl, ys)) / sw_dl
    se_dl = math.sqrt(1.0 / sw_dl)
    wts_dl = {r["row_id"]: 100.0 * w / sw_dl for r, w in zip(rows, ws_dl)}

    # REML + truncated HKSJ + 95% PI
    tau2_reml = _reml_tau2(ys, ses)
    ws_re = [1.0 / (s * s + tau2_reml) for s in ses]
    sw_re = sum(ws_re)
    mu_re = sum(w * y for w, y in zip(ws_re, ys)) / sw_re
    se_re = math.sqrt(1.0 / sw_re)

    if k >= 2:
        q_hk = sum(w * (y - mu_re) ** 2 for w, y in zip(ws_re, ys)) / df
        se_hk = math.sqrt(max(1.0, q_hk) / sw_re)
        tc = t_crit(df)
        hk_lo, hk_hi = math.exp(mu_re - tc * se_hk), math.exp(mu_re + tc * se_hk)
    else:
        hk_lo, hk_hi = math.exp(mu_re - Z95 * se_re), math.exp(mu_re + Z95 * se_re)

    if k >= 3:
        tc_pi = t_crit(k - 2)
        se_pi = math.sqrt(tau2_reml + se_re * se_re)
        pi_lo, pi_hi = f"{math.exp(mu_re - tc_pi * se_pi):.2f}", f"{math.exp(mu_re + tc_pi * se_pi):.2f}"
    else:
        pi_lo, pi_hi = "NA", "NA"

    return {
        "k": k,
        "dl_est": math.exp(mu_dl),
        "dl_lo": math.exp(mu_dl - Z95 * se_dl),
        "dl_hi": math.exp(mu_dl + Z95 * se_dl),
        "i2": i2,
        "tau2_dl": tau2_dl,
        "q": q,
        "fe_est": math.exp(mu_fe),
        "fe_lo": math.exp(mu_fe - Z95 * se_fe),
        "fe_hi": math.exp(mu_fe + Z95 * se_fe),
        "reml_est": math.exp(mu_re),
        "reml_lo": math.exp(mu_re - Z95 * se_re),
        "reml_hi": math.exp(mu_re + Z95 * se_re),
        "tau2_reml": tau2_reml,
        "hksj_lo": hk_lo,
        "hksj_hi": hk_hi,
        "pi_lo": pi_lo,
        "pi_hi": pi_hi,
        "wts_dl": wts_dl,
    }


# ---------------------------------------------------------------------------
# Embedded primary-verified dataset (zero scratch/ dependency)
# ---------------------------------------------------------------------------
PRIMARY_TRACE = [
    # Fig 2 — Current asthma (9 plotted rows)
    {
        "row_id": "F2-01",
        "figure": "Fig 2",
        "study": "Kim 2024 (pub 2025)",
        "pmid": "39608752",
        "pmcid": "",
        "doi": "10.1016/j.jaip.2024.11.013",
        "pub_year_actual": "2025",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "1.26 (1.19, 1.33)",
        "plot_est_ci": "1.26 (1.19, 1.33)",
        "plot_weight_pct": "21.48",
        "primary_metric": "aHR",
        "primary_exposure_def": "Asthma vs controls (adult NHIS)",
        "primary_outcome_def": "Death by suicide (1,383 events)",
        "primary_est_ci": "1.26 (1.19, 1.33)",
        "cohort_database_years": "Korean NHIS; >=20y; n=3,914,041; median 12.3y follow-up",
        "study_design_primary": "Nationwide cohort",
        "overlap_or_doublecount_flag": "unique",
        "discrepancy_type": "pub_year_label_and_metric_mixing",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Plot matches primary abstract aHR verbatim. Review labels year 2024 (Epub/DOI Nov 2024; issue Mar 2025). HR pooled directly as RR.",
    },
    {
        "row_id": "F2-02",
        "figure": "Fig 2",
        "study": "Chen 2024",
        "pmid": "39182318",
        "pmcid": "",
        "doi": "10.1016/j.psychres.2024.116087",
        "pub_year_actual": "2024",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "1.67 (1.24, 2.25)",
        "plot_est_ci": "1.67 (1.24, 2.25)",
        "plot_weight_pct": "12.09",
        "primary_metric": "aHR",
        "primary_exposure_def": "Current asthma (symptoms past year) vs no asthma",
        "primary_outcome_def": "Suicide mortality (285 deaths total)",
        "primary_est_ci": "1.67 (1.25, 2.24)",
        "cohort_database_years": "Taiwan 123 schools (age 11-16); n=153,526; follow-up to 2015 (20y)",
        "study_design_primary": "Community cohort",
        "overlap_or_doublecount_flag": "possible_overlap_with_Kuo2010_Taiwan_cohort",
        "discrepancy_type": "possible_cohort_overlap_minor_ci_diff_metric_mixing",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Possible participant overlap with Kuo 2010 in Taiwan school cohorts (11-16y, followed to 2015 vs 2007). Minor CI diff 1.24-2.25 vs abstract 1.25-2.24. HR pooled as RR.",
    },
    {
        "row_id": "F2-03",
        "figure": "Fig 2",
        "study": "Crump 2014",
        "pmid": "23611178",
        "pmcid": "",
        "doi": "10.1017/S0033291713000810",
        "pub_year_actual": "2014",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "1.56 (1.318, 1.845)",
        "plot_est_ci": "1.56 (1.32, 1.85)",
        "plot_weight_pct": "17.49",
        "primary_metric": "aHR",
        "primary_exposure_def": "Outpatient/inpatient asthma diagnosis (sex-stratified in Sheet 3)",
        "primary_outcome_def": "Suicide mortality (8,721 deaths)",
        "primary_est_ci": "not_printed_in_abstract (1.4-2.1x range across 5 conditions)",
        "cohort_database_years": "Swedish national cohort; >=18y; n=7,140,589; 2001-2008 (8y)",
        "study_design_primary": "National cohort",
        "overlap_or_doublecount_flag": "unique",
        "discrepancy_type": "table1_country_error_unverified_exact_number",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Sheet 3 pools women 1.71 (1.35-2.17) and men 1.44 (1.16-1.80) into 1.56 (1.318-1.845). Review Table 1 mislabels Country as USA instead of Sweden.",
    },
    {
        "row_id": "F2-04",
        "figure": "Fig 2",
        "study": "Kuo 2010",
        "pmid": "20634368",
        "pmcid": "",
        "doi": "10.1176/appi.ajp.2010.09101455",
        "pub_year_actual": "2010",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "2.51 (1.61, 3.93)",
        "plot_est_ci": "2.51 (1.61, 3.92)",
        "plot_weight_pct": "7.73",
        "primary_metric": "aHR",
        "primary_exposure_def": "Current asthma (symptoms past year) vs no asthma",
        "primary_outcome_def": "Suicide mortality",
        "primary_est_ci": "2.26 (1.43, 3.58)",
        "cohort_database_years": "Taiwan high schools (age 11-16); n=162,766; 1995-1996 to Dec 2007 (12y)",
        "study_design_primary": "Population cohort",
        "overlap_or_doublecount_flag": "possible_overlap_with_Chen2024_Taiwan_cohort",
        "discrepancy_type": "possible_cohort_overlap_estimate_diff_vs_abstract",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Abstract reports aHR 2.26 (1.43-3.58) vs workbook 2.51 (1.61-3.93). Source of difference unknown. Possible overlap with Chen 2024 cohort. CommentIn PMID 20826851.",
    },
    {
        "row_id": "F2-05",
        "figure": "Fig 2",
        "study": "Hoffman 2022",
        "pmid": "36552062",
        "pmcid": "PMC9775696",
        "doi": "10.3390/brainsci12121602",
        "pub_year_actual": "2022",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide ideation",
        "s002_est_ci": "1.28 (0.99, 1.26)",
        "plot_est_ci": "1.28 (1.13, 1.44)",
        "plot_weight_pct": "19.46",
        "primary_metric": "aOR",
        "primary_exposure_def": "History of asthma attack (medhx_6l; n=927 incl. 33 without asthma history)",
        "primary_outcome_def": "Suicidal ideation (baseline to 2y)",
        "primary_est_ci": "1.28 (0.99, 1.66) [p=0.066]",
        "cohort_database_years": "US ABCD Study; n=11,876; mean age 9.9y to 12.0y (2y follow-up)",
        "study_design_primary": "Prospective cohort",
        "overlap_or_doublecount_flag": "double_counted_within_Fig2_SI_and_SA",
        "discrepancy_type": "wrong_upper_ci_masked_by_metan_wrong_exposure_double_count",
        "access_status_2026_12_28": "full_text_pmc_xml_verified",
        "notes": "Table 3 Model 3 prints OR 1.28 (0.99-1.66), p=0.066 (NS). Workbook miscopied 1.66 as 1.26; Stata metan re-centered symmetrically to 1.28 (1.13, 1.44), inflating weight to 19.46%. Also maps asthma-attack history as current asthma.",
    },
    {
        "row_id": "F2-06",
        "figure": "Fig 2",
        "study": "Huh 2021",
        "pmid": "33418459",
        "pmcid": "",
        "doi": "10.1016/j.psychres.2020.113694",
        "pub_year_actual": "2021",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide ideation",
        "s002_est_ci": "2.10 (1.42, 3.11)",
        "plot_est_ci": "2.10 (1.42, 3.11)",
        "plot_weight_pct": "9.08",
        "primary_metric": "aOR",
        "primary_exposure_def": "Asthma diagnosis vs no diagnosis",
        "primary_outcome_def": "Suicidal thoughts (5.2% prevalence)",
        "primary_est_ci": "2.10 (1.42, 3.11)",
        "cohort_database_years": "KNHANES (Korea); n=16,059 in abstract (review Table 1 lists n=830, 4y)",
        "study_design_primary": "Cross-sectional survey (abstract)",
        "overlap_or_doublecount_flag": "unique",
        "discrepancy_type": "design_mismatch_and_table1_n_mismatch",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Plot matches abstract OR verbatim. Abstract describes KNHANES cross-sectional logistic regression (n=16,059), whereas review Table 1 calls it a 4-year prospective cohort (n=830, 63 events). OR pooled as RR.",
    },
    {
        "row_id": "F2-07",
        "figure": "Fig 2",
        "study": "Goodwin 2005",
        "pmid": "15798135",
        "pmcid": "PMC1449246",
        "doi": "10.2105/AJPH.2003.019109",
        "pub_year_actual": "2005",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide ideation",
        "s002_est_ci": "2.33 (1.03, 5.25)",
        "plot_est_ci": "2.33 (1.03, 5.26)",
        "plot_weight_pct": "3.07",
        "primary_metric": "aOR",
        "primary_exposure_def": "Asthma at wave 1 (current, 12-mo)",
        "primary_outcome_def": "Suicidal ideation at wave 2 (n=187)",
        "primary_est_ci": "2.33 (1.03, 5.25)",
        "cohort_database_years": "Baltimore ECA; waves 1981, 1982 (wave 2 ~1y), 1993-1996; n=3,481/3,504",
        "study_design_primary": "Community cohort",
        "overlap_or_doublecount_flag": "double_counted_within_Fig2_SI_and_SA",
        "discrepancy_type": "double_count_and_metric_mixing",
        "access_status_2026_12_28": "full_text_pmc_html_verified",
        "notes": "Table 4 matches verbatim. Pooled twice in Fig 2 overall (with F2-09). Wave 2 outcome follow-up is 1981 to 1982 (~1y), though review Table 1 lists 13 years.",
    },
    {
        "row_id": "F2-08",
        "figure": "Fig 2",
        "study": "Hoffman 2022",
        "pmid": "36552062",
        "pmcid": "PMC9775696",
        "doi": "10.3390/brainsci12121602",
        "pub_year_actual": "2022",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide attempt",
        "s002_est_ci": "1.92 (1.20, 3.09)",
        "plot_est_ci": "1.92 (1.20, 3.08)",
        "plot_weight_pct": "7.16",
        "primary_metric": "aOR",
        "primary_exposure_def": "History of asthma attack (medhx_6l; n=927 incl. 33 without asthma history)",
        "primary_outcome_def": "Suicide attempt (baseline to 2y)",
        "primary_est_ci": "1.92 (1.20, 3.09) [p=0.004]",
        "cohort_database_years": "US ABCD Study; n=11,876; mean age 9.9y to 12.0y (2y follow-up)",
        "study_design_primary": "Prospective cohort",
        "overlap_or_doublecount_flag": "double_counted_within_Fig2_SI_and_SA",
        "discrepancy_type": "wrong_exposure_double_count_metric_mixing",
        "access_status_2026_12_28": "full_text_pmc_xml_verified",
        "notes": "Table 4 Model 3 matches verbatim. Exposure is history of asthma attacks (not current asthma diagnosis); double-counted with F2-05 in Fig 2 overall.",
    },
    {
        "row_id": "F2-09",
        "figure": "Fig 2",
        "study": "Goodwin 2005",
        "pmid": "15798135",
        "pmcid": "PMC1449246",
        "doi": "10.2105/AJPH.2003.019109",
        "pub_year_actual": "2005",
        "review_exposure": "Current asthma",
        "review_outcome": "Suicide attempt",
        "s002_est_ci": "3.54 (1.40, 8.99)",
        "plot_est_ci": "3.54 (1.40, 8.97)",
        "plot_weight_pct": "2.44",
        "primary_metric": "aOR",
        "primary_exposure_def": "Asthma at wave 1 (current, 12-mo)",
        "primary_outcome_def": "Suicide attempt at wave 2 (n=86)",
        "primary_est_ci": "3.54 (1.40, 8.99)",
        "cohort_database_years": "Baltimore ECA; waves 1981, 1982 (wave 2 ~1y), 1993-1996; n=3,481/3,504",
        "study_design_primary": "Community cohort",
        "overlap_or_doublecount_flag": "double_counted_within_Fig2_SI_and_SA",
        "discrepancy_type": "double_count_and_metric_mixing",
        "access_status_2026_12_28": "full_text_pmc_html_verified",
        "notes": "Table 4 matches verbatim. Double-counted with F2-07 in Fig 2 overall. OR pooled as RR.",
    },
    # Fig 3 — Asthma history (10 plotted rows)
    {
        "row_id": "F3-01",
        "figure": "Fig 3",
        "study": "Chen 2024",
        "pmid": "39182318",
        "pmcid": "",
        "doi": "10.1016/j.psychres.2024.116087",
        "pub_year_actual": "2024",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "1.72 (1.16, 2.55)",
        "plot_est_ci": "1.72 (1.16, 2.55)",
        "plot_weight_pct": "10.87",
        "primary_metric": "aHR",
        "primary_exposure_def": "Previous asthma (history, no symptoms past year) vs no asthma",
        "primary_outcome_def": "Suicide mortality (285 deaths total)",
        "primary_est_ci": "1.72 (1.16, 2.54)",
        "cohort_database_years": "Taiwan 123 schools (age 11-16); n=153,526; follow-up to 2015 (20y)",
        "study_design_primary": "Community cohort",
        "overlap_or_doublecount_flag": "possible_overlap_with_Kuo2010_Taiwan_cohort",
        "discrepancy_type": "possible_cohort_overlap_minor_ci_diff_metric_mixing",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Possible overlap with Kuo 2010 Taiwan adolescent school cohort (F3-04). Minor CI diff 1.16-2.55 vs abstract 1.16-2.54. HR pooled as RR.",
    },
    {
        "row_id": "F3-02",
        "figure": "Fig 3",
        "study": "Crawford 2015",
        "pmid": "25596956",
        "pmcid": "PMC4326175",
        "doi": "10.1016/j.psychres.2014.12.012",
        "pub_year_actual": "2015",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "4.25 (1.73, 10.44)",
        "plot_est_ci": "4.25 (1.73, 10.44)",
        "plot_weight_pct": "4.94",
        "primary_metric": "aHR",
        "primary_exposure_def": "Family history of atopy (with or without atopy themselves; n=693, 6 suicides)",
        "primary_outcome_def": "Death from suicide",
        "primary_est_ci": "4.25 (1.73, 10.44) [family hx atopy, NOT asthma]",
        "cohort_database_years": "Glasgow Alumni; students 1948-1968; traced to 2012; n=11,463; 32 suicides",
        "study_design_primary": "Historical cohort",
        "overlap_or_doublecount_flag": "double_counted_within_Fig3_mort_and_SA",
        "discrepancy_type": "wrong_exposure_family_history_atopy_not_asthma",
        "access_status_2026_12_28": "full_text_pmc_xml_verified",
        "notes": "Table 2 row 'Family history of atopy (with or without atopy themselves)' (n=693, 6 suicides) extracted as participant 'Asthma history'. Own asthma Table 1 is HR 0.92 (0.13-6.73, 1 suicide); family history of asthma Table 2 is 2.44 (0.74-8.06).",
    },
    {
        "row_id": "F3-03",
        "figure": "Fig 3",
        "study": "Singhal 2014",
        "pmid": "24526464",
        "pmcid": "PMC4023515",
        "doi": "10.1177/0141076814522033",
        "pub_year_actual": "2014",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "1.85 (1.85, 1.90)",
        "plot_est_ci": "1.85 (1.83, 1.87)",
        "plot_weight_pct": "15.19",
        "primary_metric": "RR",
        "primary_exposure_def": "Hospital admission for asthma (ICD-10 J45-J46; n=2,500,814)",
        "primary_outcome_def": "Table 4 Death from suicide (n=662) vs Table 2 Self-harm (n=31,700)",
        "primary_est_ci": "1.2 (1.1, 1.3) [suicide death, T4]; 1.8 (1.8, 1.9) [self-harm, T2]",
        "cohort_database_years": "English HES & ONS mortality; 1999-2011; asthma n=2,500,814",
        "study_design_primary": "Record-linkage cohort",
        "overlap_or_doublecount_flag": "unique",
        "discrepancy_type": "mortality_estimate_mismatch_and_recentered_ci",
        "access_status_2026_12_28": "full_text_pmc_html_verified",
        "notes": "Workbook 1.85 (1.85-1.90) resembles the self-harm result but its origin is unclear. Its plot weight is 15.19% overall, or 39.9% of the 38.11% allocated to mortality rows. Refitting those four rows alone gives 83.56%. Table 4 uses a hospital comparison cohort.",
    },
    {
        "row_id": "F3-04",
        "figure": "Fig 3",
        "study": "Kuo 2010",
        "pmid": "20634368",
        "pmcid": "",
        "doi": "10.1176/appi.ajp.2010.09101455",
        "pub_year_actual": "2010",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "1.91 (0.98, 3.71)",
        "plot_est_ci": "1.91 (0.98, 3.72)",
        "plot_weight_pct": "7.11",
        "primary_metric": "aHR",
        "primary_exposure_def": "Previous asthma (history, no symptoms past year) vs no asthma",
        "primary_outcome_def": "Suicide mortality",
        "primary_est_ci": "1.76 (0.90, 3.43)",
        "cohort_database_years": "Taiwan high schools (age 11-16); n=162,766; 1995-1996 to Dec 2007 (12y)",
        "study_design_primary": "Population cohort",
        "overlap_or_doublecount_flag": "possible_overlap_with_Chen2024_Taiwan_cohort",
        "discrepancy_type": "possible_cohort_overlap_estimate_diff_vs_abstract",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Abstract reports aHR 1.76 (0.90-3.43) vs workbook 1.91 (0.98-3.71). Source of difference unknown. Possible overlap with Chen 2024 Taiwan cohort (F3-01).",
    },
    {
        "row_id": "F3-05",
        "figure": "Fig 3",
        "study": "Hoffman 2022",
        "pmid": "36552062",
        "pmcid": "PMC9775696",
        "doi": "10.3390/brainsci12121602",
        "pub_year_actual": "2022",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide ideation",
        "s002_est_ci": "1.04 (0.86, 1.25)",
        "plot_est_ci": "1.04 (0.86, 1.25)",
        "plot_weight_pct": "13.95",
        "primary_metric": "aOR",
        "primary_exposure_def": "Asthma history (parent report; n=2,282)",
        "primary_outcome_def": "Suicidal ideation (baseline to 2y)",
        "primary_est_ci": "1.04 (0.86, 1.25) [p=1]",
        "cohort_database_years": "US ABCD Study; n=11,876; mean age 9.9y to 12.0y (2y follow-up)",
        "study_design_primary": "Prospective cohort",
        "overlap_or_doublecount_flag": "double_counted_within_Fig3_SI_and_SA",
        "discrepancy_type": "double_count_and_metric_mixing",
        "access_status_2026_12_28": "full_text_pmc_xml_verified",
        "notes": "Table 3 Model 3 matches verbatim. Double-counted with F3-06 in Fig 3 overall.",
    },
    {
        "row_id": "F3-06",
        "figure": "Fig 3",
        "study": "Hoffman 2022",
        "pmid": "36552062",
        "pmcid": "PMC9775696",
        "doi": "10.3390/brainsci12121602",
        "pub_year_actual": "2022",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide attempt",
        "s002_est_ci": "1.33 (0.92, 1.93)",
        "plot_est_ci": "1.33 (0.92, 1.93)",
        "plot_weight_pct": "11.24",
        "primary_metric": "aOR",
        "primary_exposure_def": "Asthma history (parent report; n=2,282)",
        "primary_outcome_def": "Suicide attempt (baseline to 2y)",
        "primary_est_ci": "1.33 (0.92, 1.93) [p=0.162]",
        "cohort_database_years": "US ABCD Study; n=11,876; mean age 9.9y to 12.0y (2y follow-up)",
        "study_design_primary": "Prospective cohort",
        "overlap_or_doublecount_flag": "double_counted_within_Fig3_SI_and_SA",
        "discrepancy_type": "double_count_and_metric_mixing",
        "access_status_2026_12_28": "full_text_pmc_xml_verified",
        "notes": "Table 4 Model 3 matches verbatim. Double-counted with F3-05 in Fig 3 overall.",
    },
    {
        "row_id": "F3-07",
        "figure": "Fig 3",
        "study": "Bolton 2015",
        "pmid": "25032807",
        "pmcid": "",
        "doi": "10.1017/S0033291714001639",
        "pub_year_actual": "2015",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide attempt",
        "s002_est_ci": "1.03 (0.88, 1.22)",
        "plot_est_ci": "1.03 (0.87, 1.21)",
        "plot_weight_pct": "14.22",
        "primary_metric": "aOR",
        "primary_exposure_def": "Physician-diagnosed asthma",
        "primary_outcome_def": "Suicide attempt (8,641 cases vs 25,923 controls)",
        "primary_est_ci": "not_printed_in_abstract",
        "cohort_database_years": "Manitoba Population Health Repository; 1996-2009 (13y); 8,641 SA cases",
        "study_design_primary": "Balancing-score matched case-control",
        "overlap_or_doublecount_flag": "unique",
        "discrepancy_type": "design_and_unverified_exact_number",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Review Table 1 sample size 8400 matches the death analysis (2100 + 6300). The attempt analysis includes 8641 cases and 25923 controls. Asthma-specific estimate unavailable in the abstract.",
    },
    {
        "row_id": "F3-08",
        "figure": "Fig 3",
        "study": "Crawford 2015",
        "pmid": "25596956",
        "pmcid": "PMC4326175",
        "doi": "10.1016/j.psychres.2014.12.012",
        "pub_year_actual": "2015",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide attempt",
        "s002_est_ci": "0.92 (0.13, 6.73)",
        "plot_est_ci": "0.92 (0.13, 6.62)",
        "plot_weight_pct": "1.38",
        "primary_metric": "aHR",
        "primary_exposure_def": "Asthma (with or without atopy; n=387, 1 suicide death)",
        "primary_outcome_def": "Death from suicide (NO suicide attempt outcome in study)",
        "primary_est_ci": "0.92 (0.13, 6.73) [death from suicide, NOT attempt]",
        "cohort_database_years": "Glasgow Alumni; students 1948-1968; traced to 2012; n=11,463; 32 suicides",
        "study_design_primary": "Historical cohort",
        "overlap_or_doublecount_flag": "double_counted_within_Fig3_mort_and_SA",
        "discrepancy_type": "wrong_outcome_mortality_as_attempt_double_count",
        "access_status_2026_12_28": "full_text_pmc_xml_verified",
        "notes": "Table 1 Model 2 asthma death-from-suicide HR 0.92 (0.13-6.73; 1 death) placed into Suicide attempt subgroup. Study has no suicide-attempt endpoint.",
    },
    {
        "row_id": "F3-09",
        "figure": "Fig 3",
        "study": "Schumock 2012",
        "pmid": "22698520",
        "pmcid": "",
        "doi": "10.1016/j.jaci.2012.04.035",
        "pub_year_actual": "2012",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide attempt",
        "s002_est_ci": "0.70 (0.36, 1.39)",
        "plot_est_ci": "0.70 (0.36, 1.38)",
        "plot_weight_pct": "7.00",
        "primary_metric": "aOR",
        "primary_exposure_def": "Current LTMA use vs never-use WITHIN ASTHMA cohort (no non-asthma comparator)",
        "primary_outcome_def": "Suicide attempt (344 cases, 3,438 controls)",
        "primary_est_ci": "0.70 (0.36, 1.39) [LTMA vs non-LTMA inside asthma]",
        "cohort_database_years": "US LifeLink Claims; age 5-24y; 344 cases + 3,438 controls",
        "study_design_primary": "Nested case-control (within asthma)",
        "overlap_or_doublecount_flag": "unique",
        "discrepancy_type": "wrong_comparator_drug_vs_drug_inside_asthma",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "LTMA use versus never use within asthma. The 3438 in review Table 1 matches the number of controls. The abstract also reports 344 cases.",
    },
    {
        "row_id": "F3-10",
        "figure": "Fig 3",
        "study": "Christiansen 2012",
        "pmid": "20947873",
        "pmcid": "",
        "doi": "10.1136/jech.2009.103887",
        "pub_year_actual": "2012",
        "review_exposure": "Asthma history",
        "review_outcome": "Suicide attempt",
        "s002_est_ci": "1.69 (1.42, 2.01)",
        "plot_est_ci": "1.69 (1.42, 2.01)",
        "plot_weight_pct": "14.10",
        "primary_metric": "OR/IRR (unverified)",
        "primary_exposure_def": "Somatic hospital contact for asthma",
        "primary_outcome_def": "Attempted suicide (3,465 cases, 69,300 controls)",
        "primary_est_ci": "not_printed_in_abstract",
        "cohort_database_years": "Danish Civil Register; born 1983-1989; 403,431 cohort; 72,765 nested CC",
        "study_design_primary": "Nested case-control",
        "overlap_or_doublecount_flag": "unique",
        "discrepancy_type": "design_and_unverified_exact_number",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "Abstract notes asthma was associated with attempted suicide though 'not all the mentioned diagnoses were significant in the adjusted model'; exact 1.69 (1.42-2.01) is behind paywall.",
    },
    # Unplotted notable Sheet 3 row
    {
        "row_id": "S3-KIM-NO",
        "figure": "Sheet 3 only",
        "study": "Kim 2024 (pub 2025) non-obese",
        "pmid": "39608752",
        "pmcid": "",
        "doi": "10.1016/j.jaip.2024.11.013",
        "pub_year_actual": "2025",
        "review_exposure": "Asthma phenotype: non-obese",
        "review_outcome": "Suicide mortality",
        "s002_est_ci": "1.37 (1.27, 1.64)",
        "plot_est_ci": "not_plotted",
        "plot_weight_pct": "NA",
        "primary_metric": "aHR",
        "primary_exposure_def": "Non-obese asthma phenotype vs controls",
        "primary_outcome_def": "Death by suicide",
        "primary_est_ci": "1.37 (1.27, 1.64) [asymmetric in primary abstract]",
        "cohort_database_years": "Korean NHIS; >=20y; n=3,914,041; median 12.3y follow-up",
        "study_design_primary": "Nationwide cohort",
        "overlap_or_doublecount_flag": "unplotted_phenotype_subset",
        "discrepancy_type": "primary_abstract_ci_asymmetry_unplotted",
        "access_status_2026_12_28": "pubmed_abstract_and_crossref_verified_closed_fulltext",
        "notes": "2.37x log-CI asymmetry originates verbatim in primary abstract PMID 39608752; not entered in Sheet 4 or Fig 2.",
    },
]

# Helper lookup dicts for recalculations
def _row(row_id, est, lo, hi):
    return {"row_id": row_id, "est": est, "lo": lo, "hi": hi}


# Workbook / plotted inputs (exact Sheet 4 values; Stata metan uses CI width)
F2_WB = [
    _row("F2-01", 1.26, 1.19, 1.33),
    _row("F2-02", 1.67, 1.24, 2.25),
    _row("F2-03", 1.56, 1.318, 1.845),
    _row("F2-04", 2.51, 1.61, 3.93),
    _row("F2-05", 1.28, 0.99, 1.26),  # corrupted upper CI (true: 1.66)
    _row("F2-06", 2.10, 1.42, 3.11),
    _row("F2-07", 2.33, 1.03, 5.25),
    _row("F2-08", 1.92, 1.20, 3.09),
    _row("F2-09", 3.54, 1.40, 8.99),
]
F2_MORT_WB = F2_WB[:4]
F2_SI_WB = F2_WB[4:7]
F2_SA_WB = F2_WB[7:9]

F3_WB = [
    _row("F3-01", 1.72, 1.16, 2.55),
    _row("F3-02", 4.25, 1.73, 10.44),  # family hx of atopy
    _row("F3-03", 1.85, 1.85, 1.90),
    _row("F3-04", 1.91, 0.98, 3.71),
    _row("F3-05", 1.04, 0.86, 1.25),
    _row("F3-06", 1.33, 0.92, 1.93),
    _row("F3-07", 1.03, 0.88, 1.22),
    _row("F3-08", 0.92, 0.13, 6.73),   # death from suicide placed in SA
    _row("F3-09", 0.70, 0.36, 1.39),   # LTMA vs non-LTMA inside asthma
    _row("F3-10", 1.69, 1.42, 2.01),
]
F3_MORT_WB = F3_WB[:4]
F3_SI_WB = F3_WB[4:5]
F3_SA_WB = F3_WB[5:10]

# Corrected primary-source substitutions
HOFFMAN_F2_SI_FIX = _row("F2-05", 1.28, 0.99, 1.66)
KUO_F2_ABS = _row("F2-04", 2.26, 1.43, 3.58)
CHEN_F2_ABS = _row("F2-02", 1.67, 1.25, 2.24)
SINGHAL_T4_FIX = _row("F3-03", 1.20, 1.10, 1.30)
CRAWFORD_T1_MORT = _row("F3-08", 0.92, 0.13, 6.73)
CHEN_F3_ABS = _row("F3-01", 1.72, 1.16, 2.54)
KUO_F3_ABS = _row("F3-04", 1.76, 0.90, 3.43)

SCENARIOS = [
    # --- Printed reproductions ---
    ("R01", "Fig 2", "Overall", "printed_reproduction", "Exact Sheet 4 / Fig 2 reproduction (9 rows)", "1.62 (1.38, 1.88); I2=74.3%", F2_WB),
    ("R02", "Fig 2", "Suicide mortality", "printed_reproduction", "Exact Sheet 4 / Fig 2 mortality (4 rows)", "1.58 (1.26, 1.98); I2=82.1%", F2_MORT_WB),
    ("R03", "Fig 2", "Suicide ideation", "printed_reproduction", "Exact Sheet 4 / Fig 2 ideation (3 rows)", "1.69 (1.10, 2.59); I2=72.8%", F2_SI_WB),
    ("R04", "Fig 2", "Suicide attempt", "printed_reproduction", "Exact Sheet 4 / Fig 2 attempt (2 rows)", "2.27 (1.33, 3.89); I2=24.3%", F2_SA_WB),
    ("R05", "Fig 3", "Overall", "printed_reproduction", "Exact Sheet 4 / Fig 3 reproduction (10 rows)", "1.43 (1.12, 1.83); I2=91.0%", F3_WB),
    ("R06", "Fig 3", "Suicide mortality", "printed_reproduction", "Exact Sheet 4 / Fig 3 mortality (4 rows)", "1.87 (1.64, 2.14); I2=12.5%", F3_MORT_WB),
    ("R07", "Fig 3", "Suicide ideation", "printed_reproduction", "Exact Sheet 4 / Fig 3 ideation (1 row)", "1.04 (0.86, 1.25); I2=.%", F3_SI_WB),
    ("R08", "Fig 3", "Suicide attempt", "printed_reproduction", "Exact Sheet 4 / Fig 3 attempt (5 rows)", "1.20 (0.86, 1.67); I2=79.8%", F3_SA_WB),
    # --- Fig 2 sensitivities ---
    ("S01", "Fig 2", "Suicide ideation", "correction_sensitivity", "Replace Hoffman 2022 SI CI 0.99-1.26 -> primary T3 0.99-1.66", "1.69 (1.10, 2.59); I2=72.8%", [HOFFMAN_F2_SI_FIX, F2_WB[5], F2_WB[6]]),
    ("S02", "Fig 2", "Overall", "correction_sensitivity", "Replace Hoffman 2022 SI CI 0.99-1.26 -> primary T3 0.99-1.66", "1.62 (1.38, 1.88); I2=74.3%", [r if r["row_id"] != "F2-05" else HOFFMAN_F2_SI_FIX for r in F2_WB]),
    ("S03", "Fig 2", "Suicide mortality", "dedup_sensitivity", "Assume Taiwan overlap, keep Chen 2024 (20y, abstract CI), drop Kuo 2010", "1.58 (1.26, 1.98); I2=82.1%", [F2_WB[0], CHEN_F2_ABS, F2_WB[2]]),
    ("S04", "Fig 2", "Suicide mortality", "dedup_sensitivity", "Assume Taiwan overlap, keep Kuo 2010 (12y, abstract aHR 2.26), drop Chen 2024", "1.58 (1.26, 1.98); I2=82.1%", [F2_WB[0], F2_WB[2], KUO_F2_ABS]),
    ("S05", "Fig 2", "Overall", "combined_sensitivity", "Hoffman SI fix + drop Kuo 2010 + Chen abstract CI (8 rows, still 2x Hoffman/Goodwin)", "1.62 (1.38, 1.88); I2=74.3%", [F2_WB[0], CHEN_F2_ABS, F2_WB[2], HOFFMAN_F2_SI_FIX, F2_WB[5], F2_WB[6], F2_WB[7], F2_WB[8]]),
    ("S06", "Fig 2", "Overall", "combined_sensitivity", "One row per cohort (keep SI for Hoffman/Goodwin, drop Kuo 2010; 6 unique cohorts)", "1.62 (1.38, 1.88); I2=74.3%", [F2_WB[0], CHEN_F2_ABS, F2_WB[2], HOFFMAN_F2_SI_FIX, F2_WB[5], F2_WB[6]]),
    ("S07", "Fig 2", "Overall", "combined_sensitivity", "One row per cohort (keep SA for Hoffman/Goodwin, drop Kuo 2010; 6 unique cohorts)", "1.62 (1.38, 1.88); I2=74.3%", [F2_WB[0], CHEN_F2_ABS, F2_WB[2], F2_WB[5], F2_WB[7], F2_WB[8]]),
    ("S08", "Fig 2", "Overall", "strict_design_sensitivity", "Exclude cross-sectional Huh 2021 (5 unique cohorts, keep SI for Hoffman/Goodwin, drop Kuo)", "1.62 (1.38, 1.88); I2=74.3%", [F2_WB[0], CHEN_F2_ABS, F2_WB[2], HOFFMAN_F2_SI_FIX, F2_WB[6]]),
    ("S09", "Fig 2", "Suicide ideation", "strict_design_sensitivity", "Exclude cross-sectional Huh 2021 (Hoffman fix + Goodwin SI)", "1.69 (1.10, 2.59); I2=72.8%", [HOFFMAN_F2_SI_FIX, F2_WB[6]]),
    # --- Fig 3 sensitivities ---
    ("S10", "Fig 3", "Suicide mortality", "correction_sensitivity", "Replace Singhal 2014 workbook 1.85 -> Table 4 suicide death 1.2 (1.1-1.3)", "1.87 (1.64, 2.14); I2=12.5%", [F3_WB[0], F3_WB[1], SINGHAL_T4_FIX, F3_WB[3]]),
    ("S11", "Fig 3", "Suicide mortality", "correction_sensitivity", "Singhal T4 fix + replace Crawford T2 family-hx-atopy (4.25) with T1 own asthma (0.92)", "1.87 (1.64, 2.14); I2=12.5%", [F3_WB[0], CRAWFORD_T1_MORT, SINGHAL_T4_FIX, F3_WB[3]]),
    ("S12", "Fig 3", "Suicide mortality", "combined_sensitivity", "Mortality sensitivity, Chen abs + Singhal T4 + Crawford T1 (drop Kuo)", "1.87 (1.64, 2.14); I2=12.5%", [CHEN_F3_ABS, CRAWFORD_T1_MORT, SINGHAL_T4_FIX]),
    ("S13", "Fig 3", "Suicide mortality", "combined_sensitivity", "Mortality sensitivity, Kuo abs (1.76) + Singhal T4 + Crawford T1 (drop Chen)", "1.87 (1.64, 2.14); I2=12.5%", [KUO_F3_ABS, CRAWFORD_T1_MORT, SINGHAL_T4_FIX]),
    ("S14", "Fig 3", "Suicide attempt", "correction_sensitivity", "Drop misclassified Crawford mortality (0.92) & within-asthma Schumock LTMA (0.70)", "1.20 (0.86, 1.67); I2=79.8%", [F3_WB[5], F3_WB[6], F3_WB[9]]),
    ("S15", "Fig 3", "Overall", "correction_sensitivity", "Singhal T4 fix only (10 rows)", "1.43 (1.12, 1.83); I2=91.0%", [r if r["row_id"] != "F3-03" else SINGHAL_T4_FIX for r in F3_WB]),
    ("S16", "Fig 3", "Overall", "combined_sensitivity", "Fig 3 sensitivity (1 row/cohort, keep Hoffman SA; Chen abs, Singhal T4, Crawford T1, Bolton, Christiansen)", "1.43 (1.12, 1.83); I2=91.0%", [CHEN_F3_ABS, CRAWFORD_T1_MORT, SINGHAL_T4_FIX, F3_WB[5], F3_WB[6], F3_WB[9]]),
    ("S17", "Fig 3", "Overall", "combined_sensitivity", "Fig 3 sensitivity (1 row/cohort, keep Hoffman SI; Chen abs, Singhal T4, Crawford T1, Bolton, Christiansen)", "1.43 (1.12, 1.83); I2=91.0%", [CHEN_F3_ABS, CRAWFORD_T1_MORT, SINGHAL_T4_FIX, F3_WB[4], F3_WB[6], F3_WB[9]]),
]

CITATIONS_NOTICES = [
    ("PMC12133172", "40460338", "10.1371/journal.pone.0325150", "review", "2025", "PLoS One", "none", "none", "2", "4", "False", "0", "OpenAlex citing-works list HTTP 429; aggregate counts retrieved HTTP 200", "2026-12-28"),
    ("Kim 2024/2025", "39608752", "10.1016/j.jaip.2024.11.013", "primary_included", "2025", "J Allergy Clin Immunol Pract", "none", "none", "13", "NA", "NA", "NA", "PubMed XML + CrossRef HTTP 200", "2026-12-28"),
    ("Chen 2024", "39182318", "10.1016/j.psychres.2024.116087", "primary_included", "2024", "Psychiatry Res", "none", "none", "4", "NA", "NA", "NA", "PubMed XML + CrossRef HTTP 200", "2026-12-28"),
    ("Hoffman 2022", "36552062", "10.3390/brainsci12121602", "primary_included", "2022", "Brain Sci", "none", "none", "12", "NA", "NA", "NA", "PMC9775696 full XML + PubMed + CrossRef HTTP 200", "2026-12-28"),
    ("Huh 2021", "33418459", "10.1016/j.psychres.2020.113694", "primary_included", "2021", "Psychiatry Res", "none", "none", "12", "NA", "NA", "NA", "PubMed XML + CrossRef HTTP 200", "2026-12-28"),
    ("Bolton 2015", "25032807", "10.1017/S0033291714001639", "primary_included", "2015", "Psychol Med", "none", "none", "94", "NA", "NA", "NA", "PubMed XML + CrossRef HTTP 200", "2026-12-28"),
    ("Crawford 2015", "25596956", "10.1016/j.psychres.2014.12.012", "primary_included", "2015", "Psychiatry Res", "none", "none", "8", "NA", "NA", "NA", "PMC4326175 full XML + PubMed + CrossRef HTTP 200", "2026-12-28"),
    ("Crump 2014", "23611178", "10.1017/S0033291713000810", "primary_included", "2014", "Psychol Med", "none", "none", "185", "NA", "NA", "NA", "PubMed XML + CrossRef HTTP 200", "2026-12-28"),
    ("Singhal 2014", "24526464", "10.1177/0141076814522033", "primary_included", "2014", "J R Soc Med", "none", "none", "254", "NA", "NA", "NA", "PMC4023515 full HTML + PubMed + CrossRef HTTP 200", "2026-12-28"),
    ("Schumock 2012", "22698520", "10.1016/j.jaci.2012.04.035", "primary_included", "2012", "J Allergy Clin Immunol", "none", "none", "57", "NA", "NA", "NA", "PubMed XML + CrossRef HTTP 200", "2026-12-28"),
    ("Christiansen 2012", "20947873", "10.1136/jech.2009.103887", "primary_included", "2012", "J Epidemiol Community Health", "none", "none", "38", "NA", "NA", "NA", "PubMed XML + CrossRef HTTP 200", "2026-12-28"),
    ("Kuo 2010", "20634368", "10.1176/appi.ajp.2010.09101455", "primary_included", "2010", "Am J Psychiatry", "CommentIn:20826851", "none", "83", "NA", "NA", "NA", "PubMed XML + CrossRef HTTP 200", "2026-12-28"),
    ("Goodwin 2005", "15798135", "10.2105/AJPH.2003.019109", "primary_included", "2005", "Am J Public Health", "none", "none", "92", "NA", "NA", "NA", "PMC1449246 full HTML + PubMed + CrossRef HTTP 200", "2026-12-28"),
]


def main() -> None:
    # 1. primary_trace.csv
    pt_cols = list(PRIMARY_TRACE[0].keys())
    with (BASE / "primary_trace.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=pt_cols)
        w.writeheader()
        w.writerows(PRIMARY_TRACE)

    # 2. recalculations.csv
    rec_cols = [
        "scenario_id", "figure", "subgroup", "scenario_type", "description", "printed_benchmark",
        "k", "dl_est", "dl_lo", "dl_hi", "i2_pct", "tau2_dl", "q_stat",
        "fe_est", "fe_lo", "fe_hi", "reml_est", "reml_lo", "reml_hi", "tau2_reml",
        "hksj_lo", "hksj_hi", "pi_lo", "pi_hi",
    ]
    rec_rows = []
    for sid, fig, sub, stype, desc, bench, rows in SCENARIOS:
        res = compute_all(rows)
        rec_rows.append({
            "scenario_id": sid,
            "figure": fig,
            "subgroup": sub,
            "scenario_type": stype,
            "description": desc,
            "printed_benchmark": bench,
            "k": res["k"],
            "dl_est": f"{res['dl_est']:.3f}",
            "dl_lo": f"{res['dl_lo']:.3f}",
            "dl_hi": f"{res['dl_hi']:.3f}",
            "i2_pct": f"{res['i2']:.1f}",
            "tau2_dl": f"{res['tau2_dl']:.4f}",
            "q_stat": f"{res['q']:.3f}",
            "fe_est": f"{res['fe_est']:.3f}",
            "fe_lo": f"{res['fe_lo']:.3f}",
            "fe_hi": f"{res['fe_hi']:.3f}",
            "reml_est": f"{res['reml_est']:.3f}",
            "reml_lo": f"{res['reml_lo']:.3f}",
            "reml_hi": f"{res['reml_hi']:.3f}",
            "tau2_reml": f"{res['tau2_reml']:.4f}",
            "hksj_lo": f"{res['hksj_lo']:.3f}",
            "hksj_hi": f"{res['hksj_hi']:.3f}",
            "pi_lo": res["pi_lo"],
            "pi_hi": res["pi_hi"],
        })
    with (BASE / "recalculations.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rec_cols)
        w.writeheader()
        w.writerows(rec_rows)

    # 3. citations_and_notices.csv
    cn_cols = [
        "study_label", "pmid", "doi", "role", "pub_year", "journal",
        "pubmed_comments_corrections", "crossref_updates", "crossref_cited_by",
        "openalex_cited_by", "openalex_is_retracted", "pubmed_cited_in",
        "access_notes", "access_date",
    ]
    with (BASE / "citations_and_notices.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cn_cols)
        w.writeheader()
        for tup in CITATIONS_NOTICES:
            w.writerow(dict(zip(cn_cols, tup)))

    # Print readable summary
    print(f"Wrote primary_trace.csv ({len(PRIMARY_TRACE)} rows), recalculations.csv ({len(rec_rows)} rows), citations_and_notices.csv ({len(CITATIONS_NOTICES)} rows)")
    print("\n=== RECALCULATIONS SUMMARY ===")
    for r in rec_rows:
        print(
            f"  {r['scenario_id']} {r['figure']:5s} {r['subgroup']:17s} k={r['k']:2d} | "
            f"DL={r['dl_est']} [{r['dl_lo']}, {r['dl_hi']}] I2={r['i2_pct']:>4s}% | "
            f"REML-HK={r['reml_est']} [{r['hksj_lo']}, {r['hksj_hi']}] PI=[{r['pi_lo']}, {r['pi_hi']}]"
        )
    # Show Hoffman weight shift in S02 and Singhal weight shift in S10
    s02 = compute_all([r if r["row_id"] != "F2-05" else HOFFMAN_F2_SI_FIX for r in F2_WB])
    r01 = compute_all(F2_WB)
    print(f"\nHoffman F2-05 weight in Fig 2 Overall: {r01['wts_dl']['F2-05']:.2f}% -> {s02['wts_dl']['F2-05']:.2f}%")
    s01 = compute_all([HOFFMAN_F2_SI_FIX, F2_WB[5], F2_WB[6]])
    r03 = compute_all(F2_SI_WB)
    print(f"Hoffman F2-05 weight in Fig 2 SI:      {r03['wts_dl']['F2-05']:.2f}% -> {s01['wts_dl']['F2-05']:.2f}%")
    s10 = compute_all([F3_WB[0], F3_WB[1], SINGHAL_T4_FIX, F3_WB[3]])
    r06 = compute_all(F3_MORT_WB)
    print(f"Singhal F3-03 weight in Fig 3 Mort:    {r06['wts_dl']['F3-03']:.2f}% -> {s10['wts_dl']['F3-03']:.2f}%")


if __name__ == "__main__":
    main()
