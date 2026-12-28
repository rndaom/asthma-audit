#!/usr/bin/env python3
"""Reproducible verification script for direct-asthma-yes-1 follow-up checks.

Covers four open-access articles from fulltext adjudications:
  - PMC7651839.1  (PMID:33154029, DOI:10.1183/13993003.03142-2020)
  - PMC8893278.1  (PMID:35252385, DOI:10.3389/fcvm.2022.797623)
  - PMC8763256.1  (PMID:35046669, DOI:10.2147/JAA.S345427)
  - PMC12183960.1 (PMID:40552234, DOI:10.3389/fpubh.2025.1615521)

All primary table values, prose values, SHA-256 digests, and public
notice/citation snapshots (accessed 2026-12-28) are embedded below so the
script runs with Python 3 stdlib only and without any external files,
scratch cache, or .local/ directory.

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
T95_DF128 = 1.978670849724096


# ---------------------------------------------------------------------------
# Pure Python 3 stdlib statistical helpers
# ---------------------------------------------------------------------------

def z_p2(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def log_ci_stats(est: float, lo: float, hi: float) -> tuple[float, float, float, float, bool]:
    geom = math.sqrt(lo * hi)
    asym = abs(math.log((est * est) / (lo * hi)))
    se_log = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
    p_geom = z_p2(math.log(geom) / se_log)
    ok = lo <= est <= hi and lo <= hi
    return geom, asym, se_log, p_geom, ok


def or_2x2(a: int, n1: int, c: int, n2: int) -> tuple[float, float, float, float]:
    b, d = n1 - a, n2 - c
    o = (a * d) / (b * c)
    se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
    return o, math.exp(math.log(o) - Z95 * se), math.exp(math.log(o) + Z95 * se), se


# ---------------------------------------------------------------------------
# Embedded source data (extracted from verified .1.xml & supplements, 2026-12-28)
# ---------------------------------------------------------------------------

META = {
    "PMC7651839": ("33154029", "10.1183/13993003.03142-2020", "8b4d34efba97839e692a0e10878865feddf875a0902bcdb1e60ea849af656da4"),
    "PMC8893278": ("35252385", "10.3389/fcvm.2022.797623", "3032fe3d67c60c9165b10a183c6dd020303f0116ba0ac8ecfe07350e60d46a05"),
    "PMC8763256": ("35046669", "10.2147/JAA.S345427", "135670151c04e49deb880994b4a5012be4ec4a3553bb863a9e3f77dd98ae83a7"),
    "PMC12183960": ("40552234", "10.3389/fpubh.2025.1615521", "d98b29f2a485b4caf2d133e4986fd409adc3102c2b9bf2d5dfec2a389d67b39c"),
}

PMC7651839_T1_ORS = [
    ("Arterial hypertension", 0.39, 0.24, 2.02, 1.78, 2.30),
    ("Dyslipidaemia", 0.26, 0.17, 1.72, 1.49, 1.98),
    ("Diabetes mellitus", 0.16, 0.10, 1.72, 1.45, 2.03),
    ("Obesity", 0.13, 0.10, 1.35, 1.12, 1.62),
    ("Rhinitis", 0.17, 0.33, 0.42, 0.35, 0.49),
    ("Eczema", 0.01, 0.07, 0.50, 0.40, 0.76),
    ("Tobacco use", 0.11, 0.09, 1.25, 1.03, 1.53),
]

PMC8763256_T8 = [
    ("Duration of asthma (year)", 1.62, 1.02, 2.58, "0.01"),
    ("Duration of misdiagnosis (year)", 0.43, 0.65, 3.42, "0.01"),
    ("Mucus plugs, n (%)", 2.20, 0.31, 15.65, "0.04"),
    ("FEV1%", 0.52, 0.21, 3.04, "0.03"),
    ("FEV1/FVC", 1.85, 1.87, 65.87, "0.04"),
]

# OLS refit results from PMC12183960.1/Table_1.xlsx (n=138 complete rows; R140-R141 South Kazakhstan 2018-2019 are N/A)
# Verified directly via normal equations in Python stdlib: (b, se, t, p, lo_t95, hi_t95)
PMC12183960_T5_GINI_OLS = (1.675, 0.319, 5.25, 6.048e-07, 1.044, 2.306)
PMC12183960_T4_GINI_OLS = (0.153, 0.249, 0.61, 0.5406, -0.340, 0.646)

CITING_PAPERS = [
    ('PMC7651839', '33007104', 'PMC7590402', '10.1111/add.15276', '2021', 'Addiction', 'The association of smoking status with SARS-CoV-2 infection, hospitalization and mortality from COVID-19: a living ra...', 'HTTP 200', 'add15276-bib-0238', 0, 'no_inline_xref_in_body', 'Ref add15276-bib-0238 in bibliography; no inline body xref'),
    ('PMC7651839', '33053774', 'PMC7600734', '10.3390/jcm9103259', '2020', 'J Clin Med', 'Characteristics and Prognosis of COVID-19 in Patients with COPD.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33493416', 'PMC8017581', '10.1164/rccm.202008-3266OC', '2021', 'Am J Respir Crit Care Med', 'Asthma in Adult Patients with COVID-19. Prevalence and Risk of Severe Disease.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33556287', 'PMC8022341', '10.1080/02770903.2021.1888116', '2022', 'J Asthma', 'Asthma and risk of infection, hospitalization, ICU admission and mortality from COVID-19: Systematic review and meta-...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33728484', 'PMC7962927', '10.1007/s00281-021-00850-3', '2021', 'Semin Immunopathol', 'Eosinophils and COVID-19: diagnosis, prognosis, and vaccination strategies.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33812494', 'PMC8016404', '10.1016/S2213-2600(21)00095-3', '2021', 'Lancet Respir Med', 'Association between pre-existing respiratory disease and its treatment, and severe COVID-19: a population cohort study.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33849359', 'PMC8095159', '10.1080/14737159.2021.1917998', '2021', 'Expert Rev Mol Diagn', 'The importance of genomic analysis in cracking the coronavirus pandemic.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33888524', 'PMC8061231', '10.1183/13993003.04125-2020', '2021', 'Eur Respir J', 'Interstitial lung disease increases susceptibility to and severity of COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33936084', 'PMC8082137', '10.3389/fimmu.2021.656362', '2021', 'Front Immunol', 'How to Manage COVID-19 Vaccination in Immune-Mediated Inflammatory Diseases: An Expert Opinion by IMIDs Study Group.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33989164', 'PMC8190644', '10.2196/29405', '2021', 'J Med Internet Res', "Authors' Reply to: Minimizing Selection and Classification Biases Comment on 'Clinical Characteristics and Prognostic...", 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '33996694', 'PMC8116485', '10.3389/fped.2021.661206', '2021', 'Front Pediatr', 'An Overview of Asthma and COVID-19: Protective Factors Against SARS-COV-2 in Pediatric Patients.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34016619', 'PMC8135927', '10.1183/13993003.04474-2020', '2021', 'Eur Respir J', 'Chronic respiratory diseases are predictors of severe outcome in COVID-19 hospitalised patients: a nationwide study.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34107117', 'PMC8236934', '10.1111/ijcp.14461', '2021', 'Int J Clin Pract', 'The boundaries between survival and nonsurvival at COVID-19: Experience of tertiary care pandemic hospital.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34113088', 'PMC8184145', '10.2147/COPD.S312493', '2021', 'Int J Chron Obstruct Pulmon Dis', 'Characterization of COPD Admissions During the First COVID-19 Outbreak.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34126579', 'PMC8184356', '10.1016/j.rmed.2021.106495', '2021', 'Respir Med', 'Symptoms in patients with asthma infected by SARS-CoV-2.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34144110', 'PMC8205279', '10.1016/j.jaci.2021.06.006', '2021', 'J Allergy Clin Immunol', 'COVID-19 risk and outcomes in adult asthmatic patients treated with biologics or systemic corticosteroids: Nationwide...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34261543', 'PMC8279806', '10.1186/s40733-021-00075-z', '2021', 'Asthma Res Pract', 'Asthma and COVID-19: a dangerous liaison?', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34297002', 'PMC8367121', '10.2196/20492', '2021', 'JMIR Med Inform', 'Assessing the Performance of Clinical Natural Language Processing Systems: Development of an Evaluation Methodology.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34335580', 'PMC8320593', '10.3389/fimmu.2021.678661', '2021', 'Front Immunol', 'Chronic Obstructive Pulmonary Disease Patients Have Increased Levels of Plasma Inflammatory Mediators Reported Upregu...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34362608', 'PMC8330974', '10.1016/j.rmr.2021.07.003', '2021', 'Rev Mal Respir', '[COVID-19 vaccination in patients suffering from respiratory diseases. Update of 25th June 2021].', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34367380', 'PMC8329620', '10.1007/s13167-021-00249-y', '2021', 'EPMA J', 'Targeting phytoprotection in the COVID-19-induced lung damage and associated systemic effects-the evidence-based 3PM ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34416191', 'PMC8372501', '10.1016/S2213-2600(21)00286-1', '2021', 'Lancet Respir Med', 'The long-term sequelae of COVID-19: an international consensus on research priorities for patients with pre-existing ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34451978', 'PMC8402597', '10.3390/vaccines9080853', '2021', 'Vaccines (Basel)', 'COVID-19 Vaccination in Patients with Severe Asthma on Biologic Treatment: Safety, Tolerability, and Impact on Diseas...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34479095', 'PMC8393515', '10.1016/j.clinimag.2021.08.019', '2021', 'Clin Imaging', 'Evaluating current chest imaging practices of pediatric patients with COVID-19: A retrospective analysis.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34576095', 'PMC8471251', '10.3390/ijms22189924', '2021', 'Int J Mol Sci', 'Titanium Dioxide Nanoparticles Exacerbate Allergic Airway Inflammation via TXNIP Upregulation in a Mouse Model of Ast...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34623194', 'PMC8512278', '10.1177/17534666211049738', '2021', 'Ther Adv Respir Dis', 'Severe COVID-19 among patients with asthma and COPD: a report from the Swedish National Airway Register.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34629628', 'PMC7927575', '10.1016/j.arbres.2021.02.006', '2021', 'Arch Bronconeumol', 'Impact of COVID-19 on the Most Frequent Middle and Lower Obstructive Airway Diseases/Syndromes in Adult Population.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34657266', 'PMC8520500', '10.1007/s11739-021-02868-9', '2022', 'Intern Emerg Med', 'Asthma in patients admitted to emergency department for COVID-19: prevalence and risk of hospitalization.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34719394', 'PMC8557959', '10.1186/s12948-021-00159-4', '2021', 'Clin Mol Allergy', 'The potential protective role of corticosteroid therapy in patients with asthma and COPD against COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34842592', 'PMC9431895', '10.23750/abm.v92iS7.12402', '2021', 'Acta Biomed', 'Allergy and COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34868511', 'PMC8639242', '10.1155/2021/2192913', '2021', 'J Healthc Eng', 'Research and Development of an IoT-Based Remote Asthma Patient Monitoring System.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34902258', 'PMC9240101', '10.1080/02770903.2021.2018703', '2022', 'J Asthma', 'Clinical outcomes among hospitalized US adults with asthma or chronic obstructive pulmonary disease, with or without ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34911694', 'PMC8674937', '10.1183/16000617.0152-2021', '2021', 'Eur Respir Rev', 'Asthma and COVID-19: an update.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34922224', 'PMC8653412', '10.1016/j.jiph.2021.12.003', '2022', 'J Infect Public Health', 'The effects of the antecedent use of inhaled steroid on the clinical course of COVID-19: A retrospective study of ast...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34924762', 'PMC8672491', '10.2147/JAA.S337518', '2021', 'J Asthma Allergy', 'An Analysis of Demographics and Inhaled Corticosteroid Use on COVID-19 Outcomes Among Hospitalized Adult Asthmatics: ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34926333', 'PMC8675091', '10.2147/ITT.S342636', '2021', 'Immunotargets Ther', 'Understanding and Managing Severe Asthma in the Context of COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34945846', 'PMC8708521', '10.3390/jpm11121374', '2021', 'J Pers Med', 'Unraveling the Relationship of Asthma and COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '34960253', 'PMC8708837', '10.3390/vaccines9121507', '2021', 'Vaccines (Basel)', 'Promising Expectations for Pneumococcal Vaccination during COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35033701', 'PMC8757367', '10.1016/j.jaip.2021.12.034', '2022', 'J Allergy Clin Immunol Pract', 'Eosinophilia Is Associated with Improved COVID-19 Outcomes in Inhaled Corticosteroid-Treated Patients.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35084258', 'PMC8795755', '10.1177/00368504221074574', '2022', 'Sci Prog', 'Use of N-Acetylcysteine at high doses as an oral treatment for patients hospitalized with COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35103205', 'PMC8783696', '10.7759/cureus.20644', '2021', 'Cureus', 'COVID-19 in a Patient With Severe Eosinophilic Asthma on Benralizumab Therapy: A Case Report and Review of Literature.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35110197', 'PMC9450126', '10.5152/TurkThoracJ.2021.21097', '2022', 'Turk Thorac J', 'Coronavirus Disease 2019 in Patients with Asthma: Case Study from a Tertiary Center Regarding Their Phenotypes and Th...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35143527', 'PMC8830700', '10.1371/journal.pone.0263277', '2022', 'PLoS One', 'Assessment of medical management in Coronary Type 2 Diabetic patients with previous percutaneous coronary interventio...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35146925', 'PMC9060123', '10.1111/crj.13480', '2022', 'Clin Respir J', 'Asthma, from mild to severe, is an independent prognostic factor for mild to severe Coronavirus disease 2019 (COVID-19).', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35179507', 'PMC8900906', '10.2196/30345', '2022', 'JMIR Med Inform', 'Evaluation of Natural Language Processing for the Identification of Crohn Disease-Related Variables in Spanish Electr...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35205082', 'PMC8869171', '10.3390/biology11020215', '2022', 'Biology (Basel)', 'Elements and COVID-19: A Comprehensive Overview of Studies on Their Blood/Urinary Levels and Supplementation with an ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35228805', 'PMC8881918', '10.2147/JAA.S344934', '2022', 'J Asthma Allergy', 'COVID-19 Course in Allergic Asthma Patients: A Spanish Cohort Analysis.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35231915', 'PMC8985038', '10.1159/000518896', '2022', 'Respiration', 'Risk Assessment for Patients with Chronic Respiratory Conditions in the Context of the SARS-CoV-2 Pandemic Statement ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35248766', 'PMC8891145', '10.1016/j.jaip.2022.02.019', '2022', 'J Allergy Clin Immunol Pract', 'COVID-19 infection in hypereosinophilic syndrome: A survey-based analysis.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35501222', 'PMC9012323', '10.1016/j.arbres.2022.03.011', '2022', 'Arch Bronconeumol', 'Short and Long-Term Impact of COVID-19 Infection on Previous Respiratory Diseases.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35516702', 'PMC9067186', '10.4103/jfmpc.jfmpc_278_21', '2022', 'J Family Med Prim Care', 'Impact of age, gender and comorbidities affecting the severity of COVID-19 infection in Kashmir.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35571550', 'PMC9066077', '10.5415/apallergy.2022.12.e21', '2022', 'Asia Pac Allergy', 'Impact of asthma, chronic obstructive pulmonary disease (COPD), and asthma-COPD overlap on the prognosis of coronavir...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35651364', 'PMC9149383', '10.1183/23120541.00179-2022', '2022', 'ERJ Open Res', 'The polyhedric reality of the interaction between COVID-19, asthma and inhaled corticosteroids.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35662874', 'PMC9151523', '10.1016/j.waojou.2022.100656', '2022', 'World Allergy Organ J', 'Asthma and prognosis of coronavirus disease 2019.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35666117', 'PMC9494179', '10.23750/abm.v93iS3.13073', '2022', 'Acta Biomed', 'Safety of biological therapy in children and adolescents with severe asthma during the COVID-19 pandemic: a case series.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35747745', 'PMC9211747', '10.2147/JAA.S360985', '2022', 'J Asthma Allergy', 'Epidemiology, Healthcare Resource Utilization, and Mortality of Asthma and COPD in COVID-19: A Systematic Literature ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35752436', 'PMC9222651', '10.1016/j.jaip.2022.05.041', '2022', 'J Allergy Clin Immunol Pract', 'SARS-Cov-2 Infection in Severe Asthma Patients Treated With Biologics.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '35784256', 'PMC9244141', '10.3389/fpubh.2022.831189', '2022', 'Front Public Health', 'How Different Pre-existing Mental Disorders and Their Co-occurrence Affects COVID-19 Clinical Outcomes? A Real-World ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8893278', '35837610', 'PMC9273766', '10.3389/fcvm.2022.925211', '2022', 'Front Cardiovasc Med', 'Colchicine Is a Weapon for Managing the Heart Disease Among Interstitial Lung Disease With Viral Infection: Have We F...', 'HTTP 200', 'B41', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '35865312', 'PMC9294161', '10.3389/fendo.2022.936948', '2022', 'Front Endocrinol (Lausanne)', 'Associations Between Asthma and Polycystic Ovary Syndrome: Current Perspectives.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '35983066', 'PMC9379317', '10.3389/fimmu.2022.939127', '2022', 'Front Immunol', 'Clinical and immunological characteristics of Aspergillus fumigatus-sensitized asthma and allergic bronchopulmonary a...', 'HTTP 200', 'B7', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '35983537', 'PMC9379352', '10.1183/23120541.00141-2022', '2022', 'ERJ Open Res', 'Real-life burden of hospitalisations due to COPD exacerbations in Spain.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36105903', 'PMC9443068', '10.7759/cureus.28790', '2022', 'Cureus', 'The Incidence and Severity of COVID-19 in the Liverpool Severe Asthma Population Undergoing Biologic Therapy.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36186769', 'PMC9524244', '10.3389/fmed.2022.882665', '2022', 'Front Med (Lausanne)', 'Worsening of asthma control after COVID-19.', 'HTTP 200', 'B25', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '36211429', 'PMC9537444', '10.3389/fimmu.2022.988479', '2022', 'Front Immunol', 'Bioinformatics and systems-biology analysis to determine the effects of Coronavirus disease 2019 on patients with all...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36225210', 'PMC9523544', '10.12703/r/11-26', '2022', 'Fac Rev', 'Recent advances in understanding the role of eosinophils.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36229025', 'PMC9650355', '10.3345/cep.2022.00759', '2022', 'Clin Exp Pediatr', 'Management of patients with allergic diseases in the era of COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36254734', 'PMC9874824', '10.1002/ppul.26184', '2023', 'Pediatr Pulmonol', "Asthma as a comorbidity in COVID-19 pediatric ICU admissions in a large metropolitan children's hospital.", 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36294325', 'PMC9605132', '10.3390/jcm11206004', '2022', 'J Clin Med', 'Major Adverse Cardiovascular Events in Coronary Type 2 Diabetic Patients: Identification of Associated Factors Using ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36401303', 'PMC9673444', '10.1186/s40545-022-00475-3', '2022', 'J Pharm Policy Pract', 'How can artificial intelligence optimize value-based contracting?', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36450371', 'PMC9724831', '10.1183/16000617.0099-2022', '2022', 'Eur Respir Rev', 'Inhaled corticosteroids for the treatment of COVID-19.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36528110', 'PMC9749385', '10.1016/j.jaci.2022.12.800', '2023', 'J Allergy Clin Immunol', 'Treating asthma in the time of COVID.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '36601290', 'PMC9807121', '10.2147/JAA.S389985', '2022', 'J Asthma Allergy', 'The Difference in All-Cause Mortality Between Allergic Bronchopulmonary Aspergillosis with and without Chronic Obstru...', 'HTTP 200', 'cit0018', 2, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '36639403', 'PMC9839769', '10.1038/s41598-023-27863-2', '2023', 'Sci Rep', 'Symptoms timeline and outcomes in amyotrophic lateral sclerosis using artificial intelligence.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36644451', 'PMC9826982', '10.1016/j.waojou.2023.100741', '2023', 'World Allergy Organ J', 'Omalizumab may protect allergic patients against COVID-19: A systematic review.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36788605', 'PMC9927038', '10.1186/s12931-023-02363-z', '2023', 'Respir Res', 'Worsening of asthma control after recovery from mild to moderate COVID-19 in patients from Hong Kong.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '36836204', 'PMC9959732', '10.3390/jcm12041669', '2023', 'J Clin Med', 'Clinical Profile of Patients with Idiopathic Pulmonary Fibrosis in Real Life.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '36983549', 'PMC10052331', '10.3390/jof9030381', '2023', 'J Fungi (Basel)', 'Clinical Manifestations of Human Exposure to Fungi.', 'HTTP 200', 'B21-jof-09-00381', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '37085227', 'PMC9678841', '10.1016/j.ccm.2022.11.013', '2023', 'Clin Chest Med', 'COVID-19 in Patients with Chronic Lung Disease.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37093279', 'PMC10124688', '10.1007/s00508-023-02180-w', '2023', 'Wien Klin Wochenschr', 'Investigating the role of obstructive pulmonary diseases and eosinophil count at admission on all-cause mortality in ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37111418', 'PMC10146560', '10.3390/pathogens12040532', '2023', 'Pathogens', 'Coronavirus Disease 2019 and Primary Antibody Deficiencies. Comment on Milota et al. Clinical Outcome of Coronavirus ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37152228', 'PMC10158785', '10.1002/hsr2.1244', '2023', 'Health Sci Rep', 'Bibliometric analysis of the use of artificial intelligence in COVID-19 based on scientific studies.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37163179', 'PMC10164385', '10.2147/JAA.S404525', '2023', 'J Asthma Allergy', "The ATLAS ASMA Study: Assessing the Impact of Asthma on Patients' Life - The Spanish Patients' Perspective.", 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '37303384', 'PMC10250130', '10.7759/cureus.38778', '2023', 'Cureus', 'Allergic Bronchopulmonary Aspergillosis: A Case Report.', 'HTTP 200', 'REF3', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '37435548', 'PMC10331302', '10.1016/j.rmcr.2023.101887', '2023', 'Respir Med Case Rep', 'Lung cancer resembling allergic bronchopulmonary mycosis with an asthma-like presentation.', 'HTTP 200', 'bib4', 2, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '37440227', 'PMC10346130', '10.1001/jamanetworkopen.2023.23349', '2023', 'JAMA Netw Open', 'Clinical and Demographic Factors Associated With COVID-19, Severe COVID-19, and SARS-CoV-2 Infection in Adults: A Sec...', 'HTTP 200', 'zoi230691r23', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '37483265', 'PMC10359970', '10.1111/irv.13168', '2023', 'Influenza Other Respir Viruses', 'Severe forms of influenza infections admitted in intensive care units: Analysis of mortality factors.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37496585', 'PMC10369632', '10.1016/j.opresp.2022.100192', '2022', 'Open Respir Arch', '[Consensus document for severe asthma in adults. 2022 update].', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37496845', 'PMC10369638', '10.1016/j.opresp.2021.100130', '2021', 'Open Respir Arch', '[Referral Criteria in Asthma: A Need Reinforced by the Pandemic].', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37497203', 'PMC10368074', '10.1159/000528784', '2023', 'Kidney Dis (Basel)', 'Clinical Characteristics and Management of Patients with Secondary Hyperparathyroidism Undergoing Hemodialysis: A Fea...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37565045', 'PMC10411356', '10.5339/qmj.2023.15', '2023', 'Qatar Med J', 'Characteristics and outcomes of adult patients with asthma presenting with COVID-19: A comparative cohort study.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37581746', '', '10.1007/s12020-023-03482-9', '2024', 'Endocrine', 'Hyperthyroidism and cardiovascular disease: an association study using big data analytics.', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7651839', '37623441', 'PMC10455572', '10.3390/jpm13081190', '2023', 'J Pers Med', 'Longitudinal Analysis of Pulmonary Function Impairment One Year Post-COVID-19: A Single-Center Study.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37626764', 'PMC10452668', '10.3390/biomedicines11082268', '2023', 'Biomedicines', 'Post-COVID-19 Symptoms in Adults with Asthma-Systematic Review.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37627075', 'PMC10452602', '10.3390/cancers15164047', '2023', 'Cancers (Basel)', 'Real-World Evidence on the Clinical Characteristics and Management of Patients with Chronic Lymphocytic Leukemia in S...', 'HTTP 200', 'B35-cancers-15-04047', 2, 'no', "Cites EHRead® NLP method; 'mortality' mentions own CLL survival analysis"),
    ('PMC7651839', '37629262', 'PMC10456002', '10.3390/jcm12165218', '2023', 'J Clin Med', 'Impact of Advanced Age on the Incidence of Major Adverse Cardiovascular Events in Patients with Type 2 Diabetes Melli...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37886027', 'PMC10598226', '10.1016/j.opresp.2023.100277', '2023', 'Open Respir Arch', 'GEMA 5.3. Spanish Guideline on the Management of Asthma.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '37959184', 'PMC10650925', '10.3390/jcm12216718', '2023', 'J Clin Med', 'Primary Hyperparathyroidism and Cardiovascular Disease: An Association Study Using Clinical Natural Language Processi...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38020570', 'PMC10680029', '10.1183/23120541.00590-2023', '2023', 'ERJ Open Res', 'COVID-19 vaccination acceptance, safety and side-effects in European patients with severe asthma.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38026506', 'PMC10665685', '10.1016/j.jacig.2023.100181', '2024', 'J Allergy Clin Immunol Glob', 'Impact of COVID-19 pandemic on adults and children with atopic dermatitis and food allergy: Systematic review.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38027036', 'PMC10646298', '10.3389/fphar.2023.1204297', '2023', 'Front Pharmacol', 'Associations between COVID-19 outcomes and asthmatic patients with inhaled corticosteroid.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38138856', 'PMC10744898', '10.3390/jpm13121629', '2023', 'J Pers Med', 'Impact of the COVID-19 Pandemic on the Epidemiological Situation of Pulmonary Tuberculosis-Using Natural Language Pro...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38146537', 'PMC10749530', '10.1177/1759720X231220818', '2023', 'Ther Adv Musculoskelet Dis', 'Using natural language processing to explore characteristics and management of patients with axial spondyloarthritis ...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38204754', 'PMC10777727', '10.3389/fimmu.2023.1284047', '2023', 'Front Immunol', 'Allergic diseases aggravate the symptoms of SARS-CoV-2 infection in China.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38241229', 'PMC10798539', '10.1371/journal.pone.0295366', '2024', 'PLoS One', 'The influence of prior use of inhaled corticosteroids on COVID-19 outcomes: A systematic review and meta-analysis.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38375460', 'PMC10875260', '10.1016/j.jacig.2024.100219', '2024', 'J Allergy Clin Immunol Glob', 'Clinical features in patients with COVID-19 treated with biologics for severe asthma.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38640424', 'PMC11529202', '10.1080/15384101.2024.2340859', '2024', 'Cell Cycle', 'Discovery of common molecular signatures and drug repurposing for COVID-19/Asthma comorbidity: ACE2 and multi-partite...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38688547', 'PMC11147630', '10.4187/respcare.11850', '2024', 'Respir Care', 'Psychosocial Support in Pulmonary Rehabilitation.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '38796183', 'PMC11129039', '10.1136/rmdopen-2024-004302', '2024', 'RMD Open', 'Natural language processing to identify and characterize spondyloarthritis in clinical practice.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '38835831', 'PMC11149451', '10.1177/20499361241252537', '2024', 'Ther Adv Infect Dis', 'Distribution of Aspergillus species and risk factors for aspergillosis in mainland China: a systematic review.', 'HTTP 200', 'bibr96-20499361241252537', 0, 'no_inline_xref_in_body', 'Ref bibr96-20499361241252537 in bibliography; no inline body xref'),
    ('PMC7651839', '38932752', 'PMC11203787', '10.2147/JAA.S456145', '2024', 'J Asthma Allergy', 'Key Characteristics of Asthma Patients with COVID-19 Vary Substantially by Age.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '39015661', 'PMC11249838', '10.1183/20734735.0033-2024', '2024', 'Breathe (Sheff)', 'The role of radiological imaging in the management of severe and difficult-to-treat asthma.', 'HTTP 200', 'C45', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '39195750', 'PMC11359065', '10.3390/toxins16080340', '2024', 'Toxins (Basel)', 'Botulinum Toxin Type A (BoNT-A) Use for Post-Stroke Spasticity: A Multicenter Study Using Natural Language Processing...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '39276289', 'PMC12000191', '10.1007/s12094-024-03586-2', '2025', 'Clin Transl Oncol', 'Prediction model for major bleeding in anticoagulated patients with cancer-associated venous thromboembolism using ma...', 'HTTP 200', 'CR15', 4, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '39362667', 'PMC11602666', '10.1183/13993003.00803-2024', '2024', 'Eur Respir J', 'Fungal lung disease.', 'HTTP 200', 'C205', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '39497361', 'PMC11771646', '10.1097/CM9.0000000000003344', '2025', 'Chin Med J (Engl)', 'Revised clinical practice guidelines for allergic bronchopulmonary aspergillosis/mycosis: A detailed and comprehensiv...', 'HTTP 200', 'R9', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '39659481', 'PMC11629566', '10.1016/j.waojou.2024.100996', '2024', 'World Allergy Organ J', 'A multidimensional grading system for ABPA treatment escalation within the first year: The HEID score.', 'HTTP 200', 'bib30', 4, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '39682190', 'PMC11639754', '10.3390/cancers16234004', '2024', 'Cancers (Basel)', 'Real-World Evidence on Adverse Events and Healthcare Resource Utilization in Patients with Chronic Lymphocytic Leukae...', 'HTTP 200', 'B40-cancers-16-04004', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '39713012', 'PMC11658065', '10.1016/j.hctj.2023.100008', '2023', 'Health Care Transit', "Asthma patients' perspectives on telehealth in disease management: A focus group study.", 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '39737334', 'PMC11683200', '10.2147/JAA.S494250', '2024', 'J Asthma Allergy', 'Clinical Relevance of Elevated Serum Carcinoembryonic Antigen in Allergic Bronchopulmonary Aspergillosis/Mycosis: A M...', 'HTTP 200', 'cit0005', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '40065361', 'PMC11895152', '10.1186/s12931-025-03171-3', '2025', 'Respir Res', 'High level of initial Aspergillus fumigatus-specific IgE links increased risk of exacerbation in allergic bronchopulm...', 'HTTP 200', 'CR13', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '40149651', 'PMC11940151', '10.3390/biomedicines13030674', '2025', 'Biomedicines', 'Severe Asthma and Active SARS-CoV-2 Infection: Insights into Biologics.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '40226317', 'PMC11986719', '10.3389/fpubh.2025.1494463', '2025', 'Front Public Health', 'Trends of respiratory viruses and factors associated with severe acute respiratory infection in patients presenting a...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '40250996', 'PMC12433278', '10.1089/jamp.2025.0004', '2025', 'J Aerosol Med Pulm Drug Deliv', 'Association of Inhaled Corticosteroid Use with COVID-19 Severity and Hospitalization in Patients With and Without Res...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC7651839', '40357220', 'PMC12068313', '10.2147/JAA.S512175', '2025', 'J Asthma Allergy', 'Knowledge Mapping of COVID-19 and Asthma/Allergic Rhinitis: A Visual and Bibliometric Analysis.', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '40400979', 'PMC12090159', '10.21037/jtd-2024-2092', '2025', 'J Thorac Dis', 'The management of type 2 inflammatory respiratory diseases: a Chinese expert consensus [2024].', 'HTTP 200', 'r119', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '40486200', 'PMC12140996', '10.3389/fmed.2025.1557241', '2025', 'Front Med (Lausanne)', 'Clinical characteristics and risk factors analysis of allergic bronchopulmonary aspergillosis combined with bronchiec...', 'HTTP 200', 'B5', 3, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '40751367', 'PMC12666763', '10.1111/all.16687', '2025', 'Allergy', 'Fungal-Driven Airways Dis-Immunity From Asthma to Allergic Bronchopulmonary Aspergillosis: Dissecting Similarities an...', 'HTTP 200', 'all16687-bib-0030', 2, 'no', 'No flagged numbers in body citation context'),
    ('PMC12183960', '41424723', 'PMC12716145', '10.7717/peerj.20413', '2025', 'PeerJ', 'Diabetes and respiratory diseases as comorbid conditions in COVID-19 patients from Kazakhstan: a retrospective pilot ...', 'HTTP 200', 'ref-32', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '41492771', 'PMC12777823', '10.1080/07853890.2025.2612394', '2026', 'Ann Med', 'The association between different regimens of glucocorticoid and antifungal treatment with the prognosis of allergic ...', 'HTTP 200', 'CIT0020', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '41495401', '', '10.1038/s41591-025-04077-9', '2026', 'Nat Med', 'Global, regional, and national burden of chronic respiratory diseases and impact of the COVID-19 pandemic, 1990-2023:...', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC7651839', '41738365', 'PMC12933411', '10.1002/iid3.70386', '2026', 'Immun Inflamm Dis', 'Exacerbations and Management of Asthma in Viral Lower Respiratory Tract Infections: The Significance of Immunoglobuli...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '41796390', 'PMC13081546', '10.1186/s13223-026-01024-2', '2026', 'Allergy Asthma Clin Immunol', 'High total serum IgE level at diagnosis was associated with a progressive decline in lung function in asthmatic patie...', 'HTTP 200', 'CR41', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '42133179', '', '10.1007/s11033-026-11945-1', '2026', 'Mol Biol Rep', 'One health approach to management of antifungal resistance in allergic bronchopulmonary aspergillosis.', 'no_pmcid', '', 0, 'not_checked_no_pmcid', 'PubMed abstract checked (no flagged numbers); no PMCID'),
    ('PMC8763256', '42136879', 'PMC13170601', '10.2147/JAA.S605864', '2026', 'J Asthma Allergy', 'Identification of Misdiagnosis Factors in Allergic Bronchopulmonary Mycosis Using Explainable Machine Learning.', 'HTTP 200', 'cit0015', 2, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '42261548', 'PMC13242558', '10.7759/cureus.108457', '2026', 'Cureus', 'CT Findings of Asthma and Asthma-Mimicking Conditions.', 'HTTP 200', 'REF28', 1, 'no', 'No flagged numbers in body citation context'),
    ('PMC7651839', '42441711', 'PMC13361617', '10.2196/83598', '2026', 'JMIR Res Protoc', 'Toward a Better Paradigm for Head and Neck Cancer Treatment Applying AI (HNC-TACTIC): Protocol for an International C...', 'abstract_only_cap', '', 0, 'not_checked_cap', 'PubMed abstract checked (no flagged numbers); outside prioritized XML cap'),
    ('PMC8763256', '42675710', 'PMC13529180', '10.1097/MD.0000000000050224', '2026', 'Medicine (Baltimore)', 'Successful treatment of allergic bronchopulmonary aspergillosis using a combination of oral voriconazole and the bron...', 'HTTP 200', 'R3', 2, 'no', 'No flagged numbers in body citation context'),
    ('PMC8763256', '43093008', 'PMC13806780', '10.3390/pathogens15111103', '2026', 'Pathogens', 'The Infection and Coinfection of Clinical Aspergillus fumigatus and SARS-CoV-2.', 'HTTP 200', 'B33-pathogens-15-01103', 1, 'no', 'No flagged numbers in body citation context'),
]


def build_table_checks() -> list[list[str]]:
    out: list[list[str]] = []

    def add(pmcid: str, src: str, loc: str, item: str, printed: str, expected: str, computed: str, status: str, notes: str) -> None:
        pmid, doi, _ = META[pmcid]
        out.append([pmcid, pmid, doi, src, loc, item, printed, expected, computed, status, notes])

    # --- PMC7651839 ---
    o_mort, lo_mort, hi_mort, se_mort = or_2x2(23, 1006, 379, 70176)
    g_p, _, _, _, _ = log_ci_stats(2.29, 4.35, 6.66)
    g_t, _, _, _, _ = log_ci_stats(4.35, 2.84, 6.66)
    add(
        "PMC7651839", "PMC7651839.1.xml", "TABLE 4 (Mortality, r4c4)",
        "In-hospital mortality OR (95% CI)",
        "2.29 (4.35-6.66)",
        "4.35 (2.84-6.66) [Results prose]",
        f"geom(2.84,6.66)={g_t:.3f}; geom(4.35,6.66)={g_p:.3f}; crude(23/1006 vs 379/70176)={o_mort:.2f} ({lo_mort:.2f}-{hi_mort:.2f})",
        "column_shift_confirmed_by_prose",
        "Col 2 mortality 2.29% duplicated into OR; point estimate 4.35 placed in lower-CI slot; 2.84 dropped",
    )
    add(
        "PMC7651839", "PMC7651839.1.xml", "TABLE 4 vs Results (Age)",
        "Mean +/- SD age of deceased patients",
        "T4: 78+/-17 (COVID+) vs 76+/-17 (COVID-); prose: 76+/-12 vs 78+/-17",
        "consistent mean/SD between table and prose",
        "means swapped and COVID+ SD differs (12 vs 17)",
        "prose_table_mismatch",
        "Table 4 swaps age means and replaces COVID+ SD 12 with 17",
    )
    for lbl, p1, p2, o_pr, lo, hi in PMC7651839_T1_ORS:
        n1, n2 = round(p1 * 1006), round(p2 * 70176)
        o_c, _, _, _ = or_2x2(n1, 1006, n2, 70176)
        g, _, _, _, ok = log_ci_stats(o_pr, lo, hi)
        if lbl == "Eczema":
            st = "crude_or_mismatch"
            note = "1% vs 7% gives OR~0.13 vs printed 0.50 (0.40-0.76); OR=0.50 implies ~37/1006 (~3.7%, rounding to 4%)"
        else:
            st = "consistent"
            note = f"Rounded-% crude OR matches printed OR; geom={g:.2f}"
        add(
            "PMC7651839", "PMC7651839.1.xml", f"TABLE 1 ({lbl})",
            "OR (95% CI) vs rounded %",
            f"{p1*100:.0f}% vs {p2*100:.0f}%; OR={o_pr:.2f} ({lo:.2f}-{hi:.2f})",
            f"crude OR~{o_c:.2f}",
            f"diff={o_pr-o_c:+.2f}; geom={g:.2f}; ordered={ok}",
            st,
            note,
        )
    add(
        "PMC7651839", "PMC7651839.1.xml", "TABLE 1 (Tobacco use p-value)",
        "Formatting typo in p-value",
        "00.02",
        "0.02",
        "double leading zero",
        "formatting_note",
        "Typographical error; no numerical impact",
    )
    add(
        "PMC7651839", "PMC7651839.1.xml", "TABLE 1 vs TABLE 2 (Asthma+COVID-19, n=1006)",
        "Tobacco use, Dyslipidaemia, Diabetes %",
        "T1: Tobacco 11%, Dyslip 26%, DM 16%; T2: 7%, 27%, 15%",
        "consistent % for identical n=1,006 group",
        "deltas: Tobacco -4 pp, Dyslip +1 pp, DM -1 pp",
        "cross_table_pct_diff",
        "Same n=1,006 cohort shows different percentages across Tables 1 and 2",
    )
    add(
        "PMC7651839", "PMC7651839.1.xml", "TABLE 3 (ICS & biologic rows)",
        "Inequality symbol",
        "Asthma + <=1 ICS; Asthma + <=1 biologic",
        ">=1 ICS; >=1 biologic",
        "symbol reversal",
        "formatting_note",
        "Row labels print <=1 where text describes patients receiving at least one ICS/biologic",
    )

    # --- PMC8893278 ---
    g_l, asym_l, se_l, pg_l, ok_l = log_ci_stats(11.4, 0.45, 10.5)
    c_ir = (18.0 / 310.0) / (6.0 / 189.0)
    add(
        "PMC8893278", "PMC8893278.1.xml", "Table 5 (LABA >2,300 DDD, r6c9)",
        "Adjusted HR (95% CI)",
        "11.4 (0.45-10.5)",
        "est inside CI; geom=2.17",
        f"geom={g_l:.3f}; |ln|={asym_l:.3f}; crude_IR_ratio={c_ir:.2f}; Wald_P(geom)={pg_l:.4f}; ordered={ok_l}",
        "est_outside_ci",
        "aHR 11.4 exceeds UCI 10.5; Results prose & Table 6 classify >2,300 DDD as NOT associated with HDS (matching CI spanning 1.0)",
    )
    g_o, asym_o, _, _, _ = log_ci_stats(2.77, 1.44, 2.97)
    add(
        "PMC8893278", "PMC8893278.1.xml", "Table 5 (OSs Non-use, r28c9)",
        "Adjusted HR (95% CI)",
        "2.77 (1.44-2.97)***",
        f"geom={g_o:.3f}",
        f"|ln(est^2/(lo*hi))|={asym_o:.3f}",
        "high_ci_asymmetry",
        "Point estimate 2.77 lies sharply above geometric CI center 2.068",
    )
    add(
        "PMC8893278", "PMC8893278.1.xml", "Table 5 (LABA 416-2,300 DDD)",
        "CI punctuation typo",
        "18.7 (1.29,.272.7)*",
        "18.7 (1.29-272.7)*",
        f"geom={math.sqrt(1.29*272.7):.2f}",
        "formatting_note",
        "Extra period/comma in table cell; Results prose prints 1.29-272.7",
    )
    add(
        "PMC8893278", "PMC8893278.1.xml", "Table 5 (SAMA <=1.5 vs 1.6-5 DDD)",
        "Zero-event row shows adjusted HR",
        "<=1.5: 0 events, 0 PY, cHR='-', aHR=2.18 (1.17-4.09)***; 1.6-5: 52 events, aHR='-'",
        "aHR on 52-event row (1.6-5), '-' on 0-event row",
        "row shift of 1",
        "row_shifted_estimate",
        "Adjusted HR appears shifted up onto the 0-event/0-PY SAMA <=1.5 row",
    )
    add(
        "PMC8893278", "PMC8893278.1.xml", "Table 5 (LAMA 31-210 DDD)",
        "CI excludes 1.0 without significance mark",
        "2.97 (1.36, 6.51)",
        "p<0.05 (*)",
        f"Wald_P={z_p2(math.log(2.97)/((math.log(6.51)-math.log(1.36))/(2*Z95))):.4f}",
        "missing_asterisk",
        "Lower bound 1.36 > 1.0 (Wald P=0.006); Results prose classifies LAMA as NS at any dose",
    )
    add(
        "PMC8893278", "PMC8893278.1.xml", "Table 1 (PS Non-BCAS Female, n=1,118)",
        "Gender percentage sum",
        "Female 569 (60.9%); Male 549 (49.1%)",
        f"569/1118={100*569/1118:.2f}%",
        f"sum={60.9+49.1:.1f}%",
        "pct_sum_110_typo",
        "569/1118=50.89% printed as 60.9% (+10 pp typo)",
    )
    add(
        "PMC8893278", "PMC8893278.1.xml", "Table 1 (Age Mean [SD])",
        "Age SD plausibility",
        "Non-BCAS orig: 34.35 (49.6); BCAS: 54.92 (32.3)",
        "typical adult age SD ~15-20 yr",
        "mean - 1 SD = -15.25 yr",
        "anomalous_sd",
        "Unusually large SDs on age; possibly weighted/scaled or variance/IQ dispersion mislabel",
    )
    add(
        "PMC8893278", "PMC8893278.1.xml", "Table 4 (Alprazolam Recent 30-90 d)",
        "Extreme sparse-event aHR",
        "777.8 (1.34-451590.0)* (2 vs 4 events)",
        "stable Cox estimate",
        f"CI width ratio={451590.0/1.34:.0f}x",
        "sparse_separation_note",
        "Quasi-complete separation with 2 vs 4 events yields unstable adjusted HR",
    )
    add(
        "PMC8893278", "PMC8893278.1.xml", "Results prose vs Table 3 (LABAs)",
        "Quoted 95% CI upper bound",
        "prose: 2.36 (1.25-4.33); Table 3: 2.36 (1.25-4.43)*",
        "consistent CI across Table 3 and prose",
        f"geom(1.25,4.43)={math.sqrt(1.25*4.43):.3f}; geom(1.25,4.33)={math.sqrt(1.25*4.33):.3f}",
        "minor_prose_table_diff",
        "Table 3 CI is log-symmetric around 2.36",
    )

    # --- PMC8763256 ---
    for lbl, o, lo, hi, pr in PMC8763256_T8:
        g, asym, se_w, pg, ok = log_ci_stats(o, lo, hi)
        po = z_p2(math.log(o) / se_w)
        if not ok:
            st = "est_outside_ci"
        elif lo < 1.0 < hi and float(pr) < 0.05:
            st = "ci_spans_null_p_sig"
        else:
            st = "p_ci_mismatch"
        add(
            "PMC8763256", "PMC8763256.1.xml", f"Table 8 ({lbl})",
            "Multivariate OR (95% CI) & P",
            f"{o:.2f} ({lo:.2f}-{hi:.2f}), P={pr}",
            "est inside CI; Wald P matching printed P",
            f"geom={g:.3f}; 1/OR={1/o:.2f}; Wald_P(OR)={po:.4f}; Wald_P(geom)={pg:.4f}; ordered={ok}",
            st,
            "All 5 Table 8 rows fail internal consistency between OR, 95% CI, and/or P-value",
        )
    add(
        "PMC8763256", "PMC8763256.1.xml", "Table 1 vs Table 3 (Coexisting Asthma)",
        "Total asthma count across N=232",
        "T1: 180 (77.61%); T3: 126+93=219 (94.4%)",
        "consistent count across same N=232",
        "delta=+39 patients",
        "cross_table_count_mismatch",
        "Table 5 states 180 with asthma + 13 without (39 unknown); Table 3 sums to 219",
    )
    add(
        "PMC8763256", "PMC8763256.1.xml", "Table 1 (Smoking, n=232)",
        "Percentage check",
        "53 (23.27%)",
        f"53/232={100*53/232:.2f}%",
        "54/232=23.28%",
        "minor_pct_diff",
        "53/232 gives 22.84%, not 23.27%",
    )
    add(
        "PMC8763256", "PMC8763256.1.xml", "Table 2 vs Results (Pneumonia)",
        "Misdiagnosis count and % (n=132)",
        "T2: 36 (27.27%); prose: 34 (25.76%)",
        "consistent count",
        "delta=-2 cases",
        "prose_table_mismatch",
        "Table 2 sums to 132 (54+36+19+12+8+3); prose writes 34",
    )
    add(
        "PMC8763256", "PMC8763256.1.xml", "Table 1 vs Table 3 (Eosinophil)",
        "Mean total eosinophil count (x10^9/L)",
        "T1: 0.63+/-0.12; T3: 0.89+/-0.23 (n=132), 1.34+/-0.21 (n=100)",
        f"pooled T3 mean={(132*0.89+100*1.34)/232:.3f}",
        "delta=-0.454 vs T3 pooled",
        "cross_table_mean_mismatch",
        "Table 1 overall mean 0.63 lies below both subgroup means in Table 3",
    )
    add(
        "PMC8763256", "PMC8763256.1.xml", "Table 4 (ABPA-CB Sp-IgE Grade 1-2, n=174)",
        "Percentage sum",
        "29 (26.7%), 116 (66.7%), 29 (16.7%)",
        f"29/174={100*29/174:.2f}%",
        f"sum={26.7+66.7+16.7:.1f}%",
        "pct_sum_110_typo",
        "29/174=16.67% printed as 26.7% (+10 pp typo)",
    )
    add(
        "PMC8763256", "PMC8763256.1.xml", "Table 7 (Mucus plugs duplicated)",
        "Two different Mucus plugs rows in same table",
        "r4: 33 (44.00%) vs 20 (25.31%); r10 (HRCT): 37 (49.33%) vs 19 (24.05%)",
        "single consistent count across n=154",
        "sums: 53 vs 56",
        "intra_table_duplicate_mismatch",
        "Same table reports two distinct counts for mucus plugs (53 vs 56)",
    )

    # --- PMC12183960 ---
    b5, se5, t5, p5, lo5, hi5 = PMC12183960_T5_GINI_OLS
    add(
        "PMC12183960", "PMC12183960.1.xml + Table_1.xlsx", "Table 5 (LN[Gini], r2c2)",
        "Linear regression coef, SE, 95% CI, P",
        "1.675, 95% CI [-0.84; -0.46], SE=0.32, P<0.001",
        f"OLS refit (n=138): b={b5:.3f}, SE={se5:.3f}, CI=[{lo5:.2f}; {hi5:.2f}], p={p5:.2e}",
        f"t={t5:.2f}; copied CI matches Table 4 r1 LN(GRP per capita) [-0.84; -0.46]",
        "copied_ci_confirmed_by_ols_refit",
        "Raw panel data (Table_1.xlsx, n=138 complete rows) reproduces b=1.675, SE=0.319, P<0.001 exactly; only 95% CI was copied from Table 4 r1",
    )
    b4, se4, t4, p4, lo4, hi4 = PMC12183960_T4_GINI_OLS
    add(
        "PMC12183960", "PMC12183960.1.xml + Table_1.xlsx", "Table 4 (LN[Gini], r3)",
        "Linear regression coef, SE, 95% CI, P",
        "0.12, 95% CI [-0.36; 0.61], SE=0.25, P<0.001",
        f"z=0.12/0.25=0.48 -> P={z_p2(0.12/0.25):.4f}; OLS (n=138): b={b4:.3f}, SE={se4:.3f}, p={p4:.4f}",
        "CI crosses 0 widely",
        "p_ci_mismatch",
        "Printed P<0.001 matches neighbor LN(GRP per capita) row above, not LN(Gini)",
    )
    return out


def build_alternative_explanations() -> list[list[str]]:
    out: list[list[str]] = []

    def add(pmcid: str, fid: str, loc: str, hyp: str, formula: str, key_stat: str, comp: str, err_or_p: str, assess: str, notes: str) -> None:
        out.append([pmcid, fid, loc, hyp, formula, key_stat, comp, err_or_p, assess, notes])

    # PMC7651839
    o_m, lo_m, hi_m, _ = or_2x2(23, 1006, 379, 70176)
    add("PMC7651839", "t4_mortality_or", "TABLE 4 r4c4", "Printed 2.29 (4.35-6.66) is true OR/CI", "geom(4.35, 6.66)", "geom=5.382", "printed OR=2.29", "outside CI", "rejected", "2.29 duplicates col 2 mortality %")
    add("PMC7651839", "t4_mortality_or", "TABLE 4 r4c4", "Column shift from Results prose 4.35 (2.84-6.66)", "geom(2.84, 6.66)", f"geom={math.sqrt(2.84*6.66):.3f}", "prose OR=4.35", f"crude OR={o_m:.2f} ({lo_m:.2f}-{hi_m:.2f})", "supported", "Exact match to Results prose and unadjusted 2x2 OR from 2.29% vs 0.54%")

    # PMC8893278
    add("PMC8893278", "t5_laba_2300", "Table 5 r6c9", "aHR=11.4 is compatible with 95% CI (0.45-10.5)", "lo<=est<=hi", "11.4 > 10.5", "printed (0.45-10.5)", "asym=3.314", "rejected", "Exceeds upper CI bound; cannot be rounding")
    add("PMC8893278", "t5_laba_2300", "Table 5 r6c9", "Point estimate typo for a value near CI center (2.17)", "geom(0.45, 10.5)", f"geom={math.sqrt(0.45*10.5):.3f}", "crude HR=1.84 (0.73-4.64)", f"Wald_P(geom)={z_p2(math.log(math.sqrt(0.45*10.5))/((math.log(10.5)-math.log(0.45))/(2*Z95))):.4f}", "supported_qualitatively", "Consistent with Results prose & Table 6 classifying >2,300 DDD as non-significant; true aHR requires Cox output")
    add("PMC8893278", "t5_sama_shift", "Table 5 (SAMA)", "aHR=2.18 (1.17-4.09)*** belongs to 1.6-5 DDD (52 events)", "event count check", "<=1.5 has 0 events, 0 PY", "1.6-5 has 52 events, aHR='-'", "exact 1-row shift", "supported", "Zero-event category cannot yield finite regression HR with tight CI")

    # PMC8763256
    add("PMC8763256", "t8_misdx_or", "Table 8 r3c2", "Reciprocal/reference flip explains OR=0.43 vs CI (0.65-3.42)", "1/0.43 vs geom(0.65, 3.42)", f"1/0.43={1/0.43:.3f}", f"geom={math.sqrt(0.65*3.42):.3f}", "diff=0.835", "rejected", "Reciprocal does not match CI center (1.491)")
    add("PMC8763256", "t8_misdx_or", "Table 8 r3c2", "Wald test matches printed P=0.01 at CI center 1.491", "z=ln(1.491)/SE_log", "SE_log=0.4236, z=0.943", "printed P=0.01", "Wald_P=0.3457", "rejected", "Univariate Table 7 shows longer misdiagnosis in AE (5.81 vs 4.21 yr, P=0.01)")
    add("PMC8763256", "t8_fev1fvc", "Table 8 r8c2", "OR=1.85 compatible with CI (1.87-65.87), P=0.04", "geom(1.87, 65.87)", f"geom={math.sqrt(1.87*65.87):.3f}", "printed OR=1.85", "asym=3.583", "rejected", "6x gap between printed OR (1.85) and CI geometric center (11.10); true output required")

    # PMC12183960
    b5, se5, t5, p5, lo5, hi5 = PMC12183960_T5_GINI_OLS
    add("PMC12183960", "t5_lngini_ci", "Table 5 r2c2", "Printed CI [-0.84; -0.46] belongs to Asthma LN(Gini)", "b +/- t_0.975*SE", f"expected=[{lo5:.2f}; {hi5:.2f}]", "printed [-0.84; -0.46]", "outside by >1.89", "rejected", "Matches Table 4 r1 LN(GRP per capita) [-0.84; -0.46] verbatim")
    add("PMC12183960", "t5_lngini_ci", "Table 5 r2c2", "OLS refit on Table_1.xlsx (n=138 complete rows)", "log-log OLS normal eqs", f"b={b5:.3f}, SE={se5:.3f}, t={t5:.2f}", "printed b=1.675, SE=0.32", f"p={p5:.3e}; CI=[{lo5:.2f}; {hi5:.2f}]", "supported_exact", "Reproduces Table 5 coef, SE, and P<0.001 to 3 decimals; R140-R141 (South Kazakhstan 2018-2019) are N/A")
    add("PMC12183960", "t5_lngini_ci", "Table 5 r2c2", "exp(beta) or standardized beta mismatch", "exp(1.675), exp(-0.65)", f"exp(-0.65)={math.exp(-0.65):.3f}", "printed b=1.675", "mismatch", "rejected", "Direct raw-data OLS reproduces unstandardized log-log coefficient 1.675")
    b4, se4, t4, p4, _, _ = PMC12183960_T4_GINI_OLS
    add("PMC12183960", "t4_lngini_p", "Table 4 r3", "Printed P<0.001 matches Nervous LN(Gini)", "t=b/SE", f"OLS b={b4:.3f}, SE={se4:.3f}, t={t4:.2f}", "printed P<0.001", f"OLS p={p4:.4f}; Wald(0.12/0.25)={z_p2(0.12/0.25):.4f}", "rejected", "Matches Table 4 r1 LN(GRP) P<0.001 directly above; CI crosses 0 widely")
    return out


def build_notices_and_citations() -> list[list[str]]:
    out: list[list[str]] = []
    summaries = [
        ("PMC7651839", "33154029", "10.1183/13993003.03142-2020", "PubMed=0 retractions/errata (4 CommentIn letters checked: PMC7778875, PMC7926041, PMC8287734, PMC8287737); CrossRef=0 update-to/updated-by (has-preprint 10.1101/2020.07.24.20161596); OpenAlex is_retracted=False", "PM=115; CR=167; OA=255", "6/6 prioritized numeric-hit PMC XMLs + 4/4 ERJ CommentIn XMLs HTTP 200 (2 no PMCID, 107 beyond cap); 0 repeat Table 4 error 2.29 (4.35-6.66)"),
        ("PMC8893278", "35252385", "10.3389/fcvm.2022.797623", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=1; CR=2; OA=3", "1/1 PMC OA XML HTTP 200 (PMC9273766); 0 repeat flagged numbers"),
        ("PMC8763256", "35046669", "10.2147/JAA.S345427", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=22; CR=31; OA=38", "21/22 PMC OA XMLs HTTP 200 (1 no PMCID); 0 repeat flagged numbers"),
        ("PMC12183960", "40552234", "10.3389/fpubh.2025.1615521", "PubMed=0 comments/corrections; CrossRef=0 update-to/updated-by; OpenAlex is_retracted=False", "PM=1; CR=2; OA=5", "1/1 PMC OA XML HTTP 200 (PMC12716145); 0 repeat flagged numbers"),
    ]
    for pmcid, pmid, doi, notice_detail, cite_counts, check_sum in summaries:
        out.append([
            "target_notice_summary", pmcid, pmid, doi, "", "", "", "", "",
            notice_detail, cite_counts, "HTTP 200", "", "0", "none", check_sum, ACCESS_DATE,
        ])
    # 4 ERJ CommentIn records
    for cpmid, cpmc, cdoi, ttl, note in (
        ("33380511", "PMC7778875", "10.1183/13993003.04451-2020", "Asthma and COVID-19: do we finally have answers?", "Editorial discusses Izquierdo et al. (eczema/mortality qualitatively); does not quote 2.29 (4.35-6.66)"),
        ("33653808", "PMC7926041", "10.1183/13993003.04493-2020", "Reduction in asthma admissions during the COVID-19 pandemic: consequence of public health measures in Singapore.", "Mentions study; no flagged numbers repeated"),
        ("34244320", "PMC8287734", "10.1183/13993003.00920-2021", "Asthma, COPD and SARS-CoV-2 infection (COVID-19): potential mechanistic insights.", "Mentions study; no flagged numbers repeated"),
        ("34244322", "PMC8287737", "10.1183/13993003.01076-2021", "Biologics may have a beneficial effect in asthma patients with COVID-19.", "Mentions study; no flagged numbers repeated"),
    ):
        out.append([
            "pubmed_comment_in", "PMC7651839", cpmid, cdoi, cpmc, "33154029", "10.1183/13993003.03142-2020", "2021", "Eur Respir J",
            ttl, "PubMed CommentsCorrections CommentIn", "HTTP 200", "", "1", "no", note, ACCESS_DATE,
        ])
    # Preprint relation for PMC7651839
    out.append([
        "related_preprint", "PMC7651839", "33154029", "10.1183/13993003.03142-2020", "", "", "10.1101/2020.07.24.20161596", "2020", "medRxiv",
        "Linked medRxiv preprint (CrossRef relation.has-preprint)", "CrossRef relation", "metadata_only", "", "0", "not_checked_metadata_only",
        "Full preprint text not fetched", ACCESS_DATE,
    ])
    for parent, cpmid, cpmc, cdoi, yr, jrn, ttl, s3st, rid, nctx, rep, note in CITING_PAPERS:
        pmid, doi, _ = META[parent]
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
