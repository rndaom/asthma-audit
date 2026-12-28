#!/usr/bin/env python3
"""Standalone verification script for PMC3919950.1 and PMC8761047.1/.2.

Reproduces all four CSV outputs using only Python 3 stdlib and embedded
verbatim aggregate values extracted on 2026-12-28.
"""

import argparse
import csv
import math
import os


ACCESS_DATE = "2026-12-28"
Z95 = 1.959963984540054


def betacf(a, b, x):
    max_iter, eps, fpmin = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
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
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * betacf(a, b, x) / a
    return 1.0 - bt * betacf(b, a, 1.0 - x) / b


def t_p2(t_val, df):
    if df <= 0.0:
        return float("nan")
    return betainc(0.5 * df, 0.5, df / (df + t_val * t_val))


def norm_p2(z_val):
    return math.erfc(abs(z_val) / math.sqrt(2.0))


def chi2_1_p(x):
    return math.erfc(math.sqrt(max(x, 0.0) / 2.0))


def implied_df(t_abs, p_target, one_sided=False):
    p_lim = norm_p2(t_abs) * (0.5 if one_sided else 1.0)
    if p_target <= p_lim:
        return "impossible"
    lo, hi = 0.01, 1e6

    def f(df):
        p = t_p2(t_abs, df)
        return (0.5 * p if one_sided else p) - p_target

    if f(lo) < 0.0:
        return "<0.01"
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return f"{0.5 * (lo + hi):.2f}"


def student_t(m1, s1, n1, m2, s2, n2):
    sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / (n1 + n2 - 2)
    t_val = (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
    df = n1 + n2 - 2
    return t_val, df, t_p2(t_val, df)


def welch_t(m1, s1, n1, m2, s2, n2):
    v1 = s1 * s1 / n1
    v2 = s2 * s2 / n2
    t_val = (m1 - m2) / math.sqrt(v1 + v2)
    df = (v1 + v2) ** 2 / ((v1 * v1) / (n1 - 1) + (v2 * v2) / (n2 - 1))
    return t_val, df, t_p2(t_val, df)


def se_treated_t(m1, se1, m2, se2, df):
    t_val = (m1 - m2) / math.sqrt(se1 * se1 + se2 * se2)
    return t_val, df, t_p2(t_val, df)


def rounding_t_range(m1, s1, n1, m2, s2, n2, half_step=0.05):
    s1_lo, s1_hi = max(1e-9, s1 - half_step), s1 + half_step
    s2_lo, s2_hi = max(1e-9, s2 - half_step), s2 + half_step
    sp_lo = math.sqrt(((n1 - 1) * s1_lo * s1_lo + (n2 - 1) * s2_lo * s2_lo) / (n1 + n2 - 2))
    sp_hi = math.sqrt(((n1 - 1) * s1_hi * s1_hi + (n2 - 1) * s2_hi * s2_hi) / (n1 + n2 - 2))
    scale = math.sqrt(1.0 / n1 + 1.0 / n2)
    d_lo = (m1 - m2) - 2.0 * half_step
    d_hi = (m1 - m2) + 2.0 * half_step
    cands = [d / (sp * scale) for d in (d_lo, d_hi) for sp in (sp_lo, sp_hi)]
    return min(cands), max(cands)


def fisher_exact_2sided(a, b, c, d):
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d

    def hyper(x):
        return math.exp(
            math.lgamma(r1 + 1)
            + math.lgamma(r2 + 1)
            + math.lgamma(c1 + 1)
            + math.lgamma(n - c1 + 1)
            - math.lgamma(x + 1)
            - math.lgamma(r1 - x + 1)
            - math.lgamma(c1 - x + 1)
            - math.lgamma(r2 - (c1 - x) + 1)
            - math.lgamma(n + 1)
        )

    p_obs = hyper(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(hyper(x) for x in range(lo, hi + 1) if hyper(x) <= p_obs + 1e-12))


# Embedded verbatim extracted data from PMC3919950.1.xml
# (id, table, row, col_desc, label, m1, s1, m2, s2, t_rep, p_rep, flagged_rev35000)
PMC3919950_T_ROWS = [
    ("H-T1-R5", "Table I", "R5", "C2:C5", "Age (years)", 10.1, 2.2, 9.8, 1.5, 0.542, 0.590, False),
    ("H-T1-R6", "Table I", "R6", "C2:C5", "Course (years)", 3.5, 1.4, 3.4, 0.9, 0.217, 0.829, False),
    ("H-T1-R8", "Table I", "R8", "C2:C5", "Asthma score Day", 2.8, 0.7, 2.8, 0.5, 0.094, 0.925, False),
    ("H-T1-R9", "Table I", "R9", "C2:C5", "Asthma score Night", 1.8, 0.4, 1.9, 0.4, -1.139, 0.259, False),
    ("H-T1-R10", "Table I", "R10", "C2:C5", "ICS (ug) baseline", 196.7, 65.6, 206.7, 45.0, -1.775, 0.081, False),
    ("H-T1-R11", "Table I", "R11", "C2:C5", "Serum IgE (kUA/l) baseline", 91.4, 29.1, 90.9, 19.2, 0.074, 0.941, False),
    ("H-T1-R12", "Table I", "R12", "C2:C5", "PEF value (%)", 63.3, 5.4, 62.3, 5.1, 0.074, 0.941, False),
    ("H-T1-R13", "Table I", "R13", "C2:C5", "SPT", 1.2, 0.5, 1.3, 0.5, -0.629, 0.532, False),
    ("H-T2-C2", "Table II", "R2:R5", "C2", "ICS Baseline (ug)", 196.7, 65.6, 206.7, 45.0, -0.689, 0.494, False),
    ("H-T2-C3", "Table II", "R2:R5", "C3", "ICS Year 1 (ug)", 170.8, 64.4, 190.4, 46.8, -1.346, 0.183, False),
    ("H-T2-C4", "Table II", "R2:R5", "C4", "ICS Year 2 (ug)", 115.0, 54.1, 147.9, 47.0, -2.516, 0.015, False),
    ("H-T2-C5", "Table II", "R2:R5", "C5", "ICS Year 3 (ug)", 71.3, 53.8, 101.3, 48.5, -2.269, 0.027, False),
    ("H-T3-C2", "Table III", "R4:R7", "C2", "Symptom BL Day", 2.8, 0.7, 2.8, 0.5, 0.094, 0.925, False),
    ("H-T3-C3", "Table III", "R4:R7", "C3", "Symptom BL Night", 1.8, 0.4, 1.9, 0.4, 1.139, 0.259, False),
    ("H-T3-C4", "Table III", "R4:R7", "C4", "Symptom Y1 Day", 2.0, 0.7, 2.5, 0.6, 1.945, 0.013, True),
    ("H-T3-C5", "Table III", "R4:R7", "C5", "Symptom Y1 Night", 1.1, 0.4, 1.5, 0.3, 1.805, 0.024, True),
    ("H-T3-C6", "Table III", "R4:R7", "C6", "Symptom Y2 Day", 1.1, 0.7, 1.6, 0.6, 2.064, 0.012, True),
    ("H-T3-C7", "Table III", "R4:R7", "C7", "Symptom Y2 Night", 0.8, 0.3, 1.2, 0.3, 2.027, 0.011, True),
    ("H-T3-C8", "Table III", "R4:R7", "C8", "Symptom Y3 Day", 0.7, 0.5, 1.0, 0.5, 2.206, 0.009, True),
    ("H-T3-C9", "Table III", "R4:R7", "C9", "Symptom Y3 Night", 0.4, 0.3, 0.7, 0.3, 2.365, 0.007, True),
    ("H-T4-C2", "Table IV", "R2:R5", "C2", "PEF Baseline (labeled l/min)", 63.3, 5.4, 62.3, 5.1, 0.941, 0.074, True),
    ("H-T4-C3", "Table IV", "R2:R5", "C3", "PEF Year 1 (labeled l/min)", 72.5, 6.3, 69.4, 4.8, 1.346, 0.063, True),
    ("H-T4-C4", "Table IV", "R2:R5", "C4", "PEF Year 2 (labeled l/min)", 87.4, 9.2, 73.5, 5.1, 2.324, 0.018, True),
    ("H-T4-C5", "Table IV", "R2:R5", "C5", "PEF Year 3 (labeled l/min)", 91.3, 5.8, 81.6, 4.5, 2.769, 0.007, False),
    ("H-T5-C2", "Table V", "R2:R5", "C2", "IgE Baseline (kUA/l)", 91.4, 29.1, 92.6, 24.5, 1.846, 0.092, False),
    ("H-T5-C3", "Table V", "R2:R5", "C3", "IgE Year 1 (kUA/l)", 85.3, 18.2, 92.1, 18.8, 0.818, 0.073, True),
    ("H-T5-C4", "Table V", "R2:R5", "C4", "IgE Year 2 (kUA/l)", 80.4, 14.2, 90.3, 25.6, 2.582, 0.024, False),
    ("H-T5-C5", "Table V", "R2:R5", "C5", "IgE Year 3 (kUA/l)", 77.6, 26.4, 90.8, 20.5, 3.147, 0.003, False),
]

# Embedded verbatim extracted data from PMC8761047.2.xml
PMC8761047_T1_PCT = [
    ("Sex Female", 186, 780, 23.8),
    ("Sex Male", 594, 780, 76.2),
    ("Occupation Manual", 688, 780, 88.2),
    ("Occupation Observer", 92, 780, 11.8),
    ("Marital Married", 583, 780, 74.7),
    ("Marital Single", 182, 780, 23.3),
    ("Marital Widow", 15, 780, 1.9),
    ("Atopy -VE", 642, 780, 82.3),
    ("Atopy +VE", 138, 780, 17.7),
    ("Smoking No", 593, 780, 76.0),
    ("Smoking Smoker", 187, 780, 24.0),
    ("PPE No", 719, 780, 92.2),
    ("PPE Yes", 61, 780, 7.8),
]

PMC8761047_T2_PCT = [
    ("OA total", 276, 780, 35.4),
    ("Previously diagnosed OA", 185, 780, 23.7),
    ("Newly diagnosed OA", 91, 780, 11.7),
    ("Free of OA", 504, 780, 64.6),
]

PMC8761047_T3_PCT = [
    ("Control Controlled", 77, 185, 41.6),
    ("Control Uncontrolled", 108, 185, 58.4),
    ("FEV1/FVC Normal", 92, 185, 49.7),
    ("FEV1/FVC Obstructive", 78, 185, 42.1),
    ("FEV1/FVC Obstructive+mild restrictive", 15, 185, 8.1),
    ("FEV1 Normal", 92, 185, 49.7),
    ("FEV1 Mild", 77, 185, 41.6),
    ("FEV1 Moderate", 16, 185, 8.6),
    ("Long-term treatment No", 123, 185, 66.5),
    ("Long-term treatment YES", 62, 185, 33.5),
    ("Change work No", 153, 185, 82.7),
    ("Change work Yes", 32, 185, 17.3),
    ("Other allergy No", 92, 185, 49.7),
    ("Other allergy Allergic rhinitis", 93, 185, 50.3),
]

PMC8761047_T4_CONT = [
    ("A-T4-R2", "Age (years)", 36.17, 9.22, 36.92, 9.57, 36.43, 9.35, 1.071, 0.285),
    ("A-T4-R3", "Duration of work (years)", 8.03, 2.96, 7.76, 2.38, 7.79, 3.86, 1.718, 0.091),
]

PMC8761047_T4_CHI2 = [
    ("A-T4-R4:R5", "Occupation (Manual/Observer)", 427, 77, 261, 15, 16.60, "<0.001"),
    ("A-T4-R6:R7", "History of atopy (Neg/Pos)", 427, 77, 215, 61, 5.71, "0.017"),
    ("A-T4-R8:R9", "Smoking (Non-smoker/Smoker)", 374, 130, 219, 57, 2.58, "0.108"),
    ("A-T4-R10:R11", "PPE (No/Yes)", 468, 36, 251, 25, 0.90, "0.34"),
]

PMC8761047_T5_REG = [
    ("A-T5-R3", "Positive history of atopy", 0.467, 0.194, 5.814, 0.016, 1.596, 1.091, 2.33),
    ("A-T5-R4", "Manually working", 1.121, 0.294, 14.512, 0.000, 3.067, 1.723, 5.46),
    ("A-T5-R5", "Female gender", 0.434, 0.175, 5.662, 0.047, 1.397, 1.092, 1.96),
]

PMC8761047_T6_QOL = [
    ("A-T6-R3:R4", "Symptoms", 5.94, 0.51, 4.52, 0.84, 25.47, 0.000),
    ("A-T6-R6:R7", "Activity limitations", 6.07, 0.60, 4.53, 0.86, 26.33, 0.000),
    ("A-T6-R9:R10", "Emotional function", 5.60, 0.94, 5.56, 0.96, 0.53, 0.59),
    ("A-T6-R12:R13", "Exposure to environmental stimuli", 5.93, 0.66, 5.78, 0.49, 3.44, 0.001),
    ("A-T6-R15:R16", "Total", 5.89, 0.46, 5.10, 0.49, 21.60, 0.000),
]

# Exact XML diff between PMC8761047.1.xml (87,865 B) and PMC8761047.2.xml (87,832 B)
V1_V2_DIFF = [
    ("PMC8761047", "journal-meta/journal-id[@journal-id-type='pmc-domain-id']", "3814", "365", "metadata_only", "PMC domain ID migration"),
    ("PMC8761047", "journal-meta/journal-id[@journal-id-type='pmc-domain']", "phenaturepg", "springeropen", "metadata_only", "PMC domain migration"),
    ("PMC8761047", "journal-meta/custom-meta[pmc-collection-title]/meta-value", "Springer Nature - PMC COVID-19 Collection", "Springer", "metadata_only", "Collection reassignment"),
    ("PMC8761047", "article-meta/article-id[@pub-id-type='pmcid-ver']", "PMC8761047.1", "PMC8761047.2", "metadata_only", "Version identifier increment"),
    ("PMC8761047", "article-meta/article-id[@pub-id-type='pmcaiid']", "8761047", "9076718", "metadata_only", "Internal PMC archive ID"),
    ("PMC8761047", "article-meta/article-version[@article-version-type='pmc-version']", "1", "2", "metadata_only", "Version number increment"),
    ("PMC8761047", "article-meta/issue-id[@pub-id-type='pmc-issue-id']", "398574", "407145", "metadata_only", "Internal PMC issue ID"),
    ("PMC8761047", "article-meta/pub-history/event[@event-type='pmc-last-change']/date", "2026-05-29 16:25:18.023", "2026-07-07 02:25:18.573", "metadata_only", "PMC re-deposit timestamp"),
    ("PMC8761047", "abstract + body + all 6 tables + references", "identical (sha256 v1 xml=35267ce64eff)", "identical (sha256 v2 xml=af669a823129)", "unchanged", "Zero scientific/text/table edits; Table 5 R5 persisted identically"),
]

# Notices and PubMed-linked citing records (2026-12-28)
NOTICES_AND_CITATIONS = [
    ("target_summary", "PMC3919950", "24520258", "PMC3919950", "10.3892/etm.2014.1469", "2014", "Exp Ther Med", "Efficacy analysis of three-year subcutaneous SQ-standardized specific immunotherapy in house dust mite-allergic children with asthma", "200", "200", "200 (citers HTTP 429)", "0", "0", "false", "PM=13; CR=22; OA=27", "no", "Zero retractions/errata/EOCs in PubMed, CrossRef, or OpenAlex"),
    ("target_summary", "PMC8761047", "35034305", "PMC8761047", "10.1007/s11356-022-18558-8", "2022", "Environ Sci Pollut Res Int", "Prevalence and predictors of occupational asthma among workers in detergent and cleaning products industry and its impact on quality of life in El Asher Men Ramadan, Egypt", "200", "200", "200 (citers HTTP 429)", "0", "0", "false", "PM=2; CR=11; OA=16", "no", "Zero retractions/errata/EOCs; v2 is metadata-only migration"),
    ("citer_pubmed", "PMC3919950", "42493475", "PMC13544763", "", "2026", "Chin Med J (Engl)", "Recent advances in allergen immunotherapy", "200", "", "", "s3_200", "", "", "ref R138", "partial_n45", "Table row lists Hui et al[138]/2014/China as SCIT+ICS 45, ICS+placebo 45; no t/P quoted"),
    ("citer_pubmed", "PMC3919950", "41784325", "PMC12964469", "", "2026", "Ann Med", "Efficacy and safety of allergen-specific immunotherapy for allergic asthma: a meta-analysis", "200", "", "", "s3_200", "", "", "ref CIT0038", "included_rct_range", "Included in 29 RCTs [10-38] (per-study table in supplement/figure not in XML); no flagged t/P in XML"),
    ("citer_pubmed", "PMC3919950", "38260178", "PMC10801290", "", "2023", "Front Allergy", "Allergen immunotherapy in China", "200", "", "", "s3_200", "", "", "ref B62", "design_claim_only", "Describes study as placebo-controlled, 90 children, improved symptoms/PEF; no flagged t/P quoted"),
    ("citer_pubmed", "PMC3919950", "37397157", "PMC10310999", "", "2023", "Front Pediatr", "Efficacy and safety of subcutaneous immunotherapy in asthmatic children allergic to house dust mite", "200", "", "", "s3_200", "", "", "ref B23", "included_range", "Included inside studies range (7, 8, 14-16, 21-53); no flagged t/P in XML"),
    ("citer_pubmed", "PMC3919950", "34239066", "", "", "2022", "Pediatr Res", "Epigenetic regulation of pediatric and neonatal immune responses", "200", "", "", "no_pmcid", "", "", "abstract_only", "unchecked_fulltext", "No PMCID for PMC OA S3 XML; PubMed metadata/abstract only"),
    ("citer_pubmed", "PMC3919950", "34070764", "PMC8229888", "", "2021", "Biomolecules", "Effect of You-Gui-Wan on House Dust Mite-Induced Mouse Allergic Asthma", "200", "", "", "s3_200", "", "", "ref B7", "no", "Background citation [7,8] for HDM immunotherapy; no study statistics quoted"),
    ("citer_pubmed", "PMC3919950", "33280709", "PMC7924476", "", "2020", "J Allergy Clin Immunol", "2020 Focused Updates to the Asthma Management Guidelines (NAEPP)", "200", "", "", "s3_200", "", "", "ref R203", "guideline_range", "Cited in range 199-203 for Recommendation 17 evidence summary; no flagged t/P in XML"),
    ("citer_pubmed", "PMC3919950", "32436290", "PMC7317851", "", "2020", "Pediatr Allergy Immunol", "EAACI Allergen Immunotherapy User's Guide", "200", "", "", "s3_200", "", "", "ref 374", "design_and_efficacy", "Cites Hui et al. 374 for steroid-sparing effect and groups it under DBPCRTs for symptom scores; contradicts Discussion open/retrospective wording"),
    ("citer_pubmed", "PMC3919950", "29569506", "PMC5994829", "", "2018", "Immunotherapy", "Impact of allergen immunotherapy in allergic asthma", "200", "", "", "s3_404", "", "", "pubmed_only", "unchecked_fulltext", "Absent from public PMC OA S3 (HTTP 404); not inferred as paywalled"),
    ("citer_pubmed", "PMC3919950", "29288175", "PMC5770836", "", "2017", "BMJ Open", "Applicability of evidence from previous systematic reviews on immunotherapy in childhood asthma", "200", "", "", "s3_200", "", "", "ref R36", "excluded_after_fulltext", "States full-text examination resulted in exclusion of refs 36 and 37"),
    ("citer_pubmed", "PMC3919950", "28603280", "PMC6207658", "", "2018", "Cell Mol Immunol", "Dust mite allergen-specific immunotherapy increases IL4 DNA methylation", "200", "", "", "s3_404", "", "", "pubmed_only", "unchecked_fulltext", "Absent from public PMC OA S3 (HTTP 404); not inferred as paywalled"),
    ("citer_pubmed", "PMC3919950", "27446332", "PMC4950231", "", "2016", "Exp Ther Med", "Anti-allergic effect of Artemisia extract in rats", "200", "", "", "s3_404", "", "", "pubmed_only", "unchecked_fulltext", "Absent from public PMC OA S3 (HTTP 404); not inferred as paywalled"),
    ("citer_pubmed", "PMC3919950", "24717453", "PMC5396242", "", "2014", "Hum Vaccin Immunother", "Immunotherapy in allergy and cellular tests: state of art", "200", "", "", "s3_404", "", "", "pubmed_only", "unchecked_fulltext", "Absent from public PMC OA S3 (HTTP 404); not inferred as paywalled"),
    ("citer_pubmed", "PMC8761047", "40771251", "PMC12325056", "", "2025", "Front Public Health", "The study for asthma in older adults: a combined analysis of occupational exposure and smoking", "200", "", "", "s3_200", "", "", "ref ref13", "no", "Background citation in range (12-14) on smoke-related airway vulnerability; no Table 5/3 stats quoted"),
    ("citer_pubmed", "PMC8761047", "37510462", "PMC10379107", "", "2023", "Healthcare (Basel)", "Occupational Asthma Prevalence among Migrant Workers Attending Shuaiba Industrial Medical Center", "200", "", "", "s3_200", "", "", "ref B24", "no", "Cited solely for spirometry protocol (3 curves +/-5%, 8-11 am); no Table 5/3 stats quoted"),
]


def build_table_checks():
    rows = []
    # 1. PMC3919950.1 all 28 t-test rows
    for cid, tbl, rw, col, lbl, m1, s1, m2, s2, t_rep, p_rep, rev_flag in PMC3919950_T_ROWS:
        t30, _, p30 = student_t(m1, s1, 30, m2, s2, 30)
        t45, _, p45 = student_t(m1, s1, 45, m2, s2, 45)
        p_t58 = t_p2(t_rep, 58)
        p_t88 = t_p2(t_rep, 88)
        p_t88_1 = 0.5 * p_t88
        df_imp_2 = implied_df(abs(t_rep), p_rep, False)
        df_imp_1 = implied_df(abs(t_rep), p_rep, True)
        p58_ok = abs(p_t58 - p_rep) <= 0.0006
        p88_ok = abs(p_t88 - p_rep) <= 0.0006
        t30_lo, t30_hi = rounding_t_range(m1, s1, 30, m2, s2, 30)
        t30_in = (t30_lo - 0.0005 <= t_rep <= t30_hi + 0.0005)
        if rev_flag:
            status = "confirmed_t_p_impossible"
        elif cid == "H-T1-R12":
            status = "duplicate_t_p_and_unit_conflict"
        elif cid == "H-T1-R10":
            status = "table1_vs_table2_conflict"
        elif cid == "H-T5-C2":
            status = "baseline_mismatch_and_t_p_error"
        elif cid in ("H-T4-C5", "H-T5-C4", "H-T5-C5"):
            status = "t_vs_means_sd_mismatch"
        elif p58_ok and t30_in:
            status = "matches_df58_n30_per_group"
        elif p58_ok:
            status = "p_matches_df58_t_outside_box"
        else:
            status = "discrepancy"
        note = (
            f"df58_P={p_t58:.4f} ({'match' if p58_ok else 'no'}); "
            f"df88_2s={p_t88:.4f} ({'match' if p88_ok else 'no'}), 1s={p_t88_1:.4f}; "
            f"stud30_t={t30:.3f} (P={p30:.4g}); stud45_t={t45:.3f} (P={p45:.4g}); "
            f"imp_df_2s={df_imp_2}, imp_df_1s={df_imp_1}"
        )
        rows.append([
            cid, "PMC3919950.1", tbl, f"{rw} {col}", lbl,
            f"{m1}+/-{s1} vs {m2}+/-{s2}", f"t={t_rep:.3f}, P={p_rep:.3f}",
            f"t45={t45:.3f} (P={p45:.4g}); t30={t30:.3f} (P={p30:.4g})",
            status, "yes" if rev_flag or cid in ("H-T1-R10", "H-T1-R12", "H-T5-C2", "H-T4-C5", "H-T5-C4", "H-T5-C5") else "df58_vs_n45",
            note,
        ])

    # 2. PMC3919950.1 binary/Z/prose/design/unit checks
    z_gender = (24 / 45 - 22 / 45) / math.sqrt((46 / 90) * (44 / 90) * (2 / 45))
    z_disc = (13 / 45 - 9 / 45) / math.sqrt((22 / 90) * (68 / 90) * (2 / 45))
    rows.extend([
        ["H-T1-R4", "PMC3919950.1", "Table I", "R3:R4 C2:C5", "Gender (M/F: 24/21 vs 22/23)",
         "24/45 vs 22/45", "Z=-1.026, P=0.305", f"Z_prop={z_gender:.3f} (P={norm_p2(z_gender):.4f}); Fisher P={fisher_exact_2sided(24,21,22,23):.4f}",
         "z_mismatch", "yes", f"norm_p2(-1.026)={norm_p2(-1.026):.4f} matches 0.305, but Z does not match 24/45 vs 22/45"],
        ["H-DISC", "PMC3919950.1", "Results (Dose of ICS)", "text", "ICS discontinuation (13/45 vs 9/45)",
         "28.9% vs 20.0%", "Z=-2.327, P=0.020", f"Z_prop={z_disc:.3f} (P={norm_p2(z_disc):.4f}); Fisher P={fisher_exact_2sided(13,32,9,36):.4f}",
         "z_mismatch", "yes", f"norm_p2(-2.327)={norm_p2(-2.327):.4f} matches 0.020, but 13/45 vs 9/45 gives P={norm_p2(z_disc):.4f} (NS)"],
        ["H-AE", "PMC3919950.1", "Results/Discussion", "text", "Adverse reaction rate",
         "203/1735 injections", "11.7%", f"{203/1735*100:.3f}%",
         "consistent", "no", "Exact arithmetic match"],
        ["H-UNIT-PEF", "PMC3919950.1", "Table I vs Table IV", "T1 R12 vs T4 caption", "PEF unit conflict",
         "63.3+/-5.4 vs 62.3+/-5.1", "T1='%', T4='l/min'", "same numeric values",
         "unit_conflict", "yes", "Table IV labels identical baseline values (l/min) instead of (%)"],
        ["H-PROSE-IGE", "PMC3919950.1", "Results (IgE) vs Table V vs Abstract", "text vs T5 C4", "Year 2 IgE significance contradiction",
         "Y2: 80.4+/-14.2 vs 90.3+/-25.6", "Results: P=0.897 (Y1), P=0.665 (Y2); T5: P=0.073 (Y1), P=0.024 (Y2)",
         f"Ctrl BL vs Y1 P={student_t(92.6,24.5,45,92.1,18.8,45)[2]:.3f}; Ctrl BL vs Y2 P={student_t(92.6,24.5,45,90.3,25.6,45)[2]:.3f}",
         "prose_table_conflict", "yes", "Abstract claims Y2+Y3 reduced vs control; Results prose says Y1/Y2 NS with P values resembling within-control tests"],
        ["H-PROSE-PEF", "PMC3919950.1", "Discussion vs Table IV", "text", "Direction reversal for PEF in Discussion",
         "T4 Y3: 91.3 vs 81.6", "Discussion: 'PEF values and serum IgE levels were lower in the treatment group'",
         "T4 higher in treatment (+9.7)",
         "prose_direction_reversal", "yes", "Abstract and Table IV show higher PEF in treatment group"],
        ["H-DESIGN", "PMC3919950.1", "Methods vs Abstract vs Discussion", "text", "Contradictory study design labels",
         "N=90 (16 withdrawn: 9 trt, 7 ctrl)", "Methods: DBPCRT + control received vaccine; Abstract: ICS alone; Discussion: open/ITT and retrospective",
         "completers=36 vs 38 (df=72)",
         "design_contradiction", "yes", "Four mutually inconsistent design descriptions inside one paper; also exclusion (iii) contradicts inclusion (v) and '>800 g' drops micro"],
        ["H-T1-DUP", "PMC3919950.1", "Table I vs Table IV", "T1 R11/R12 vs T4 C2", "Duplicated and digit-swapped t/P",
         "T1 IgE & T1 PEF%", "T1 both t=0.074, P=0.941; T4 BL t=0.941, P=0.074",
         "T4 Y1 t=1.346 matches |T2 ICS Y1 t=-1.346|",
         "copied_or_swapped_stats", "yes", "Exact cross-row/cross-table statistic reuse"],
    ])

    # 3. PMC8761047.2 Table 1, 2, 3 percentage checks (summary rows + prose flips)
    t1_max = max(abs(100.0 * n / d - p) for _, n, d, p in PMC8761047_T1_PCT)
    t2_max = max(abs(100.0 * n / d - p) for _, n, d, p in PMC8761047_T2_PCT)
    t3_max = max(abs(100.0 * n / d - p) for _, n, d, p in PMC8761047_T3_PCT)
    rows.extend([
        ["A-T1-PCT", "PMC8761047.2", "Table 1", "13 rows", "Sociodemographic percentages (N=780)",
         "13 counts / 780", "printed %", f"max |diff|={t1_max:.3f} pp", "consistent", "no", "All 13 rows match N=780 within rounding (truncation on 1.923%->1.9%, 23.333%->23.3%)"],
        ["A-T2-PCT", "PMC8761047.2", "Table 2", "4 rows", "OA prevalence percentages (N=780)",
         "276=185+91; 504 free", "35.4, 23.7, 11.7, 64.6", f"max |diff|={t2_max:.3f} pp", "consistent", "no", "Exact sum 185+91+504=780"],
        ["A-T3-PCT", "PMC8761047.2", "Table 3", "14 rows", "Clinical characteristic percentages (N=185)",
         "14 counts / 185", "printed %", f"max |diff|={t3_max:.3f} pp", "consistent", "no", "All 14 rows match N=185 within 0.062 pp (42.162%->42.1%, 8.649%->8.6%)"],
        ["A-T3-PROSE", "PMC8761047.2", "Results vs Table 3", "text vs R10:R13", "Long-term treatment and work-change % inverted",
         "Yes: 62/185=33.5%, 32/185=17.3%; No: 123=66.5%, 153=82.7%",
         "Results: '66.5% were on long-term treatment, and 82.7% changed work'",
         "33.5% and 17.3% are actual 'Yes' shares",
         "prose_table_inversion", "yes", "Results prose reports the 'No' percentages as 'Yes' for both variables"],
        ["A-DISC-PCT", "PMC8761047.2", "Discussion vs Table 1", "text", "PPE and smoking % misstated",
         "PPE: 61/780=7.8%; Smoking: 187/780=24.0%",
         "Discussion: 'only 7%' PPE, 'only 20%' smokers",
         "diff -0.8 pp (PPE), -4.0 pp (smoking)",
         "prose_table_mismatch", "minor", "Imprecise/incorrect percentages repeated in Discussion"],
    ])

    # 4. Fig. 1 sex vs OA check
    a, b, c, d = 78, 108, 198, 396
    chi2_f = 780 * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))
    or_f = (a * d) / (b * c)
    se_f = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    rows.append([
        "A-FIG1", "PMC8761047.2", "Fig. 1 / Results", "text + note", "Gender vs OA (F=186, M=594)",
        "F: 47+31=78 (41.9%); M: 138+60=198 (33.3%)", "X2=4.58, P=0.032",
        f"X2={chi2_f:.4f}, P={chi2_1_p(chi2_f):.4f}; univar OR={or_f:.3f} ({math.exp(math.log(or_f)-Z95*se_f):.3f}-{math.exp(math.log(or_f)+Z95*se_f):.3f})",
        "consistent", "no", "Reproduces X2=4.58, P=0.032 and Table 2 totals (47+138=185, 31+60=91)"
    ])

    # 5. Table 4 continuous + pooled check + chi2
    for cid, lbl, m0, s0, m1, s1, mt1, st1, t_rep, p_rep in PMC8761047_T4_CONT:
        n0, n1 = 504, 276
        mp = (n0 * m0 + n1 * m1) / (n0 + n1)
        ss_tot = (n0 - 1) * s0 * s0 + (n1 - 1) * s1 * s1 + n0 * (m0 - mp) ** 2 + n1 * (m1 - mp) ** 2
        sp_tot = math.sqrt(ss_tot / (n0 + n1 - 1))
        ts, _, ps = student_t(m1, s1, n1, m0, s0, n0)
        tw, dfw, pw = welch_t(m1, s1, n1, m0, s0, n0)
        is_ok = abs(mp - mt1) < 0.01 and abs(sp_tot - st1) < 0.01 and abs(abs(ts) - abs(t_rep)) < 0.01
        rows.append([
            cid, "PMC8761047.2", "Table 4 vs Table 1", cid.split("-")[-1], lbl,
            f"non-OA {m0}+/-{s0} (504) vs OA {m1}+/-{s1} (276)", f"t={t_rep:.3f}, P={p_rep:.3f}; T1={mt1}+/-{st1}",
            f"pooled={mp:.3f}+/-{sp_tot:.3f}; stud t={ts:.3f} (P={ps:.4f}); welch t={tw:.3f} (P={pw:.4f})",
            "consistent" if is_ok else "pooled_and_t_mismatch",
            "no" if is_ok else "yes",
            f"T1 total SS={(n0+n1-1)*st1*st1:.1f} vs T4 pooled SS={ss_tot:.1f}",
        ])

    for cid, lbl, x0, y0, x1, y1, chi_r, p_r in PMC8761047_T4_CHI2:
        n_tot = x0 + y0 + x1 + y1
        chi2 = n_tot * (x0 * y1 - y0 * x1) ** 2 / ((x0 + y0) * (x1 + y1) * (x0 + x1) * (y0 + y1))
        p_val = chi2_1_p(chi2)
        rows.append([
            cid, "PMC8761047.2", "Table 4", cid.split("-")[-1], lbl,
            f"{x0}/{y0} vs {x1}/{y1}", f"X2={chi_r:.2f}, P={p_r}",
            f"X2={chi2:.4f}, P={p_val:.4g}",
            "consistent", "no", "Row totals match Table 1 (note Occupation and Atopy share 427/77 in non-OA legitimately)",
        ])

    # 6. Table 5 logistic regression
    for cid, lbl, b_val, se_val, w_rep, p_rep, or_rep, ll_rep, ul_rep in PMC8761047_T5_REG:
        exp_b = math.exp(b_val)
        w_calc = (b_val / se_val) ** 2
        p_calc = chi2_1_p(w_calc)
        ll_calc = math.exp(b_val - Z95 * se_val)
        ul_calc = math.exp(b_val + Z95 * se_val)
        ok = (
            abs(exp_b - or_rep) <= 0.002
            and abs(w_calc - w_rep) <= 0.03
            and abs(ll_calc - ll_rep) <= 0.002
            and abs(ul_calc - ul_rep) <= 0.01
        )
        rows.append([
            cid, "PMC8761047.2", "Table 5", cid.split("-")[-1], lbl,
            f"B={b_val:.3f}, SE={se_val:.3f}",
            f"W={w_rep:.3f}, P={p_rep:.3f}, OR={or_rep:.3f} ({ll_rep:.3f}-{ul_rep:.2f})",
            f"exp(B)={exp_b:.3f}, W={w_calc:.3f} (P={p_calc:.4f}), CI=({ll_calc:.3f}-{ul_calc:.3f})",
            "consistent" if ok else "confirmed_multivariate_mismatch",
            "no" if ok else "yes",
            "All columns internally consistent (SPSS Wald)" if ok else "Conflicts across B, SE, Wald, P, OR, and 95% CI; persisted unchanged in v2 XML and Abstract",
        ])

    # 7. Table 6 QoL
    for cid, lbl, m0, s0, m1, s1, t_rep, p_rep in PMC8761047_T6_QOL:
        ts, _, ps = student_t(m0, s0, 504, m1, s1, 276)
        tw, dfw, pw = welch_t(m0, s0, 504, m1, s1, 276)
        rows.append([
            cid, "PMC8761047.2", "Table 6", cid.split("-")[-1], lbl,
            f"non-OA {m0:.2f}+/-{s0:.2f} (504) vs OA {m1:.2f}+/-{s1:.2f} (276)",
            f"t={t_rep:.2f}, P={p_rep:.3f}",
            f"stud t={ts:.2f} (P={ps:.3g}); welch t={tw:.2f} (df={dfw:.1f}, P={pw:.3g})",
            "consistent_with_welch_pattern", "no",
            "Matches Welch unequal-variance t more closely than Student t for Symptoms, Activity, and Total (small rounding gap); conclusions unchanged",
        ])
    return rows


def build_alternative_explanations():
    rows = []
    # PMC3919950.1 aggregate hypothesis checks
    p58_cnt = sum(1 for r in PMC3919950_T_ROWS if abs(t_p2(r[9], 58) - r[10]) <= 0.0006)
    p72_cnt = sum(1 for r in PMC3919950_T_ROWS if abs(t_p2(r[9], 72) - r[10]) <= 0.0006)
    p88_cnt = sum(1 for r in PMC3919950_T_ROWS if abs(t_p2(r[9], 88) - r[10]) <= 0.0006)
    t2_imp_n = ", ".join(
        f"{30.0 * (r[9] / student_t(r[5], r[6], 30, r[7], r[8], 30)[0]) ** 2:.2f}"
        for r in PMC3919950_T_ROWS
        if r[1] == "Table II"
    )
    rows.append([
        "ALT-H01", "PMC3919950.1", "Tables I-V (28 t-rows)", "Sample size n=30/group (df=58) vs completers 36/38 (df=72) vs stated 45/45 (df=88)",
        f"df58={p58_cnt}/28 exact P matches; df72={p72_cnt}/28; df88={p88_cnt}/28",
        "All 12/12 rows in Tables I-II and 2/2 BL rows in Table III match df=58 to +/-0.0005; all 4/4 Table II t-values match n=30/30 means/SDs",
        "supported_for_T1_T2_only",
        f"Table II implied n/group = {t2_imp_n}; does not resolve 10 post-BL impossible t/P rows",
    ])
    for cid, tbl, rw, col, lbl, m1, s1, m2, s2, t_rep, p_rep, rev_flag in PMC3919950_T_ROWS:
        if not rev_flag:
            continue
        p_z2 = norm_p2(t_rep)
        p_z1 = 0.5 * p_z2
        t_se, _, p_se = se_treated_t(m1, s1, m2, s2, 88)
        t_w45, df_w45, p_w45 = welch_t(m1, s1, 45, m2, s2, 45)
        t30, _, p30 = student_t(m1, s1, 30, m2, s2, 30)
        t36, _, p36 = student_t(m1, s1, 36, m2, s2, 38)
        t45, _, p45 = student_t(m1, s1, 45, m2, s2, 45)
        lo45, hi45 = rounding_t_range(m1, s1, 45, m2, s2, 45)
        lo30, hi30 = rounding_t_range(m1, s1, 30, m2, s2, 30)
        imp1 = implied_df(abs(t_rep), p_rep, True)
        f_ratio = (s1 / s2) ** 2
        rows.append([
            f"ALT-{cid}", "PMC3919950.1", f"{tbl} {rw} {col} ({lbl})",
            "SD vs SE, Student vs Welch, paired df (29/44), 1-sided vs 2-sided, rounding box, unequal n",
            f"z2s={p_z2:.4f}, z1s={p_z1:.4f}, imp_df1s={imp1}; ifSE t={t_se:.3f} (P={p_se:.3f}); W45 t={t_w45:.3f} (df={df_w45:.1f}, P={p_w45:.3g})",
            f"n30 P={p30:.4g} tbox[{lo30:.2f},{hi30:.2f}]; n36/38 P={p36:.4g}; n45 P={p45:.4g} tbox[{lo45:.2f},{hi45:.2f}]; F_var={f_ratio:.2f}",
            "impossible_any_df" if imp1 == "impossible" else "implausible_df_13.7_1sided",
            f"Printed P={p_rep:.3f} < z 1-sided limit {p_z1:.4f}" if imp1 == "impossible" else f"Only 1-sided df={imp1} matches, incompatible with n=30/30, 36/38, or 45/45",
        ])

    # PMC3919950.1 Y2 IgE sensitivity to n=30 vs 36/38 vs 45
    _, _, p_ige2_30 = student_t(80.4, 14.2, 30, 90.3, 25.6, 30)
    _, _, p_ige2_36 = student_t(80.4, 14.2, 36, 90.3, 25.6, 38)
    _, _, p_ige2_45 = student_t(80.4, 14.2, 45, 90.3, 25.6, 45)
    rows.append([
        "ALT-H-IGE-Y2", "PMC3919950.1", "Table V C4 (IgE Year 2)", "Sensitivity of significance to sample size",
        f"n30/30 P={p_ige2_30:.4f}; n36/38 P={p_ige2_36:.4f}; n45/45 P={p_ige2_45:.4f}",
        f"Printed t=2.582, P=0.024 (t@df58={t_p2(2.582,58):.4f}, t@df88={t_p2(2.582,88):.4f})",
        "borderline_sample_size_sensitive",
        "Crosses P=0.05 threshold under n=30/30 (NS), matching Results prose claim that Y2 was NS",
    ])

    # PMC8761047.2 Table 5 Female gender decompositions
    b_f, se_f, w_f, p_f, or_f, ll_f, ul_f = 0.434, 0.175, 5.662, 0.047, 1.397, 1.092, 1.96
    b_from_or = math.log(or_f)
    se_from_ci = math.log(ul_f / ll_f) / (2.0 * Z95)
    a_f, bb_f, cc_f, dd_f = 78, 108, 198, 396
    or_u = (a_f * dd_f) / (bb_f * cc_f)
    se_u = math.sqrt(1 / a_f + 1 / bb_f + 1 / cc_f + 1 / dd_f)
    b_u = math.log(or_u)
    w_u = (b_u / se_u) ** 2
    rows.extend([
        ["ALT-A-T5-B", "PMC8761047.2", "Table 5 R5 (Female gender)", "Use printed B=0.434, SE=0.175",
         f"exp(B)={math.exp(b_f):.3f}, CI=({math.exp(b_f-Z95*se_f):.3f}-{math.exp(b_f+Z95*se_f):.3f})",
         f"Wald={(b_f/se_f)**2:.3f}, P={chi2_1_p((b_f/se_f)**2):.4f}",
         "significant_higher_OR",
         "LL=1.095 matches printed 1.092 closely; OR, UL, Wald, and P all differ"],
        ["ALT-A-T5-OR", "PMC8761047.2", "Table 5 R5 (Female gender)", "Use printed OR=1.397 (B=0.334), SE=0.175",
         f"CI=({math.exp(b_from_or-Z95*se_f):.3f}-{math.exp(b_from_or+Z95*se_f):.3f})",
         f"Wald={(b_from_or/se_f)**2:.3f}, P={chi2_1_p((b_from_or/se_f)**2):.4f}",
         "non_significant_crosses_1",
         "UL=1.969 matches printed 1.96 closely, but CI crosses 1.0 (P=0.0561 > 0.05)"],
        ["ALT-A-T5-CI", "PMC8761047.2", "Table 5 R5 (Female gender)", "Use printed CI=(1.092-1.96) directly",
         f"geom_mean={math.sqrt(ll_f*ul_f):.3f}, SE_ci={se_from_ci:.4f}",
         f"Wald_ci={(math.log(math.sqrt(ll_f*ul_f))/se_from_ci)**2:.3f}, P={chi2_1_p((math.log(math.sqrt(ll_f*ul_f))/se_from_ci)**2):.4f}",
         "inconsistent_with_B_SE_OR_W",
         "Printed CI implies OR=1.463 and SE=0.149, neither matching printed OR=1.397 or SE=0.175"],
        ["ALT-A-T5-W", "PMC8761047.2", "Table 5 R5 (Female gender)", "Check printed Wald=5.662 and P=0.047",
         f"P(W=5.662)={chi2_1_p(w_f):.4f}; sqrt(W)*SE={math.sqrt(w_f)*se_f:.4f}",
         f"B needed for P=0.047 at SE=0.175 is {1.9863*se_f:.3f} (OR={math.exp(1.9863*se_f):.3f})",
         "internal_wald_p_conflict",
         "Wald=5.662 implies P=0.0173, not 0.047; no single rounding perturbation reconciles all columns"],
        ["ALT-A-T5-UNI", "PMC8761047.2", "Fig. 1 vs Table 5 R5", "Univariate Female gender from Fig. 1 counts",
         f"B={b_u:.3f}, SE={se_u:.3f}, OR={or_u:.3f} ({math.exp(b_u-Z95*se_u):.3f}-{math.exp(b_u+Z95*se_u):.3f})",
         f"Wald={w_u:.3f}, P={chi2_1_p(w_u):.4f}",
         "context_only_univariate",
         "Supports female risk direction unadjusted (P=0.033), but does not explain multivariate row mismatch"],
        ["ALT-A-T4-DUR", "PMC8761047.2", "Table 4 R3 vs Table 1 (Duration of work)", "Pooled mean/SD and total SS check (504+276=780)",
         "T4 pooled=7.934+/-2.770 (SS=5977.8); T1=7.79+/-3.86 (SS=11606.8)",
         f"stud t={student_t(7.76,2.38,276,8.03,2.96,504)[0]:.3f} (P={student_t(7.76,2.38,276,8.03,2.96,504)[2]:.4f}); welch t={welch_t(7.76,2.38,276,8.03,2.96,504)[0]:.3f}",
         "not_reconciled_by_rounding",
         "T1 total SS is 1.94x T4 pooled SS; printed t=1.718 (P=0.091) also does not match either Student or Welch t"],
        ["ALT-A-T6-WELCH", "PMC8761047.2", "Table 6 (QoL)", "Student vs Welch unequal-variance t-test",
         "Symptoms: stud=29.35, welch=25.62, rep=25.47; Activity: stud=29.26, welch=26.43, rep=26.33",
         "Total: stud=22.41, welch=22.00, rep=21.60; Emotional: welch=0.56, rep=0.53",
         "likely_welch_spss_output",
         "Pattern matches SPSS Levene-switched unequal-variance t-tests; primary QoL conclusion unaffected"],
    ])
    return rows


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Generate scit-rct-review audit CSVs.")
    parser.add_argument("--out", default=".", help="Output directory for generated CSV files.")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)

    tc_rows = build_table_checks()
    ae_rows = build_alternative_explanations()

    write_csv(
        os.path.join(args.out, "table_checks.csv"),
        ["check_id", "source_id", "table_or_section", "locator", "variable", "printed_summary", "reported_stat", "recomputed_stat", "status", "affects_reported_value", "notes"],
        tc_rows,
    )
    write_csv(
        os.path.join(args.out, "alternative_explanations.csv"),
        ["alt_id", "source_id", "target", "hypothesis", "primary_calc", "comparison_calc", "assessment", "explanation"],
        ae_rows,
    )
    write_csv(
        os.path.join(args.out, "v1_v2_diff.csv"),
        ["pmcid", "xml_path", "v1_value", "v2_value", "diff_class", "note"],
        V1_V2_DIFF,
    )
    write_csv(
        os.path.join(args.out, "notices_and_citations.csv"),
        ["row_type", "target_pmcid", "pmid", "pmcid", "doi", "year", "journal", "title", "pubmed_http", "crossref_http", "openalex_http", "fulltext_status", "notices_count", "is_retracted", "ref_or_counts", "repeats_flagged_claim", "notes"],
        NOTICES_AND_CITATIONS,
    )
    print(
        f"Wrote table_checks.csv ({len(tc_rows)} rows), "
        f"alternative_explanations.csv ({len(ae_rows)} rows), "
        f"v1_v2_diff.csv ({len(V1_V2_DIFF)} rows), "
        f"notices_and_citations.csv ({len(NOTICES_AND_CITATIONS)} rows)"
    )


if __name__ == "__main__":
    main()
