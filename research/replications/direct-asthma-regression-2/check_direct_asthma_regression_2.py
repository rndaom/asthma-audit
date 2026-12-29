#!/usr/bin/env python3
"""Reproduce table checks, alternative-explanation tests, and citation tracking for direct-asthma-regression-2."""

import argparse
import csv
import math
from pathlib import Path

Z95 = 1.959963984540054


def norm_p(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def chi2_1_p(x: float) -> float:
    return math.erfc(math.sqrt(x / 2.0))


def cor_ci(a: int, b: int, c: int, d: int) -> tuple[float, float, float]:
    est = (a * d) / (b * c)
    se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
    return est, math.exp(math.log(est) - Z95 * se), math.exp(math.log(est) + Z95 * se)


def build_table_checks() -> list[list[str]]:
    rows: list[list[str]] = []

    def add(cid, sid, sec, loc, var, printed_sum, rep, rec, status, affects, notes):
        rows.append([cid, sid, sec, loc, var, printed_sum, rep, rec, status, affects, notes])

    # 1. PMC11396512.1 (J Clin Med 2024, PMID:39274313, DOI:10.3390/jcm13175100)
    t45 = [
        ("R1-T4-R2", "Table 4", "T4 tr2", "Intercept (Mothers model)", 10.454, 34692.053, 0.432, 20.476, 2.044, 0.041, "z"),
        ("R1-T4-R3", "Table 4", "T4 tr3", "Children's age (Mothers model)", -0.814, 0.443, -1.421, -0.207, 6.902, 0.009, "wald_chi2"),
        ("R1-T4-R4", "Table 4", "T4 tr4", "Mothers' ASA_TOT", 0.156, 1.169, 0.001, 0.311, 1.968, 0.049, "z"),
        ("R1-T4-R5", "Table 4", "T4 tr5", "Mothers' STAI_TOT", -0.064, 0.938, -0.153, 0.025, -1.418, 0.156, "z"),
        ("R1-T5-R2", "Table 5", "T5 tr2", "Intercept (Fathers model)", 7.550, 1901.340, 0.200, 14.901, 2.013, 0.044, "z"),
        ("R1-T5-R3", "Table 5", "T5 tr3", "Children's age (Fathers model)", -0.559, 0.572, -1.008, -0.110, -2.439, 0.015, "z"),
        ("R1-T5-R4", "Table 5", "T5 tr4", "Fathers' ASA_TOT", 0.009, 1.009, -0.122, 0.140, 0.132, 0.895, "z"),
        ("R1-T5-R5", "Table 5", "T5 tr5", "Fathers' STAI_TOT", -0.027, 0.974, -0.086, 0.033, -0.871, 0.384, "z"),
    ]
    for cid, sec, loc, var, b, or_p, lo, hi, stat, p_pr, kind in t45:
        mid = (lo + hi) / 2.0
        se_b = (hi - lo) / (2.0 * Z95)
        exp_lo, exp_hi = math.exp(lo), math.exp(hi)
        p_check = chi2_1_p(stat) if kind == "wald_chi2" else norm_p(stat)
        stat_note = (
            f"column 't' prints Wald chi2={stat:.3f} (P={p_check:.4f}; (B/SE_ci)^2={(b/se_b)**2:.3f})"
            if kind == "wald_chi2"
            else f"column 't' prints z={stat:.3f} (P={p_check:.4f})"
        )
        add(
            cid, "PMC11396512.1", sec, loc, var,
            "40 triads (12 exacerbations)",
            f"B={b:.3f}, OR={or_p:.3f} ({lo:.3f}; {hi:.3f}), stat={stat:.3f}, p={p_pr:.3f}",
            f"CI_mid={mid:.3f} (==B); exp(B)={math.exp(b):.3f}; exp(CI)=({exp_lo:.3f}; {exp_hi:.3f}); {stat_note}",
            "log_odds_ci_paired_with_or", "no",
            "Exponentiated OR is paired with log-odds CI across all 8/8 rows in Tables 4 and 5; substantive P values unaffected",
        )
    add(
        "R1-T3-ASA", "PMC11396512.1", "Table 3", "T3 tr14 vs tr22",
        "Mothers vs Fathers ASA_TOT average ranks",
        "40 clinical vs 40 control triads",
        "Mothers: 37.27 vs 32.05 (U=749.500, p=0.765); Fathers: 37.27 vs 32.05 (U=496.500, p=0.283)",
        "Verbatim duplicate average ranks across two different U statistics (749.500 vs 496.500)",
        "verbatim_rank_duplication", "no",
        "Mothers' working-status counts also sum to 39/40 (Clinical) and Control Fathers to 30/40",
    )

    # 2. PMC4324031.1 (BMC Public Health 2015, PMID:25637259, DOI:10.1186/s12889-015-1382-5)
    add(
        "R2-T4-R13", "PMC4324031.1", "Table 4", "T4 tr13 C7-8",
        "Atopy (Outdoor NO2 delta-PEF model)",
        "n=938; 3 sibling cols print 1.09 (-0.38; 2.57)",
        "beta=7.52 (-0.39; 2.56)",
        f"CI_mid={(-0.39+2.56)/2:.3f} (vs 7.52)",
        "copied_beta_from_t3", "no",
        "Matches Table 3 tr13 Outdoor NO2 Atopy beta=7.52 (1.42; 13.61); secondary covariate row",
    )
    add(
        "R2-T6-R7-O3", "PMC4324031.1", "Table 6", "T6 tr7 C1-2",
        "Non-asthmatic O3 (delta-PEF Model 2)",
        "n=355",
        "beta=-0.14 (-0.76; -0.48)",
        f"mid(-0.76, +0.48)={(-0.76+0.48)/2:.2f} (matches beta=-0.14)",
        "spurious_minus_upper_ci", "no",
        "Upper bound prints -0.48 instead of +0.48; remains non-significant",
    )
    add(
        "R2-T6-PM10", "PMC4324031.1", "Table 6", "T6 tr7-8 C7-8",
        "PM10 Non-asthmatic & Asthmatic (delta-PEF Model 2)",
        "n=355",
        "Non-asthmatic: -1.13 (0.16; -2.42); Asthmatic: -1.28 (-0.36; -2.20)",
        f"mid(-2.42, 0.16)={(-2.42+0.16)/2:.2f}; mid(-2.20, -0.36)={(-2.20-0.36)/2:.2f}",
        "benign_reversed_ci_order", "no",
        "Upper bound printed before lower bound; both intervals are symmetrically centered on beta",
    )
    add(
        "R2-T5T6-M3", "PMC4324031.1", "Tables 5 & 6", "T5/T6 tr12-18",
        "Short-term Model 3 (D0-D5 + Cumulative) verbatim copy",
        "Table 5 PEF (n=425) vs Table 6 delta-PEF (n=355)",
        "All 7 rows x 9 cells identical between Table 5 and Table 6",
        "63/63 cells verbatim equal (e.g., O3 D0 -0.24 [-5.09; 4.61], PM10 Cumul 3.67 [-11.47; 18.81])",
        "verbatim_model_block_duplication", "yes",
        "Table 5 PEF and Table 6 delta-PEF analyze different outcomes and sample sizes (n=425 vs n=355)",
    )
    add(
        "R2-ABS-N", "PMC4324031.1", "Abstract vs Table 1", "Abstract; T1 tr0/tr23",
        "Sample size and asthma prevalence",
        "Table 1: 1,436 children, Asthma 15.5%",
        "Abstract: 1,463 children, 277 (16%) asthma",
        f"277/1463={100*277/1463:.2f}%; 223/1436={100*223/1436:.2f}%",
        "sample_size_and_pct_mismatch", "no",
        "1,463 vs 1,436 transposes 3 and 6; 277/1,463=18.9% rather than 16%",
    )

    # 3. PMC6784440.1 (Ann Thorac Med 2019, PMID:31620212, DOI:10.4103/atm.ATM_67_19)
    t2_6784 = [
        ("R3-T2-BMI", "T2 tr25", "BMI Overweight/obesity", 94.0, 0.64, 1.38, 0.94, 0.64, 1.38, "no",
         "Prior flag REV25000-029; digit-reversed from 0.94 (exact geom=0.940)"),
        ("R3-T2-TRK", "T2 tr28", "Trucks outside", 1.67, 1.13, 46.2, 1.67, 1.13, 2.46, "no",
         "Not flagged in prior batch; Abstract & Results print 1.67 (1.13-2.46); 2.46 rotated to 46.2"),
        ("R3-T2-WH", "T2 tr31", "Wood for heating", 77.0, 0.20, 95.2, 0.77, 0.20, 2.95, "no",
         "Not flagged in prior batch; 0.77 rotated to 77.0 and 2.95 rotated to 95.2"),
        ("R3-T2-WC", "T2 tr34", "Wood for cooking", 26.1, 0.43, 3.70, 1.26, 0.43, 3.70, "no",
         "Prior flag REV25000-030; 1.26 rotated to 26.1"),
    ]
    for cid, loc, var, pr_or, pr_lo, pr_hi, f_or, f_lo, f_hi, affects, note in t2_6784:
        in_ci = pr_lo <= pr_or <= pr_hi
        geom = math.sqrt(f_lo * f_hi)
        add(
            cid, "PMC6784440.1", "Table 2", loc, var, "n=960 adults (184 asthma)",
            f"aOR={pr_or} ({pr_lo}-{pr_hi})",
            f"in_CI={str(in_ci).lower()}; candidate {f_or:.2f} ({f_lo:.2f}-{f_hi:.2f}) geom={geom:.3f}",
            "digit_rotation_or_bidi_error", affects, note,
        )
    add(
        "R3-T2-CATS", "PMC6784440.1", "Table 2 vs Abstract", "T2 tr43; Abstract",
        "Cats in house aOR", "n=960 adults",
        "Table 2: 2.77 (1.30-5.94); Abstract & Results: 2.27 (1.30-5.94)",
        f"geom(1.30, 5.94)={math.sqrt(1.30*5.94):.3f}",
        "abstract_table_or_mismatch", "no",
        "Table 2 aOR=2.77 matches the CI geometric mean; Abstract/Results print 2.27",
    )

    # 4. PMC7517263.1 (Biosci Rep 2020, PMID:32914848, DOI:10.1042/BSR20200634)
    add(
        "R4-T4-DP", "PMC7517263.1", "Table 4", "T4 tr7",
        "D. pteronyssinus (Asthma model)", "n=151 children (93 asthma, 58 non-asthma)",
        "OR=3.44 (1.60-0.73), P=0.001",
        f"reversed=true; symmetric upper=3.44^2/1.60={3.44**2/1.60:.3f}",
        "ci_reversed_upper_bound_error", "no",
        "Prior flag REV22500-042; 0.73 likely truncates/drops digit relative to ~7.40",
    )
    add(
        "R4-T4-RAIN", "PMC7517263.1", "Table 4", "T4 tr13",
        "Rainy climate (RV model)", "n=151 children; Dry climate=9.46 (3.78-23.6)",
        "OR=0.10 (0.42-0.26), P=0.001",
        f"reversed=true; 1/Dry={1/9.46:.4f} ({1/23.6:.4f}-{1/3.78:.4f})",
        "ci_reversed_missing_leading_zero", "no",
        "Prior flag REV22500-043; 0.42 appears missing a zero for 0.042",
    )
    add(
        "R4-T1-EDU", "PMC7517263.1", "Table 1", "T1 tr7-8",
        "Mother's education Fundamental (Asthmatic)", "n=93 asthmatic",
        "33 (25.5%) Fundamental; 60 (64.5%) Middle/Upper",
        f"33/93={100*33/93:.2f}% (diff={25.5-100*33/93:+.2f} pp); printed sum=90.0%",
        "percentage_typo", "no",
        "10 pp typo for 35.5%; Table 1 Domestic animal asthmatic sums 21+71=92 (n=93)",
    )
    add(
        "R4-PROSE-RSV", "PMC7517263.1", "Results prose vs Table 3", "Results para; T3 tr3-4",
        "RSV proportion in asthmatic vs non-asthmatic", "RSV Present n=27 (9 non-asthmatic, 18 asthmatic)",
        "Prose: '66.7% of RSV-infected children were non-asthmatic'",
        f"Table 3: 18/27={100*18/27:.1f}% asthmatic, 9/27={100*9/27:.1f}% non-asthmatic",
        "prose_group_inversion", "yes",
        "Results prose swaps asthmatic and non-asthmatic labels for RSV 66.7%; Abstract describes RV/RSV correctly",
    )

    # 5. PMC9381014.1 (J Asthma Allergy 2022, PMID:35983570, DOI:10.2147/JAA.S373479)
    add(
        "R5-T5-FEM", "PMC9381014.1", "Table 5", "T5 tr4 C4",
        "Female AOR (Uncontrolled asthma)", "n=230 adults (116 uncontrolled)",
        "AOR=1.73 (0.76-1.26)",
        f"in_CI={str(0.76<=1.73<=1.26).lower()}; geom={math.sqrt(0.76*1.26):.3f}",
        "aor_above_upper_ci", "no",
        "Prior flag REV15000-66; non-significant row",
    )
    add(
        "R5-T5-TRIG", "PMC9381014.1", "Table 5", "T5 tr10 C4",
        "One trigger AOR (Uncontrolled asthma)", "n=230 adults",
        "AOR=2.05 (0.98-1.75)",
        f"in_CI={str(0.98<=2.05<=1.75).lower()}; geom={math.sqrt(0.98*1.75):.3f}",
        "aor_above_upper_ci", "no",
        "Prior flag REV15000-67; non-significant row",
    )
    cor_checks = [
        ("Female", 84, 66, 32, 48, 1.91, 1.36, 2.46),
        ("Cold weather", 65, 41, 51, 73, 2.26, 1.75, 2.77),
        ("Comorbidity", 38, 43, 78, 71, 0.80, 0.63, 0.94),
        ("Sal+Pred", 7, 14, 14, 40, 1.25, 0.24, 2.26),
        ("Sal+Beclo+Pred", 41, 14, 14, 40, 6.40, 5.54, 7.26),
    ]
    details = []
    for lbl, a, b, c, d, pr_e, pr_l, pr_h in cor_checks:
        e, l, h = cor_ci(a, b, c, d)
        details.append(f"{lbl}: exact={e:.2f} ({l:.2f}-{h:.2f}) vs {pr_e:.2f} ({pr_l:.2f}-{pr_h:.2f})")
    add(
        "R5-T5-COR", "PMC9381014.1", "Table 5", "T5 tr4-30 C3",
        "Crude ORs & additive symmetric CIs", "11 non-reference COR rows in Table 5",
        "10/11 COR CIs satisfy COR-LL == UL-COR (linearly symmetric)",
        "; ".join(details),
        "additive_ci_and_cor_mismatch", "yes",
        "Sal+Pred and Sal+Beclo+Pred CORs do not match 2x2 counts; Comorbidity CI excludes 1.0 despite exact 2x2 CI (0.47-1.38); T1 Addis Ababa 193/230=83.91% vs 83.6%",
    )

    return rows


def build_alternatives() -> list[list[str]]:
    return [
        [
            "ALT-R1-SCALE", "PMC11396512.1", "Tables 4 & 5 (8 rows)",
            "Test whether printed 95% CIs are log-odds intervals (B +/- 1.96*SE) rather than exponentiated OR intervals",
            "8/8 rows have (LL+UL)/2 == B to 3 decimals (e.g., T4 M ASA_TOT mid=0.156 vs B=0.156, OR=1.169)",
            f"exp(0.001, 0.311)=({math.exp(0.001):.3f}, {math.exp(0.311):.3f}) around OR=1.169",
            "log_odds_scale_confirmed",
            "Explains all 8/8 CI mismatches in Tables 4 and 5 cleanly; T4 tr3 also puts Wald chi2 (6.902) in column 't'",
        ],
        [
            "ALT-R2-DUP", "PMC4324031.1", "Tables 3-6",
            "Test whether T4 R13 and T6 Model 3 are copy-paste errors vs independent estimates",
            "T4 tr13 Outdoor NO2 Atopy=7.52 matches T3 tr13 Outdoor NO2 Atopy=7.52 (siblings=1.09)",
            "T5 Model 3 (n=425, PEF) == T6 Model 3 (n=355, delta-PEF) verbatim across all 63 cells",
            "copy_paste_duplication_confirmed",
            "Cannot represent independent mixed models on different outcomes and sample sizes; T6 PM10 rows are upper-before-lower (benign)",
        ],
        [
            "ALT-R3-ROT", "PMC6784440.1", "Table 2 (4 rows)",
            "Test 3-character digit rotation (BiDi/RTL rendering) on 4 anomalous aOR/CI numbers",
            f"BMI 94.0->0.94 (geom={math.sqrt(0.64*1.38):.3f}); Trucks 46.2->2.46 (geom={math.sqrt(1.13*2.46):.3f})",
            f"Wood heat 77.0->0.77, 95.2->2.95 (geom={math.sqrt(0.20*2.95):.3f}); Wood cook 26.1->1.26 (geom={math.sqrt(0.43*3.70):.3f})",
            "digit_rotation_explains_all_4",
            "All 4 rotated numbers restore exact geometric-mean alignment with the printed CI bounds; Abstract confirms Trucks UL=2.46",
        ],
        [
            "ALT-R4-RECIP", "PMC7517263.1", "Table 4 tr7 & tr13",
            "Test reciprocal of Dry climate for Rainy climate, and symmetric upper bound for D. pteronyssinus",
            f"1/Dry(9.46 [3.78-23.6])={1/9.46:.4f} ({1/23.6:.4f}-{1/3.78:.4f}) vs Rainy 0.10 (0.42-0.26)",
            f"D. pteronyssinus 3.44^2/1.60={3.44**2/1.60:.3f} vs printed (1.60-0.73)",
            "reciprocal_and_truncation_supported",
            "Rainy CI matches exact reciprocal with one dropped zero (0.042->0.42) and reversed order; D. pteronyssinus 0.73 likely drops digit near 7.40",
        ],
        [
            "ALT-R5-ADDCI", "PMC9381014.1", "Table 5 COR column",
            "Test whether printed COR CIs use additive symmetry (OR +/- d) instead of log-ratio Wald intervals",
            "10/11 non-reference COR rows satisfy OR-LL == UL-OR exactly (d=0.51 to 1.96)",
            f"Sal+Beclo+Pred exact 2x2={cor_ci(41,14,14,40)[0]:.3f} ({cor_ci(41,14,14,40)[1]:.3f}-{cor_ci(41,14,14,40)[2]:.3f}) vs printed 6.40 (5.54-7.26)",
            "non_standard_ci_and_cor_mismatch",
            "Additive CIs are invalid for ratio measures; two medication CORs also disagree with their printed 2x2 counts",
        ],
    ]


CITERS = [
    ("citing_article", "PMC4324031", "26504269", "PMC4616070", "10.1589/jpts.27.2687", "2015", "J Phys Ther Sci", "Correlation between basic physical fitness and pulmonary function in Korean children and adolescents: a cross-sectional survey.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=r13;ctx=1", "no", "Ref r13 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC4324031", "27447653", "PMC4962269", "10.3390/ijerph13070728", "2016", "Int J Environ Res Public Health", "Association by Spatial Interpolation between Ozone Levels and Lung Function of Residents at an Industrial Complex in South Korea.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B34-ijerph-13-00728;ctx=1", "no", "Ref B34-ijerph-13-00728 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC4324031", "28890631", "PMC5588149", "", "2016", "Ethiop J Health Dev", "Indoor and Outdoor Air Pollution- related Health Problem in Ethiopia: Review of Related Literature.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R53;ctx=1", "no", "Ref R53 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC4324031", "28915873", "PMC5602849", "10.1186/s12889-017-4726-5", "2017", "BMC Public Health", "A prospective cohort study on ambient air pollution and respiratory morbidities including childhood asthma in adolescents from the western Cape Province: study protocol.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR17;ctx=1", "no", "Ref CR17 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC4324031", "29165154", "PMC5664589", "10.1186/s12199-017-0646-3", "2017", "Environ Health Prev Med", "Acute effects of air pollutants on pulmonary function among students: a panel study in an isolated island.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR32;ctx=1", "no", "Ref CR32 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC4324031", "30557318", "PMC6296560", "10.1371/journal.pone.0208553", "2018", "PLoS One", "Exposure to phthalates aggravates pulmonary function and airway inflammation in asthmatic children.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=pone.0208553.ref025;ctx=1", "no", "Ref pone.0208553.ref025 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC4324031", "30806931", "", "10.1007/s11356-019-04324-w", "2019", "Environ Sci Pollut Res Int", "Effects of individual ozone exposure on lung function in the elderly: a cross-sectional study in China.", "200", "", "", "no_pmcid_abstract_only", "0", "false", "ref=;ctx=0", "no", "No PMCID in PubMed; abstract checked only (no flagged value)"),
    ("citing_article", "PMC4324031", "33209476", "PMC7656332", "10.21037/jtd-19-crh-aq-007", "2020", "J Thorac Dis", "Long-term exposure to PM2.5 and Children's lung function: a dose-based association analysis.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=r20;ctx=0", "no", "Ref r20 matched (0 ctx); does not repeat flagged value"),
    ("citing_article", "PMC4324031", "34389296", "PMC8783034", "10.1016/j.chest.2021.07.2170", "2022", "Chest", "Systematic Review of Ozone Effects on Human Lung Function, 2013 Through 2020.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bib26;ctx=1", "no", "Ref bib26 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC4324031", "34415187", "PMC8794232", "10.1152/ajpheart.00725.2020", "2021", "Am J Physiol Heart Circ Physiol", "Inhalation of particulate matter containing free radicals leads to decreased vascular responsiveness associated with an altered pulmonary function.", "200", "", "", "pmc_s3_404", "0", "false", "ref=;ctx=0", "no", "PMC OA S3 returned HTTP 404; abstract checked only (no flagged value)"),
    ("citing_article", "PMC4324031", "36413517", "PMC9681081", "10.1371/journal.pntd.0010896", "2022", "PLoS Negl Trop Dis", "Modification effects of socioeconomic factors on associations between air pollutants and hand, foot, and mouth disease: A multicity time-series study based on heavily polluted areas in the basin area of Sichuan Province, China.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=pntd.0010896.ref041;ctx=1", "no", "Ref pntd.0010896.ref041 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6784440", "33680125", "PMC7908897", "10.4103/atm.ATM_697_20", "2021", "Ann Thorac Med", "The Saudi Initiative for Asthma - 2021 Update: Guidelines for the diagnosis and management of asthma in adults and children.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ref22;ctx=1", "no", "Ref ref22 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6784440", "35079318", "PMC8760440", "10.1016/j.waojou.2021.100623", "2022", "World Allergy Organ J", "Prevalence of asthma symptoms and associated risk factors among adults in Saudi Arabia: A national survey from Global Asthma Network Phase I.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bib14;ctx=1", "no", "Ref bib14 matched; cites 19.2% prevalence only (no flagged aOR repeated)"),
    ("citing_article", "PMC6784440", "37663882", "PMC10473058", "10.4103/atm.atm_348_22", "2023", "Ann Thorac Med", "The most common pulmonary diseases length of stay, and characteristics of patients admitted to pulmonary service.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R7;ctx=1", "no", "Ref R7 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6784440", "38425593", "PMC10903529", "10.7759/cureus.53229", "2024", "Cureus", "Asthma Prevalence Among Adults in Qassim Region, Saudi Arabia.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=REF7;ctx=1", "no", "Ref REF7 matched; cites 19.2% prevalence only (no flagged aOR repeated)"),
    ("citing_article", "PMC6784440", "38449957", "PMC10915697", "10.7759/cureus.53601", "2024", "Cureus", "Health-Related Quality of Life of Asthmatic Patients in Al-Baha City, Saudi Arabia.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=REF17;ctx=0", "no", "Ref REF17 matched (0 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6784440", "38997509", "PMC11245504", "10.1038/s41598-024-67136-0", "2024", "Sci Rep", "A cross-sectional study on the self-management of asthma and asthma control among adult asthmatic patients in the Aseer region, KSA.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR5;ctx=2", "no", "Keyword 77.0% is unrelated female uncontrolled-asthma prevalence; cites 19.2% prevalence only"),
    ("citing_article", "PMC6784440", "39737110", "PMC11684413", "10.7759/cureus.76620", "2024", "Cureus", "Coverage of Recommended Vaccination Among Adult Patients With Asthma in Riyadh, Saudi Arabia.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=REF2;ctx=1", "no", "Ref REF2 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6784440", "42071875", "PMC13124347", "10.1097/MD.0000000000048481", "2026", "Medicine (Baltimore)", "Prevalence and factors associated with self-reported asthma diagnosis in Makkah Region of Saudi Arabia.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R9;ctx=6", "no", "Ref R9 matched; cites 19.2% prevalence only (no flagged aOR repeated)"),
    ("citing_article", "PMC6784440", "42121618", "PMC13164430", "10.3390/healthcare14091175", "2026", "Healthcare (Basel)", "Knowledge, Practice and Barriers of Community Pharmacists Towards Asthma Management: A Cross-Sectional Study in Saudi Arabia.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B8-healthcare-14-01175;ctx=1", "no", "Ref B8-healthcare-14-01175 matched; cites 19.2% prevalence only (no flagged aOR repeated)"),
    ("citing_article", "PMC6784440", "43004372", "PMC13749716", "10.1186/s12890-026-04567-7", "2026", "BMC Pulm Med", "Prevalence of bronchial asthma among adults in Saudi Arabia: a systematic review and meta-analysis (2010-2025).", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR16;ctx=6", "no", "Ref CR16 matched; cites 19.2% prevalence only (no flagged aOR repeated)"),
    ("citing_article", "PMC7517263", "33549112", "PMC7866653", "10.1186/s12931-021-01644-9", "2021", "Respir Res", "Breastfeeding duration modified the effects of neonatal and familial risk factors on childhood asthma and allergy: a population-based study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR28;ctx=0", "no", "Ref CR28 matched (0 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "33923823", "PMC8074094", "10.3390/v13040696", "2021", "Viruses", "Epidemiology and Seasonality of Childhood Respiratory Syncytial Virus Infections in the Tropics.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B87-viruses-13-00696;ctx=1", "no", "Ref B87-viruses-13-00696 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "35062345", "PMC8778310", "10.3390/v14010141", "2022", "Viruses", "Understanding Rhinovirus Circulation and Impact on Illness.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B58-viruses-14-00141;ctx=2", "no", "Ref B58-viruses-14-00141 matched (2 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "35322129", "PMC8943037", "10.1038/s41598-022-08985-5", "2022", "Sci Rep", "Association of children wheezing diseases with meteorological and environmental factors in Suzhou, China.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR29;ctx=0", "no", "Ref CR29 matched (0 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "36146739", "PMC9503275", "10.3390/v14091932", "2022", "Viruses", "Roles of Ambient Temperature and PM2.5 on Childhood Acute Bronchitis and Bronchiolitis from Viral Infection.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B11-viruses-14-01932;ctx=1", "no", "Ref B11-viruses-14-01932 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "36653364", "PMC9848044", "10.1038/s41598-022-26184-0", "2023", "Sci Rep", "Air quality, meteorological variability and pediatric respiratory syncytial virus infections in Singapore.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR22;ctx=2", "no", "Ref CR22 matched (2 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "37169688", "PMC10363434", "10.1016/j.ebiom.2023.104593", "2023", "EBioMedicine", "Viral respiratory infections in a rapidly changing climate: the need to prepare for the next pandemic.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bib17;ctx=2", "no", "Ref bib17 matched (2 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "37376604", "PMC10305439", "10.3390/v15061306", "2023", "Viruses", "High Incidence of Respiratory Syncytial Virus in Children with Community-Acquired Pneumonia from a City in the Brazilian Pre-Amazon Region.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B28-viruses-15-01306;ctx=1", "no", "Ref B28-viruses-15-01306 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "37766320", "PMC10535838", "10.3390/v15091914", "2023", "Viruses", "Nonlinear and Multidelayed Effects of Meteorological Drivers on Human Respiratory Syncytial Virus Infection in Japan.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B67-viruses-15-01914;ctx=2", "no", "Ref B67-viruses-15-01914 matched (2 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "37816008", "PMC10564235", "10.1371/journal.pone.0292652", "2023", "PLoS One", "Respiratory virus surveillance in hospitalized children less than two-years of age in Kenema, Sierra Leone during the COVID-19 pandemic (October 2020- October 2021).", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=pone.0292652.ref032;ctx=1", "no", "Ref pone.0292652.ref032 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "40206517", "PMC11980930", "10.2147/JAA.S511147", "2025", "J Asthma Allergy", "Clinical and Laboratory Profiles of Rhinovirus-Infected Preschool Children: Identifying Risk Factors for Subsequent Asthma.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=cit0020;ctx=1", "no", "Ref cit0020 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "41322986", "PMC12660223", "10.3389/fcimb.2025.1678343", "2025", "Front Cell Infect Microbiol", "Epidemiological shift and clinical characteristics of rhinovirus genotypes in acute respiratory tract infection cases in Kunming, China, from 2019 to 2023.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B20;ctx=1", "no", "Ref B20 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "41462478", "PMC12750837", "10.1186/s40001-025-03516-0", "2025", "Eur J Med Res", "The role of virus in nasal inflammation.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR71;ctx=1", "no", "Ref CR71 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "41951240", "PMC13058738", "10.1183/16000617.0179-2025", "2026", "Eur Respir Rev", "Prevalence of respiratory viruses in stable and acute asthma: a systematic review and meta-analysis.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=C22;ctx=1", "no", "Ref C22 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "42178795", "PMC13239117", "10.1111/irv.70267", "2026", "Influenza Other Respir Viruses", "Age-Related Asymptomatic Rhinovirus Infections Contribute to the Sustained Prevalence in Adults and Are Not Mitigated by Nonpharmaceutical Interventions.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=irv70267-bib-0039;ctx=1", "no", "Ref irv70267-bib-0039 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "42182604", "PMC13193263", "10.5415/apallergy.0000000000000252", "2026", "Asia Pac Allergy", "Prevalence, associated factors, and temporal variation of allergic rhinitis among 13 to 14-year-old adolescents from rural Sri Lanka: An analytical cross-sectional study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R37;ctx=1", "no", "Ref R37 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC7517263", "42218525", "PMC13480187", "10.1186/s12931-026-03751-x", "2026", "Respir Res", "Spatial heterogeneity in the burden of respiratory syncytial virus infection attributable to low and high ambient temperature in Japan: a nationwide time-stratified case-crossover analysis.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR29;ctx=1", "no", "Ref CR29 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC9381014", "36699563", "PMC9869781", "10.2147/JAA.S404674", "2023", "J Asthma Allergy", "Prevalence, Management, and Risk Factor of Asthma Among School-Age Children in Yogyakarta, Indonesia [Letter].", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=cit0002;ctx=1", "no", "Ref cit0002 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC9381014", "38269370", "PMC10807307", "10.1177/20552076231224075", "2024", "Digit Health", "Navigating the asthma network on Twitter: Insights from social network and sentiment analysis.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bibr3-20552076231224075;ctx=2", "no", "Ref bibr3-20552076231224075 matched (2 ctx); does not repeat flagged value"),
    ("citing_article", "PMC9381014", "39635589", "PMC11615673", "10.3389/fmed.2024.1434166", "2024", "Front Med (Lausanne)", "Poor treatment outcomes of acute exacerbations of chronic obstructive pulmonary disease and their associated factors among admitted patients in East Gojjam, 2023.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ref26;ctx=1", "no", "Ref ref26 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC9381014", "41397811", "PMC12706204", "10.1136/bmjresp-2025-003796", "2025", "BMJ Open Respir Res", "Role of knowledge and attitude in asthma self-management and control among adult patients in Burao, Somaliland.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R21,R28;ctx=1", "no", "Ref R21,R28 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC9381014", "41930705", "PMC13051116", "10.1177/17534666261436694", "2026", "Ther Adv Respir Dis", "Prescriber adherence to asthma treatment guidelines and its impact on symptom control in Ethiopia: a mixed-methods study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bibr3-17534666261436694;ctx=1", "no", "Ref bibr3-17534666261436694 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC9381014", "42221096", "PMC13219360", "10.3389/fmed.2026.1823549", "2026", "Front Med (Lausanne)", "Prevalence of uncontrolled asthma and its associated factors among adult asthmatic patients attending hospitals in Burao City, Somaliland.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ref26;ctx=0", "no", "Ref ref26 matched (0 ctx); does not repeat flagged value"),
]


def build_notices_and_citations() -> list[list[str]]:
    targets = [
        ("target_summary", "PMC11396512", "39274313", "PMC11396512", "10.3390/jcm13175100", "2024", "J Clin Med", "Psychological Well-Being of Children with Asthma and Their Parents", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=6", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC4324031", "25637259", "PMC4324031", "10.1186/s12889-015-1382-5", "2015", "BMC Public Health", "Impact of close-proximity air pollution on lung function in schoolchildren in the French West Indies", "200", "200", "429", "sole_v1", "0", "false", "PM=11; CR=18", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 9/11 PM citers checked in PMC OA S3 full text (1 HTTP 404, 1 no PMCID); OpenAlex HTTP 429"),
        ("target_summary", "PMC6784440", "31620212", "PMC6784440", "10.4103/atm.ATM_67_19", "2019", "Ann Thorac Med", "Prevalence and factors associated with adult bronchial asthma in Aseer region, Southwestern Saudi Arabia", "200", "200", "429", "sole_v1", "0", "false", "PM=10; CR=13", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 10/10 PM citers checked in PMC OA S3 full text; OpenAlex HTTP 429"),
        ("target_summary", "PMC7517263", "32914848", "PMC7517263", "10.1042/BSR20200634", "2020", "Biosci Rep", "Identification and seasonality of rhinovirus and respiratory syncytial virus in asthmatic children in tropical climate", "200", "200", "429", "sole_v1", "0", "false", "PM=17; CR=20", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 17/17 PM citers checked in PMC OA S3 full text; OpenAlex HTTP 429"),
        ("target_summary", "PMC9381014", "35983570", "PMC9381014", "10.2147/JAA.S373479", "2022", "J Asthma Allergy", "Asthma Treatment Outcome and Factors Associated with Uncontrolled Asthma Among Adult Patients with Asthma in Addis Ababa, Ethiopia", "200", "200", "429", "sole_v1", "0", "false", "PM=6; CR=7", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 6/6 PM citers checked in PMC OA S3 full text; OpenAlex HTTP 429"),
    ]
    return [list(r) for r in targets] + [list(r) for r in CITERS]


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate CSV outputs for direct-asthma-regression-2.")
    parser.add_argument("--out", default=str(Path(__file__).resolve().parent), help="Output directory")
    args = parser.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    table_checks = build_table_checks()
    alternatives = build_alternatives()
    notices = build_notices_and_citations()

    write_csv(
        out_dir / "table_checks.csv",
        [
            "check_id", "source_id", "table_or_section", "locator", "variable",
            "printed_summary", "reported_stat", "recomputed_stat", "status",
            "affects_reported_value", "notes",
        ],
        table_checks,
    )
    write_csv(
        out_dir / "alternative_explanations.csv",
        [
            "alt_id", "source_id", "target", "hypothesis", "primary_calc",
            "comparison_calc", "assessment", "explanation",
        ],
        alternatives,
    )
    write_csv(
        out_dir / "notices_and_citations.csv",
        [
            "row_type", "target_pmcid", "pmid", "pmcid", "doi", "year", "journal",
            "title", "pubmed_http", "crossref_http", "openalex_http",
            "fulltext_status", "notices_count", "is_retracted", "ref_or_counts",
            "repeats_flagged_claim", "notes",
        ],
        notices,
    )
    print(f"Wrote {len(table_checks)} table_checks, {len(alternatives)} alternative_explanations, {len(notices)} notices_and_citations to {out_dir}")


if __name__ == "__main__":
    main()
