#!/usr/bin/env python3
"""Reproducible verification script for batch14000 follow-up checks.

Covers four open-access articles flagged in ../../supplements/batch14000/:
  - PMC7783204 (PMID:34754459, DOI:10.35371/aoem.2020.32.e38)
  - PMC7492512 (PMID:32935489, DOI:10.4168/aair.2020.12.6.964)
  - PMC7423095 (PMID:32785232, DOI:10.1371/journal.pone.0237186)
  - PMC7840874 (PMID:33474861, DOI:10.4168/aair.2021.13.2.271)

All primary table values, supplementary workbook values (true 1-based Excel
coordinates matching static_cells.py), and public notice/citation snapshots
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
Z95 = 1.959963984540054


# ---------------------------------------------------------------------------
# Pure Python 3 stdlib statistical helpers
# ---------------------------------------------------------------------------

def z_p2(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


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


def chi2_pval(obs: list[list[int]]) -> tuple[float, float]:
    rs = [sum(r) for r in obs]
    cs = [sum(obs[i][j] for i in range(len(obs))) for j in range(len(obs[0]))]
    tot = sum(rs)
    stat = sum(
        (obs[i][j] - rs[i] * cs[j] / tot) ** 2 / (rs[i] * cs[j] / tot)
        for i in range(len(obs))
        for j in range(len(obs[0]))
    )
    df = (len(obs) - 1) * (len(obs[0]) - 1)
    return stat, gammaincc(df / 2.0, stat / 2.0)


def log_ci_stats(est: float, lo: float, hi: float) -> tuple[float, float, bool]:
    geom = math.sqrt(lo * hi)
    asym = abs(math.log((est * est) / (lo * hi)))
    ok = lo <= est <= hi and lo <= hi
    return geom, asym, ok


def se_scale(p_ref: float, se_ref: float, p_target: float) -> float:
    return se_ref * math.sqrt((p_target * (1.0 - p_target)) / (p_ref * (1.0 - p_ref)))


# ---------------------------------------------------------------------------
# Embedded source data (extracted from cached XML/XLS/XLSX on 2026-12-28)
# ---------------------------------------------------------------------------

META = {
    "PMC7783204": ("34754459", "10.35371/aoem.2020.32.e38"),
    "PMC7492512": ("32935489", "10.4168/aair.2020.12.6.964"),
    "PMC7423095": ("32785232", "10.1371/journal.pone.0237186"),
    "PMC7840874": ("33474861", "10.4168/aair.2021.13.2.271"),
}

# PMC7783204 s005.xls (464) R10-R15 + R19 AR visits/pop/printed_rate
PMC7783204_S005_AR = [
    (10, "Hoecheon 4-dong (0)", 884, 5395, 22.3),
    (11, "Hoecheon 4-dong (1)", 2726, 12241, 17.4),
    (12, "Byeollae-dong (0)", 8872, 50949, 20.0),
    (13, "Byeollae-dong (1)", 13911, 69507, 26.1),
    (14, "Myeongji-dong (0)", 8143, 31143, 34.6),
    (15, "Myeongji-dong (1)", 17221, 49748, 14.4),
    (19, "Jayang 1-dong (0)", 3445, 23911, 14.4),
]

# PMC7783204 RR/CI flags across s006 (465), s007 (466), s008 (467), and main Table 2
PMC7783204_RR_FLAGS = [
    ("aoem-32-e38-s006.xls", "R9C9", "Control Overall Asthma ED Pre-CHP", 1.239, 1.018, 1.307, "high_ci_asymmetry", "Log-CI center 1.153 vs est 1.239"),
    ("aoem-32-e38-s006.xls", "R9C18", "Control Overall AD ED Pre-CHP", 1.151, 0.872, 1.471, "moderate_ci_asymmetry", "Log-CI center 1.133 vs est 1.151"),
    ("aoem-32-e38-s007.xls", "R5C9", "Mok 5-dong AD Pre-CHP", 1.332, 0.561, 1.602, "copied_ci", "Exact CI copied from R5C11 (0.947, 0.561-1.602)"),
    ("aoem-32-e38-s007.xls", "R9C3", "Byeollae-dong Total Pre-CHP", 1.125, 1.165, 1.087, "inverted_ci_bounds", "Lower/upper bounds reversed; geometric center matches 1.125"),
    ("aoem-32-e38-s007.xls", "R16C3", "Sutaek 3-dong Total Pre-CHP", 1.068, 1.235, 0.924, "inverted_ci_bounds", "Lower/upper bounds reversed; geometric center matches 1.068"),
    ("aoem-32-e38-s007.xls", "R16C9", "Sutaek 3-dong AD Pre-CHP", 0.981, 0.473, 2.192, "swapped_point_estimate", "Geom center 1.018 matches R16C11 printed est 1.016"),
    ("aoem-32-e38-s007.xls", "R16C11", "Sutaek 3-dong AD Intercept", 1.016, 0.725, 1.328, "swapped_point_estimate", "Geom center 0.981 matches R16C9 printed est 0.981"),
    ("aoem-32-e38-s007.xls", "R17C3", "Sema-dong Total Pre-CHP", 1.010, 1.502, 1.056, "inverted_ci_and_swap", "Est 1.010 outside CI; geom center 1.259 matches R17C4 (1.258) and Table 2 Pre (1.258)"),
    ("aoem-32-e38-s007.xls", "R17C4", "Sema-dong Total Post-CHP", 1.258, 0.708, 1.440, "swapped_point_estimate", "Geom center 1.010 matches R17C3 (1.010) and Table 2 Post (1.010)"),
    ("aoem-32-e38-s007.xls", "R19C8", "Yangjeong 2-dong Asthma Intercept", 1.056, 0.639, 2.527, "high_ci_asymmetry", "Log-CI center 1.271 vs est 1.056 (Table 2 Poisson shows 1.056, 0.885-1.260)"),
    ("aoem-32-e38-s008.xls", "R12C6", "Byeollae-dong Age AR", 0.972, 0.972, 10.972, "stray_digit_in_upper_ci", "Stray leading 1 on upper CI bound (0.972 -> 10.972)"),
    ("PMC7783204.1.xml", "Table 2 (Sutaek 3-dong, AD Post-CHP)", "Control Sutaek 3-dong AD Post-CHP", 4.346, 0.863, 1.135, "est_outside_ci", "Geom center 0.990 matches s007 R16C10 (0.990)"),
    ("PMC7783204.1.xml", "Table 2 (Janggi-dong, Asthma Pre-CHP)", "Control Janggi-dong Asthma Pre-CHP", 1.550, 1.243, 1.259, "swapped_point_estimate", "Geom center 1.251 matches s007 R18C6 (1.251)"),
    ("PMC7783204.1.xml", "Table 2 (Janggi-dong, Asthma Post-CHP)", "Control Janggi-dong Asthma Post-CHP", 1.251, 1.482, 1.622, "swapped_point_estimate", "Geom center 1.550 matches s007 R18C7 (1.550)"),
    ("PMC7783204.1.xml", "Table 2 (Janggi-dong, AR Post-CHP)", "Control Janggi-dong AR Post-CHP", 1.442, 1.412, 1.437, "est_outside_ci", "Upper bound 1.437 vs 1.442^2/1.412=1.473 (digit transposition)"),
    ("PMC7783204.1.xml", "Table 2 (Control Overall, AD Intercept)", "Control Overall AD Intercept", 0.980, 0.857, 0.962, "est_outside_ci", "Geom center 0.908 matches s007 R20C11 (0.908; transposition 908->980)"),
]

# PMC7840874 s001.xls (476) asthma severity/control counts
PMC7840874_S001 = [
    ("R4C3", "Mild intermittent", "Suspected PID", 0, 16, 17, 0.0),
    ("R4C4", "Mild intermittent", "Confirmed PID", 2, 22, 30, 9.1),
    ("R4C5", "Mild intermittent", "All", 2, 38, 47, 5.2),
    ("R5C3", "Mild persistent", "Suspected PID", 2, 16, 17, 11.8),
    ("R5C4", "Mild persistent", "Confirmed PID", 6, 22, 30, 20.0),
    ("R5C5", "Mild persistent", "All", 8, 38, 47, 21.0),
    ("R6C3", "Moderate", "Suspected PID", 10, 16, 17, 58.8),
    ("R6C4", "Moderate", "Confirmed PID", 13, 22, 30, 59.1),
    ("R6C5", "Moderate", "All", 23, 38, 47, 60.5),
    ("R7C3", "Severe", "Suspected PID", 4, 16, 17, 23.5),
    ("R7C4", "Severe", "Confirmed PID", 1, 22, 30, 4.5),
    ("R7C5", "Severe", "All", 5, 38, 47, 13.2),
]

# PMC7423095 Table 5 Wald P checks
PMC7423095_T5 = [
    ("Number of drugs", 2.41, 1.46, 3.35, "<0.001"),
    ("ATC A group", 4.83, 2.02, 7.64, "0.001"),
    ("ATC M group", 4.81, 1.85, 7.77, "0.002"),
    ("ATC N group", 3.31, 0.87, 5.74, "0.008"),
    ("Diabetes", -6.29, -9.00, -3.58, "<0.001"),
    ("IHD", -6.92, -10.61, -3.23, "<0.001"),
    ("Asthma", -9.13, -12.59, -5.67, "<0.001"),
    ("Postgraduate Trainers", -5.52, -9.60, -1.44, "<0.001"),
]

# PMC7423095 s004.xlsx (381) R15 Anxiety/Depression across 4 models
PMC7423095_S004_R15 = [
    ("MAI", 1.31, 0.79, 2.17, "0.006"),
    ("STOPP 2014", 1.21, 1.00, 1.46, "0.056"),
    ("STOPP 2008", 1.18, 0.97, 1.43, "0.092"),
    ("Beers 2015", 1.51, 1.23, 1.85, "<0.001"),
]

CITING_PAPERS = [
    ('PMC7492512', '32935485', 'PMC7492517', '10.4168/aair.2020.12.6.906', '2020', 'Allergy Asthma Immunol Res', 'Understanding the Impact of Chronic Cough on the Quality of Life in the General Population.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '33145096', 'PMC7578448', '10.21037/jtd-2020-icc-004', '2020', 'J Thorac Dis', 'Perspectives on chronic cough in Korea.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '33212819', 'PMC7711582', '10.3390/pharmacy8040219', '2020', 'Pharmacy (Basel)', 'Potentially Inappropriate Medication Use in Older Hospitalized Patients with Type 2 Diabetes: A Cross-Sectional Study.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '33374629', 'PMC7822493', '10.3390/medicina57010004', '2020', 'Medicina (Kaunas)', 'Health-Related Quality of Life and Related Factors in Persons with Preserved Ratio Impaired Spirometry: Data from the...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '33982632', 'PMC8128212', '10.1080/13814788.2021.1917543', '2021', 'Eur J Gen Pract', 'Drug interactions detected by a computer-assisted prescription system in primary care patients in Spain: MULTIPAP study.', 'HTTP 200', 'CIT0010', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '34007832', 'PMC8103004', '10.5415/apallergy.2021.11.e22', '2021', 'Asia Pac Allergy', 'Impact and disease burden of chronic cough.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '34025449', 'PMC8138462', '10.3389/fphys.2021.654797', '2021', 'Front Physiol', 'Gender Difference in Chronic Cough: Are Women More Likely to Cough?', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '34132623', 'PMC8211130', '10.1080/13814788.2021.1933425', '2021', 'Eur J Gen Pract', 'Non-random relations in drug use expressed as patterns comprising prescription and over-the-counter drugs in multimor...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '34306966', 'PMC8294219', '10.1007/s40471-021-00274-5', '2021', 'Curr Epidemiol Rep', 'An Update on Medication Use in Older Adults: a Narrative Review.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '34786368', 'PMC8563099', '10.5415/apallergy.2021.11.e38', '2021', 'Asia Pac Allergy', 'Epidemiology of adult chronic cough: disease burden, regional issues, and recent findings.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '34794961', 'PMC8603289', '10.1136/fmch-2021-001325', '2021', 'Fam Med Community Health', 'Factors associated with potentially inappropriate prescriptions and barriers to medicines optimisation among older ad...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '34820337', 'PMC8606917', '10.1177/26335565211039780', '2021', 'J Multimorb Comorb', 'One year follow-up and exploratory analysis of a patient-centered interdisciplinary care intervention for multimorbid...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '34853095', 'PMC9488126', '10.1183/16000617.0127-2021', '2021', 'Eur Respir Rev', 'Chronic cough: new insights and future prospects.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '35151307', 'PMC8840780', '10.1186/s12890-022-01847-w', '2022', 'BMC Pulm Med', 'Prevalence of chronic cough in China: a systematic review and meta-analysis.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '35210761', 'PMC8859540', '10.2147/CIA.S318578', '2022', 'Clin Interv Aging', 'Inclusion of Potentially Inappropriate Medicines for the Older Adults in the Brazilian Consensus in Accordance with I...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '35212907', '', '10.1007/s11096-022-01380-0', '2022', 'Int J Clin Pharm', 'Comparison of the prevalence and nature of potentially inappropriate medication use in geriatric outpatients between ...', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7492512', '35402604', 'PMC8982749', '10.1183/23120541.00069-2022', '2022', 'ERJ Open Res', 'The interrelationship of chronic cough and depression: a prospective population-based study.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '35464156', 'PMC9020506', '10.2147/CIA.S358633', '2022', 'Clin Interv Aging', 'Medication Appropriateness, Polypharmacy, and Drug-Drug Interactions in Ambulatory Elderly Patients with Cardiovascul...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '35620851', 'PMC9150240', '10.1177/14799731221098722', '2022', 'Chron Respir Dis', 'Prevalence of chronic cough and patient characteristics in adults in Spain: A population-based cross-sectional survey.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '35629175', 'PMC9144280', '10.3390/jpm12050752', '2022', 'J Pers Med', 'How to Improve Healthcare for Patients with Multimorbidity and Polypharmacy in Primary Care: A Pragmatic Cluster-Rand...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '35662686', 'PMC9159915', '10.3389/fphar.2022.787113', '2022', 'Front Pharmacol', 'Tools for Identifying Potentially Inappropriate Prescriptions for Children and Their Applicability in Clinical Practi...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '35666453', '', '10.1007/s40520-022-02154-4', '2022', 'Aging Clin Exp Res', 'Chronic cough in adults: recommendations from an Italian intersociety consensus.', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7423095', '35681224', 'PMC9178530', '10.1186/s13063-022-06293-x', '2022', 'Trials', 'Effectiveness of the MULTIPAP Plus intervention in youngest-old patients with multimorbidity and polypharmacy aimed a...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '35780391', 'PMC9464694', '10.1002/pds.5506', '2022', 'Pharmacoepidemiol Drug Saf', 'Potentially inappropriate medication use by level of polypharmacy among US Veterans 49-64 and 65-70 years old.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '35807092', 'PMC9267842', '10.3390/jcm11133808', '2022', 'J Clin Med', 'Potentially Inappropriate Medication and Polypharmacy in Nursing Home Residents: A Cross-Sectional Study.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '35810219', '', '10.1007/s00408-022-00555-w', '2022', 'Lung', 'Cough Presentation and Cough-Related Healthcare Utilization in Tertiary Care: Analysis of Routinely Collected Academi...', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7423095', '35814333', 'PMC9260603', '10.1177/20420986221100117', '2022', 'Ther Adv Drug Saf', 'The patterns and implications of potentially suboptimal medicine regimens among older adults: a narrative review.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '35898809', 'PMC9309344', '10.1183/23120541.00075-2022', '2022', 'ERJ Open Res', 'Prevalence and burden of chronic cough in China: a national cross-sectional study.', 'HTTP 200', 'C29', 3, 'no_quotes_correct_prevalence', 'Quotes 3.48% chronic cough prevalence (row 1), not Stroke 3.48 +/- 1.78'),
    ('PMC7423095', '35964083', 'PMC9375189', '10.1186/s12911-022-01962-y', '2022', 'BMC Med Inform Decis Mak', 'Human-centered design of clinical decision support for management of hypertension with chronic kidney disease.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '36034817', 'PMC9402906', '10.3389/fphar.2022.804566', '2022', 'Front Pharmacol', 'A machine learning-based risk warning platform for potentially inappropriate prescriptions for elderly patients with ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '36119656', 'PMC9463600', '10.1016/j.waojou.2022.100681', '2022', 'World Allergy Organ J', 'The disease burden and quality of life of chronic cough patients in South Korea and Taiwan.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '36245630', 'PMC9562517', '10.21037/jtd-21-1737', '2022', 'J Thorac Dis', 'A multicenter survey on the current status of chronic cough and its impact on quality of life in Guangdong, China.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '36329168', 'PMC9675671', '10.1007/s00408-022-00586-3', '2022', 'Lung', 'Cough Characteristics and Healthcare Journeys of Chronic Cough Patients in Community-Based Populations in South Korea...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '36426392', 'PMC9709685', '10.4168/aair.2022.14.6.581', '2022', 'Allergy Asthma Immunol Res', 'Neuro-Immune Interactions and IFN-γ in Post-Infectious Cough.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7783204', '36544890', 'PMC9748140', '10.35371/aoem.2022.34.e38', '2022', 'Ann Occup Environ Med', 'Risk perceptions of a population living near a municipal waste incinerator and associated factors with the prevalence...', 'HTTP 200', 'B14', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '36589155', 'PMC9795405', '10.3389/fped.2022.1018924', '2022', 'Front Pediatr', 'Process of diagnosis and treatment of chronic cough in children at primary hospitals.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '36692678', 'PMC9925489', '10.1007/s40266-022-01001-5', '2023', 'Drugs Aging', 'Prevalence of Drug-Drug Interactions in Older Community-Dwelling Individuals: A Systematic Review and Meta-analysi\ufeffs.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '37075795', 'PMC10186125', '10.4168/aair.2023.15.3.348', '2023', 'Allergy Asthma Immunol Res', 'Health-Related Quality of Life and Its Determinants in Chronic Cough: The Korean Chronic Cough Registry Study.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '37197517', 'PMC10183537', '10.21037/jtd-22-1404', '2023', 'J Thorac Dis', 'Chest computed tomography scan utilization and diagnostic outcomes in chronic cough patients with normal chest X-rays...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '37197554', 'PMC10183506', '10.21037/jtd-22-1435', '2023', 'J Thorac Dis', 'Worldwide prevalence, risk factors and burden of chronic cough in the general population: a narrative review.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '37658853', '', '10.1007/s00408-023-00644-4', '2023', 'Lung', 'Baseline Cohort Profile of the Korean Chronic Cough Registry: A Multicenter, Prospective, Observational Study.', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7840874', '37744960', 'PMC10516308', '10.5415/apallergy.0000000000000114', '2023', 'Asia Pac Allergy', 'Evaluating immune responses to pneumococcal vaccines.', 'HTTP 200', 'R24', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '37753282', 'PMC10518856', '10.1183/23120541.00425-2023', '2023', 'ERJ Open Res', "Burden of refractory and unexplained chronic cough on patients' lives: a cohort study.", 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7840874', '37827977', 'PMC10570785', '10.4168/aair.2023.15.5.562', '2023', 'Allergy Asthma Immunol Res', 'Current Issues in the Management of IgG Subclass Deficiencies in Adults With Chronic Respiratory Diseases.', 'HTTP 200', 'B16', 2, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '37834931', 'PMC10573590', '10.3390/jcm12196286', '2023', 'J Clin Med', 'Patterns of Cough Medication Prescribing among Patients with Chronic Cough in Florida: 2012-2021.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '37917234', 'PMC10896788', '10.1007/s00415-023-12001-9', '2024', 'J Neurol', 'Clinical and functional characteristics, possible causes, and impact of chronic cough in patients with cerebellar ata...', 'HTTP 200', 'CR45', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '37920213', 'PMC10619915', '10.3389/fphar.2023.1230604', '2023', 'Front Pharmacol', 'Herbal medicine for the treatment of chronic cough: a systematic review and meta-analysis.', 'HTTP 200', 'B84', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '37976015', 'PMC10769941', '10.1007/s40266-023-01078-6', '2024', 'Drugs Aging', 'Potentially inappropriate prescribing in multimorbid and polymedicated older adults with AF: A Systematic Review and ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '38026998', 'PMC10664652', '10.3389/fphar.2023.1273655', '2023', 'Front Pharmacol', 'The impact of partnered pharmacist medication charting in the emergency department on the use of potentially inapprop...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '38153616', '', '10.1007/s11136-023-03556-1', '2024', 'Qual Life Res', 'Chronic cough: more than just a persistent cough: a systematic literature review to understand the impact of chronic ...', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7423095', '38169950', 'PMC10758959', '10.1016/j.rcsop.2023.100390', '2024', 'Explor Res Clin Soc Pharm', 'Primary care pharmacist-led medication review in older adult patients in coordination with general practitioners: an ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '38256457', 'PMC10816937', '10.3390/jcm13020323', '2024', 'J Clin Med', 'Potentially Inappropriate Prescribing and Potential Prescribing Omissions and Their Association with Adverse Drug Rea...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '38319887', 'PMC11216896', '10.1097/JNC.0000000000000452', '2024 Mar-Apr 01', 'J Assoc Nurses AIDS Care', 'Symptomatology and Quality of Life of Older People With HIV and Comorbid Chronic Obstructive Pulmonary Diseases From ...', 'HTTP 404', '', 0, 'not_checked_s3_404', 'PubMed abstract checked (no flagged numbers); PMC S3 returned HTTP 404'),
    ('PMC7423095', '38528817', 'PMC11050754', '10.4103/ijmr.ijmr_2309_22', '2024', 'Indian J Med Res', 'Evaluation of prescriptions from tertiary care hospitals across India for deviations from treatment guidelines & thei...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7840874', '38713421', 'PMC11142944', '10.1007/s00408-024-00699-x', '2024', 'Lung', 'Airway and Systemic Immunoglobulin Profiling and Immune Response in Adult Asthma.', 'HTTP 200', 'CR12', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '38803265', 'PMC11129052', '10.1136/bmjopen-2023-081698', '2024', 'BMJ Open', 'Defining, identifying and addressing problematic polypharmacy within multimorbidity in primary care: a scoping review.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '38872125', 'PMC11170768', '10.1186/s12875-024-02334-3', '2024', 'BMC Prim Care', "Management of potentially inappropriate medication use among older adult's patients in primary care settings: descrip...", 'HTTP 200', 'CR38', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '38965528', 'PMC11225231', '10.1186/s12890-024-03017-6', '2024', 'BMC Pulm Med', 'Prevalence and disease burden of chronic cough in nine cities of China: an observational study.', 'HTTP 200', 'CR26', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '38978009', 'PMC11232270', '10.1186/s12877-024-05185-w', '2024', 'BMC Geriatr', 'Multidisciplinary medication review during older patient hospitalization according to STOPP/START criteria reduces po...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '39169279', 'PMC11337775', '10.1186/s12877-024-05296-4', '2024', 'BMC Geriatr', 'Polypharmacy and potentially inappropriate medications in older adults who use long-term care services: a cross-secti...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7423095', '39267960', 'PMC11390406', '10.3389/fmed.2024.1403546', '2024', 'Front Med (Lausanne)', 'Potentially inappropriate prescribing in elderly patients with epilepsy at two referral hospitals in Ethiopia.', 'HTTP 200', 'B36', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '39331645', 'PMC11432865', '10.1371/journal.pone.0309290', '2024', 'PLoS One', 'Development of explicit definitions of potentially inappropriate prescriptions for antidiabetic drugs in patients wit...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside sequential XML cap'),
    ('PMC7492512', '39444876', 'PMC11494547', '10.21037/jtd-23-1744', '2024', 'J Thorac Dis', 'Prescription patterns and symptom relief of antitussives and expectorants in patients with cough: a nationwide study ...', 'HTTP 200', 'r8', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '39534772', 'PMC11551855', '10.1183/23120541.00260-2024', '2024', 'ERJ Open Res', 'Could cough hypersensitivity symptom profile differentiate phenotypes of chronic cough?', 'HTTP 200', 'C35', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '39576445', '', '10.1007/s11655-024-3918-y', '2025', 'Chin J Integr Med', 'Efficacy and Safety of Zihua Wenfei Zhisou Granule in Treatment of Postinfectious Cough: A Multicenter, Randomized, D...', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7423095', '39622789', 'PMC11773097', '10.1111/bcp.16352', '2025', 'Br J Clin Pharmacol', 'Inter-rater agreement for detection of potentially inappropriate medication according to explicit and implicit STOPP ...', 'HTTP 200', 'bcp16352-bib-0018', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '39930889', 'PMC12122134', '10.1111/bcp.16372', '2025', 'Br J Clin Pharmacol', 'Evaluating the impact of general practice pharmacist-led person-centred medicines reviews on medicines appropriatenes...', 'HTTP 200', 'bcp16372-bib-0050', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '39931584', 'PMC11807913', '10.7759/cureus.77254', '2025', 'Cureus', 'Evaluating the Usefulness of Online Tools for Detecting Inappropriate Prescriptions in the Geriatric Population at a ...', 'HTTP 200', 'REF22', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '39941490', 'PMC11818911', '10.3390/jcm14030819', '2025', 'J Clin Med', 'Factors Associated with Potentially Inappropriate Prescribing in Patients with Prostate Cancer.', 'HTTP 200', 'B12-jcm-14-00819', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '40179219', 'PMC11970046', '10.1177/00368504251330037', '2025', 'Sci Prog', 'Retrospective evaluation of medication appropriateness in older adults with hepatic cirrhosis.', 'HTTP 200', 'bibr40-00368504251330037', 2, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '40213264', 'PMC11982520', '10.1002/hsr2.70600', '2025', 'Health Sci Rep', 'Polypharmacy and Potentially Inappropriate Medication in Iranian People With Metabolic Syndrome: Epidemiological Aspe...', 'HTTP 200', 'hsr270600-bib-0033', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '40414808', 'PMC12117485', '10.4168/aair.2025.17.3.304', '2025', 'Allergy Asthma Immunol Res', 'How Will a Treatable Traits Approach Reshape Clinical Practice in Chronic Cough?', 'HTTP 200', 'B10', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '40785370', 'PMC12460961', '10.1111/jgs.70002', '2025', 'J Am Geriatr Soc', 'A Prospective Study on Potentially Inappropriate Drug Use and All-Cause Mortality in Community-Dwelling Older Adults.', 'HTTP 200', 'jgs70002-bib-0036', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '40809204', 'PMC12340281', '10.21037/jtd-2024-1994', '2025', 'J Thorac Dis', 'Association of throat sensation severity with quality of life in patients with chronic cough.', 'HTTP 200', 'r6', 0, 'no_inline_xref_in_body', 'Ref r6 in bibliography; no inline body xref'),
    ('PMC7492512', '40874165', 'PMC12378597', '10.1183/23120541.01357-2024', '2025', 'ERJ Open Res', 'Treatable traits in chronic cough: a prospective evaluation for predicting cough persistence.', 'HTTP 200', 'C3', 0, 'no_inline_xref_in_body', 'Ref C3 in bibliography; no inline body xref'),
    ('PMC7492512', '40989229', 'PMC12452582', '10.1016/j.ijregi.2025.100733', '2025', 'IJID Reg', 'Prevalence of cough and associated symptoms among pilgrims in large mass gathering event 2024: a cross-sectional study.', 'HTTP 200', 'bib0005', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7840874', '41039842', 'PMC12687353', '10.1093/cei/uxaf066', '2025', 'Clin Exp Immunol', 'Children with recurrent infections: perspective of immunoglobulin G subclasses deficiency and impaired specific antib...', 'HTTP 404', '', 0, 'not_checked_s3_404', 'PubMed abstract checked (no flagged numbers); PMC S3 returned HTTP 404'),
    ('PMC7492512', '41367665', 'PMC12683565', '10.1183/23120541.00453-2025', '2025', 'ERJ Open Res', 'Quality of life associated with chronic cough in the multinational Burden of Obstructive Lung Disease study: a cross-...', 'HTTP 200', 'C30', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '41914524', 'PMC13047427', '10.4168/aair.2026.18.2.155', '2026', 'Allergy Asthma Immunol Res', 'Quality of Life Impairment in Patients With Chronic Cough: How Does It Compare to Other Chronic Conditions?', 'HTTP 200', 'B2', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '41914527', 'PMC13047429', '10.4168/aair.2026.18.2.182', '2026', 'Allergy Asthma Immunol Res', 'Health-Related Quality of Life in Chronic Cough: A Comparative Analysis With Other Chronic Diseases.', 'HTTP 200', 'B4', 3, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '42094980', 'PMC13138948', '10.3389/fmed.2026.1772444', '2026', 'Front Med (Lausanne)', 'Experiences of medication burden among patients with multimorbidity in rural China: a qualitative study.', 'HTTP 200', 'ref20', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '42101672', 'PMC13156121', '10.1007/s00408-026-00892-0', '2026', 'Lung', 'Burden of Chronic Cough and Refractory/Unexplained Chronic Cough in South Korea: A Multicenter, Observational Study (...', 'HTTP 200', 'CR16', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '42479260', '', '10.1007/s00408-026-00909-8', '2026', 'Lung', 'Patient-Anchored Cough Visual Analogue Scale and Leicester Cough Questionnaire Thresholds for Cough Control Classific...', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7492512', '42547465', 'PMC13441556', '10.4168/aair.2026.18.4.507', '2026', 'Allergy Asthma Immunol Res', 'KAAACI Consensus Document on the Goals and Standards of Chronic Cough Clinics in Korea: A Delphi Study.', 'HTTP 200', 'B1', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7423095', '42645000', 'PMC13512022', '10.3390/geriatrics11040096', '2026', 'Geriatrics (Basel)', 'Polypharmacy in Older Adults: A Narrative Review of Clinical Risks, Deprescribing Strategies, and Interdisciplinary M...', 'HTTP 200', 'B9-geriatrics-11-00096', 2, 'no', 'No flagged numbers in body citation context'),
    ('PMC7840874', '42754530', 'PMC13585700', '10.3904/kjim.2026.072', '2026', 'Korean J Intern Med', 'Clinical and immunologic features of adult primary antibody deficiency according to IVIGRT exposure.', 'HTTP 200', 'b7-kjim-2026-072', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7840874', '42867869', 'PMC13660582', '10.2196/101835', '2026', 'JMIR Res Protoc', 'Memory B Cells and Antibody Responses to Vaccines in Infected Children (MARVIC) With Recurrent Infections: Protocol f...', 'HTTP 200', 'R12', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7840874', '42992300', 'PMC13739191', '10.7759/cureus.117519', '2026', 'Cureus', 'Interpretability of Paired Pneumococcal Serotype-Specific IgG Testing in Adults With Solid Tumors: A Retrospective Ch...', 'HTTP 200', 'REF17', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7492512', '43106921', 'PMC13814926', '10.1016/j.opresp.2026.100697', '2027', 'Open Respir Arch', 'Evaluation of Health-Related Quality of Life in Patients with Refractory and Unexplained Chronic Cough in Spain.', 'HTTP 200', 'bib0080', 1, 'no', 'No flagged numbers in body citation context'),
]


def build_table_checks() -> list[list[str]]:
    out: list[list[str]] = []

    def add(pmcid: str, src: str, loc: str, item: str, printed: str, expected: str, computed: str, status: str, notes: str) -> None:
        pmid, doi = META[pmcid]
        out.append([pmcid, pmid, doi, src, loc, item, printed, expected, computed, status, notes])

    # --- PMC7783204 ---
    for i, (r, lbl, cnt, pop, pr) in enumerate(PMC7783204_S005_AR[:-1]):
        comp = 100.0 * cnt / pop
        next_r, next_lbl, next_cnt, next_pop, _ = PMC7783204_S005_AR[i + 1]
        next_comp = 100.0 * next_cnt / next_pop
        add(
            "PMC7783204",
            "aoem-32-e38-s005.xls",
            f"R{r}C6",
            f"AR visits (rate/100) {lbl}",
            f"{cnt} ({pr:.1f})",
            f"{cnt}/{pop}={comp:.2f}",
            f"next_row R{next_r} ({next_lbl})={next_comp:.2f}",
            "rate_shifted_up_1_row",
            f"Printed {pr:.1f} matches computed rate of R{next_r} ({next_comp:.2f}); other columns (Asthma, AD, Overall) match own rows",
        )
    for src, loc, item, est, lo, hi, st, notes in PMC7783204_RR_FLAGS:
        geom, asym, ok = log_ci_stats(est, lo, hi)
        add(
            "PMC7783204",
            src,
            loc,
            item,
            f"{est:.3f} ({lo:.3f}-{hi:.3f})",
            f"ordered CI containing est; geom~{est:.3f}",
            f"geom={geom:.3f}; |ln(est^2/(lo*hi))|={asym:.3f}; ordered={ok}",
            st,
            notes,
        )

    # --- PMC7492512 ---
    for r6, r1, c, val, label in (
        (3, 3, 2, "90.17% +/- 0.30%", "No current cough prevalence"),
        (3, 3, 3, "0.86 +/- 0.00", "No current cough EQ-5D"),
        (4, 4, 2, "1.04% +/- 0.08%", "Current <2 mo / CC-only prevalence"),
        (4, 4, 3, "0.80 +/- 0.02", "Current <2 mo / CC-only EQ-5D"),
        (5, 6, 2, "2.45% +/- 0.15%", "Current >=2 mo / CC+phlegm prevalence"),
        (5, 6, 3, "0.79 +/- 0.02", "Current >=2 mo / CC+phlegm EQ-5D"),
    ):
        add(
            "PMC7492512",
            "aair-12-964-s006.xls",
            f"R{r6}C{c}",
            f"S6 (2010-2012) {label}",
            val,
            "distinct 2010-2012 estimate (sum=100%)",
            f"verbatim copy of s001 (2010-2016) R{r1}C{c}",
            "cross_table_s1_duplicate",
            "Omits S1 phlegm-only 6.35%; S6 prevalences sum to 93.66%; Discussion prose repeats 0.79+/-0.02 vs 0.86+/-0.00",
        )
    se_mob_698 = se_scale(0.9291, 0.39, 0.0698)
    se_mob_1698 = se_scale(0.9291, 0.39, 0.1698)
    add(
        "PMC7492512",
        "aair-12-964-s005.xls",
        "R5:R7C4",
        "Men 40-64 Mobility (No CC)",
        "92.91+/-0.39; 16.98+/-0.39; 0.11+/-0.05",
        "sum=100.00% (R6C4=6.98)",
        f"sum={92.91+16.98+0.11:.2f}%; SE_exp(6.98)={se_mob_698:.2f}; SE_exp(16.98)={se_mob_1698:.2f}",
        "stray_digit_sum_110",
        "Stray leading 1 in R6C4 (6.98->16.98); printed SE 0.39 matches 6.98% exactly",
    )
    se_smk = se_scale(0.0360, 0.44, 0.0277)
    add(
        "PMC7492512",
        "aair-12-964-s002.xls",
        "R8C5",
        "Elderly women No CC Current smoker",
        "2.77 +/- 3.65",
        f"expected SE~{se_smk:.2f}% from Former 3.60+/-0.44",
        f"ratio={3.65/se_smk:.1f}x expected; sum(R6:R8C5)=100.00%",
        "anomalous_se",
        "3.65 matches R16C4 COPD (12.00+/-3.65) or decimal shift 0.365->3.65",
    )
    add(
        "PMC7492512",
        "aair-12-964-s003.xls",
        "R3C3",
        "Univariate regression Age (yr)",
        "-0.006 (-0.006 to -0.007)",
        "ordered CI (lo<=hi)",
        "lo=-0.006 > hi=-0.007",
        "inverted_ci_bounds",
        "Lower and upper 95% CI bounds reversed",
    )
    se_str = se_scale(0.0226, 0.12, 0.0348)
    add(
        "PMC7492512",
        "PMC7492512.1.xml",
        "Table 1 (Stroke, No CC)",
        "Stroke prevalence +/- SE (No CC)",
        "3.48 +/- 1.78",
        f"expected SE~{se_str:.2f}% from Angina/MI 2.26+/-0.12",
        f"ratio={1.78/se_str:.1f}x expected",
        "anomalous_se_and_value",
        "3.48 matches row 1 CC prevalence (3.48+/-0.17); SE 1.78 is 12x adjacent comorbidity SE",
    )

    # --- PMC7423095 ---
    add(
        "PMC7423095",
        "pone.0237186.s001.xlsx",
        "R16:R25 vs R3:R12",
        "Patients (n=589) block vs Total prescriptions (n=4,386)",
        "140 non-empty cells in R16:R25",
        "distinct patient-level counts (<=589)",
        "140/140 literal cells identical to R3:R12",
        "full_block_duplicate",
        "Second table block titled n=589 duplicates every cell of n=4,386 block verbatim",
    )
    for mod, o, lo, hi, pr in PMC7423095_S004_R15:
        se_l = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
        z = math.log(o) / se_l
        pw = z_p2(z)
        st = "p_ci_mismatch" if mod == "MAI" else "consistent_or_minor"
        note = (
            "CI crosses 1.0 (Wald P=0.2949 vs printed 0.006); Results prose claims related across 4 main criteria"
            if mod == "MAI"
            else f"Wald P={pw:.4f} vs printed {pr}"
        )
        add(
            "PMC7423095",
            "pone.0237186.s004.xlsx",
            f"R15 ({mod})",
            "Anxiety/Depression OR (95% CI) & P",
            f"{o:.2f} ({lo:.2f}-{hi:.2f}); P={pr}",
            f"Wald P={pw:.4f}",
            f"SE_log={se_l:.4f}; z={z:.3f}; Wald_P={pw:.5f}",
            st,
            note,
        )
    add(
        "PMC7423095",
        "pone.0237186.s002.xlsx",
        "R2C4 / R6C1",
        "Correlation table column label",
        "STOPP 2018 (r=0.1928 vs MAI)",
        "STOPP 2014 vs STOPP 2008",
        "Results prose writes STOPP 2014 r=0.192, STOPP 2008 r=0.185",
        "label_mismatch",
        "Workbook writes STOPP 2018 where paper analyzes STOPP 2008 and 2014",
    )
    add(
        "PMC7423095",
        "PMC7423095.1.xml",
        "Table 1 (Diabetes)",
        "Diabetes prevalence (N=593)",
        "250 (43.3; 38.1-46.1)",
        f"250/593={100*250/593:.2f}%",
        "CI midpoint=42.10%; 5-6 drugs row prints 43.3%",
        "minor_pct_copy",
        "Printed 43.3% matches 5-6 drugs row (257/593=43.34%); CI centers on 42.1%",
    )
    add(
        "PMC7423095",
        "PMC7423095.1.xml",
        "Table 3 (Effectiveness)",
        "Inappropriate MAI Effectiveness per drug",
        "724 (16.1; 15.4-17.3)",
        f"724/4386={100*724/4386:.2f}%",
        "diff=-0.41 pp; CI midpoint=16.35%",
        "minor_pct_typo",
        "Patient column 385/589=65.37% matches printed 65.4%",
    )
    for lbl, b, lo, hi, pr in PMC7423095_T5:
        se = (hi - lo) / (2.0 * Z95)
        z = b / se
        pw = z_p2(z)
        st = "p_ci_mismatch" if lbl == "Postgraduate Trainers" else "consistent"
        note = "Wald P=0.0080 vs printed <0.001 (neighbor Asthma above prints <0.001)" if st != "consistent" else "Matches CI-implied Wald P"
        add(
            "PMC7423095",
            "PMC7423095.1.xml",
            f"Table 5 ({lbl})",
            "Multivariable linear regression for MAI",
            f"{b:.2f} ({lo:.2f}; {hi:.2f}); P={pr}",
            f"Wald P={pw:.4f}",
            f"SE={se:.3f}; z={z:.3f}; Wald_P={pw:.5f}",
            st,
            note,
        )

    # --- PMC7840874 ---
    for loc, sev, grp, cnt, n_ast, n_all, pr in PMC7840874_S001:
        p_ast = 100.0 * cnt / n_ast
        p_all = 100.0 * cnt / n_all
        if loc == "R5C4":
            st = "wrong_denominator_n30"
            note = "6/30=20.00% (main Table 1 Confirmed PID n=30) instead of asthma subgroup n=22 (27.27%)"
        elif loc in ("R5C3", "R6C3", "R7C3"):
            st = "wrong_denominator_n17"
            note = f"{cnt}/17={p_all:.2f}% (main Table 1 Suspected PID n=17) instead of asthma subgroup n=16 ({p_ast:.2f}%)"
        elif loc == "R4C5":
            st = "minor_rounding"
            note = "2/38=5.26% printed as 5.2% (truncated)"
        elif loc in ("R5C5",):
            st = "minor_rounding"
            note = "8/38=21.05% printed as 21.0% (truncated)"
        else:
            st = "consistent"
            note = "Matches asthma subgroup denominator"
        add(
            "PMC7840874",
            "aair-13-271-s001.xls",
            loc,
            f"Asthma severity {sev} ({grp}, n={n_ast})",
            f"{cnt} ({pr:.1f})",
            f"{cnt}/{n_ast}={p_ast:.2f}%",
            f"{cnt}/{n_all}={p_all:.2f}% (main Table 1 n={n_all})",
            st,
            note,
        )
    # Main Table 1 & Table 2 findings in PMC7840874
    add(
        "PMC7840874",
        "PMC7840874.1.xml",
        "Table 1 (Bronchiectasis, All)",
        "Sum & % across 47 patients",
        "2 (4.3)",
        "29 (61.7)",
        "7+22=29; 29/47=61.70%",
        "copied_count_mismatch",
        "Prints 2 (4.3) matching Family history of PID All row instead of 7+22=29",
    )
    add(
        "PMC7840874",
        "PMC7840874.1.xml",
        "Table 1 (Malignancy, All)",
        "Sum & % across 47 patients",
        "2 (4.3)",
        "3 (6.4)",
        "2+1=3; 3/47=6.38%",
        "copied_count_mismatch",
        "Prints 2 (4.3) instead of 2+1=3",
    )
    add(
        "PMC7840874",
        "PMC7840874.1.xml",
        "Table 1 vs Table 2 (Age)",
        "Suspected/Confirmed PID Age vs SAD-/SAD+ Age",
        "T1: 47.9+/-12.6, 51.9+/-10.0, All=48.8+/-12.0",
        f"w(17,30)={(17*47.9+30*51.9)/47:.2f}",
        f"w(SAD 36,11)={(36*47.9+11*51.9)/47:.2f}",
        "cross_table_copied_group_means",
        "Table 1 Suspected/Confirmed ages match Table 2 SAD-/SAD+ exactly; Table 1 All (48.8) matches SAD weights (36,11)",
    )
    add(
        "PMC7840874",
        "PMC7840874.1.xml",
        "Table 2 (Recurrent URI, SAD-)",
        "Percentage with n=36",
        "25 (64.9)",
        f"25/36={100*25/36:.2f}%",
        "diff=-4.54 pp",
        "transposed_pct_typo",
        "Consistent with digit transposition 69.4 -> 64.9",
    )
    add(
        "PMC7840874",
        "PMC7840874.1.xml",
        "Results prose (SAD in PID)",
        "SAD % in Confirmed vs Suspected PID",
        "Confirmed 7/30 (23.5%); Suspected 4/17 (23.3%)",
        "Confirmed 7/30 (23.3%); Suspected 4/17 (23.5%)",
        "7/30=23.33%; 4/17=23.53%",
        "swapped_prose_pct",
        "Table 1 prints correct 23.5% (Suspected) and 23.3% (Confirmed); Results prose swaps them",
    )
    add(
        "PMC7840874",
        "PMC7840874.1.xml",
        "Table 1 (Family history PID, Conf)",
        "Percentage with n=30",
        "2 (7.0)",
        f"2/30={100*2/30:.2f}%",
        "diff=+0.33 pp",
        "minor_pct_diff",
        "Minor rounding/typo relative to 6.7%",
    )
    return out


def build_alternative_explanations() -> list[list[str]]:
    out: list[list[str]] = []

    def add(pmcid: str, fid: str, loc: str, hyp: str, formula: str, key_stat: str, comp: str, err_or_p: str, assess: str, notes: str) -> None:
        out.append([pmcid, fid, loc, hyp, formula, key_stat, comp, err_or_p, assess, notes])

    # PMC7783204 s005 R10:R15C6
    add("PMC7783204", "s005_ar_rates", "s005.xls R10:R15C6", "Rates belong to own row (cnt / pop * 100)", "100*cnt/pop", "max diff=20.22 per 100", "printed R10:R15C6", "6/6 fail", "rejected", "All 6 rows fail own-row ratio by 2.6-20.2 per 100")
    add("PMC7783204", "s005_ar_rates", "s005.xls R10:R15C6", "Column shifted up 1 row (R11,R12,R13,R14,R15,R19)", "100*cnt[next]/pop[next]", "max diff=0.05 per 100", "printed R10:R15C6", "6/6 match", "supported", "Exact 1-decimal match on all 6 rows (skips Overall/header rows R16-R18)")

    # PMC7783204 s007 / Table 2 swaps
    add("PMC7783204", "s007_r17_swap", "s007.xls R17C3:C4", "Point estimates swapped between Pre-CHP and Post-CHP", "geom(CI_lo, CI_hi)", "R17C3 geom=1.259; R17C4 geom=1.010", "printed 1.010 / 1.258", "Table 2 shows 1.258 / 1.010", "supported", "Both swap AND R17C3 bound reversal confirmed against main Table 2")
    add("PMC7783204", "s007_r16_swap", "s007.xls R16C9,C11", "Point estimates swapped between AD Pre-CHP and Intercept", "geom(CI_lo, CI_hi)", "R16C9 geom=1.018; R16C11 geom=0.981", "printed 0.981 / 1.016", "swap diffs<=0.002", "supported", "Also Table 2 Sutaek 3-dong AD Post-CHP prints 4.346 inside (0.863-1.135) where s007 R16C10=0.990")
    add("PMC7783204", "s008_r12c6", "s008.xls R12C6", "Stray leading digit '1' in upper CI bound", "0.972 -> 10.972", "symmetric CI 0.972-0.972 matches R4C6, R6C6, R10C6", "printed 0.972-10.972", "asym=2.424->0.000", "supported", "Sibling Age rows have CI width 0.000-0.001")

    # PMC7492512 s006 vs s001
    add("PMC7492512", "s006_duplicate", "s006.xls R3:R5", "Distinct 2010-2012 current-cough 8-week estimates", "sum(prevalences)", "90.17+1.04+2.45=93.66%", "100.00%", "diff=-6.34 pp", "rejected", "Missing 6.35% equals S1 phlegm-only row; all 6 cells match S1 R3,R4,R6 verbatim")
    add("PMC7492512", "s006_duplicate", "s006.xls R3:R5", "Copied cells from s001.xls (2010-2016) omitting phlegm-only", "S6==S1[R3,R4,R6]", "6/6 verbatim string matches", "S1 rows R3,R4,R6", "exact", "supported", "Discussion prose cites 0.79+/-0.02 vs 0.86+/-0.00 as 2010-2012 sensitivity check")

    # PMC7492512 s005 R6C4
    se698 = se_scale(0.9291, 0.39, 0.0698)
    se1698 = se_scale(0.9291, 0.39, 0.1698)
    add("PMC7492512", "s005_r6c4", "s005.xls R5:R7C4", "Printed 16.98% is correct", "SE~sqrt(p(1-p))", f"SE_exp={se1698:.2f}%", "printed SE=0.39%; sum=110.00%", "sum+10.00 pp", "rejected", "Exceeds 100% by exactly 10.00 pp and expected SE is 1.46x printed")
    add("PMC7492512", "s005_r6c4", "s005.xls R5:R7C4", "Stray leading digit '1' (6.98 -> 16.98)", "SE~sqrt(p(1-p))", f"SE_exp={se698:.2f}%", "printed SE=0.39%; sum=100.00%", "exact", "supported", "Restores exact 100.00% sum and matches printed SE 0.39% to 2 decimals")

    # PMC7492512 s002 R8C5 & Table 1 Stroke
    se_smk = se_scale(0.0360, 0.44, 0.0277)
    add("PMC7492512", "s002_r8c5", "s002.xls R8C5", "Printed SE=3.65% reflects high survey design effect", "SE scaling from R7C5", f"SE_exp={se_smk:.2f}%", "printed SE=3.65%", f"ratio={3.65/se_smk:.1f}x", "unlikely_without_raw_data", "Note 3.65 matches R16C4 COPD (12.00+/-3.65) and decimal shift of 0.365")

    # PMC7423095 s004 R15
    se_l = (math.log(2.17) - math.log(0.79)) / (2.0 * Z95)
    pw_mai = z_p2(math.log(1.31) / se_l)
    se_006 = math.log(1.31) / 2.74778
    ci_lo_006, ci_hi_006 = math.exp(math.log(1.31) - Z95 * se_006), math.exp(math.log(1.31) + Z95 * se_006)
    or_006 = math.exp(2.74778 * se_l)
    add("PMC7423095", "s004_r15_p", "s004.xlsx R15C4:C7", "Wald test matches printed OR=1.31 (0.79-2.17)", "z=ln(OR)/SE_log", f"SE_log={se_l:.4f}, z={math.log(1.31)/se_l:.3f}", "printed P=0.006", f"Wald_P={pw_mai:.5f}", "rejected", "Printed CI crosses 1.0 widely; Wald P=0.2949")
    add("PMC7423095", "s004_r15_p", "s004.xlsx R15C4:C7", "True CI if OR=1.31 and P=0.006", "exp(ln(1.31)+/-1.96*SE)", f"implied CI=[{ci_lo_006:.2f}, {ci_hi_006:.2f}]", "printed [0.79, 2.17]", "4.4x narrower", "possible_copied_ci", "Requires much narrower CI than printed")
    add("PMC7423095", "s004_r15_p", "s004.xlsx R15C4:C7", "True OR if SE_log=0.2578 and P=0.006", "exp(2.748*SE_log)", f"implied OR={or_006:.2f}", "printed OR=1.31", "+0.72 higher", "possible_copied_or", "Unverified without raw data; no other cell in S4 prints 0.006")
    add("PMC7423095", "s004_r15_p", "s004.xlsx R15C4:C7", "Omnibus/trend/interaction/unadjusted P copied to R15C7", "not testable without raw data", "cannot recompute", "printed P=0.006", "unverified", "untestable_without_ipd", "Results prose cites Anxiety/Depression as related across 4 main criteria, though STOPP 2014 (0.056) and 2008 (0.092) are also NS")

    # PMC7423095 Table 5 PG Trainers
    se_pg = (9.60 - 1.44) / (2.0 * Z95)
    pw_pg = z_p2(-5.52 / se_pg)
    add("PMC7423095", "t5_pg_trainers", "Table 5 (PG Trainers)", "Printed P<0.001 matches CI (-9.60; -1.44)", "z=b/SE", f"SE={se_pg:.3f}, z={-5.52/se_pg:.3f}", "printed P<0.001", f"Wald_P={pw_pg:.5f}", "rejected", "Consistent with copied <0.001 from Asthma row above")

    # PMC7840874 s001 denominators & Table 1 Age
    add("PMC7840874", "s001_denominators", "s001.xls R5C4", "Denominator is asthma subgroup Confirmed PID (n=22)", "6/22*100", "27.27%", "printed 20.0%", "diff=-7.27 pp", "rejected", "Other Confirmed rows in R4,R6,R7,R9-R11 use n=22")
    add("PMC7840874", "s001_denominators", "s001.xls R5C4", "Denominator copied from main Table 1 Confirmed PID (n=30)", "6/30*100", "20.00%", "printed 20.0%", "diff=0.00 pp", "supported", "Exact match to main Table 1 total Confirmed PID n=30")
    add("PMC7840874", "s001_denominators", "s001.xls R5:R7C3", "Denominator copied from main Table 1 Suspected PID (n=17)", "n/17*100", "11.76%, 58.82%, 23.53%", "printed 11.8%, 58.8%, 23.5%", "3/3 exact match", "supported", "Control block R9:R11C3 right below uses n=16 (12.5%, 62.5%, 25.0%)")
    c2_sev, p_sev = chi2_pval([[0, 2], [2, 6], [10, 13], [4, 1]])
    c2_ctl, p_ctl = chi2_pval([[2, 2], [10, 16], [4, 4]])
    add("PMC7840874", "s001_chi2", "s001.xls R3, R8", "Pearson chi-square on reported counts (n=16, 22)", "chi2_pval", f"R3 p={p_sev:.3f}; R8 p={p_ctl:.3f}", "printed R3=0.069; R8=0.321", f"chi2={c2_sev:.2f}, {c2_ctl:.2f}", "differs_may_be_trend_or_fisher", "Sparse cells; exact/trend test cannot be excluded without software output")
    add("PMC7840874", "t1_age_copy", "Table 1 vs Table 2 (Age)", "Table 1 Age matches PID split (n=17, 30)", "(17*47.9+30*51.9)/47", "50.45 yr", "printed All=48.8", "diff=-1.65 yr", "rejected", "Cannot reconcile with 17/30 split")
    add("PMC7840874", "t1_age_copy", "Table 1 vs Table 2 (Age)", "Table 1 Age copied from Table 2 SAD split (n=36, 11)", "(36*47.9+11*51.9)/47", "48.84 yr", "printed All=48.8", "diff=-0.04 yr", "supported", "Exact match to Table 2 SAD- (47.9+/-12.6, n=36) and SAD+ (51.9+/-10.0, n=11)")
    return out


def build_notices_and_citations() -> list[list[str]]:
    out: list[list[str]] = []
    summaries = [
        ("PMC7783204", "34754459", "10.35371/aoem.2020.32.e38", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=1; CR=3; OA=5", "1/1 PMC OA XML HTTP 200; 0 repeat flagged numbers"),
        ("PMC7492512", "32935489", "10.4168/aair.2020.12.6.964", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=43; CR=47; OA=64", "16/43 PMC OA XML HTTP 200 (1 S3 404, 6 no PMCID, 20 beyond cap); 43/43 abstracts scanned; 0 repeat flagged errors (PMC9309344 quotes correct 3.48% CC prev)"),
        ("PMC7423095", "32785232", "10.1371/journal.pone.0237186", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=38; CR=60; OA=97", "12/38 PMC OA XML HTTP 200 (1 no PMCID, 25 beyond cap); 38/38 abstracts scanned; 0 repeat flagged errors"),
        ("PMC7840874", "33474861", "10.4168/aair.2021.13.2.271", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=7; CR=9; OA=13", "6/7 PMC OA XML HTTP 200 (1 S3 404: PMC12687353); 7/7 abstracts scanned; 0 repeat flagged errors"),
    ]
    for pmcid, pmid, doi, notice_detail, cite_counts, check_sum in summaries:
        out.append([
            "target_notice_summary", pmcid, pmid, doi, "", "", "", "", "",
            notice_detail, cite_counts, "HTTP 200", "", "0", "none", check_sum, ACCESS_DATE,
        ])
    for parent, cpmid, cpmc, cdoi, yr, jrn, ttl, s3st, rid, nctx, rep, note in CITING_PAPERS:
        pmid, doi = META[parent]
        out.append([
            "citing_article", parent, cpmid, cdoi, cpmc, pmid, doi, yr, jrn, ttl,
            "PubMed elink pubmed_pubmed_citedin", s3st, rid, str(nctx), rep, note, ACCESS_DATE,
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

    tc = build_table_checks()
    ae = build_alternative_explanations()
    nc = build_notices_and_citations()

    write_csv(
        out_dir / "table_checks.csv",
        ["pmcid", "pmid", "doi", "source_file", "locator", "metric_or_row", "printed_value", "expected_or_counterpart", "computed_metric", "status", "notes"],
        tc,
    )
    write_csv(
        out_dir / "alternative_explanations.csv",
        ["pmcid", "finding_id", "locator", "hypothesis", "model_or_formula", "key_statistic", "comparison_value", "fit_error_or_p", "assessment", "notes"],
        ae,
    )
    write_csv(
        out_dir / "notices_and_citations.csv",
        ["record_type", "target_pmcid", "pmid", "doi", "citing_pmcid", "parent_pmid_or_blank", "related_or_parent_doi", "year", "journal", "title_or_notice_summary", "source_or_counts", "access_status", "ref_id", "body_ctx_count", "flagged_number_repeated", "notes", "access_date"],
        nc,
    )
    print(f"Wrote table_checks.csv ({len(tc)} rows), alternative_explanations.csv ({len(ae)} rows), notices_and_citations.csv ({len(nc)} rows) to {out_dir}")


if __name__ == "__main__":
    main()
