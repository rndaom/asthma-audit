#!/usr/bin/env python3
"""Standalone verification script for direct-asthma-yes-2 (6 PMC .1.xml targets).

Uses only Python 3 stdlib and verbatim aggregate values extracted on 2026-12-28.
Reproduces all three CSVs byte-identically without external files.
"""

import argparse
import csv
import math
import os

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
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * betacf(a, b, x) / a
    return 1.0 - bt * betacf(b, a, 1.0 - x) / b


def t_p2(t_val, df):
    return betainc(0.5 * df, 0.5, df / (df + t_val * t_val))


def norm_p2(z_val):
    return math.erfc(abs(z_val) / math.sqrt(2.0))


def chi2_1_p(x):
    return math.erfc(math.sqrt(max(x, 0.0) / 2.0))


def wald_ci_stats(ll, ul):
    geom = math.sqrt(ll * ul)
    se = math.log(ul / ll) / (2.0 * Z95)
    z_val = math.log(geom) / se
    return geom, se, z_val, norm_p2(z_val)


def or_2x2(a, b, c, d):
    val = (a * d) / (b * c)
    se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
    return val, math.exp(math.log(val) - Z95 * se), math.exp(math.log(val) + Z95 * se)


def chi2_2x2(a, b, c, d):
    n = a + b + c + d
    return n * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))


def fisher2(a, b, c, d):
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d

    def hyper(x):
        return math.exp(
            math.lgamma(r1 + 1) + math.lgamma(r2 + 1)
            + math.lgamma(c1 + 1) + math.lgamma(n - c1 + 1)
            - math.lgamma(x + 1) - math.lgamma(r1 - x + 1)
            - math.lgamma(c1 - x + 1) - math.lgamma(r2 - (c1 - x) + 1)
            - math.lgamma(n + 1)
        )

    p0 = hyper(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(hyper(x) for x in range(lo, hi + 1) if hyper(x) <= p0 + 1e-12))


def student_t(m1, s1, n1, m2, s2, n2):
    sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / (n1 + n2 - 2)
    t_val = (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
    df = n1 + n2 - 2
    return t_val, df, t_p2(t_val, df)


def welch_t(m1, s1, n1, m2, s2, n2):
    v1, v2 = s1 * s1 / n1, s2 * s2 / n2
    t_val = (m1 - m2) / math.sqrt(v1 + v2)
    df = (v1 + v2) ** 2 / ((v1 * v1) / (n1 - 1) + (v2 * v2) / (n2 - 1))
    return t_val, df, t_p2(t_val, df)


PMC11353067_T4_CHARGES = [
    ("R2", "Age", 287.60, 8651.03, 294.52),
    ("R3", "Gender", 518.35, 280.67, 580.82),
    ("R6", "African American", 1525.91, 455.88, 1607.22),
    ("R7", "Hispanic", 4040.43, 1444.59, 4132.92),
    ("R8", "Others (race)", -854.68, 3947.95, -770.39),
    ("R11", "Private ins", -445.28, -938.98, -378.79),
    ("R12", "Others ins", -1270.63, -511.76, -1152.07),
    ("R13", "Allergic rhinitis", 1813.44, -1389.19, 2033.00),
    ("R14", "GERD", 6021.49, 1593.87, 6206.57),
    ("R15", "Obesity", 1327.82, 2076.69, 1550.53),
    ("R16", "Metabolic syndrome", 2743.74, 1105.10, 4095.41),
    ("R17", "Dyslipidemia", 523.41, 1392.07, 1768.45),
    ("R18", "T2DM", -293.21, -721.62, 506.77),
    ("R19", "OSA", 10479.49, -1093.18, 10848.08),
]

PMC7058133_T4 = [
    ("Winter temp", 0.353, 0.183, 1.772, 0.966, 3.248),
    ("Air pollution", 0.224, 0.240, 1.478, 0.657, 3.323),
    ("Heat wave", 0.306, 0.280, 1.752, 0.659, 4.659),
    ("Polluted river water", 0.352, 0.184, 1.565, 0.308, 1.039),
    ("Age", 0.017, 0.006, 1.030, 1.008, 1.053),
    ("Pipe water", 0.297, 0.169, 1.659, 0.956, 2.877),
    ("Wood fuel", 0.140, 0.228, 1.241, 0.576, 2.674),
    ("No awareness", 0.440, 0.240, 2.105, 0.969, 4.569),
    ("Pesticides", 0.414, 0.171, 1.872, 1.129, 3.513),
    ("Purification device", -0.457, 0.254, 0.465, 0.198, 1.093),
    ("Dist market", 0.010, 0.012, 1.017, 0.979, 1.056),
    ("Dist health center", -0.053, 0.037, 0.916, 0.810, 1.035),
    ("Pipe flow", 0.344, 0.169, 1.752, 1.004, 3.057),
]

PMC7058133_T1_BIN = [
    ("Winter temp", 0.269, 0.443),
    ("Outdoor air poll", 0.602, 0.297),
    ("Heat wave", 0.821, 0.269),
    ("River pollution", 0.704, 0.396),
    ("Piped water", 0.527, 0.432),
    ("Wood fuel", 0.786, 0.329),
    ("No awareness", 0.392, 0.290),
    ("Pesticides", 0.354, 0.479),
    ("Purification dev", 0.109, 0.312),
    ("Pipe flow", 0.259, 0.438),
]

PMC9911831_T4 = [
    ("R2", "Mean temp", 17.76, 8.64, 18.10, 8.14, -0.155, 0.877),
    ("R3", "RH", 72.47, 5.45, 73.62, 6.40, -0.745, 0.459),
    ("R4", "Total rainfall", 139.19, 70.64, 120.27, 14.92, 0.275, 0.893),
    ("R5", "Total sunshine", 136.01, 42.03, 128.87, 40.41, 0.568, 0.687),
    ("R6", "Wind velocity", 2.57, 0.31, 2.67, 0.39, 2.424, 0.059),
    ("R7", "NO2", 45.91, 12.48, 33.46, 11.59, 3.895, 0.000),
    ("R8", "SO2", 9.34, 4.59, 5.75, 1.29, 4.438, 0.000),
    ("R9", "CO", 0.99, 0.38, 0.96, 0.23, 0.449, 0.685),
    ("R10", "O3", 129.58, 48.44, 144.04, 42.30, -1.191, 0.039),
    ("R11", "PM2.5", 41.43, 15.54, 30.55, 12.45, 2.866, 0.006),
    ("R12", "PM10", 63.48, 17.84, 47.79, 14.15, 3.614, 0.000),
]

NOTICES_AND_CITATIONS = [('target_summary',
  'PMC11353067',
  '39201964',
  'PMC11353067',
  '10.3390/children11081029',
  '2024',
  'Children',
  'Obstructive Sleep Apnea Is Associated with Worsened Hospital Outcomes in Children Hospitalized with Asthma',
  '200',
  '200',
  '429',
  'sole_v1',
  '0',
  'false',
  'PM=1; CR=1',
  'no',
  'Zero retractions/errata/EOCs in PubMed or CrossRef; OpenAlex batch HTTP 429'),
 ('target_summary',
  'PMC7058133',
  '32175181',
  'PMC7058133',
  '10.5696/2156-9614-10.25.200310',
  '2020',
  'J Health Pollut',
  'Beyond Smoking: Environmental Determinants of Asthma Prevalence in Western Nepal',
  '200',
  '200',
  '429',
  'sole_v1',
  '0',
  'false',
  'PM=8; CR=10',
  'no',
  'Zero retractions/errata/EOCs in PubMed or CrossRef; OpenAlex batch HTTP 429'),
 ('target_summary',
  'PMC7496314',
  '32491255',
  'PMC7496314',
  '10.1111/cpf.12647',
  '2020',
  'Clin Physiol Funct Imaging',
  'Cut-off values to evaluate exercise-induced asthma in eucapnic voluntary hyperventilation test for children',
  '200',
  '200',
  '429',
  'sole_v1',
  '0',
  'false',
  'PM=4; CR=4',
  'no',
  'Zero retractions/errata/EOCs in PubMed or CrossRef; OpenAlex batch HTTP 429'),
 ('target_summary',
  'PMC8695657',
  '34963832',
  'PMC8695657',
  '10.7759/cureus.19810',
  '2021',
  'Cureus',
  'The Association of Breastfeeding With Childhood Asthma: A Case-Control Study From India',
  '200',
  '200',
  '429',
  'sole_v1',
  '0',
  'false',
  'PM=3; CR=1',
  'no',
  'Zero retractions/errata/EOCs in PubMed or CrossRef; OpenAlex batch HTTP 429'),
 ('target_summary',
  'PMC8909487',
  '35283635',
  'PMC8909487',
  '10.2147/JAA.S348369',
  '2022',
  'J Asthma Allergy',
  'Maintenance of Asthma Control in Adolescents with Severe Asthma After Transitioning to a Specialist Adult Centre',
  '200',
  '200',
  '429',
  'sole_v1',
  '0',
  'false',
  'PM=6; CR=12',
  'no',
  'Zero retractions/errata/EOCs in PubMed or CrossRef; OpenAlex batch HTTP 429'),
 ('target_summary',
  'PMC9911831',
  '36778545',
  'PMC9911831',
  '10.3389/fpubh.2023.1090474',
  '2023',
  'Front Public Health',
  'Relationship between meteorological and environmental factors and acute bronchial asthma before and after COVID-19',
  '200',
  '200',
  '429',
  'sole_v1',
  '0',
  'false',
  'PM=3; CR=3',
  'no',
  'Zero retractions/errata/EOCs in PubMed or CrossRef; OpenAlex batch HTTP 429'),
 ('citer_pubmed',
  'PMC11353067',
  '42200974',
  'PMC13214661',
  '',
  '2026',
  'Clocks Sleep',
  'Obstructive Sleep Apnea in Critically Ill Patients: A Structured Narrative Review of Prevalence, Diagnostic Barriers, and Clinical '
  'Implicati',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC7058133',
  '38070896',
  'PMC10729215',
  '',
  '2023',
  'BMJ Open',
  'Self-reported prevalence of asthma and its associated factors among adult rural population in Bangladesh: a cross-sectional study using '
  'WHO ',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=0',
  'no',
  'No flagged error repeated (ctx=0)'),
 ('citer_pubmed',
  'PMC7058133',
  '37862336',
  'PMC10588826',
  '',
  '2023',
  'PLoS One',
  'Living with bronchial asthma: A qualitative study among patients in a hill village in Nepal.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=2',
  'no',
  'No flagged error repeated (ctx=2)'),
 ('citer_pubmed',
  'PMC7058133',
  '36741854',
  'PMC9887632',
  '',
  '2023',
  'Health Sci Rep',
  'Burden and risk factors of chronic respiratory diseases in Nepal, 1990-2019: An analysis of the global burden of diseases study.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC7058133',
  '35071796',
  'PMC8749950',
  '',
  '2021',
  'Wellcome Open Res',
  'A systematic review of the evidence of outdoor air pollution on asthma hospital visits in children and adolescents in South Asia - a '
  'call fo',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC7058133',
  '34886907',
  'PMC8662898',
  '',
  '2021',
  'J Physiol Anthropol',
  'Risk factors of asthma in the Asian population: a systematic review and meta-analysis.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC7058133',
  '34434593',
  'PMC8383790',
  '',
  '2021',
  'J Health Pollut',
  'Documenting Environmental Contamination in Vulnerable Populations.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC7058133',
  '33596581',
  'PMC8315665',
  '',
  '2021',
  'Int Arch Allergy Immunol',
  'Changes in Clinical and Histological Characteristics of Nasal Polyps in Northern China over the Past 2-3 Decades.',
  '200',
  '',
  '',
  's3_404',
  '',
  '',
  'ctx=0',
  'no',
  'Absent from public PMC OA S3 (HTTP 404); not inferred as paywalled'),
 ('citer_pubmed',
  'PMC7058133',
  '33241153',
  'PMC7674302',
  '',
  '2020',
  'Heliyon',
  'Estimation of household health cost and climate adaptation cost with its health related determinants: empirical evidences from western '
  'Nepal',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=2',
  'no',
  'No flagged error repeated (ctx=2)'),
 ('citer_pubmed',
  'PMC7496314',
  '39124824',
  'PMC11312884',
  '',
  '2024',
  'J Clin Med',
  'Exercise-Induced Bronchoconstriction in Children: State of the Art from Diagnosis to Treatment.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC7496314',
  '38475842',
  'PMC10935963',
  '',
  '2024',
  'Ital J Pediatr',
  'Exercise-induced bronchoconstriction, allergy and sports in children.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC7496314',
  '35199229',
  '',
  '',
  '2022',
  'Lung',
  'Ventilation Rates Achieved in Eucapnic Voluntary Hyperpnea Challenge and Exercise-Induced Bronchoconstriction Diagnosis in Young '
  'Patients wi',
  '200',
  '',
  '',
  'no_pmcid',
  '',
  '',
  'ctx=0',
  'no',
  'No PMCID; PubMed metadata/abstract only'),
 ('citer_pubmed',
  'PMC7496314',
  '34586155',
  'PMC8448549',
  '',
  '2021',
  'Einstein (Sao Paulo)',
  'Impact of climate variability on exercise-induced bronchospasm in adolescents living in a semi-arid region.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=2',
  'no',
  'No flagged error repeated (ctx=2)'),
 ('citer_pubmed',
  'PMC8695657',
  '38195750',
  'PMC10803272',
  '',
  '2024',
  'Nat Med',
  'Health effects associated with exposure to secondhand smoke: a Burden of Proof study.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=0',
  'no',
  'XML checked (ctx=0 via rid match); 1.44 (0.67-3.12) in text refers to COPD, unrelated to PMC8695657'),
 ('citer_pubmed',
  'PMC8695657',
  '36981683',
  'PMC10049367',
  '',
  '2023',
  'Int J Environ Res Public Health',
  'The Effect of Environmental Factors on Immunological Pathways of Asthma in Children of the Polish Mother and Child Cohort Study.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC8695657',
  '36676802',
  'PMC9867101',
  '',
  '2023',
  'Medicina (Kaunas)',
  'Relation of Maternal Pre-Pregnancy Factors and Childhood Asthma: A Cross-Sectional Survey in Pre-School Children Aged 2-5 Years Old.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=2',
  'no',
  'No flagged error repeated (ctx=2)'),
 ('citer_pubmed',
  'PMC8909487',
  '42232564',
  'PMC13224155',
  '',
  '2026',
  'ERJ Open Res',
  'Adverse outcomes in young adults with severe asthma: results from the UK Severe Asthma Registry.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=2',
  'abstract_25pct_only',
  'Quotes Abstract 25% loss to follow-up (13/52=25.0%, 13/54=24.1%); does not quote p=1.69'),
 ('citer_pubmed',
  'PMC8909487',
  '41049458',
  'PMC12495165',
  '',
  '2025',
  'Open Respir Arch',
  '[Consensus document for Severe Asthma. 2025 Update].',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=2',
  'no',
  'No flagged error repeated (ctx=2)'),
 ('citer_pubmed',
  'PMC8909487',
  '40121020',
  'PMC11931952',
  '',
  '2025',
  'BMJ Open Respir Res',
  'Psychosocial experience of living with severe and uncontrolled asthma as a young adult: a qualitative synthesis.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=2',
  'abstract_25pct_only',
  'Quotes Abstract 25% loss to follow-up (13/52=25.0%, 13/54=24.1%); does not quote p=1.69'),
 ('citer_pubmed',
  'PMC8909487',
  '38978545',
  'PMC11228613',
  '',
  '2024',
  'ERJ Open Res',
  'Transition of care from adolescence to early adulthood in severe asthmatic patients treated with omalizumab in real life.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC8909487',
  '38450298',
  'PMC10915074',
  '',
  '2024',
  'Front Pediatr',
  'Breathing across ages: a systematic review on challenges and components of transitional care for young people with asthma.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=13',
  'no',
  'No flagged error repeated (ctx=13)'),
 ('citer_pubmed',
  'PMC8909487',
  '35887659',
  'PMC9321181',
  '',
  '2022',
  'J Pers Med',
  'Allergic Asthma in the Era of Personalized Medicine.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC9911831',
  '42761952',
  'PMC13588253',
  '',
  '2026',
  'J Inflamm Res',
  'From Bibliometrics to Preliminary Clinical Evidence: TRP Channel-Mediated Neuroimmune Crosstalk in Temperature-Sensitive Airway '
  'Hyperrespons',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC9911831',
  '39633418',
  'PMC11619297',
  '',
  '2024',
  'J Health Popul Nutr',
  'Short-term effects of air pollutants on hospitalization for childhood respiratory diseases in Suzhou City: a time-stratified '
  'case-crossover ',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)'),
 ('citer_pubmed',
  'PMC9911831',
  '37993873',
  'PMC10664380',
  '',
  '2023',
  'BMC Pediatr',
  'Epidemiology of asthma exacerbation in children before and after the COVID-19 pandemic: a retrospective study in Chengdu, China.',
  '200',
  '',
  '',
  's3_200',
  '',
  '',
  'ctx=1',
  'no',
  'No flagged error repeated (ctx=1)')]


def build_table_checks():
    rows = []
    # 1. PMC11353067
    gm_h, _, _, wp_h = wald_ci_stats(0.25, 1.17)
    gm_o, _, _, wp_o = wald_ci_stats(0.28, 1.07)
    co_m, co_l, co_u = or_2x2(14, 11440, 429, 1594365)
    rows.extend([
        ["P1-T1-MORT", "PMC11353067.1", "Table 1", "R21", "Mortality rate (OSA vs non-OSA)",
         "14/11454 vs 429/1594794", "1% vs 0.02%", f"{14/11454*100:.3f}% vs {429/1594794*100:.3f}%; crude OR={co_m:.2f} ({co_l:.2f}-{co_u:.2f})",
         "percentage_error", "yes", "OSA mortality printed as 1% instead of 0.12% (8.2x higher)"],
        ["P1-T1-SUM", "PMC11353067.1", "Table 1", "R4:R14", "Sex/Race/Insurance sums",
         "OSA N=11454; non-OSA N=1594794", "displayed counts", "OSA Sex/Race/Ins=11453 (-1); non-OSA Sex=1581006, Race=1594574",
         "missing_not_shown", "no", "Small missingness omitted from footnotes; OSA%=0.71% matches Abstract 0.7%"],
        ["P1-T2-R11", "PMC11353067.1", "Table 2", "R11 C2:C3", "Hispanic mortality OR",
         "Hispanic vs Caucasian (Ref)", "OR=0.54 (0.25-1.17), p=0.001", f"geom={gm_h:.3f}, Wald P={wp_h:.4f}",
         "ci_null_vs_p_and_copy", "yes", "OR (95% CI) is identical to R13 Allergic Rhinitis (0.54, 0.25-1.17, p=0.11); p=0.001 matches R10 AA"],
        ["P1-T2-R12", "PMC11353067.1", "Table 2", "R12 C2:C3", "Others (race) mortality OR",
         "Others vs Caucasian (Ref)", "OR=0.55 (0.28-1.07), p=0.94", f"geom={gm_o:.3f}, Wald P={wp_o:.4f}",
         "p_value_mismatch", "yes", "CI implies P=0.078, not 0.94"],
        ["P1-T4-SHIFT", "PMC11353067.1", "Table 4", "R2:R19 C4", "Hospitalization charges lower CIs",
         "14 non-ref linear beta rows", "Abstract OSA: 10479 (10110-10848)", f"T4 R19 OSA sym_LL={2*10479.49-10848.08:.1f}; 12/13 adjacent rows shifted down 1 row",
         "column_shift_confirmed", "yes", "Printed LL in row r matches symmetric 2*est-UL of prior non-ref row; header also says Odds Ratio instead of beta"],
    ])
    # 2. PMC7058133
    gm_rw, _, _, wp_rw = wald_ci_stats(0.308, 1.039)
    ratios = [math.log(o) / b for lbl, b, se, o, l, u in PMC7058133_T4 if lbl != "Polluted river water"]
    rows.extend([
        ["P2-T4-R7", "PMC7058133.1", "Table 4", "R7 C3:C4", "Polluted river water OR",
         "b=0.352* (SE=0.184)", "OR=1.565 (0.308-1.039)", f"geom={gm_rw:.3f}, Wald CI P={wp_rw:.4f}; ln(geom)/b={math.log(gm_rw)/0.352:.3f}",
         "outside_ci_and_sign_conflict", "yes", f"Other 12/13 rows follow OR=exp(c*b) with c in [{min(ratios):.3f}, {max(ratios):.3f}]; negated -1.618 matches Table 3 r=-0.07"],
        ["P2-T1-SD", "PMC7058133.1", "Table 1", "R2:R14", "Binary variable SD check",
         "10 binary (0/1) variables", "printed SD", "4 match sqrt(p(1-p)) within 0.001; 6 fall 0.060-0.198 below Bernoulli SD",
         "scale_or_sd_mismatch", "minor", "Air poll (0.297 vs 0.489) and No awareness (0.290 vs 0.488) fall well below binary SD"],
    ])
    # 3. PMC7496314
    for cid, lbl, a, n1, b, n2, pr in [
        ("P3-T2-R2", "10% FEV1 fall, cases", 5, 58, 14, 72, 0.083),
        ("P3-T2-R3", "15% FEV1 fall, cases", 2, 58, 6, 72, 0.30),
        ("P3-T2-R4", "10% FEV1 fall, controls", 2, 29, 2, 70, 0.58),
        ("P3-T2-R5", "15% FEV1 fall, controls", 1, 29, 0, 70, 0.29),
    ]:
        fp = fisher2(a, n1 - a, b, n2 - b)
        cp = chi2_1_p(chi2_2x2(a, n1 - a, b, n2 - b))
        pct_note = "2/70=2.86% printed as 19% (copied from R2 14/72=19.44%)" if cid == "P3-T2-R4" else "Percentages match within rounding"
        rows.append([
            cid, "PMC7496314.1", "Table 2", cid.split("-")[-1], lbl,
            f"{a}/{n1} vs {b}/{n2}", f"P={pr}", f"{a/n1*100:.2f}% vs {b/n2*100:.2f}%; Fisher P={fp:.4f}, chi2 P={cp:.4f}",
            "percent_copy_error" if cid == "P3-T2-R4" else "consistent",
            "yes" if cid == "P3-T2-R4" else "no", pct_note,
        ])
    rows.append([
        "P3-T1-R4", "PMC7496314.1", "Table 1", "R4:R5 C2", "Doctor-diagnosed asthma/eczema",
        "42/134 each", "Asthma=33%, Eczema=31% (prose=33%)", f"42/134={42/134*100:.2f}%",
        "minor_percent_mismatch", "minor", "42/134 is 31.3%, printed 33% in Table 1 R4 and eczema prose",
    ])
    # 4. PMC8695657
    ps_o, ps_l, ps_u = or_2x2(111, 69, 123, 57)
    gm_pa, _, _, wp_pa = wald_ci_stats(0.22, 0.86)
    gm_sa, _, _, wp_sa = wald_ci_stats(0.72, 1.34)
    ma_o, ma_l, ma_u = or_2x2(85, 95, 65, 115)
    eb_o, eb_l, eb_u = or_2x2(90, 90, 125, 55)
    rows.extend([
        ["P4-T4-R20U", "PMC8695657.1", "Table 4", "R20 C3:C4", "Paternal smoking unadjusted OR",
         "T2: 111/69 vs 123/57", "OR=1.75 (0.48-1.15), p=0.19", f"crude OR={ps_o:.3f} ({ps_l:.2f}-{ps_u:.2f}), chi2 P={chi2_1_p(chi2_2x2(111,69,123,57)):.4f}",
         "leading_digit_typo", "yes", "Exact 0.75->1.75 leading-digit typo; CI matches raw Table 2"],
        ["P4-T4-R20A", "PMC8695657.1", "Table 4 / Abstract", "R20 C5:C6", "Paternal smoking adjusted OR",
         "repeated in Abstract as higher odds", "aOR=1.44 (0.22-0.86), p=0.02", f"geom={gm_pa:.3f}, Wald P={wp_pa:.4f}",
         "direction_reversal_typo", "yes", "Exact 0.44->1.44 leading-digit typo; Abstract reverses protective CI direction (<1.0)"],
        ["P4-T4-R16A", "PMC8695657.1", "Table 4", "R16 C5:C6", "Sibling asthma adjusted OR",
         "T2: 61/119 vs 73/107", "aOR=1.26 (0.72-1.34), p=0.99", f"geom={gm_sa:.3f}, Wald P={wp_sa:.4f}",
         "ci_mismatch", "minor", "CI spans 1.0 (geom=0.982), matching p=0.99 rather than OR=1.26"],
        ["P4-T4-R18U", "PMC8695657.1", "Table 4", "R18 C3", "Maternal asthma unadjusted OR",
         "T2: 85/95 vs 65/115", "OR=0.63 (0.41-0.96), p=0.03", f"crude OR={ma_o:.3f}; 1/OR={1/ma_o:.3f} ({1/ma_u:.2f}-{1/ma_l:.2f})",
         "reference_category_flip", "minor", "Reciprocal of raw Table 2 OR (same flip pattern in Abstract excl BF: OR=1.85 vs 0.44)"],
        ["P4-T3-BF", "PMC8695657.1", "Table 3", "R3:R4", "Exclusive breastfeeding row sums",
         "90+125 and 90+55", "Total Yes=208, No=138 (sum=346)", f"actual sums 215 and 145 (total=360); crude OR={eb_o:.3f} ({eb_l:.2f}-{eb_u:.2f})",
         "row_sum_mismatch", "minor", "14 observations omitted from printed Total column"],
    ])
    # 5. PMC8909487
    ts_bl, df_bl, ps_bl = student_t(10.4, 3.4, 12, 21.9, 2.8, 40)
    tw_bl, dfw_bl, pw_bl = welch_t(10.4, 3.4, 12, 21.9, 2.8, 40)
    rows.extend([
        ["P5-T3-R38", "PMC8909487.1", "Table 3", "R38 C4", "Baseline ACT score p-value",
         "10.4 (SD 3.4, n=12) vs 21.9 (SD 2.8, n=40)", "p=1.69", f"stud t={ts_bl:.2f} (df={df_bl}, P={ps_bl:.2e}); welch t={tw_bl:.2f} (df={dfw_bl:.1f}, P={pw_bl:.2e})",
         "impossible_p_lost_exponent", "yes", "P>1.0 mathematically impossible; consistent with dropped scientific-notation exponent (e.g. 1.69e-xx)"],
        ["P5-ABS-PCT", "PMC8909487.1", "Abstract / Results", "text", "Cohort denominators (N=54 vs 52)",
         "31 controlled; 13 LTFU", "73% controlled; 25% LTFU", f"31/54={31/54*100:.1f}%, 31/42={31/42*100:.1f}%; 13/54={13/54*100:.1f}%, 13/52={13/52*100:.1f}%",
         "denominator_mismatch", "minor", "Table 1 ICS sums to 53; Table 3 sums to 52 (missing 2 of 54)"],
    ])
    # 6. PMC9911831
    for rw, lbl, m1, s1, m2, s2, tr, pr in PMC9911831_T4:
        ts, _, ps = student_t(m1, s1, 36, m2, s2, 24)
        tw, dfw, pw = welch_t(m1, s1, 36, m2, s2, 24)
        p_t58 = t_p2(tr, 58)
        if rw == "R10":
            st = "t_p_impossible"
            aff = "yes"
            nt = f"Normal 2-sided limit >= {norm_p2(tr):.4f}; stud(36,24) P={ps:.4f} (NS), yet prose states O3 increased significantly"
        elif rw == "R6":
            st = "t_vs_means_sd_mismatch"
            aff = "yes"
            nt = f"stud(36,24) t={ts:.3f} (P={ps:.4f}) vs printed t=2.424 (sign flip and magnitude mismatch; t@df58={p_t58:.4f})"
        elif rw in ("R4", "R5", "R9"):
            st = "minor_t_p_gap"
            aff = "minor"
            nt = f"t_rep@df58={p_t58:.4f} vs printed P={pr:.3f}"
        else:
            st = "consistent"
            aff = "no"
            nt = f"df58={p_t58:.4f}, stud(36,24)={ts:.3f}, welch={tw:.3f} (SO2 matches Welch)"
        rows.append([
            f"P6-T4-{rw}", "PMC9911831.1", "Table 4", f"{rw} C2:C5", lbl,
            f"{m1}+/-{s1} (36m) vs {m2}+/-{s2} (24m)", f"t={tr:.3f}, P={pr:.3f}",
            f"stud t={ts:.3f} (P={ps:.4f}); welch t={tw:.3f} (P={pw:.4f})",
            st, aff, nt,
        ])
    return rows


def build_alt_explanations():
    shift_matches = 0
    pairs = []
    for i in range(1, len(PMC11353067_T4_CHARGES)):
        prev_r = PMC11353067_T4_CHARGES[i - 1]
        cur_r = PMC11353067_T4_CHARGES[i]
        prev_sym = 2.0 * prev_r[2] - prev_r[4]
        if abs(cur_r[3] - prev_sym) <= 0.05:
            shift_matches += 1
        pairs.append(f"{cur_r[0]}:{cur_r[3]:.2f}~{prev_r[0]}_sym={prev_sym:.2f}")
    rows = [
        ["ALT-P1-T2", "PMC11353067.1", "Table 2 R11 (Hispanic)", "Compare with R13 (Allergic rhinitis) and R10 (AA)",
         "R11=0.54 (0.25-1.17), p=0.001", "R13=0.54 (0.25-1.17), p=0.11; R10 p=0.001",
         "row_copy_supported", "Exact match of OR and CI to R13 and p to R10; CI Wald P=0.1185 matches R13"],
        ["ALT-P1-T4", "PMC11353067.1", "Table 4 C4 (Charges LL)", "Test 1-row downward shift using symmetric 2*est-UL",
         f"{shift_matches}/{len(PMC11353067_T4_CHARGES)-1} adjacent rows match within +/-0.05",
         f"R19 OSA sym_LL={2*10479.49-10848.08:.1f} vs Abstract 10110",
         "shift_confirmed", "; ".join(pairs[:5]) + " ..."],
        ["ALT-P2-R7", "PMC7058133.1", "Table 4 R7 (River water)", "Amemiya probit-to-logit scaling exp(c*b) across 13 rows",
         f"R7 ln(OR)/b={math.log(1.565)/0.352:.3f}; ln(geom)/b={math.log(math.sqrt(0.308*1.039))/0.352:.3f}",
         "12/13 sibling rows have c in [1.515, 1.833]; Table 3 r(Ast,Wq)=-0.07",
         "sign_plus_digit_mismatch", "Both leading digit (1.565 vs 0.566) and sign of b diverge from CI (0.308-1.039) and Table 3 r=-0.07"],
        ["ALT-P3-R4", "PMC7496314.1", "Table 2 R4 (2/70, 19%)", "Test 2/70 vs 13/70 via Fisher exact vs printed P=0.58",
         f"2/29 vs 2/70: Fisher P={fisher2(2,27,2,68):.4f}",
         f"2/29 vs 13/70: Fisher P={fisher2(2,27,13,57):.4f}",
         "percent_copy_confirmed", "Printed P=0.58 matches 2/70 (not 13/70), confirming 19% was copied from R2 (14/72=19.44%)"],
        ["ALT-P4-U", "PMC8695657.1", "Table 4 R20 unadj (1.75)", "Compare to raw Table 2 2x2 (111/69 vs 123/57)",
         f"raw OR={or_2x2(111,69,123,57)[0]:.3f} (0.48-1.15), P={chi2_1_p(chi2_2x2(111,69,123,57)):.4f}",
         "printed 1.75 (0.48-1.15), p=0.19",
         "leading_digit_typo_confirmed", "0.75->1.75 matches exact CI and p-value"],
        ["ALT-P4-A", "PMC8695657.1", "Table 4 R20 adj (1.44)", "Test geometric mean and Wald P of CI (0.22-0.86)",
         f"geom={math.sqrt(0.22*0.86):.3f}, Wald P={wald_ci_stats(0.22,0.86)[3]:.4f}",
         "printed 1.44 (0.22-0.86), p=0.02 (repeated in Abstract)",
         "leading_digit_typo_reverses_claim", "0.44->1.44 reverses protective association (<1.0) into stated risk factor (>1.0)"],
        ["ALT-P5-BL", "PMC8909487.1", "Table 3 R38 (p=1.69)", "Student and Welch t on 10.4+/-3.4 (n=12) vs 21.9+/-2.8 (n=40)",
         f"stud t={student_t(10.4,3.4,12,21.9,2.8,40)[0]:.2f}, P={student_t(10.4,3.4,12,21.9,2.8,40)[2]:.2e}",
         f"welch t={welch_t(10.4,3.4,12,21.9,2.8,40)[0]:.2f}, P={welch_t(10.4,3.4,12,21.9,2.8,40)[2]:.2e}",
         "lost_exponent_supported", "Consistent with dropped scientific-notation exponent (e.g. 1.69e-xx from nonparametric test); baseline ACT clearly differs"],
        ["ALT-P6-O3", "PMC9911831.1", "Table 4 R10 (O3)", "Student/Welch t for 36m vs 24m (df=58) and asymptotic z",
         f"z2s={norm_p2(-1.191):.4f}, df58={t_p2(-1.191,58):.4f}",
         f"stud(36,24)={student_t(129.58,48.44,36,144.04,42.30,24)[2]:.4f}; welch={welch_t(129.58,48.44,36,144.04,42.30,24)[2]:.4f}",
         "impossible_p_for_t", "No finite or infinite df yields P=0.039 from t=-1.191 (2-sided >= 0.2337; 1-sided >= 0.1168)"],
        ["ALT-P6-WIND", "PMC9911831.1", "Table 4 R6 (Wind)", "Student/Welch t for 36m vs 24m (df=58)",
         f"stud(36,24) t={student_t(2.57,0.31,36,2.67,0.39,24)[0]:.3f}, P={student_t(2.57,0.31,36,2.67,0.39,24)[2]:.4f}",
         f"printed t=2.424, P=0.059 (t@df58={t_p2(2.424,58):.4f})",
         "sign_and_p_mismatch", "2.57 < 2.67 gives negative t, not +2.424"],
    ]
    return rows


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Generate direct-asthma-yes-2 CSV outputs.")
    parser.add_argument("--out", default=".", help="Output directory.")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)

    tc = build_table_checks()
    ae = build_alt_explanations()
    write_csv(
        os.path.join(args.out, "table_checks.csv"),
        ["check_id", "source_id", "table_or_section", "locator", "variable", "printed_summary", "reported_stat", "recomputed_stat", "status", "affects_reported_value", "notes"],
        tc,
    )
    write_csv(
        os.path.join(args.out, "alternative_explanations.csv"),
        ["alt_id", "source_id", "target", "hypothesis", "primary_calc", "comparison_calc", "assessment", "explanation"],
        ae,
    )
    write_csv(
        os.path.join(args.out, "notices_and_citations.csv"),
        ["row_type", "target_pmcid", "pmid", "pmcid", "doi", "year", "journal", "title", "pubmed_http", "crossref_http", "openalex_http", "fulltext_status", "notices_count", "is_retracted", "ref_or_counts", "repeats_flagged_claim", "notes"],
        NOTICES_AND_CITATIONS,
    )
    print(f"Wrote table_checks.csv ({len(tc)} rows), alternative_explanations.csv ({len(ae)} rows), notices_and_citations.csv ({len(NOTICES_AND_CITATIONS)} rows)")


if __name__ == "__main__":
    main()
