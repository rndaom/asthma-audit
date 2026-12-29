#!/usr/bin/env python3
"""Standalone numerical replication for direct-asthma-p-range-1.

Recomputes p-value range flags, regression/OR/CI checks, contingency tables,
two-sample t-tests, and cross-table/prose consistency checks for six sole-v1
PMC .1.xml records (PMC10163641.1, PMC10795248.1, PMC11856950.1,
PMC12980147.1, PMC13461206.1, PMC13596864.1).

Requires only Python 3 standard library modules and reads no external files.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

Z95 = 1.959963984540054

TABLE_CHECK_FIELDS = [
    "pmcid",
    "pmid",
    "doi",
    "queue_source",
    "queue_flag",
    "table_id",
    "row_label",
    "metric",
    "reported_values",
    "recomputed_values",
    "check_class",
    "delta_or_summary",
    "disposition",
    "notes",
]

ALT_EXP_FIELDS = [
    "pmcid",
    "pmid",
    "issue_ref",
    "candidate_explanation",
    "test_performed",
    "result",
    "supports_explanation",
    "remaining_gap",
]

NOTICE_FIELDS = [
    "pmcid",
    "pmid",
    "doi",
    "pubmed_comments_corrections",
    "crossref_updated_by",
    "crossref_update_to",
    "openalex_status",
    "pubmed_elink_cited_by",
    "crossref_cited_by",
    "citing_pmcs_total",
    "citing_pmcs_fetched",
    "citing_pmcs_404",
    "citing_no_pmcid",
    "citing_sr_ma_count",
    "flagged_value_propagated",
    "notes",
]


def norm_p_2s(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def _betacf(a: float, b: float, x: float) -> float:
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < 1e-300:
        d = 1e-300
    d = 1.0 / d
    h = d
    for m in range(1, 201):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        c = 1.0 + aa / c
        if abs(d) < 1e-300:
            d = 1e-300
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        c = 1.0 + aa / c
        if abs(d) < 1e-300:
            d = 1e-300
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return h


def t_p_2s(t: float, df: float) -> float:
    x = df / (df + t * t)
    a = df / 2.0
    b = 0.5
    bt = math.exp(
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def chi2_p(x: float, df: int) -> float:
    a = df / 2.0
    y = x / 2.0
    if y <= 0.0:
        return 1.0
    gln = math.lgamma(a)
    if y < a + 1.0:
        ap = a
        s = 1.0 / a
        delta = s
        for _ in range(200):
            ap += 1.0
            delta *= y / ap
            s += delta
            if abs(delta) < abs(s) * 1e-12:
                break
        return 1.0 - s * math.exp(-y + a * math.log(y) - gln)
    b = y + 1.0 - a
    c = 1e300
    d = 1.0 / b
    h = d
    for i in range(1, 200):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-300:
            d = 1e-300
        c = b + an / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-12:
            break
    return math.exp(-y + a * math.log(y) - gln) * h


def t_indep(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> tuple[float, float, float, float, float]:
    sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / (n1 + n2 - 2)
    tp = (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
    pp = t_p_2s(abs(tp), n1 + n2 - 2)
    v1 = s1 * s1 / n1
    v2 = s2 * s2 / n2
    tw = (m1 - m2) / math.sqrt(v1 + v2)
    dfw = (v1 + v2) ** 2 / ((v1 * v1) / (n1 - 1) + (v2 * v2) / (n2 - 1))
    pw = t_p_2s(abs(tw), dfw)
    return tp, pp, tw, dfw, pw


def chi2_2x2(a: int, b: int, c: int, d: int) -> tuple[float, float]:
    n = a + b + c + d
    stat = n * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))
    return stat, chi2_p(stat, 1)


def or_wald(a: int, b: int, c: int, d: int) -> tuple[float, float, float, float]:
    or_val = (a * d) / (b * c)
    se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
    ln_or = math.log(or_val)
    return or_val, math.exp(ln_or - Z95 * se), math.exp(ln_or + Z95 * se), norm_p_2s(ln_or / se)


def pooled_mean_sd(n1: int, m1: float, s1: float, n2: int, m2: float, s2: float) -> tuple[float, float]:
    mp = (n1 * m1 + n2 * m2) / (n1 + n2)
    ss = (n1 - 1) * s1 * s1 + n1 * (m1 - mp) ** 2 + (n2 - 1) * s2 * s2 + n2 * (m2 - mp) ** 2
    return mp, math.sqrt(ss / (n1 + n2 - 1))


def add_row(rows: list[dict[str, str]], fields: list[str], data: dict[str, object]) -> None:
    rows.append({k: str(data[k]) for k in fields})


def build_table_checks() -> list[dict[str, str]]:
    out: list[dict[str, str]] = []

    # 1. PMC10163641.1 (PMID:37159703, review-12500, p=10.49)
    m1 = {
        "pmcid": "PMC10163641.1",
        "pmid": "37159703",
        "doi": "10.1016/j.heliyon.2023.e15708",
        "queue_source": "review-12500/REV12500-41",
        "queue_flag": "p_range",
    }
    add_row(out, TABLE_CHECK_FIELDS, {
        **m1,
        "table_id": "Table 4",
        "row_label": "Constant",
        "metric": "p-value domain [0, 1]",
        "reported_values": "OR=0.229; p=10.49",
        "recomputed_values": "p must be in [0, 1]; no CI printed",
        "check_class": "p_range_flag",
        "delta_or_summary": "p=10.49 > 1.0",
        "disposition": "confirmed_discrepancy",
        "notes": "Primary flagged cell (REV12500-41). Mathematically impossible p-value; original model output absent.",
    })
    for lbl, o, lo, hi, rp in [
        ("Age (per 1 year)", 2.087, 0.78, 5.57, "0.142"),
        ("BMI >=30", 1.240, 0.71, 2.14, "0.440"),
        ("Asthma initiation age", 0.479, 0.17, 1.28, "0.142"),
        ("Asthma duration", 0.487, 0.18, 1.30, "0.152"),
        ("Rhinitis (present)", 0.44, 0.22, 0.88, "0.019"),
        ("Other comorbid diseases", 1.46, 0.69, 3.08, "0.317"),
        ("Metabolic diseases", 1.48, 0.67, 3.26, ".0319"),
        ("Cardiovascular diseases", 2.64, 1.19, 5.84, "0.016"),
    ]:
        se = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
        pw = norm_p_2s(math.log(o) / se)
        gm = math.sqrt(lo * hi)
        is_meta = lbl == "Metabolic diseases"
        add_row(out, TABLE_CHECK_FIELDS, {
            **m1,
            "table_id": "Table 4",
            "row_label": lbl,
            "metric": "Wald p-value and CI symmetry",
            "reported_values": f"OR={o}; 95% CI={lo}-{hi}; p={rp}",
            "recomputed_values": f"geom_CI={gm:.3f}; P_wald={pw:.4f}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"dP={pw - float(rp):+.4f}" if is_meta else f"dP={pw - float(rp):+.4f}",
            "disposition": "confirmed_discrepancy" if is_meta else "consistent_rounding",
            "notes": (
                "Printed .0319 implies p=0.0319 (significant), contradicting 95% CI 0.67-3.26 and Wald p=0.3314; consistent with decimal shift from 0.319."
                if is_meta
                else "Consistent with printed 95% CI within rounding."
            ),
        })
    mp_age, sd_age = pooled_mean_sd(93, 54.83, 14.22, 289, 43.9, 14.8)
    add_row(out, TABLE_CHECK_FIELDS, {
        **m1,
        "table_id": "Table 1",
        "row_label": "Age, mean ± SD (Total n=382)",
        "metric": "pooled SD from subgroup means/SDs",
        "reported_values": "Total=46.61±30.04 (Abstract: 46.6±30.0); Non-atopic (n=93)=54.83±14.22; Atopic (n=289)=43.9±14.8",
        "recomputed_values": f"pooled={mp_age:.2f}±{sd_age:.2f}",
        "check_class": "additional_table_check",
        "delta_or_summary": f"dSD={30.04 - sd_age:+.2f}",
        "disposition": "confirmed_discrepancy",
        "notes": "Total SD 30.04 is roughly twice the exact pooled subgroup SD (15.38) and is repeated in the Abstract.",
    })
    add_row(out, TABLE_CHECK_FIELDS, {
        **m1,
        "table_id": "Table 1",
        "row_label": "BMI group counts",
        "metric": "subgroup count sum vs column n",
        "reported_values": "Total: 165+194; Non-atopic: 49+38 (n=93); Atopic: 116+156 (n=289)",
        "recomputed_values": f"Total={165+194}/382; Non-atopic={49+38}/93; Atopic={116+156}/289",
        "check_class": "additional_table_check",
        "delta_or_summary": "23 missing BMI values not footnoted",
        "disposition": "consistent_with_missing_data",
        "notes": "Total percentages use n=359 (165/359=46.0%), whereas subgroup percentages divide by 93 and 289 (summing to 93.4% and 94.0%).",
    })

    # 2. PMC10795248.1 (PMID:37345397, review-12500, p= 0657)
    m2 = {
        "pmcid": "PMC10795248.1",
        "pmid": "37345397",
        "doi": "10.5578/tt.20239918",
        "queue_source": "review-12500/REV12500-37",
        "queue_flag": "p_range",
    }
    add_row(out, TABLE_CHECK_FIELDS, {
        **m2,
        "table_id": "Table 2",
        "row_label": "FEV1/FVC Month 12",
        "metric": "p-value formatting/domain",
        "reported_values": "p= 0657 (baseline 70.6±13.2 vs M12 72.8±25.3)",
        "recomputed_values": "missing decimal point; 0.657",
        "check_class": "p_range_flag",
        "delta_or_summary": "raw integer 657 vs 0.657",
        "disposition": "confirmed_discrepancy_typo",
        "notes": "Primary flagged cell (REV12500-37). Missing decimal point after leading zero (0657 -> 0.657).",
    })
    add_row(out, TABLE_CHECK_FIELDS, {
        **m2,
        "table_id": "Table 2",
        "row_label": "ICU admission before mepolizumab",
        "metric": "mean vs printed (min-max) range",
        "reported_values": "1.1 ± 0.3 (0-1)",
        "recomputed_values": "mean cannot exceed max=1",
        "check_class": "additional_table_check",
        "delta_or_summary": "mean-max=+0.1",
        "disposition": "confirmed_discrepancy",
        "notes": "Mean 1.1 is strictly greater than the printed maximum of 1.",
    })
    add_row(out, TABLE_CHECK_FIELDS, {
        **m2,
        "table_id": "Table 2",
        "row_label": "FEF25-75 (mL) vs (%) p-values & FVC/FEV1-FVC SD",
        "metric": "duplicate values across distinct rows",
        "reported_values": "FEF25-75 mL and %: both M6 p=0.767, M12 p=0.156; FEV1 mL and %: both M12 p=0.028; FVC% and FEV1/FVC M12 SD=25.3",
        "recomputed_values": "distinct variables rarely share exact 3-decimal p-values and SDs",
        "check_class": "additional_table_check",
        "delta_or_summary": "repeated p/SD cells across rows",
        "disposition": "needs_raw_data",
        "notes": "Could reflect identical rank ordering in small Wilcoxon sample (n=21) or copy-paste; raw paired data unavailable.",
    })
    for lbl, r_m1, r_s1, r_m2, r_s2, tot_m, tot_s in [
        ("Age (years)", 47.6, 14.0, 54.2, 8.6, 50.7, 11.9),
        ("Asthma duration (years)", 21.6, 16.6, 13.0, 8.2, 17.5, 13.7),
        ("Eosinophil count (cells/uL)", 1350.0, 1914.0, 1070.0, 971.0, 1217.0, 1509.0),
        ("Eosinophil (%)", 11.3, 12.2, 10.1, 6.1, 10.7, 9.5),
        ("FEV1 baseline (mL)", 1487.0, 875.0, 1539.0, 908.0, 1558.0, 868.0),
        ("ACT score baseline", 14.2, 3.3, 13.6, 4.5, 13.9, 3.8),
    ]:
        pm, ps = pooled_mean_sd(11, r_m1, r_s1, 10, r_m2, r_s2)
        is_fev = lbl == "FEV1 baseline (mL)"
        add_row(out, TABLE_CHECK_FIELDS, {
            **m2,
            "table_id": "Table 3 vs Table 2",
            "row_label": lbl,
            "metric": "pooled mean/SD (n=11+10=21) vs Table 2",
            "reported_values": f"T3: {r_m1}±{r_s1} (n=11), {r_m2}±{r_s2} (n=10); T2: {tot_m}±{tot_s}",
            "recomputed_values": f"pooled={pm:.2f}±{ps:.2f}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"dMean={pm - tot_m:+.2f}; dSD={ps - tot_s:+.2f}",
            "disposition": "confirmed_discrepancy" if is_fev else "consistent_rounding",
            "notes": (
                "Both Table 3 subgroup means (1487 and 1539 mL) lie below the Table 2 overall mean (1558 mL), so no weighting yields 1558."
                if is_fev
                else "Pooled subgroup mean and SD match Table 2 within rounding."
            ),
        })

    # 3. PMC11856950.1 (PMID:39997320, review-7500, p=1.17)
    m3 = {
        "pmcid": "PMC11856950.1",
        "pmid": "39997320",
        "doi": "10.3390/jpm15020043",
        "queue_source": "review-7500/REV7500-09",
        "queue_flag": "p_range",
    }
    add_row(out, TABLE_CHECK_FIELDS, {
        **m3,
        "table_id": "Table 3",
        "row_label": "Antihistamine",
        "metric": "p-value domain [0, 1] and Wald p from CI",
        "reported_values": "OR=0.83; CI=0.30-4.59; p=1.17",
        "recomputed_values": f"geom_CI={math.sqrt(0.30*4.59):.3f}; P_wald={norm_p_2s(math.log(0.83)/((math.log(4.59)-math.log(0.30))/(2*Z95))):.3f}",
        "check_class": "p_range_flag",
        "delta_or_summary": "p=1.17 > 1.0 (matches geom_CI=1.173)",
        "disposition": "confirmed_discrepancy",
        "notes": "Primary flagged cell (REV7500-09). Printed p=1.17 is mathematically impossible and equals the geometric mean of the printed CI bounds (sqrt(0.30*4.59)=1.173).",
    })
    for lbl, o, lo, hi, rp in [
        ("Sex (M vs F)", 1.73, 0.51, 0.91, "0.38"),
        ("SNOT-22", 0.78, 0.90, 1.08, "0.98"),
        ("CRSwNP (y/n)", 4.09, 1.04, 16.2, "0.04"),
        ("AERD", 7.64, 1.38, 42.3, "0.02"),
        ("Montelukast", 1.50, 0.37, 6.14, "0.57"),
        ("LAMA", 0.49, 0.18, 2.31, "0.49"),
        ("FEV1 (L)", 1.90, 0.04, 3.84, "0.08"),
    ]:
        gm = math.sqrt(lo * hi)
        se = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
        pw = norm_p_2s(math.log(o) / se)
        outside = not (lo <= o <= hi)
        disp = "confirmed_discrepancy" if (outside or abs(pw - float(rp)) > 0.20) else "consistent_rounding"
        notes = (
            "Reported OR lies outside its own 95% CI."
            if outside
            else (
                "Large gap between Wald p from CI and printed p (asymmetric CI)."
                if disp == "confirmed_discrepancy"
                else "OR matches geometric mean of 95% CI and printed p within rounding."
            )
        )
        add_row(out, TABLE_CHECK_FIELDS, {
            **m3,
            "table_id": "Table 3",
            "row_label": lbl,
            "metric": "OR inside 95% CI and Wald p",
            "reported_values": f"OR={o}; CI={lo}-{hi}; p={rp}",
            "recomputed_values": f"geom_CI={gm:.2f}; inside_CI={not outside}; P_wald={pw:.3f}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"OR-geom={o - gm:+.2f}; dP={pw - float(rp):+.3f}",
            "disposition": disp,
            "notes": notes,
        })
    add_row(out, TABLE_CHECK_FIELDS, {
        **m3,
        "table_id": "Table 1",
        "row_label": "OCS dependent patients (Before vs Post Oma)",
        "metric": "identical proportions vs p-value",
        "reported_values": "Before Oma: 16 (38%); Post Oma: 16 (38%); p=0.047",
        "recomputed_values": "identical counts yield p=1.000 (chi2=0.000)",
        "check_class": "additional_table_check",
        "delta_or_summary": "diff=0 vs p=0.047",
        "disposition": "confirmed_discrepancy",
        "notes": "Identical 16 (38%) in both columns cannot produce p=0.047.",
    })
    add_row(out, TABLE_CHECK_FIELDS, {
        **m3,
        "table_id": "Table 1",
        "row_label": "Smoking Former (Post 1y Dupi) & FEV1 (L) SD",
        "metric": "inequality sign and plausible SD",
        "reported_values": "Former: 8 (19%) vs 8 (19%), p<0.999; FEV1 (L) Post Oma: 2.34±2.7; BMI Post 1y: 26 (4)",
        "recomputed_values": "p>0.999 expected for identical counts; FEV1 SD 2.7 copies Exacerbations/OCS SD above",
        "check_class": "additional_table_check",
        "delta_or_summary": "sign flip (<0.999) and copied SD (2.7)",
        "disposition": "confirmed_discrepancy",
        "notes": "Three formatting/transcription anomalies in Table 1.",
    })

    # 4. PMC12980147.1 (PMID:41836487, review-2500, p=1.416)
    m4 = {
        "pmcid": "PMC12980147.1",
        "pmid": "41836487",
        "doi": "10.5937/jomb0-59800",
        "queue_source": "review-2500/REV2500-54",
        "queue_flag": "p_range",
    }
    c_fam, p_fam = chi2_2x2(26, 114 - 26, 28, 93 - 28)
    add_row(out, TABLE_CHECK_FIELDS, {
        **m4,
        "table_id": "Table 1",
        "row_label": "Family history of disease in BA",
        "metric": "Pearson chi2 and p-value",
        "reported_values": "Control 26/114 (22.81%); Obs 28/93 (30.11%); chi2=0.234; P=1.416",
        "recomputed_values": f"chi2={c_fam:.3f}; P={p_fam:.3f}",
        "check_class": "p_range_flag",
        "delta_or_summary": "chi2 and P columns swapped verbatim",
        "disposition": "confirmed_discrepancy_column_swap",
        "notes": "Primary flagged cell (REV2500-54). Exact column swap: recomputed chi2=1.416 and P=0.234 match the printed values in reversed columns.",
    })
    for lbl, mm1, ss1, mm2, ss2, rt, rp in [
        ("Age (years)", 6.78, 1.46, 6.72, 1.36, 0.304, 0.761),
        ("Weight (kg)", 23.68, 3.17, 24.37, 3.41, 1.486, 0.139),
        ("Duration of BA (months)", 17.04, 7.52, 17.77, 7.00, 0.726, 0.469),
    ]:
        tp, pp, tw, _, pw = t_indep(mm1, ss1, 114, mm2, ss2, 93)
        add_row(out, TABLE_CHECK_FIELDS, {
            **m4,
            "table_id": "Table 1",
            "row_label": lbl,
            "metric": "two-sample t-test (n=114 vs 93)",
            "reported_values": f"t={rt:.3f}; P={rp:.3f}",
            "recomputed_values": f"t_pooled={tp:+.3f} (P={pp:.3f}); t_welch={tw:+.3f} (P={pw:.3f})",
            "check_class": "additional_table_check",
            "delta_or_summary": f"d|t|={abs(tp) - rt:+.3f}; dP={pp - rp:+.3f}",
            "disposition": "consistent_rounding",
            "notes": "Consistent within rounding of printed means and SDs (sign omitted on printed |t| for Weight and Duration).",
        })
    c_sex, p_sex = chi2_2x2(61, 53, 55, 38)
    add_row(out, TABLE_CHECK_FIELDS, {
        **m4,
        "table_id": "Table 1",
        "row_label": "Male/Female",
        "metric": "Pearson chi2 (n=114 vs 93)",
        "reported_values": "chi2=0.659; P=0.417",
        "recomputed_values": f"chi2={c_sex:.3f}; P={p_sex:.3f}",
        "check_class": "additional_table_check",
        "delta_or_summary": f"dchi2={c_sex - 0.659:+.3f}; dP={p_sex - 0.417:+.3f}",
        "disposition": "consistent_rounding",
        "notes": "Exact match to printed counts.",
    })

    # 5. PMC13461206.1 (PMID:42391152, review-0000, p=1.120)
    m5 = {
        "pmcid": "PMC13461206.1",
        "pmid": "42391152",
        "doi": "10.1159/000553361",
        "queue_source": "review-0000/REV0-22",
        "queue_flag": "p_range",
    }
    for lbl, a, b, c, d, r_or, r_lo, r_hi, r_p in [
        ("Apa 1 CT vs CC", 64, 86, 41, 38, 0.64, 0.37, 1.12, "1.120"),
        ("Apa 1 TT vs CC", 11, 86, 3, 38, 1.62, 0.42, 6.14, "0.477"),
        ("Apa 1 T vs C", 75, 86, 44, 38, 0.75, 0.44, 1.28, "0.297"),
        ("Fok1 AC vs AA", 65, 91, 40, 37, 0.66, 0.38, 1.14, "0.138"),
        ("Fok1 CC vs AA", 5, 91, 5, 37, 0.40, 0.11, 1.46, "0.173"),
        ("Fok1 C vs A", 70, 91, 45, 37, 0.63, 0.37, 1.08, "0.093"),
    ]:
        ov, lo, hi, pw = or_wald(a, b, c, d)
        _, pc2 = chi2_2x2(a, b, c, d)
        is_apa_ct = lbl == "Apa 1 CT vs CC"
        add_row(out, TABLE_CHECK_FIELDS, {
            **m5,
            "table_id": "Table 3",
            "row_label": lbl,
            "metric": "OR, 95% CI, and p from printed counts",
            "reported_values": f"OR={r_or:.2f} ({r_lo:.2f}-{r_hi:.2f}); p={r_p}",
            "recomputed_values": f"OR={ov:.2f} ({lo:.2f}-{hi:.2f}); P_wald={pw:.3f}; P_chi2={pc2:.3f}",
            "check_class": "p_range_flag" if is_apa_ct else "additional_table_check",
            "delta_or_summary": f"dOR={ov - r_or:+.2f}; p=1.120 copies upper CI bound 1.12" if is_apa_ct else f"dOR={ov - r_or:+.2f}; dP={pw - float(r_p):+.3f}",
            "disposition": "confirmed_discrepancy" if is_apa_ct else "consistent_rounding",
            "notes": (
                "Primary flagged cell (REV0-22). Printed p=1.120 duplicates upper CI bound 1.12; counts also give OR=0.69 (0.40-1.19), p=0.183 rather than 0.64 (0.37-1.12)."
                if is_apa_ct
                else "Consistent with printed genotype/allele counts (note totals sum to 161/82 rather than 162/85)."
            ),
        })
    add_row(out, TABLE_CHECK_FIELDS, {
        **m5,
        "table_id": "Table 1",
        "row_label": "Control group comorbidities denominator",
        "metric": "percentage denominators vs header n=85",
        "reported_values": "None=71 (84.5%); Sinusitis=3 (21.4%); GERD=1 (7.1%); Sleep apnea=2 (14.2%); Other=9 (64.2%)",
        "recomputed_values": f"71/84={71/84*100:.1f}%; 3/14={3/14*100:.1f}%; 1/14={1/14*100:.1f}%; 2/14={2/14*100:.1f}%; 9/14={9/14*100:.1f}%",
        "check_class": "additional_table_check",
        "delta_or_summary": "None uses n=84; comorbidities use n=14",
        "disposition": "confirmed_discrepancy",
        "notes": "Mixed denominators inside the control column (n=84 for None, n=14 among those with comorbidities) vs header n=85.",
    })
    for lbl, b, lo, hi, rp in [
        ("BMI", -0.21, -0.219, 0.177, "0.835"),
        ("Eosinophil", 9.33, -0.004, 0.004, "0.966"),
        ("ACT", 0.74, -0.148, 0.297, "0.510"),
    ]:
        mid = (lo + hi) / 2.0
        add_row(out, TABLE_CHECK_FIELDS, {
            **m5,
            "table_id": "Table 5",
            "row_label": lbl,
            "metric": "B coefficient vs 95% CI midpoint",
            "reported_values": f"B={b}; 95% CI=[{lo}, {hi}]; p={rp}",
            "recomputed_values": f"mid={mid:.4f}; inside_CI={lo <= b <= hi}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"B-mid={b - mid:+.4f}",
            "disposition": "confirmed_discrepancy",
            "notes": (
                "BMI and ACT show apparent decimal-place shifts (-0.021 -> -0.21; 0.074 -> 0.74); Eosinophil B=9.33 sits far outside [-0.004, 0.004] (missing negative exponent such as e-5)."
                if lbl == "Eosinophil"
                else "Apparent decimal-place shift relative to CI midpoint."
            ),
        })

    # 6. PMC13596864.1 (PMID:42775035, review-2500, p=1.331)
    m6 = {
        "pmcid": "PMC13596864.1",
        "pmid": "42775035",
        "doi": "10.5937/jomb0-62326",
        "queue_source": "review-2500/REV2500-41",
        "queue_flag": "p_range",
    }
    tp_sat, pp_sat, _, _, _ = t_indep(76.7, 3.5, 63, 75.9, 3.2, 71)
    add_row(out, TABLE_CHECK_FIELDS, {
        **m6,
        "table_id": "Table 1",
        "row_label": "Pre-Treatment Oxygen Saturation (%)",
        "metric": "p-value domain [0, 1] and two-sample t-test",
        "reported_values": "76.7±3.5 (n=63) vs 75.9±3.2 (n=71); t=1.331; P=1.331",
        "recomputed_values": f"t_pooled={tp_sat:+.3f}; P={pp_sat:.4f}",
        "check_class": "p_range_flag",
        "delta_or_summary": "P=1.331 > 1.0 (copies adjacent t=1.331)",
        "disposition": "confirmed_discrepancy",
        "notes": "Primary flagged cell (REV2500-41). P duplicates the adjacent t-statistic verbatim.",
    })
    for lbl, mm1, ss1, mm2, ss2, rt, rp in [
        ("Gestational Age (weeks) / prose 'age'", 36.16, 5.29, 35.17, 5.23, 1.274, "0.091"),
        ("Birth Weight (kg) / prose 'body weight' (63.19 vs 62.9)", 3.19, 0.28, 2.9, 0.54, 1.158, "0.103"),
        ("Pulmonary artery pressure (mmHg)", 66.4, 5.1, 68.1, 4.4, -1.852, "0.066"),
        ("Arterial Blood Pressure (mmHg)", 60.0, 6.3, 63.2, 7.0, 0.121, "0.003"),
    ]:
        tp, pp, _, _, _ = t_indep(mm1, ss1, 63, mm2, ss2, 71)
        add_row(out, TABLE_CHECK_FIELDS, {
            **m6,
            "table_id": "Table 1",
            "row_label": lbl,
            "metric": "two-sample t-test and label consistency",
            "reported_values": f"{mm1}±{ss1} vs {mm2}±{ss2}; t={rt}; P={rp}",
            "recomputed_values": f"t_pooled={tp:+.3f}; P={pp:.4f}",
            "check_class": "additional_table_check",
            "delta_or_summary": f"dt={tp - rt:+.3f}; dP={pp - float(rp):+.4f}",
            "disposition": "confirmed_discrepancy",
            "notes": (
                "Table 1 prints neonatal labels 'Gestational Age (weeks)' and 'Birth Weight (kg)' while Methods state age >=18 (mangled as '218') and BMI>=30; Results prose reuses the exact digits as 'age' and 'body weight (63.19 vs 62.9 kg)'. Arterial BP repeats Gender chi2=0.121."
            ),
        })
    c_mild, p_mild = chi2_2x2(17, 63 - 17, 29, 71 - 29)
    add_row(out, TABLE_CHECK_FIELDS, {
        **m6,
        "table_id": "Table 1",
        "row_label": "Pre-Treatment PAP Severity (control n=71)",
        "metric": "category count sum and chi2",
        "reported_values": "Control: Mild=29, Moderate=39, Severe=23; Mild chi2=0.001, P=0.976",
        "recomputed_values": f"Control sum={29+39+23} vs n=71; Mild chi2(n=63,71)={c_mild:.3f}, P={p_mild:.3f}",
        "check_class": "additional_table_check",
        "delta_or_summary": "control_sum=+20 over n=71",
        "disposition": "confirmed_discrepancy",
        "notes": "Control subgroup counts sum to 91 despite group size n=71; printed chi2 values (0.001, 0.004, 0.000) do not match 2x2 tests.",
    })
    add_row(out, TABLE_CHECK_FIELDS, {
        **m6,
        "table_id": "Table 2",
        "row_label": "PASP pre-treatment (mmHg)",
        "metric": "cross-table consistency vs Table 1 and inclusion rule",
        "reported_values": "T2: 19±1 vs 16±1 (prose: 'cm H2O2'); T1 PAP: 66.4±5.1 vs 68.1±4.4; Abstract: PASP > 30 mmHg",
        "recomputed_values": "19 and 16 are below the 30 mmHg entry threshold and disagree with Table 1 by ~47-52 mmHg",
        "check_class": "additional_table_check",
        "delta_or_summary": "T1-T2 gap ~47-52 mmHg",
        "disposition": "confirmed_discrepancy",
        "notes": "Units also appear as 'cm H2O2' in Results prose.",
    })
    add_row(out, TABLE_CHECK_FIELDS, {
        **m6,
        "table_id": "Table 3",
        "row_label": "Control group CPAP treatment duration (h)",
        "metric": "protocol vs reported exposure",
        "reported_values": "Control (sildenafil alone, n=71): CPAP=94.4±14.8 h",
        "recomputed_values": "sildenafil-only control arm should have 0 h CPAP per Methods",
        "check_class": "additional_table_check",
        "delta_or_summary": "non-zero CPAP in sildenafil-only arm",
        "disposition": "confirmed_discrepancy",
        "notes": "Table 3 and Results prose both report 94.4±14.8 h CPAP in the sildenafil-alone control group.",
    })
    tp_act, pp_act, _, _, _ = t_indep(5.7, 1.3, 63, 2.3, 0.4, 71)
    tp_fev, pp_fev, _, _, _ = t_indep(65.3, 3.5, 63, 5.4, 1.8, 71)
    add_row(out, TABLE_CHECK_FIELDS, {
        **m6,
        "table_id": "Table 4",
        "row_label": "ACT score pre-treatment & FEV (% pred) post-treatment",
        "metric": "instrument range and two-sample t-test",
        "reported_values": "ACT pre: 5.7±1.3 vs 2.3±0.4 (t=19.95); FEV post: 65.3±3.5 vs 5.4±1.8 (t=122.20)",
        "recomputed_values": f"ACT min=5 (standard 5-25 scale), t_pooled={tp_act:+.2f}; FEV post t_pooled={tp_fev:+.2f}, P={pp_fev:.2g}",
        "check_class": "additional_table_check",
        "delta_or_summary": "control ACT 2.3±0.4 below minimum 5; FEV post gap 59.9% pred",
        "disposition": "confirmed_discrepancy",
        "notes": "Standard ACT scores range 5-25 (Methods prose prints '0-25 points'). Pre-treatment FEV (% pred) prints 8.2±1.9 vs 4.1±10.",
    })

    return out


def build_alt_explanations() -> list[dict[str, str]]:
    rows = [
        ("PMC10163641.1", "37159703", "Table 4 Constant p=10.49 & Metabolic p=.0319",
         "Decimal-place shift or misplaced decimal point",
         "Compare Metabolic p=.0319 against Wald p from OR=1.48 (0.67-3.26); check Constant (no CI)",
         "Metabolic Wald p=0.3314 matches 0.319 (shifted one place to .0319); Constant p=10.49 has no CI to confirm exact value",
         "partial", "Source logistic regression output is absent; Constant value cannot be recovered uniquely."),
        ("PMC10163641.1", "37159703", "Table 1 Age SD=30.04 (Abstract: 30.0)",
         "Typographical error or SE/variance confusion in total column",
         "Compute exact pooled SD from Non-atopic (n=93, 54.83±14.22) and Atopic (n=289, 43.9±14.8)",
         "Exact pooled SD=15.38; variance would be 236.5, so 30.04 matches neither SD nor variance",
         "no", "Origin of 30.04 cannot be determined without raw age data."),
        ("PMC10795248.1", "37345397", "Table 2 FEV1/FVC M12 p=0657",
         "Omitted decimal point (0.657 -> 0657)",
         "Inspect formatting of neighboring Table 2 p-values",
         "Neighboring rows use 3 decimals (0.894, 0.767, 0.156, 0.102); 0.657 fits a non-significant change from 70.6 to 72.8",
         "yes", "None for formatting; raw data absent."),
        ("PMC10795248.1", "37345397", "Table 2 ICU mean=1.1 (0-1) & T3/T2 FEV1 gap",
         "Separate subset/missing values or transcription typo",
         "Check pooled subgroup mean/SD across all 6 Table 3 baseline variables (n=11, 10)",
         "5 of 6 match Table 2 within ±0.33, while FEV1 pooled=1511.76 mL vs Table 2 1558 mL (-46.24 mL); ICU mean 1.1 exceeds printed max 1",
         "no", "Cannot reconcile mean>max or FEV1 mean exceeding both subgroup means without patient-level records."),
        ("PMC11856950.1", "39997320", "Table 3 Antihistamine p=1.17",
         "Column copy/shift from CI geometric mean",
         "Compute sqrt(0.30 * 4.59) and Wald p from CI",
         "sqrt(0.30*4.59)=1.173 (rounds to 1.17), whereas Wald p=0.789",
         "partial", "Other Table 3 rows (Sex OR=1.73 outside 0.51-0.91; SNOT-22 OR=0.78 outside 0.90-1.08) and Table 1 OCS (16 vs 16, p=0.047) also conflict."),
        ("PMC12980147.1", "41836487", "Table 1 Family history chi2=0.234, P=1.416",
         "Transposed chi2 and P columns",
         "Recompute exact Pearson chi2 and P from 26/114 vs 28/93",
         "Recomputed chi2=1.416, P=0.234 match printed values in reversed columns; all 4 other Table 1 rows match",
         "yes", "None for Table 1; Tables 2+ are absent from XML (results appear in Figures 1-4)."),
        ("PMC13461206.1", "42391152", "Table 3 Apa 1 CT p=1.120",
         "Upper 95% CI bound (1.12) copied into p column",
         "Recompute OR, CI, and p from printed counts (64/86 vs 41/38)",
         "Counts yield OR=0.69 (0.40-1.19), p=0.183; printed OR=0.64 (0.37-1.12) also differs slightly from counts",
         "partial", "Total genotype counts sum to 161/82 vs 162/85; Table 5 B values (BMI, ACT, Eosinophil) show additional mismatches."),
        ("PMC13596864.1", "42775035", "Table 1 P=1.331 and multi-table mismatches",
         "Single typo vs cross-study/template contamination",
         "Check Table 1 labels, counts, t-tests, Methods inclusion/dosing, Tables 2-4, and Results prose",
         "Neonatal labels/values ('Gestational Age', 'Birth Weight 3.19 vs 2.9', prose '63.19 vs 62.9 kg'), tube-fed sildenafil 0.5 mg/kg, control sum 91>71, PASP 19 vs 66.4, control CPAP 94.4 h, ACT 2.3<5, age '218 years'",
         "no", "Simple typo does not explain multiple mutually inconsistent clinical and demographic variables; source records unavailable."),
    ]
    return [dict(zip(ALT_EXP_FIELDS, r)) for r in rows]


def build_notices() -> list[dict[str, str]]:
    rows = [
        ("PMC10163641.1", "37159703", "10.1016/j.heliyon.2023.e15708", "none", "0", "0", "http_429",
         "1", "1", "1", "1", "0", "0", "0", "no",
         "No erratum/retraction in PubMed or CrossRef. 1 citing XML (PMC12056521, PMID:40337207) fetched HTTP 200; no flagged values repeated."),
        ("PMC10795248.1", "37345397", "10.5578/tt.20239918", "none", "0", "0", "http_429",
         "0", "1", "0", "0", "0", "0", "0", "no_citing_records",
         "No erratum/retraction in PubMed or CrossRef. PubMed elink returned 0 citing PMIDs (CrossRef reports 1 citation)."),
        ("PMC11856950.1", "39997320", "10.3390/jpm15020043", "none", "0", "0", "http_429",
         "9", "13", "8", "8", "0", "1", "1", "no",
         "No erratum/retraction in PubMed or CrossRef. All 8 citing PMC XMLs fetched HTTP 200 (incl. 1 SR: PMC13835972, PMID:43140101, which lists cohort size n=42 only); 1 citing PMID has no PMCID (PMID:42087001). No flagged values repeated."),
        ("PMC12980147.1", "41836487", "10.5937/jomb0-59800", "none", "0", "0", "http_429",
         "0", "0", "0", "0", "0", "0", "0", "no_citing_records",
         "No erratum/retraction in PubMed or CrossRef. 0 citations in PubMed elink and CrossRef."),
        ("PMC13461206.1", "42391152", "10.1159/000553361", "none", "0", "0", "http_429",
         "0", "0", "0", "0", "0", "0", "0", "no_citing_records",
         "No erratum/retraction in PubMed or CrossRef. 0 citations in PubMed elink and CrossRef. Supplement Supplementary_material-Suppl.1-s1.docx (26,353 B, STROBE checklist) fetched HTTP 200 and inspected."),
        ("PMC13596864.1", "42775035", "10.5937/jomb0-62326", "none", "0", "0", "http_429",
         "0", "0", "0", "0", "0", "0", "0", "no_citing_records",
         "No erratum/retraction in PubMed or CrossRef. 0 citations in PubMed elink and CrossRef."),
    ]
    return [dict(zip(NOTICE_FIELDS, r)) for r in rows]


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Recompute direct-asthma-p-range-1 audit CSVs.")
    parser.add_argument("--out", required=True, help="Output directory for the 3 generated CSV files.")
    args = parser.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    tc = build_table_checks()
    ae = build_alt_explanations()
    nc = build_notices()

    write_csv(out_dir / "table_checks.csv", TABLE_CHECK_FIELDS, tc)
    write_csv(out_dir / "alternative_explanations.csv", ALT_EXP_FIELDS, ae)
    write_csv(out_dir / "notices_and_citations.csv", NOTICE_FIELDS, nc)

    print(f"table_checks={len(tc)} alternative_explanations={len(ae)} notices_and_citations={len(nc)}")


if __name__ == "__main__":
    main()
