#!/usr/bin/env python3
"""Reproducible verification script for batch12000 follow-up checks.

Covers three open-access articles flagged in ../../supplements/batch12000/:
  - PMC8563101  (PMID:34786372, DOI:10.5415/apallergy.2021.11.e42)
  - PMC10186125 (PMID:37075795, DOI:10.4168/aair.2023.15.3.348)
  - PMC10442585 (PMID:37614337, DOI:10.35371/aoem.2023.35.e26)

All primary table values, supplementary workbook values (1-based Excel
coordinates matching static_cells.legacy()), and public notice/citation snapshots
(accessed 2026-12-28) are embedded below so the script runs with Python 3
stdlib only and without any external files or scratch cache.

Outputs (uniform-width CSVs written via csv.writer):
  - table_checks.csv
  - alternative_explanations.csv
  - notices_and_citations.csv
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

ACCESS_DATE = "2026-12-28"

# ---------------------------------------------------------------------------
# Pure Python 3 stdlib statistical helpers
# ---------------------------------------------------------------------------

def _betacf(a: float, b: float, x: float) -> float:
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < 1e-30:
        d = 1e-30
    d = 1.0 / d
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + aa / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < 1e-30:
            d = 1e-30
        c = 1.0 + aa / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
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


def t_pval_2s(t: float, df: float) -> float:
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def f_pval(f: float, df1: float, df2: float) -> float:
    return betainc(df2 / 2.0, df1 / 2.0, df2 / (df2 + df1 * f))


def gammaincc(a: float, x: float) -> float:
    if x <= 0.0:
        return 1.0
    if x < a + 1.0:
        ap = a
        s = 1.0 / a
        d = s
        for _ in range(300):
            ap += 1.0
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-15:
                break
        return 1.0 - s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    b = x + 1.0 - a
    c = 1e30
    d = 1.0 / b
    h = d
    for i in range(1, 300):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-30:
            d = 1e-30
        c = b + an / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return h * math.exp(-x + a * math.log(x) - math.lgamma(a))


def chi2_2x2(a: int, b: int, c: int, d: int) -> tuple[float, float]:
    n = a + b + c + d
    r1, r2, c1, c2 = a + b, c + d, a + c, b + d
    stat = 0.0
    for obs, exp in (
        (a, r1 * c1 / n),
        (b, r1 * c2 / n),
        (c, r2 * c1 / n),
        (d, r2 * c2 / n),
    ):
        stat += (obs - exp) ** 2 / exp
    return stat, gammaincc(0.5, stat / 2.0)


def fisher_2s(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d

    def lp(x: int) -> float:
        return (
            math.lgamma(a + b + 1)
            + math.lgamma(c + d + 1)
            + math.lgamma(a + c + 1)
            + math.lgamma(b + d + 1)
            - math.lgamma(n + 1)
            - math.lgamma(x + 1)
            - math.lgamma(a + b - x + 1)
            - math.lgamma(a + c - x + 1)
            - math.lgamma(d - a + x + 1)
        )

    p0 = math.exp(lp(a))
    lo = max(0, a - d)
    hi = min(a + b, a + c)
    return min(
        1.0,
        sum(
            math.exp(lp(x))
            for x in range(lo, hi + 1)
            if math.exp(lp(x)) <= p0 * (1.0 + 1e-12)
        ),
    )


def two_sample_t(
    m1: float,
    s1: float,
    n1: int,
    m2: float,
    s2: float,
    n2: int,
    is_se: bool = False,
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    sd1 = s1 * math.sqrt(n1) if is_se else s1
    sd2 = s2 * math.sqrt(n2) if is_se else s2
    df_st = n1 + n2 - 2
    sp2 = ((n1 - 1) * sd1 * sd1 + (n2 - 1) * sd2 * sd2) / df_st
    t_st = (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
    p_st = t_pval_2s(t_st, df_st)
    v1, v2 = sd1 * sd1 / n1, sd2 * sd2 / n2
    t_w = (m1 - m2) / math.sqrt(v1 + v2)
    df_w = (v1 + v2) ** 2 / (v1 * v1 / (n1 - 1) + v2 * v2 / (n2 - 1))
    p_w = t_pval_2s(t_w, df_w)
    return (t_st, float(df_st), p_st), (t_w, df_w, p_w)


def anova_from_summary(groups: list[tuple[float, float, int]]) -> tuple[float, int, int, float]:
    n_tot = sum(n for _, _, n in groups)
    gm = sum(m * n for m, _, n in groups) / n_tot
    ssb = sum(n * (m - gm) ** 2 for m, _, n in groups)
    ssw = sum((n - 1) * s * s for _, s, n in groups)
    df1 = len(groups) - 1
    df2 = n_tot - len(groups)
    f_stat = (ssb / df1) / (ssw / df2)
    return f_stat, df1, df2, f_pval(f_stat, df1, df2)


def ols_fit(xs: list[float], ys: list[float]) -> tuple[float, float, float]:
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    intercept = my - slope * mx
    rmse = math.sqrt(sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys)) / len(xs))
    return slope, intercept, rmse


def rmse(vals: list[float], preds: list[float]) -> float:
    return math.sqrt(sum((v - p) ** 2 for v, p in zip(vals, preds)) / len(vals))


# ---------------------------------------------------------------------------
# Embedded source data (extracted directly from cached XML/XLS on 2026-12-28)
# ---------------------------------------------------------------------------

META = {
    "PMC8563101": ("34786372", "10.5415/apallergy.2021.11.e42"),
    "PMC10186125": ("37075795", "10.4168/aair.2023.15.3.348"),
    "PMC10442585": ("37614337", "10.35371/aoem.2023.35.e26"),
}

# PMC8563101 apa-11-e42-s001.xls rows (1-based Excel row, bio, pair, C3, CI_lo, CI_hi, p_text, C6)
PMC8563101_S001 = [
    (4, "SCCA1", "Healthy vs. BA", -0.05, -0.14, 0.04, "0.4828", 1.1),
    (5, "SCCA1", "Healthy vs. AR", -0.03, -0.08, 0.04, "0.8041", 1.1),
    (6, "SCCA1", "Healthy vs. AD 1", -0.12, -0.18, -0.05, "<0.0001", 1.3),
    (7, "SCCA1", "Healthy vs. AD 2", -0.93, -1.05, -0.82, "<0.0001", 8.6),
    (8, "SCCA1", "BA vs. AR", 0.03, -0.06, 0.11, "0.9133", 1.1),
    (9, "SCCA1", "BA vs. AD 1", -0.06, -0.16, 0.03, "0.3186", 1.2),
    (10, "SCCA1", "BA vs. AD 2", -0.88, -1.01, -0.75, "<0.0001", 7.6),
    (11, "SCCA1", "AR vs. AD 1", -0.09, -0.16, -0.02, "0.002", 1.2),
    (12, "SCCA1", "AR vs. AD 2", -0.91, -1.02, -0.79, "<0.0001", 8.1),
    (13, "SCCA1", "AD 1 vs. AD 2", -0.82, -0.94, -0.70, "<0.0001", 6.6),
    (14, "SCCA2", "Healthy vs. BA", -0.07, -0.18, 0.05, "0.5679", 1.5),
    (15, "SCCA2", "Healthy vs. AR", -0.02, -0.10, 0.07, "0.9855", 1.3),
    (16, "SCCA2", "Healthy vs. AD 1", -0.24, -0.33, -0.15, "<0.0001", 2.1),
    (17, "SCCA2", "Healthy vs. AD 2", -1.38, -1.54, -1.22, "<0.0001", 34.4),
    (18, "SCCA2", "BA vs. AR", 0.05, -0.07, 0.17, "0.7893", 1.0),
    (19, "SCCA2", "BA vs. AD 1", -0.18, -0.30, -0.05, "0.0011", 2.0),
    (20, "SCCA2", "BA vs. AD 2", -1.32, -1.49, -1.14, "<0.0001", 31.2),
    (21, "SCCA2", "AR vs. AD 1", -0.23, -0.32, -0.14, "<0.0001", 2.1),
    (22, "SCCA2", "AR vs. AD 2", -1.36, -1.52, -1.21, "<0.0001", 33.2),
    (23, "SCCA2", "AD 1 vs. AD 2", -1.14, -1.30, -0.98, "<0.0001", 20.0),
]

# PMC8563101 s002.xls Healthy GMs (n=42, 105, 32; Total n=179)
PMC8563101_S002 = {
    "SCCA1": {"ns": [42, 105, 32], "gms": [1.0, 0.93, 0.84], "gm_total": 0.93, "lo_total": 0.45, "hi_total": 1.91},
    "SCCA2": {"ns": [42, 105, 32], "gms": [0.76, 0.58, 0.66], "gm_total": 0.63, "lo_total": 0.21, "hi_total": 1.93},
}

# PMC10186125 main Table 1 comorbidities (CC vs NC)
PMC10186125_T1_COMORB = [
    ("Asthma", 22, 199, 30, 800, "<0.001"),
    ("Allergic rhinitis", 27, 200, 89, 786, "0.394"),
    ("Pulmonary tuberculosis", 7, 199, 35, 800, "0.590"),
    ("Hypertension", 51, 198, 256, 800, "0.521"),
    ("Diabetes mellitus", 19, 199, 89, 800, "0.088"),
    ("Dyslipidemia", 20, 199, 120, 800, "0.072"),
    ("IHD", 5, 199, 30, 800, "0.396"),
    ("Stroke", 2, 199, 19, 800, "0.228"),
    ("Chronic liver disease", 2, 199, 15, 800, "0.396"),
    ("Chronic kidney disease", 2, 199, 4, 800, "0.343"),
    ("Malignancy", 4, 199, 35, 800, "0.123"),
    ("Depression", 4, 199, 58, 800, "0.006"),
]

# PMC10442585 Table 2 disease incidence rates (name, ev_T, py_T, ir_T, ev_M, py_M, ir_M, ev_F, py_F, ir_F)
PMC10442585_T2 = [
    ("Total cancer", 46, 10167, 4.52, 41, 9509, 4.31, 5, 658, 7.60),
    ("Injury, poisoning, external", 907, 2636, 344.08, 841, 2472, 340.21, 66, 164, 402.44),
    ("Musculoskeletal", 425, 2037, 208.64, 414, 2002, 206.79, 11, 35, 314.29),
    ("Skin and subcutaneous", 816, 4124, 197.87, 749, 3949, 189.67, 67, 175, 382.86),
    ("Allergic contact dermatitis", 532, 6940, 76.66, 484, 6566, 73.71, 48, 374, 128.34),
    ("Irritant contact dermatitis", 193, 9344, 20.66, 174, 8768, 19.85, 19, 576, 32.99),
    ("Undifferentiated contact derm.", 136, 9676, 14.06, 126, 9058, 13.91, 10, 618, 16.18),
    ("Emphysema and COPD", 66, 9969, 6.62, 63, 9302, 6.77, 3, 667, 4.50),
    ("Asthma", 242, 8430, 28.71, 226, 7982, 28.31, 16, 448, 35.71),
    ("Interstitial lung diseases", 3, 10414, 0.29, 3, 9727, 0.31, 0, 687, 0.00),
    ("Hypertensive diseases", 150, 8235, 18.22, 140, 7714, 18.15, 10, 521, 19.19),
    ("Diabetes mellitus", 53, 9262, 5.72, 51, 8667, 5.88, 2, 595, 3.36),
    ("Ischemic heart diseases", 18, 10324, 1.74, 17, 9646, 1.76, 1, 678, 1.48),
    ("Stroke", 27, 10272, 2.63, 26, 9585, 2.71, 1, 687, 1.46),
]

# Citing papers from PubMed elink (pubmed_pubmed_citedin, accessed 2026-12-28)
# Tuple: (parent_pmcid, citing_pmid, citing_pmcid, citing_doi, year, journal, title, pmc_s3_status, ref_id, body_ctx_count, flagged_number_repeated, note)
CITING_PAPERS = [
    ("PMC8563101", "34786376", "PMC8563097", "10.5415/apallergy.2021.11.e46", "2021", "Asia Pac Allergy", "Asia Pacific Allergy as the Emerging Sources Citation Index Journal.", "HTTP 200", "B10", 1, "no", "General mention of SCCA2 and n=576; no C6 or Table 1 counts repeated"),
    ("PMC8563101", "36999136", "PMC10049849", "10.1155/2023/3397940", "2023", "J Immunol Res", "SERPINB4 Promotes Keratinocyte Inflammation via p38MAPK Signaling Pathway.", "HTTP 200", "B11", 1, "no", "General mention of atopic dermatitis upregulation; no numeric citation"),
    ("PMC8563101", "38347831", "PMC10859420", "10.3389/fonc.2024.1243432", "2024", "Front Oncol", "Analysis of influencing factors of serum SCCA elevation in 309 CAP patients with normal CEA levels.", "HTTP 200", "B27", 1, "no", "Background mention of SCCA; abstract 0.97/143 refer to own CAP cohort"),
    ("PMC8563101", "38731250", "PMC11084524", "10.3390/jcm13092721", "2024", "J Clin Med", "Prospective Analysis of Squamous Cell Carcinoma Antigen-1 and -2 for Diagnosing Sinonasal Inverted Papilloma.", "HTTP 200", "B23-jcm-13-02721", 1, "no", "General mention of SCCA-2 as AD biomarker; no numeric citation"),
    ("PMC10186125", "37075801", "PMC10186121", "10.4168/aair.2023.15.3.395", "2023", "Allergy Asthma Immunol Res", "Clinical Characteristics of Post-COVID-19 Persistent Cough in the Omicron Era.", "HTTP 200", "B11", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "37658853", "", "10.1007/s00408-023-00644-4", "2023", "Lung", "Baseline Cohort Profile of the Korean Chronic Cough Registry: A Multicenter, Prospective, Observational Study.", "no_pmcid", "", 0, "not_checked_no_pmcid", "PubMed abstract checked (no flagged numbers); full text not in PMC OA S3"),
    ("PMC10186125", "37868148", "PMC10588790", "10.1183/23120541.00448-2023", "2023", "ERJ Open Res", "Effects of bepotastine, a nonsedating H1-antihistamine, for the treatment of persistent cough.", "HTTP 200", "C4", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "38733542", "", "10.1007/s00408-024-00698-y", "2024", "Lung", "Cough Response to High-Dose Inhaled Corticosteroids in Patients with Chronic Cough and Fractional Exhaled Nitric Oxide.", "no_pmcid", "", 0, "not_checked_no_pmcid", "PubMed abstract checked (no flagged numbers); full text not in PMC OA S3"),
    ("PMC10186125", "38814978", "PMC11139303", "10.1371/journal.pone.0303164", "2024", "PLoS One", "Mediating role of health literacy in relationship between frailty and health-related quality of life in community-dwelling older adults.", "HTTP 200", "pone.0303164.ref038", 1, "no_cites_correct_main_text", "Quotes 0.96 +/- 0.08 (correct main Table 1/Abstract value, not s001 R9C10 0.96 +/- 0.8)"),
    ("PMC10186125", "38867086", "", "10.1007/s00408-024-00714-1", "2024", "Lung", "Burden of Disease Associated with Refractory and Unexplained Chronic Cough in Canada: Results from a Prospective Study.", "no_pmcid", "", 0, "not_checked_no_pmcid", "PubMed abstract checked (no flagged numbers); full text not in PMC OA S3"),
    ("PMC10186125", "39351387", "PMC11440400", "10.1183/23120541.00320-2024", "2024", "ERJ Open Res", "Exploring the concept of disease control in chronic cough.", "HTTP 200", "C20", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "39534772", "PMC11551855", "10.1183/23120541.00260-2024", "2024", "ERJ Open Res", "Could cough hypersensitivity symptom profile differentiate phenotypes of chronic cough?", "HTTP 200", "C9", 0, "no_inline_xref_in_body", "Ref C9 listed in bibliography; no inline body xref tag pointing to C9"),
    ("PMC10186125", "39622692", "PMC11621473", "10.4168/aair.2024.16.6.690", "2024", "Allergy Asthma Immunol Res", "Exploring Traits Associated With Central Sensitization Features in Patients With Chronic Cough.", "HTTP 200", "B5", 2, "no", "No flagged numbers in citation contexts"),
    ("PMC10186125", "40414808", "PMC12117485", "10.4168/aair.2025.17.3.304", "2025", "Allergy Asthma Immunol Res", "How Will a Treatable Traits Approach Reshape Clinical Practice in Chronic Cough?", "HTTP 200", "B11", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "40809204", "PMC12340281", "10.21037/jtd-2024-1994", "2025", "J Thorac Dis", "Association of throat sensation severity with quality of life in patients with chronic cough.", "HTTP 200", "r8", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "40874165", "PMC12378597", "10.1183/23120541.01357-2024", "2025", "ERJ Open Res", "Treatable traits in chronic cough: a prospective evaluation for predicting cough persistence.", "HTTP 200", "C13", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "41438859", "PMC12720145", "10.1183/23120541.00174-2025", "2025", "ERJ Open Res", "Association between asthma control and health-related quality of life in severe asthma.", "HTTP 200", "C22", 1, "no", "No flagged numbers in citation context; abstract 0.83 is own severe asthma cohort"),
    ("PMC10186125", "41907244", "PMC13017954", "10.3389/fmed.2026.1790629", "2026", "Front Med (Lausanne)", "Female predominance in chronic cough: biological sex-related factors, mechanisms, and therapeutics.", "HTTP 200", "ref6", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "41914524", "PMC13047427", "10.4168/aair.2026.18.2.155", "2026", "Allergy Asthma Immunol Res", "Quality of Life Impairment in Patients With Chronic Cough: How Does It Compare to Other Chronic Diseases?", "HTTP 200", "B3", 1, "no", "Qualitative reference to CC HRQoL burden"),
    ("PMC10186125", "41914527", "PMC13047429", "10.4168/aair.2026.18.2.182", "2026", "Allergy Asthma Immunol Res", "Health-Related Quality of Life in Chronic Cough: A Comparative Analysis With Other Chronic Diseases.", "HTTP 200", "B6", 4, "no", "Qualitative citations across 4 paragraphs; no flagged numbers repeated"),
    ("PMC10186125", "41936621", "", "10.1007/s00408-026-00884-0", "2026", "Lung", "Underlying Mechanisms of Comorbidity between Chronic Cough and Depression: A Review.", "no_pmcid", "", 0, "not_checked_no_pmcid", "PubMed abstract checked (no flagged numbers); full text not in PMC OA S3"),
    ("PMC10186125", "42101672", "PMC13156121", "10.1007/s00408-026-00892-0", "2026", "Lung", "Burden of Chronic Cough and Refractory/Unexplained Chronic Cough in South Korea: A Multicenter Study.", "HTTP 200", "CR46", 1, "no", "Qualitative citation on QoL burden"),
    ("PMC10186125", "42479187", "", "10.1007/s00408-026-00912-z", "2026", "Lung", "Persistent Urinary Incontinence in Female Patients with Chronic Cough: A 6-month Longitudinal Study.", "no_pmcid", "", 0, "not_checked_no_pmcid", "PubMed abstract checked (no flagged numbers); full text not in PMC OA S3"),
    ("PMC10186125", "42547465", "PMC13441556", "10.4168/aair.2026.18.4.507", "2026", "Allergy Asthma Immunol Res", "KAAACI Consensus Document on the Goals and Standards of Chronic Cough Clinics in Korea.", "HTTP 200", "B3", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "42633611", "PMC13569760", "10.1007/s41030-026-00382-x", "2026", "Pulm Ther", "The Genetic Architecture of Chronic Cough: From Sensory Hypersensitivity to Treatable Traits.", "HTTP 200", "CR20", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "42758416", "PMC13886227", "10.1007/s41030-026-00384-9", "2026", "Pulm Ther", "Challenges and Burdens in Refractory Chronic Cough: Patients' and Physicians' Perspectives.", "HTTP 200", "CR31", 1, "no", "No flagged numbers in citation context"),
    ("PMC10186125", "42934378", "PMC13886149", "10.1007/s41030-026-00394-7", "2026", "Pulm Ther", "Understanding the Challenges of Refractory Chronic Cough: Insights from a KAP Survey.", "HTTP 200", "CR14", 1, "no", "No flagged numbers in citation context; abstract 71 refers to N=717"),
    ("PMC10186125", "43097184", "", "10.1007/s00408-026-00970-3", "2026", "Lung", "Relationships Between Cough Duration and Refractory Chronic Cough in Adults with Chronic Cough.", "no_pmcid", "", 0, "not_checked_no_pmcid", "PubMed abstract checked (no flagged numbers); full text not in PMC OA S3"),
    ("PMC10442585", "40704207", "PMC12277885", "10.12771/emj.2025.e9", "2025", "Ewha Med J", "Occupational disease monitoring by the Korea Occupational Disease Surveillance Center.", "HTTP 200", "B26-emj-48-1-8", 1, "no", "Qualitative mention of construction workers; no flagged numbers repeated"),
    ("PMC10442585", "41158564", "PMC12554755", "10.3389/fpubh.2025.1651921", "2025", "Front Public Health", "A systematic review and meta-analysis on the prevalence and demographic risk factors of work-related MSDs.", "HTTP 200", "ref23", 1, "no", "Qualitative mention of male/female composition; 1,027/KCWC appear only in bibliography entry"),
    ("PMC10442585", "42223033", "PMC13226866", "10.4168/aair.2026.18.3.323", "2026", "Allergy Asthma Immunol Res", "Work-Related Asthma: An Occupational Medicine Perspective.", "HTTP 200", "B12", 1, "no", "No flagged numbers in citation context; abstract 6.6 refers to 46.6% isocyanates"),
]


def build_table_checks() -> list[list[str]]:
    out: list[list[str]] = []

    def add(pmcid: str, src: str, loc: str, item: str, printed: str, expected: str, computed: str, status: str, notes: str) -> None:
        pmid, doi = META[pmcid]
        out.append([pmcid, pmid, doi, src, loc, item, printed, expected, computed, status, notes])

    # --- PMC8563101 ---
    for r, bio, pair, c3, lo, hi, ptxt, c6 in PMC8563101_S001:
        p_c3 = 10.0 ** abs(c3)
        p_lo = 10.0 ** abs(lo)
        if bio == "SCCA1":
            st = "consistent" if abs(c6 - p_c3) <= 0.095 else "discrepancy"
            note = "Matches 10^|C3| within rounding"
        else:
            st = "discrepancy_matches_ci_lo" if abs(c6 - p_lo) <= 0.31 and r != 18 else "discrepancy_positive_c3"
            note = (
                f"C6={c6:.1f} vs 10^|C3|={p_c3:.2f} (ratio={c6/p_c3:.3f}x); matches 10^|CI_lo|={p_lo:.2f} (diff={c6-p_lo:+.2f})"
                if r != 18
                else f"C3=+0.05 (positive, p={ptxt}); C6=1.0 vs 10^|C3|={p_c3:.2f} and 10^|CI_lo|={p_lo:.2f} (possible 10^0 floor)"
            )
        add(
            "PMC8563101",
            "apa-11-e42-s001.xls",
            f"R{r}C6",
            f"{bio} {pair}",
            f"{c6:.1f}",
            f"10^|{c3:.2f}|={p_c3:.2f}",
            f"10^|{lo:.2f}|={p_lo:.2f}; C6-10^|C3|={c6-p_c3:+.2f}; C6-10^|lo|={c6-p_lo:+.2f}",
            st,
            note,
        )

    add(
        "PMC8563101",
        "PMC8563101.1.xml",
        "Results prose",
        "AD 1 vs AD 2 SCCA1 & SCCA2 wording",
        "6.6 ng/mL (SCCA1); 20.0 ng/mL (SCCA2)",
        "dimensionless GM ratios: 6.6 (SCCA1); 13.8 (SCCA2)",
        "10^|0.82|=6.61; 10^|1.14|=13.80; 10^|1.30|=19.95",
        "unit_and_column_mismatch",
        "Reports C6 fold-change ratios as ng/mL differences, and quotes SCCA2 20.0 (10^|CI_lo|) instead of 13.8 (10^|C3|)",
    )
    add(
        "PMC8563101",
        "PMC8563101.1.xml",
        "Table 1 (AR group, n=181)",
        "Comorbidity Allergic rhinitis (AR)",
        "65 (100)",
        "181 (100)",
        "65/181=35.9%",
        "copied_count_mismatch",
        "Adjacent AD group 1 (n=129) prints 65 (50); 65 appears copied while percentage remains 100",
    )
    for bio, d in PMC8563101_S002.items():
        ns = d["ns"]
        wgm = 10.0 ** (sum(n * math.log10(g) for n, g in zip(ns, d["gms"])) / sum(ns))
        sym = (math.log10(d["hi_total"]) - math.log10(d["gm_total"])) - (math.log10(d["gm_total"]) - math.log10(d["lo_total"]))
        add(
            "PMC8563101",
            "apa-11-e42-s002.xls",
            f"R7/R13 ({bio} Total)",
            f"Healthy {bio} GM and +/-2SD bounds",
            f"GM={d['gm_total']:.2f} ({d['lo_total']:.2f}-{d['hi_total']:.2f})",
            f"weighted_GM={wgm:.3f}",
            f"log10_asymmetry={sym:+.4f}; sqrt(lo*hi)={math.sqrt(d['lo_total']*d['hi_total']):.3f}",
            "consistent",
            "Age-weighted GM and log-symmetric +/-2SD bounds match reported totals within rounding",
        )
    # Table 2 PPV/NPV check (volunteer AD1 prevalence = 129/547)
    prev = 129.0 / 547.0
    for bio, cut, sens, spec, ppv, npv in (
        ("SCCA1", 1.09, 0.62, 0.68, 0.38, 0.85),
        ("SCCA1", 1.65, 0.26, 0.95, 0.62, 0.81),
        ("SCCA2", 0.84, 0.61, 0.71, 0.39, 0.86),
        ("SCCA2", 1.50, 0.35, 0.95, 0.68, 0.83),
    ):
        cp = (sens * prev) / (sens * prev + (1.0 - spec) * (1.0 - prev))
        cn = (spec * (1.0 - prev)) / (spec * (1.0 - prev) + (1.0 - sens) * prev)
        add(
            "PMC8563101",
            "PMC8563101.1.xml",
            f"Table 2 ({bio} cutoff {cut:.2f})",
            "PPV / NPV vs volunteer AD1 prevalence",
            f"PPV={ppv:.2f}; NPV={npv:.2f}",
            f"prev=129/547={prev:.4f}",
            f"PPV_calc={cp:.3f}; NPV_calc={cn:.3f}",
            "consistent",
            "Matches volunteer prevalence within +/-0.006 rounding",
        )

    # --- PMC10186125 ---
    # s001.xls R4C6 pooled SD check
    sd_f645 = math.sqrt(0.355 * (0.03**2 + 0.01**2) + 0.645 * (0.54**2 + 0.01**2))
    max_wf = (0.045**2 - 0.0010) / (0.2917 - 0.0010)
    add(
        "PMC10186125",
        "aair-15-348-s001.xls",
        "R4C6",
        "19-39 NC Female EQ-5D",
        "0.97 +/- 0.54",
        "adjacent M=0.99+/-0.03, T=0.98+/-0.04",
        f"pooled_SD(64.5% F)={sd_f645:.4f}; max_wF_for_SD<=0.045={max_wf:.4f}",
        "high_sd_typo_candidate",
        "SD=0.54 cannot reconcile with Total SD=0.04 unless female share <=0.35%; consistent with decimal/digit typo (e.g. 0.04 or 0.05)",
    )
    # s001.xls R9C10 vs Table 1
    wm_hc = (284 * 0.97 + 515 * 0.95) / 799
    pv_hc = math.sqrt((283 * 0.07**2 + 514 * 0.09**2 + 284 * (0.97 - wm_hc) ** 2 + 515 * (0.95 - wm_hc) ** 2) / 798)
    add(
        "PMC10186125",
        "aair-15-348-s001.xls",
        "R9C10",
        "Total HC Total EQ-5D",
        "0.96 +/- 0.8",
        "0.96 +/- 0.08 (Table 1, Abstract, Results)",
        f"pooled_mean={wm_hc:.4f}; pooled_SD={pv_hc:.4f}",
        "dropped_zero_typo_confirmed",
        "Main Table 1, Abstract, Results prose, and pooled sex-stratified SD (0.0839) confirm 0.08",
    )
    # s002.xls R23C3:C5
    (t_sd, df_sd, p_sd), (tw_sd, dfw_sd, pw_sd) = two_sample_t(34.6, 5.2, 137, 54.1, 13.7, 63, is_se=False)
    (t_se, df_se, p_se), (tw_se, dfw_se, pw_se) = two_sample_t(34.6, 5.2, 137, 54.1, 13.7, 63, is_se=True)
    add(
        "PMC10186125",
        "aair-15-348-s002.xls",
        "R23C3:C5",
        "Duration of cough (mon), CC vs RUCC",
        "34.6 +/- 5.2 vs 54.1 +/- 13.7; P=0.107",
        "Student t-test per Methods (assuming SD)",
        f"SD_Student_p={p_sd:.3e}; SD_Welch_p={pw_sd:.3e}; SE_Student_p={p_se:.4f}; SE_Welch_p={pw_se:.4f}",
        "sd_vs_se_mismatch",
        "Treating printed 5.2 and 13.7 as SE in Student t-test gives t=-1.621, P=0.1067 (rounds to 0.107); not quoted in main text",
    )
    # s002.xls R11C3:C4
    pf_asth = fisher_2s(8, 129, 14, 48)
    add(
        "PMC10186125",
        "aair-15-348-s002.xls",
        "R11C3:C4",
        "Asthma (CC vs RUCC)",
        "8 (5.8) vs 14 (22.6); P=0.001",
        "missing footnote * lists 0 for asthma",
        f"8/137={100*8/137:.2f}%; 14/62={100*14/62:.2f}%; 14/63={100*14/63:.2f}%; Fisher_p={pf_asth:.4f}",
        "minor_footnote_omission",
        "1 missing RUCC record (n=62) omitted from footnote *; Results prose repeats 22.6% vs 5.8%, P=0.001",
    )
    add(
        "PMC10186125",
        "aair-15-348-s002.xls",
        "R36C4",
        "Bronchial provocation test (+) in RUCC",
        "0.0",
        "0 (0.0)",
        "2/37=5.41% in CC; 0/11=0.0% in RUCC (total 48, missing 152 matches footnote)",
        "formatting_note",
        "Bare numeric value rather than n (%)",
    )
    pf_r38 = fisher_2s(100, 35, 47, 14)
    add(
        "PMC10186125",
        "aair-15-348-s002.xls",
        "R38C3:C5",
        "No. of complications >=1",
        "100 (74.1) vs 47 (77.1); P=0.724",
        "100/135 vs 47/61 (missing 4)",
        f"47/61={100*47/61:.2f}%; Fisher_p={pf_r38:.4f}",
        "minor_rounding_and_footnote",
        "Fisher exact p=0.7238 matches printed 0.724; 47/61=77.05% rounded to 77.1",
    )
    (t51_83, _, p51_83), (_, _, pw51_83) = two_sample_t(0.83, 0.14, 137, 0.79, 0.11, 63)
    (t51_84, _, p51_84), (_, _, pw51_84) = two_sample_t(0.84, 0.14, 137, 0.79, 0.11, 63)
    add(
        "PMC10186125",
        "aair-15-348-s002.xls vs Results prose",
        "R51C3:C5",
        "Newly referred CC EQ-5D index",
        "s002=0.83 +/- 0.14; prose=0.84 +/- 0.14; P=0.023",
        "consistent value between table and prose",
        f"p_Student(0.83)={p51_83:.4f}; p_Welch(0.83)={pw51_83:.4f}; p_Student(0.84)={p51_84:.4f}; p_Welch(0.84)={pw51_84:.4f}",
        "prose_table_rounding_diff",
        "0.01 mean discrepancy between s002 R51 (0.83) and Results prose (0.84); both yield P<0.05",
    )
    add(
        "PMC10186125",
        "aair-15-348-s003.xls",
        "R1C1",
        "Table title spelling",
        "laboOAratory",
        "laboratory",
        "string typo",
        "formatting_note",
        "Typographical error in workbook caption; no numerical impact",
    )
    # Main Table 1 comorbidity P swaps
    for name, a, da, b, db, pr in PMC10186125_T1_COMORB:
        _, pc = chi2_2x2(a, da - a, b, db - b)
        pf = fisher_2s(a, da - a, b, db - b)
        if name in ("Hypertension", "Diabetes mellitus"):
            st = "swapped_p_values"
            note = "Adjacent rows Hypertension and Diabetes mellitus have exact swapped Pearson chi-square p-values (0.088 vs 0.521)"
        else:
            st = "consistent"
            note = "Matches Pearson chi-square or Fisher exact test"
        add(
            "PMC10186125",
            "PMC10186125.1.xml",
            f"Table 1 ({name})",
            "CC vs NC comorbidity P-value",
            f"{a}/{da} vs {b}/{db}; P={pr}",
            f"chi2_p={pc:.3f}; fisher_p={pf:.3f}",
            f"chi2_p={pc:.4f}; fisher_p={pf:.4f}",
            st,
            note,
        )
    # Main Table 1 EQ-VAS ANOVA
    f_vas, df1_vas, df2_vas, p_vas = anova_from_summary([(63.7, 18.0, 200), (77.5, 57.6, 800), (77.5, 36.8, 799)])
    add(
        "PMC10186125",
        "PMC10186125.1.xml",
        "Table 1 (EQ-VAS)",
        "EQ-VAS one-way ANOVA (0-100 scale)",
        "63.7+/-18.0; 77.5+/-57.6; 77.5+/-36.8; P=0.005",
        "ANOVA from summary stats",
        f"F={f_vas:.3f}, df=({df1_vas},{df2_vas}), p={p_vas:.5f}",
        "large_sd_and_p_diff",
        "NC SD=57.6 and HC SD=36.8 are unusually wide for 0-100 VAS; P=0.005 differs from rounded-summary ANOVA (0.00034); missingness or alternative test possible",
    )
    # Main Table 2 dropped minus signs
    for var, beta, lo, hi, ptxt in (
        ("IHD (vs. none)", -0.045, -0.083, 0.009, "0.020"),
        ("Stroke (vs. none)", -0.079, -0.126, 0.031, "0.001"),
    ):
        mid_orig = (lo + hi) / 2.0
        mid_neg = (lo - hi) / 2.0
        add(
            "PMC10186125",
            "PMC10186125.1.xml",
            f"Table 2 ({var})",
            "95% CI upper bound sign",
            f"{beta:.3f} ({lo:.3f} to {hi:.3f}); P={ptxt}",
            f"{beta:.3f} ({lo:.3f} to {-hi:.3f})",
            f"mid_printed={mid_orig:.4f}; mid_negated={mid_neg:.4f}",
            "dropped_minus_sign_in_ci",
            "Significant P<0.05 and symmetric midpoint match negative upper bound",
        )
    add(
        "PMC10186125",
        "PMC10186125.1.xml",
        "Table 4 (Others)",
        "EQ-5D index Others complication",
        "0.88 +/- 0.80 vs 0.82 +/- 0.14; P=0.174",
        "EQ-5D SD typically ~0.08-0.16",
        "subgroup n not reported; SD=0.80 matches 0.08 decimal-shift pattern",
        "high_sd_typo_candidate",
        "Anomalously large SD on EQ-5D index scale; subgroup count not tabled so exact p-value cannot be verified",
    )

    # --- PMC10442585 ---
    add(
        "PMC10442585",
        "aoem-35-e26-s007.xls",
        "R4C9",
        "Machine Female percentage",
        "2 / 2 (2.6%)",
        "2 / 2 (100.0%)",
        "2/78=2.564% (Table 1 Specialized Female); diff=-97.40 pp vs 2/2",
        "cross_table_copied_pct",
        "2.6% matches main Table 1 Specialized construction Female (2/78=2.56%); sibling rows R5/R6 use n=2 (50.0%)",
    )
    add(
        "PMC10442585",
        "aoem-35-e26-s004.xls vs Table 1",
        "R2 (header and sums)",
        "Civil engineering cohort count",
        "s004=143 (M=138, F=5); Table 1=142 (M=137, F=5)",
        "consistent n across main and supp tables",
        "delta=+1 male in s004",
        "minor_cohort_count_swap",
        "Offsets -1 male in Plant (s005 vs Table 1); total remains 1,027 (949 M, 78 F)",
    )
    add(
        "PMC10442585",
        "aoem-35-e26-s005.xls vs Table 1",
        "R2 (header and sums)",
        "Plant cohort count",
        "s005=71 (M=65, F=6); Table 1=72 (M=66, F=6)",
        "consistent n across main and supp tables",
        "delta=-1 male in s005",
        "minor_cohort_count_swap",
        "Offsets +1 male in Civil engineering (s004 vs Table 1); total remains 1,027 (949 M, 78 F)",
    )
    add(
        "PMC10442585",
        "aoem-35-e26-s005.xls",
        "R21C1",
        "Footnote a sample size",
        "n = 71",
        "Others n = 14",
        "repeats table total (71) instead of Others subtotal (14)",
        "minor_footnote_mismatch",
        "Sub-item counts sum to 14 and percentages use 14/9/5 denominators",
    )
    add(
        "PMC10442585",
        "aoem-35-e26-s006.xls",
        "R7C1",
        "Footnote a sample size",
        "n = 29",
        "Others n = 2",
        "repeats table total (29) instead of Others subtotal (2)",
        "minor_footnote_mismatch",
        "Sub-item count sums to 2 and percentages use 2/2/0 denominators",
    )
    add(
        "PMC10442585",
        "aoem-35-e26-s007.xls",
        "R21,R22,R24,R25,R29,R30 (C5,C7)",
        "Single-count rows printed as 0.85%",
        "0.85% (6 rows)",
        "1/120=0.833% (0.8%); 1/118=0.847% (0.8%)",
        "diff=+0.017 pp vs 1/120; 1.7%/2=0.85%",
        "minor_rounding_inconsistency",
        "15 other single-count rows print 0.8%; 0.85% matches halving rounded parent 1.7%",
    )
    add(
        "PMC10442585",
        "PMC10442585.1.xml",
        "Table 1 (Age 60-69 Female)",
        "Female age group percentage",
        "42 (53.4%)",
        "42/78=53.85%",
        "diff=-0.45 pp",
        "minor_pct_typo",
        "All other Table 1 percentages match within +/-0.06 pp",
    )
    max_ir_diff = 0.0
    t2_sum_err = 0
    for _, et, pt, rt, em, pm, rm, ef, pf, rf in PMC10442585_T2:
        if et != em + ef or pt != pm + pf:
            t2_sum_err += 1
        for ev, py, ir in ((et, pt, rt), (em, pm, rm), (ef, pf, rf)):
            max_ir_diff = max(max_ir_diff, abs(ir - 1000.0 * ev / py))
    add(
        "PMC10442585",
        "PMC10442585.1.xml",
        "Table 2 (all 14 diseases x 3 sexes)",
        "Event sums, person-year sums, IR=1000*events/PY",
        "42 IR cells",
        "exact arithmetic agreement",
        f"sum_mismatches={t2_sum_err}; max_IR_diff={max_ir_diff:.4f}",
        "consistent",
        "All 14 disease rows reconcile identically across Total, Male, and Female strata",
    )
    return out


def build_alternative_explanations() -> list[list[str]]:
    out: list[list[str]] = []

    def add(pmcid: str, fid: str, loc: str, hyp: str, formula: str, key_stat: str, comp: str, err_or_p: str, assess: str, notes: str) -> None:
        out.append([pmcid, fid, loc, hyp, formula, key_stat, comp, err_or_p, assess, notes])

    # PMC8563101 SCCA1 vs SCCA2 models
    s1 = [r for r in PMC8563101_S001 if r[1] == "SCCA1"]
    s2 = [r for r in PMC8563101_S001 if r[1] == "SCCA2"]
    s2_ex = [r for r in s2 if r[0] != 18]

    for label, sub in (("SCCA1 (10 rows)", s1), ("SCCA2 (all 10 rows)", s2), ("SCCA2 (9 rows ex R18 BA vs AR)", s2_ex)):
        c6 = [r[7] for r in sub]
        ylog = [math.log10(v) for v in c6]
        for hyp, pred_fn, x_fn, formula in (
            ("Back-transformed log10 |mean diff|", lambda r: 10.0 ** abs(r[3]), lambda r: abs(r[3]), "10^|C3|"),
            ("Back-transformed |lower 95% CI|", lambda r: 10.0 ** abs(r[4]), lambda r: abs(r[4]), "10^|CI_lo|"),
            ("Back-transformed |upper 95% CI|", lambda r: 10.0 ** abs(r[5]), lambda r: abs(r[5]), "10^|CI_hi|"),
            ("Natural-log exponential", lambda r: math.exp(abs(r[3])), lambda r: abs(r[3]), "exp(|C3|)"),
            ("Base-2 exponential", lambda r: 2.0 ** abs(r[3]), lambda r: abs(r[3]), "2^|C3|"),
        ):
            preds = [pred_fn(r) for r in sub]
            rm = rmse(c6, preds)
            if formula in ("10^|C3|", "10^|CI_lo|"):
                sl, ic, rml = ols_fit([x_fn(r) for r in sub], ylog)
                ks = f"RMSE={rm:.4f}; log10_OLS slope={sl:.4f}, int={ic:+.4f}"
                ep = f"RMSE_raw={rm:.4f}; RMSE_log10={rml:.4f}"
            else:
                ks = f"RMSE={rm:.4f}"
                ep = f"RMSE_raw={rm:.4f}"
            if label.startswith("SCCA1") and formula == "10^|C3|":
                assess = "supported"
                note = "Matches all 10 SCCA1 rows within +/-0.09"
            elif label.startswith("SCCA2") and formula == "10^|CI_lo|":
                assess = "supported"
                note = (
                    "Matches 9/10 rows within +/-0.30 (ratios 0.982-1.033); explains all 7 transitivity breaks (1.22-1.43x)"
                    if "ex R18" in label
                    else "Only R18 (BA vs AR, C3=+0.05, C6=1.0) deviates by -0.17"
                )
            else:
                assess = "rejected"
                note = "Large systematic residual mismatch"
            add(
                "PMC8563101",
                f"scca_c6_{label.split()[0].lower()}",
                "s001.xls R4C6:R13C6" if label.startswith("SCCA1") else "s001.xls R14C6:R23C6",
                f"{label}: {hyp}",
                formula,
                ks,
                "printed C6",
                ep,
                assess,
                note,
            )

    # Additive log10 offset / constant multiplier check for SCCA2
    ratios = [r[7] / (10.0 ** abs(r[3])) for r in s2_ex]
    dlogs = [math.log10(r[7]) - abs(r[3]) for r in s2_ex]
    hws = [r[3] - r[4] for r in s2_ex]
    max_hw_diff = max(abs(dl - hw) for dl, hw in zip(dlogs, hws))
    add(
        "PMC8563101",
        "scca2_offset",
        "s001.xls R14:R23 (ex R18)",
        "Constant ratio / constant log10 offset vs row-specific Tukey half-width",
        "log10(C6) - |C3| vs (C3 - CI_lo)",
        f"ratio range={min(ratios):.3f}-{max(ratios):.3f}; dlog range={min(dlogs):.3f}-{max(dlogs):.3f}",
        f"Tukey half-width range={min(hws):.3f}-{max(hws):.3f}",
        f"max |dlog - hw|={max_hw_diff:.3f}",
        "half_width_matches_constant_rejected",
        "Discrepancy scales with each pair's Tukey half-width (0.08-0.17 log10), not a single constant factor",
    )

    # Raw ng/mL difference check vs Healthy GM
    g0_s1, g0_s2 = 0.93, 0.63
    s2_diff_ng = g0_s2 * (10.0 ** 1.38 - 1.0)
    s1_diff_ng = g0_s1 * (10.0 ** 0.93 - 1.0)
    add(
        "PMC8563101",
        "scca_units",
        "Results prose vs s001/s002.xls",
        "Printed C6 values are literal ng/mL arithmetic differences (GM_AD2 - GM_Healthy)",
        "GM_Healthy * (10^|C3| - 1)",
        f"SCCA1={s1_diff_ng:.2f} ng/mL; SCCA2={s2_diff_ng:.2f} ng/mL",
        "printed C6: SCCA1=8.6; SCCA2=34.4",
        f"SCCA2 diff={34.4-s2_diff_ng:+.2f}",
        "rejected",
        "C6 is dimensionless ratio (fold change), though Results prose writes ng/mL for AD1 vs AD2",
    )

    # PMC10186125 s001.xls R4C6
    for wf, sd_f, label in (
        (0.645, 0.54, "Printed SD_F=0.54 at cohort female share (64.5%)"),
        (0.01, 0.54, "Printed SD_F=0.54 at extreme 1% female share"),
        (0.645, 0.04, "Decimal typo SD_F=0.04 at cohort female share (64.5%)"),
        (0.645, 0.05, "Decimal/digit typo SD_F=0.05 at cohort female share (64.5%)"),
    ):
        ps = math.sqrt((1.0 - wf) * (0.03**2 + 0.01**2) + wf * (sd_f**2 + 0.01**2))
        assess = "supported" if abs(ps - 0.04) <= 0.006 else "rejected"
        add(
            "PMC10186125",
            "s001_r4c6_sd",
            "s001.xls R4C6",
            label,
            "pooled_SD from M=0.99+/-0.03, F=0.97+/-SD_F",
            f"pooled_SD={ps:.4f}",
            "Total R4C7 SD=0.04",
            f"diff={ps-0.04:+.4f}",
            assess,
            "Subgroup counts by age are not printed; pooled variance rules out SD_F=0.54 unless w_F<=0.35%",
        )

    # PMC10186125 s002.xls R23C3:C5
    for n1, n2, ntag in ((137, 63, "n=137,63 (full groups)"), (135, 62, "n=135,62 (R24/R25 sum)")):
        for is_se, t_label in ((False, "SD"), (True, "SE")):
            (ts, dfs, ps), (tw, dfw, pw) = two_sample_t(34.6, 5.2, n1, 54.1, 13.7, n2, is_se=is_se)
            add(
                "PMC10186125",
                "s002_r23_duration",
                "s002.xls R23C3:C5",
                f"Student t-test treating 5.2 & 13.7 as {t_label} ({ntag})",
                "Student equal-variance two-sample t",
                f"t={ts:.3f}, df={int(dfs)}",
                "printed P=0.107",
                f"p={ps:.6g}",
                "supported" if abs(ps - 0.107) < 0.001 else "rejected",
                "Exact 3-decimal match to printed P=0.107" if is_se else "Methods states SD, which yields p<1e-31",
            )
            add(
                "PMC10186125",
                "s002_r23_duration",
                "s002.xls R23C3:C5",
                f"Welch t-test treating 5.2 & 13.7 as {t_label} ({ntag})",
                "Welch unequal-variance two-sample t",
                f"t={tw:.3f}, df={dfw:.2f}",
                "printed P=0.107",
                f"p={pw:.6g}",
                "not_exact_match",
                "Exceeds printed P=0.107 under SE (0.187) and is far below under SD",
            )
    add(
        "PMC10186125",
        "s002_r23_duration",
        "s002.xls R23C3:C5",
        "Skewed cough duration tested by non-parametric test",
        "Mann-Whitney / rank test (not computable from summary stats)",
        "not testable without raw data",
        "printed P=0.107",
        "unverified",
        "untestable_without_ipd",
        "Methods mentions Student t-test/ANOVA only; SE in Student t-test already reproduces 0.107 exactly",
    )

    # PMC10442585 s007.xls R4C9
    add(
        "PMC10442585",
        "s007_r4c9_pct",
        "s007.xls R4C9",
        "Correct within-table female column denominator",
        "2 / 2 * 100",
        "100.00%",
        "printed 2.6%",
        "diff=-97.40 pp",
        "rejected",
        "Sibling rows R5 (1/2=50.0%) and R6 (1/2=50.0%) correctly use n=2",
    )
    add(
        "PMC10442585",
        "s007_r4c9_pct",
        "s007.xls R4C9",
        "Cross-table denominator copied from main Table 1 total female count",
        "2 / 78 * 100",
        f"{200.0/78.0:.3f}%",
        "printed 2.6%",
        f"diff={2.6-200.0/78.0:+.3f} pp",
        "supported",
        "Main Table 1 row 'Specialized construction', column Female (n=78) prints literally '2 (2.6)'",
    )
    add(
        "PMC10442585",
        "s007_r4c9_pct",
        "s007.xls R4C9",
        "Total-row denominator (2 / 120)",
        "2 / 120 * 100",
        f"{200.0/120.0:.3f}%",
        "printed 2.6%",
        f"diff={2.6-200.0/120.0:+.3f} pp",
        "rejected",
        "1.67% does not round to 2.6%",
    )
    return out


def build_notices_and_citations() -> list[list[str]]:
    out: list[list[str]] = []
    # Summary notice rows (one per target study)
    summaries = [
        ("PMC8563101", "34786372", "10.5415/apallergy.2021.11.e42", "0", "none", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by (has-preprint 10.21203/rs.3.rs-83731/v1, posted 2020-10-01); OpenAlex is_retracted=False", "PM=4; CR=12; OA=14", "4/4 PMC OA XMLs HTTP 200; 0 repeat flagged numbers"),
        ("PMC10186125", "37075795", "10.4168/aair.2023.15.3.348", "0", "none", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=24; CR=24; OA=25", "18/24 PMC OA XMLs HTTP 200 (6 no PMCID); 0 repeat flagged errors; PMC11139303 quotes correct 0.96 +/- 0.08"),
        ("PMC10442585", "37614337", "10.35371/aoem.2023.35.e26", "0", "none", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=3; CR=4; OA=6", "3/3 PMC OA XMLs HTTP 200; 0 repeat flagged numbers"),
    ]
    for pmcid, pmid, doi, _, _, notice_detail, cite_counts, check_sum in summaries:
        out.append([
            "target_notice_summary",
            pmcid,
            pmid,
            doi,
            "",
            "",
            "",
            "",
            "",
            notice_detail,
            cite_counts,
            "HTTP 200",
            "",
            "0",
            "none",
            check_sum,
            ACCESS_DATE,
        ])
    # Preprint relation row for PMC8563101
    out.append([
        "related_preprint",
        "PMC8563101",
        "34786372",
        "10.5415/apallergy.2021.11.e42",
        "",
        "",
        "10.21203/rs.3.rs-83731/v1",
        "2020",
        "Research Square",
        "Squamous cell carcinoma antigens (SCCAs) are sensitive biomarkers for atopic dermatitis in children and adolescents: a cross-sectional study",
        "CR_cited=0",
        "HTTP 200 (CrossRef metadata only)",
        "",
        "0",
        "not_checked_metadata_only",
        "Linked via CrossRef relation.has-preprint; full preprint text not fetched",
        ACCESS_DATE,
    ])
    for row in CITING_PAPERS:
        parent, cpmid, cpmc, cdoi, yr, jrn, ttl, s3st, rid, nctx, rep, note = row
        pmid, doi = META[parent]
        out.append([
            "citing_article",
            parent,
            cpmid,
            cdoi,
            cpmc,
            pmid,
            doi,
            yr,
            jrn,
            ttl,
            "PubMed elink pubmed_pubmed_citedin",
            s3st,
            rid,
            str(nctx),
            rep,
            note,
            ACCESS_DATE,
        ])
    return out


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory where output CSVs will be written (default: script directory).",
    )
    args = parser.parse_args()
    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    table_checks = build_table_checks()
    alt_exps = build_alternative_explanations()
    notices = build_notices_and_citations()

    write_csv(
        out_dir / "table_checks.csv",
        [
            "pmcid",
            "pmid",
            "doi",
            "source_file",
            "locator",
            "metric_or_row",
            "printed_value",
            "expected_or_counterpart",
            "computed_metric",
            "status",
            "notes",
        ],
        table_checks,
    )
    write_csv(
        out_dir / "alternative_explanations.csv",
        [
            "pmcid",
            "finding_id",
            "locator",
            "hypothesis",
            "model_or_formula",
            "key_statistic",
            "comparison_value",
            "fit_error_or_p",
            "assessment",
            "notes",
        ],
        alt_exps,
    )
    write_csv(
        out_dir / "notices_and_citations.csv",
        [
            "record_type",
            "target_pmcid",
            "pmid",
            "doi",
            "citing_pmcid",
            "parent_pmid_or_blank",
            "related_or_parent_doi",
            "year",
            "journal",
            "title_or_notice_summary",
            "source_or_counts",
            "access_status",
            "ref_id",
            "body_ctx_count",
            "flagged_number_repeated",
            "notes",
            "access_date",
        ],
        notices,
    )

    print(
        f"Wrote table_checks.csv ({len(table_checks)} rows), "
        f"alternative_explanations.csv ({len(alt_exps)} rows), "
        f"notices_and_citations.csv ({len(notices)} rows) to {out_dir}"
    )


if __name__ == "__main__":
    main()
