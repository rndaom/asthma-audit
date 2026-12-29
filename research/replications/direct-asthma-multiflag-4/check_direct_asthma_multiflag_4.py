#!/usr/bin/env python3
"""Reproduce table checks, alternative-explanation tests, and citation tracking for direct-asthma-multiflag-4."""

import argparse
import csv
import math
from pathlib import Path

Z95 = 1.959963984540054


def two_sided_wald_p(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def log_wald_from_ci(est: float, lo: float, hi: float) -> tuple[float, float, float]:
    geom = math.sqrt(lo * hi)
    se = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
    p_est = two_sided_wald_p(math.log(est) / se)
    return geom, se, p_est


def build_table_checks() -> list[list[str]]:
    rows: list[list[str]] = []

    def add(cid, sid, sec, loc, var, printed_sum, rep, rec, status, affects, notes):
        rows.append([cid, sid, sec, loc, var, printed_sum, rep, rec, status, affects, notes])

    # 1. PMC11243052.1 (Nutrients 2024, PMID:38999820, DOI:10.3390/nu16132070)
    shu_rows = [
        ("M1-T3-R5", "T3 tr5", "Shu et al. 2022 [18] Total cholesterol vs global sleep score", -0.062, "p_impossible_negative"),
        ("M1-T3-R6", "T3 tr6", "Shu et al. 2022 [18] Triglycerides vs global sleep score", 0.136, "p_mislabeled_coefficient"),
        ("M1-T3-R7", "T3 tr7", "Shu et al. 2022 [18] HDL-C vs global sleep score", -0.199, "p_impossible_negative"),
        ("M1-T3-R8", "T3 tr8", "Shu et al. 2022 [18] LDL-C vs global sleep score", -0.018, "p_impossible_negative"),
        ("M1-T3-R9", "T3 tr9", "Shu et al. 2022 [18] Total/HDL-C ratio vs global sleep score", 0.154, "p_mislabeled_coefficient"),
    ]
    for cid, loc, var, val, status in shu_rows:
        in_unit = 0.0 <= val <= 1.0
        sign = f"{val:+.3f}"
        note = (
            "Primary source abstract (PMID:38468625, PMC10900037) reports standardized beta (e.g., HDL-C Model 3 Sbeta=-0.224, P=0.049); full text S3 returned HTTP 404"
        )
        add(
            cid,
            "PMC11243052.1",
            "Table 3",
            loc,
            var,
            "n=1013 (127 asthma, 886 non-asthma)",
            f"p = {val:.3f}",
            f"in [0,1]={str(in_unit).lower()}; signed coefficient={sign}",
            status,
            "yes",
            note,
        )

    tang_rows = [
        ("M1-T3-R20", "T3 tr20", "Tang et al. 2022 [10] TG vs asthma", -0.005, "<0.001"),
        ("M1-T3-R21", "T3 tr21", "Tang et al. 2022 [10] LDL vs asthma", -0.003, "<0.001"),
        ("M1-T3-R22", "T3 tr22", "Tang et al. 2022 [10] TC vs asthma", -0.002, "<0.001"),
        ("M1-T3-R23", "T3 tr23", "Tang et al. 2022 [10] HDL vs asthma", 0.004, "<0.001"),
    ]
    for cid, loc, var, beta, ptxt in tang_rows:
        add(
            cid,
            "PMC11243052.1",
            "Table 3",
            loc,
            var,
            "n=502,505 (UK Biobank; printed 502.505 in Table 2)",
            f"p {ptxt}, beta = {beta:.3f}",
            f"Matches PMC8899503 abstract beta={beta:.3f}, p<0.001",
            "verified_against_primary",
            "no",
            "Direct check against open-access primary source XML (PMC8899503, PMID:35265637) confirms beta and p-value",
        )

    add(
        "M1-T2-FMT",
        "PMC11243052.1",
        "Table 2",
        "T2 tr5/tr10/tr11",
        "Sample sizes and Table 2 vs Table 3 years",
        "n=502.505; n=2.544; n=24.853",
        "European decimal-point thousands separators; Barochia 64%+35%=99%",
        "Four publication years differ by 1 yr between T2 and T3 (Heo, Lei Liu, Yi-Shian Liu, Singh)",
        "editorial_formatting_note",
        "no",
        "Formatting/citation-year inconsistencies only; does not alter primary study findings",
    )

    # 2. PMC11252059.1 (Front Nutr 2024, PMID:39021605, DOI:10.3389/fnut.2024.1402635)
    t3_1125 = [
        ("M2-T3-R2", "T3 tr2", "WQS Chronic bronchitis", 0.92, 0.86, 0.098, 0.98, 0.04, "ci_upper_lt_lower_extra_zero"),
        ("M2-T3-R3", "T3 tr3", "WQS Emphysema", 0.84, 0.71, 0.98, None, 0.04, "internally_consistent"),
        ("M2-T3-R4", "T3 tr4", "WQS Asthma", 0.95, 0.92, 0.099, 0.99, 0.01, "ci_upper_lt_lower_extra_zero"),
        ("M2-T3-R6", "T3 tr6", "qgcomp Chronic bronchitis", 0.49, 0.33, 0.074, 0.74, 0.00, "ci_upper_lt_lower_extra_zero"),
        ("M2-T3-R7", "T3 tr7", "qgcomp Emphysema", 0.39, 0.01, 1.55, None, 0.18, "internally_consistent_wide_ci"),
        ("M2-T3-R8", "T3 tr8", "qgcomp Asthma", 0.37, 0.22, 0.66, None, 0.00, "internally_consistent"),
    ]
    for cid, loc, var, est, lo, hi, alt_hi, pr_p, status in t3_1125:
        if alt_hi is not None:
            geom, se, wp_est = log_wald_from_ci(est, lo, alt_hi)
            wp_g = two_sided_wald_p(math.log(geom) / se)
            rec = (
                f"CI order valid={str(lo <= est <= hi).lower()}; "
                f"if UL={alt_hi:.2f}: geom={geom:.3f}, SE={se:.4f}, Wald P(est)={wp_est:.4f}, Wald P(geom)={wp_g:.4f}"
            )
            affects = "yes"
            note = f"Extra zero after decimal point in printed UL ({hi:.3f} vs candidate {alt_hi:.2f}); raw R output unavailable"
        else:
            geom, se, wp_est = log_wald_from_ci(est, lo, hi)
            rec = f"CI order valid={str(lo <= est <= hi).lower()}; geom={geom:.3f}, SE={se:.4f}, Wald P(est)={wp_est:.4f}"
            affects = "no"
            note = (
                "Non-flagged Table 3 comparator row; wide CI on rare outcome (n=75)"
                if "wide" in status
                else "Non-flagged Table 3 comparator row"
            )
        add(
            cid,
            "PMC11252059.1",
            "Table 3",
            loc,
            var,
            "NHANES 2017-2018 (n=4,499)",
            f"OR={est:.2f} ({lo:.2f}, {hi:.3f}), p={pr_p:.2f}",
            rec,
            status,
            affects,
            note,
        )

    emp_blocks = [
        ("M2-T1-INC", "T1 tr22-24", "Family income (Emp non-patients)", [17.1, 32.3, 55.0], "Total >350 FPL=50.0%; CB non-patients=51.3%; Ast non-patients=51.2%"),
        ("M2-T1-BMI", "T1 tr26-29", "BMI (Emp non-patients)", [22.0, 1.1, 30.3, 43.4], "Total normal=25.0%; CB non-patients=25.9%; Ast non-patients=25.5%"),
        ("M2-T1-PA", "T1 tr38-40", "Physical activity (Emp non-patients)", [20.2, 44.0, 39.3], "Total low PA=40.0%; CB non-patients=39.8%; Ast non-patients=39.9%"),
        ("M2-T1-T", "T1 tr49-51", "HEI Tertile (Emp non-patients)", [34.3, 33.3, 31.3], "Each category ends in .3%; sum deviates -1.1 pp from 100%"),
        ("M2-T1-Q", "T1 tr53-56", "HEI Quartile (Emp non-patients)", [26.2, 24.2, 25.2, 23.2], "Each category ends in .2%; sum deviates -1.2 pp from 100%"),
    ]
    for cid, loc, var, pcts, note in emp_blocks:
        s = sum(pcts)
        add(
            cid,
            "PMC11252059.1",
            "Table 1",
            loc,
            var,
            "Emphysema non-patients n=4,424",
            " + ".join(f"{p:.1f}%" for p in pcts),
            f"sum={s:.1f}% (diff={s - 100.0:+.1f} pp from 100%)",
            "weighted_pct_sum_error",
            "yes",
            note,
        )

    add(
        "M2-T2-STAR",
        "PMC11252059.1",
        "Table 2",
        "T2 tr19/tr27",
        "Missing significance asterisks on CIs excluding 1.0",
        "NHANES 2017-2018 (n=4,499)",
        "Emp Q4 unwt 0.27 (0.10,0.65); Ast Q3 crude wt 0.67 (0.48,0.94)",
        "Both 95% CIs exclude 1.0 but lack '*' marker",
        "missing_asterisk",
        "no",
        "Minor table annotation omission; point estimates and CIs unaffected",
    )

    # 3. PMC12584834.1 (Ann Med 2025, PMID:41178590, DOI:10.1080/07853890.2025.2581812)
    fracs_1258 = [
        ("M3-T2-R4", "Table 2", "T2 tr4 C1", "Baseline LAMA", 27, 33, 75.5, "fraction_percent_mismatch", "yes",
         f"Table 1 & baseline prose report 25/33 ({100*25/33:.2f}%, printed 75.7%); follow-up prose prints 67.7% (=12m LAMA 21/31)"),
        ("M3-T2-R5", "Table 2", "T2 tr5 C8", "24m Local nasal medication", 21, 25, 87.5, "fraction_percent_mismatch", "yes",
         f"21/24={100*21/24:.2f}% (1 missing?); Table 2 column header states n=25"),
        ("M3-T3-R2", "Table 3", "T3 tr2 C6", "12m Asthma exacerbations", 7, 31, 21.9, "fraction_percent_mismatch", "yes",
         f"7/32={100*7/32:.2f}%; Table 3 column header states n=31"),
        ("M3-T4-R2", "Table 4", "T4 tr2 C1", "Primary failure discontinuation", 2, 12, 15.4, "fraction_percent_mismatch", "yes",
         f"Results prose states '2 patients (16.7%)' (matching 2/12={100*2/12:.2f}%); 2/13={100*2/13:.2f}% and reasons sum 2+9+1+1={2+9+1+1} vs n=12"),
    ]
    for cid, sec, loc, var, num, den, pr, status, affects, note in fracs_1258:
        ex = 100.0 * num / den
        add(
            cid,
            "PMC12584834.1",
            sec,
            loc,
            var,
            "EGPA cohort (baseline n=33)",
            f"{num}/{den} ({pr:.1f}%)",
            f"exact={ex:.2f}% (diff={pr - ex:+.2f} pp)",
            status,
            affects,
            note,
        )

    add(
        "M3-T1-R2",
        "PMC12584834.1",
        "Table 1",
        "T1 tr2 C1",
        "Age at EGPA diagnosis (years)",
        "EGPA cohort (n=33)",
        "52 (41-48)",
        "median 52 > upper IQR 48 (gap=+4 yr); impossible median(IQR) ordering",
        "median_outside_iqr",
        "yes",
        "Raw patient age distribution unavailable; 48 may be a typo (e.g., for 58 or 68)",
    )
    add(
        "M3-T3-R7",
        "PMC12584834.1",
        "Table 3",
        "T3 tr7 C1",
        "FEF 25-75 baseline",
        "data on 28 patients (vs FVC n=31)",
        "90 (81.5-102)",
        "Verbatim duplicate of Table 3 tr6 C1 FVC (%) baseline: 90 (81.5-102)",
        "verbatim_row_duplicate",
        "yes",
        "3-month FEF 25-75 is 73 (60-91) and unit header states L/s while values match % predicted",
    )
    ocs_off_20 = 100.0 * (20 - 3) / 20
    ocs_off_30 = 100.0 * (30 - 3) / 30
    add(
        "M3-T5-R9",
        "PMC12584834.1",
        "Table 5",
        "T5 tr9 C9",
        "Present study OCS discontinuation (%)",
        "36m n=20; baseline OCS 30/33",
        "90%",
        f"36m off OCS=17/20={ocs_off_20:.1f}%; (30-3)/30={ocs_off_30:.1f}%",
        "mixed_denominator_ratio",
        "yes",
        "Table 2 reports 3/20 (15.0%) on OCS at 36 months; 90% corresponds to (30-3)/30, conflating baseline n=30 with 36m n=20",
    )
    add(
        "M3-PROSE-IS",
        "PMC12584834.1",
        "Results prose",
        "Results para 3",
        "Concomitant immunosuppressants at initiation",
        "EGPA cohort (n=33)",
        "six (7.8%) cases",
        f"6/33={100*6/33:.2f}% (diff={7.8 - 100*6/33:+.2f} pp)",
        "fraction_percent_mismatch",
        "yes",
        "Follow-up prose also cites 'no significant changes' for nasal (90.9%->65.0%, T2 p=0.019) and LAMA (67.7%->55.0%, T2 p=0.036), and '25 months' for 24m",
    )

    # 4. PMC4807945.1 (Patient Prefer Adherence 2016, PMID:27051275, DOI:10.2147/PPA.S98637)
    t2_4807 = [
        ("M4-T2-R1", "T2 tr1", "Sex: female", -0.76, 0.90, 0.47, 0.08, 2.72, 0.40),
        ("M4-T2-R2", "T2 tr2", "Duration >=7 yr", -0.12, 0.68, 0.89, 0.23, 3.35, 0.86),
        ("M4-T2-R3", "T2 tr3", "Cough predominant", -0.59, 0.66, 0.55, 0.15, 2.01, 0.37),
        ("M4-T2-R4", "T2 tr4", "Family hx asthma: yes", 0.68, 0.65, 1.97, 0.55, 7.09, 0.30),
        ("M4-T2-R5", "T2 tr5", "Phlegm grade <=5", -1.13, 8.50, 0.32, 0.09, 0.98, 0.04),
        ("M4-T2-R6", "T2 tr6", "Rhinitis/rhinosinusitis", -1.30, 3.81, 1.27, 0.07, 0.97, 0.04),
    ]
    for cid, loc, var, b, se, or_p, lo, hi, p_pr in t2_4807:
        expb = math.exp(b)
        geom, se_ci, _ = log_wald_from_ci(or_p if or_p > 0 else expb, lo, hi)
        p_bs = two_sided_wald_p(b / se)
        p_ci_b = two_sided_wald_p(b / se_ci)
        p_ci_g = two_sided_wald_p(math.log(geom) / se_ci)
        ok_or = abs(expb - or_p) <= 0.02
        ok_se = abs(se_ci - se) <= 0.02
        ok_p = abs(p_bs - p_pr) <= 0.02
        if ok_or and ok_se and ok_p:
            status = "internally_consistent"
            affects = "no"
            note = "exp(B), CI-implied SE, and Wald P(B/SE) all match printed table values"
        elif (not ok_or) and (not ok_se):
            status = "or_and_se_inconsistent"
            affects = "yes"
            note = f"exp(-1.30)={expb:.3f} vs printed OR=1.27 (leading-digit mismatch with B and CI); printed SE=3.81 vs CI-implied {se_ci:.3f}"
        else:
            status = "se_inconsistent_with_ci_and_p"
            affects = "yes"
            note = f"exp(-1.13)={expb:.3f} matches OR=0.32, but printed SE=8.50 disagrees with CI-implied {se_ci:.3f} and P=0.04"
        add(
            cid,
            "PMC4807945.1",
            "Table 2",
            loc,
            var,
            "ICS step-down cohort (n=126; 29 failures)",
            f"B={b:.2f}, SE={se:.2f}, OR={or_p:.2f} ({lo:.2f}-{hi:.2f}), P={p_pr:.2f}",
            f"exp(B)={expb:.3f}; geom={geom:.3f}; SE_ci={se_ci:.3f}; W_P(B/SE)={p_bs:.4f}; W_P(B/SE_ci)={p_ci_b:.4f}; W_P(geom/SE_ci)={p_ci_g:.4f}",
            status,
            affects,
            note,
        )

    combo_sum = 61 + 22
    laba_sum = 57 + 26
    add(
        "M4-T1-COMBO",
        "PMC4807945.1",
        "Table 1",
        "T1 tr23/tr25-26",
        "Combination therapy & LABA counts",
        "n=126 (97 success, 29 failure)",
        "Combo Total=93 (73%); Success=61 (63%), Fail=22 (76%); Salmeterol=57 (61%), Formoterol=26 (39%)",
        f"Subgroup sum={combo_sum} (diff={93 - combo_sum:+d}); LABA sum={laba_sum}; 57/93={100*57/93:.1f}%, 26/93={100*26/93:.1f}%; 57/83={100*57/83:.1f}%, 26/83={100*26/83:.1f}%",
        "subgroup_sum_and_pct_mismatch",
        "yes",
        "61+22=83 matches Salmeterol+Formoterol=57+26=83; Formoterol 39% equals 100%-61% rather than 26/93=28.0% or 26/83=31.3%",
    )

    # 5. PMC6875483.1 (Allergy Asthma Immunol Res 2020, PMID:31743966, DOI:10.4168/aair.2020.12.1.86)
    fam_ex = 100.0 * 466 / 652
    add(
        "M5-T3-R12",
        "PMC6875483.1",
        "Table 3",
        "T3 tr12 C4",
        "Family history of allergic diseases (Total)",
        "n=246+253+153=652; num=170+183+113=466",
        "466/652 (28.5)",
        f"exact={fam_ex:.2f}%; complement 100%-exact={100.0 - fam_ex:.2f}% (diff={28.5 - fam_ex:+.2f} pp)",
        "complement_percentage_inverted",
        "yes",
        "Subgroup percentages are 69.1%, 72.3%, 73.9%; printed Total 28.5% is exact complement of 71.47%",
    )
    fa_sub_den = 249 + 236 + 154
    fa_sub_num = 36 + 24 + 19
    add(
        "M5-T3-R23-MP",
        "PMC6875483.1",
        "Table 3",
        "T3 tr23 C2",
        "Current FA: Mild persistent",
        f"Subgroup sum {fa_sub_num}/{fa_sub_den} vs Total 79/663",
        "24/236 (9.2)",
        f"24/236={100*24/236:.2f}% (diff={9.2 - 100*24/236:+.2f} pp); 24/260={100*24/260:.2f}%",
        "wrong_denominator_percentage",
        "yes",
        "Printed 9.2% matches 24/260 (full subgroup n=260), not valid n=236; denom sum 639 vs printed Total 663 (+24)",
    )
    add(
        "M5-T3-R23-MSP",
        "PMC6875483.1",
        "Table 3",
        "T3 tr23 C3",
        "Current FA: Mod/sev persistent",
        f"Subgroup sum {fa_sub_num}/{fa_sub_den} vs Total 79/663",
        "19/154 (11.9)",
        f"19/154={100*19/154:.2f}% (diff={11.9 - 100*19/154:+.2f} pp); 19/156={100*19/156:.2f}%; Total 79/663={100*79/663:.2f}%",
        "fraction_percent_mismatch",
        "yes",
        "Printed 11.9% duplicates Total column 79/663 (11.9%); denom sum 639 vs Total 663 (+24)",
    )
    cat_den_sum = 246 + 251 + 153
    cat_num_sum = 8 + 12 + 9
    add(
        "M5-T4-R6",
        "PMC6875483.1",
        "Table 4",
        "T4 tr6 C4",
        "Current cat ownership (Total)",
        f"Subgroup sum {cat_num_sum}/{cat_den_sum}",
        "29/350 (4.5)",
        f"29/350={100*29/350:.2f}% (diff={4.5 - 100*29/350:+.2f} pp); 29/650={100*29/650:.2f}%",
        "denominator_typo",
        "yes",
        "Denominator 350 is a typo for 650 (sum 246+251+153=650), which yields exact printed 4.5%",
    )
    wmean = (251 * 8.9 + 260 * 8.7 + 156 * 9.5) / 667.0
    ss_within = 250 * (2.5 ** 2) + 259 * (2.5 ** 2) + 155 * (2.8 ** 2)
    ss_between = 251 * ((8.9 - wmean) ** 2) + 260 * ((8.7 - wmean) ** 2) + 156 * ((9.5 - wmean) ** 2)
    pooled_sd = math.sqrt((ss_within + ss_between) / 666.0)
    add(
        "M5-T3-R2",
        "PMC6875483.1",
        "Table 3 vs Table 2",
        "T3 tr2 C4 vs T2 tr2",
        "Age (yr) Total mean +/- SD",
        "n=251+260+156=667",
        "T3: 9.47 +/- 4.23; T2: 8.90 +/- 2.59",
        f"Subgroup weighted mean={wmean:.3f}, pooled SD={pooled_sd:.3f}",
        "cross_table_mean_sd_mismatch",
        "yes",
        "T3 Total mean 9.47 +/- 4.23 is +0.57 yr mean and +1.64 yr SD above T2 (8.90 +/- 2.59) and subgroup-derived 8.96 +/- 2.59; repeated by PMC7546904",
    )
    male_sum = 176 + 159 + 107
    add(
        "M5-T3-R3",
        "PMC6875483.1",
        "Table 3 vs Table 2",
        "T3 tr3 C4 vs T2 tr3",
        "Sex (male) count",
        "n=251+260+156=667",
        "T3: 442/667 (66.3); T2: 445/667 (66.7)",
        f"T3 subgroup sum={male_sum}/667 ({100*male_sum/667:.2f}%); diff vs T2={male_sum - 445:+d} patients",
        "cross_table_count_mismatch",
        "yes",
        "Later KAS cohort overview (PMC12480151, n=674) reports Male 445/674 (66.0%), echoing T2 count",
    )
    dfev_gm = math.sqrt(0.003 * 12.775)
    add(
        "M5-T5-R13",
        "PMC6875483.1",
        "Table 5",
        "T5 tr13 C2",
        "DFEV1 (L) Mild persistent geomean (range)",
        "Table 5 footnote: geomean +/- 1 SD",
        "0.1827 (0.003-12.775)",
        f"sqrt(0.003*12.775)={dfev_gm:.4f}; implied lower bound=(0.1827^2)/12.775={(0.1827**2)/12.775:.5f}",
        "explained_by_rounding",
        "no",
        "Implied lower bound 0.00261 rounds to 0.003 at 3 decimals; consistent with rounding artifact",
    )
    geom6, se6, wp6 = log_wald_from_ci(5.86, 1.30, 26.41)
    add(
        "M5-T6-R7",
        "PMC6875483.1",
        "Table 6",
        "T6 tr7 C1-C2",
        "Dog ownership + sensitization vs mild persistent",
        "Sparse cell (2/244 ref vs 13/254)",
        "aOR=5.86 (1.30-26.41), P=0.012",
        f"geom={geom6:.2f}; SE_ci={se6:.4f}; Wald P={wp6:.4f}",
        "minor_p_test_difference",
        "no",
        "Modest gap (0.0214 vs 0.012) compatible with likelihood-ratio test on sparse cell or digit transposition; CI matches point estimate",
    )

    return rows


def build_alternatives() -> list[list[str]]:
    # Dynamically verify key numeric claims
    wqs_cb_g, wqs_cb_se, wqs_cb_p = log_wald_from_ci(0.92, 0.86, 0.98)
    wqs_as_g, wqs_as_se, wqs_as_p = log_wald_from_ci(0.95, 0.92, 0.99)
    qg_cb_g, qg_cb_se, qg_cb_p = log_wald_from_ci(0.49, 0.33, 0.74)

    p_bse_ph = two_sided_wald_p(-1.13 / 8.50)
    _, se_ci_ph, _ = log_wald_from_ci(0.32, 0.09, 0.98)
    p_ci_ph = two_sided_wald_p(-1.13 / se_ci_ph)
    wchi_ph = (-1.13 / se_ci_ph) ** 2

    p_bse_rh = two_sided_wald_p(-1.30 / 3.81)
    _, se_ci_rh, _ = log_wald_from_ci(0.27, 0.07, 0.97)
    p_ci_rh = two_sided_wald_p(-1.30 / se_ci_rh)
    wchi_rh = (-1.30 / se_ci_rh) ** 2

    return [
        [
            "ALT-M1-COEFF",
            "PMC11243052.1",
            "Table 3 tr5-tr9 (Shu 2022)",
            "Test whether printed p-values (-0.062, 0.136, -0.199, -0.018, 0.154) are mislabeled correlation/regression coefficients",
            "3 of 5 values are negative (-0.062, -0.199, -0.018), outside valid p in [0,1]",
            "Primary abstract (PMC10900037) reports Sbeta=-0.224 (95% CI -0.448 to -0.001, P=0.049) for HDL-C Model 3",
            "mislabeled_effect_estimate_likely",
            "Consistent with regression/correlation coefficients placed under 'p =' prefix; full table of Shu & Wang (2022) unavailable via PMC OA S3 (HTTP 404)",
        ],
        [
            "ALT-M2-ZERO",
            "PMC11252059.1",
            "Table 3 tr2, tr4, tr6",
            "Test single extra-zero typo in upper 95% CI bounds (0.098->0.98, 0.099->0.99, 0.074->0.74)",
            f"WQS CB geom={wqs_cb_g:.3f} (OR=0.92, Wald P={wqs_cb_p:.4f} vs 0.04); WQS Asthma geom={wqs_as_g:.3f} (OR=0.95, Wald P={wqs_as_p:.4f} vs 0.01)",
            f"qgcomp CB geom={qg_cb_g:.3f} (OR=0.49, Wald P={qg_cb_p:.4f} vs 0.00)",
            "extra_decimal_zero_typo_supported",
            "All 3 point estimates sit within 0.004 of candidate geometric means; raw R WQS/qgcomp output not provided so exact intended decimals remain unconfirmed",
        ],
        [
            "ALT-M2-T1EMP",
            "PMC11252059.1",
            "Table 1 (Emp non-patients)",
            "Test whether Emp_no weighted % sums fail 100% due to rounding vs entry errors",
            "Family income=104.4% (+4.4 pp); BMI=96.8% (-3.2 pp); PA=103.5% (+3.5 pp)",
            "HEI Tertile=98.9% (-1.1 pp); HEI Quartile=98.8% (-1.2 pp); CB_no and Ast_no match Total closely",
            "not_explained_by_rounding",
            "Deviations up to +4.4 pp exceed 0.1%-rounding bounds (<=0.2 pp); adjacent non-patient columns follow Total closely, indicating transcription typos in Emp_no",
        ],
        [
            "ALT-M3-DENOM",
            "PMC12584834.1",
            "Tables 2, 3, 4, 5",
            "Test whether mismatched percentages match nearby denominators or baseline counts",
            f"T2 LAMA 25/33={100*25/33:.2f}% (T1 prints 75.7%); T2 24m nasal 21/24={100*21/24:.2f}%; T3 12m exac 7/32={100*7/32:.2f}%",
            f"T4 Primary failure prose=16.7% (2/12={100*2/12:.2f}%; 2/13={100*2/13:.2f}%); T5 OCS discont (30-3)/30={100*27/30:.1f}% vs 17/20={100*17/20:.1f}%",
            "mixed_or_stale_denominators",
            "Several printed percentages match off-by-one or stale baseline denominators rather than the column header n; Table 5 90% matches (30-3)/30 while 36m column has n=20",
        ],
        [
            "ALT-M4-WALD",
            "PMC4807945.1",
            "Table 2 tr5-tr6",
            "Test whether printed SE=8.50 and SE=3.81 are Wald chi2 statistics or typos, and whether OR=1.27 is 0.27 typo",
            f"Phlegm: SE_ci={se_ci_ph:.3f}, Wald chi2={wchi_ph:.2f} (vs 8.50), W_P(B/SE)={p_bse_ph:.4f}, W_P(B/SE_ci)={p_ci_ph:.4f}",
            f"Rhinitis: exp(-1.30)={math.exp(-1.30):.3f} vs 1.27; SE_ci={se_ci_rh:.3f}, Wald chi2={wchi_rh:.2f} (vs 3.81), W_P(B/SE)={p_bse_rh:.4f}, W_P(B/SE_ci)={p_ci_rh:.4f}",
            "wald_hypothesis_partial_only",
            "Rhinitis Wald chi2 (3.76) is near 3.81, but Phlegm Wald chi2 (3.44) does not match 8.50; OR=1.27 is incompatible with B=-1.30 and CI (0.07-0.97) (0.27->1.27 leading-digit typo)",
        ],
        [
            "ALT-M5-DENOM",
            "PMC6875483.1",
            "Table 3 tr12, tr23; Table 4 tr6",
            "Test complement inversion and alternate denominators on flagged cells",
            f"T3 tr12 100%-466/652={100-100*466/652:.2f}% (printed 28.5%); T4 tr6 29/650={100*29/650:.2f}% (printed 4.5% with denom 350)",
            f"T3 tr23 Mild pers 24/260={100*24/260:.2f}% (printed 9.2%); Mod/sev 19/154={100*19/154:.2f}% vs Total 79/663={100*79/663:.2f}% (printed 11.9%)",
            "exact_transcription_patterns_identified",
            "Each cell matches a specific transcription slip (complement, 650->350, valid n->group n, subgroup->Total copy); raw cohort data unavailable",
        ],
    ]


CITERS = [
    ("citing_article", "PMC11243052", "39478611", "PMC11523672", "10.1186/s12944-024-02338-z", "2024", "Lipids Health Dis", "Gender-specific association between a lipid composite index and asthma among US adults: insights from a population-based study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR11;ctx=1", "no", "Ref CR11 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "39891084", "PMC11786546", "10.1186/s12890-025-03517-z", "2025", "BMC Pulm Med", "Association between the triglyceride glucose body mass index and asthma: evidence from NHANES 2011-2018.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR6;ctx=1", "no", "Ref CR6 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "40507769", "PMC12155609", "10.3390/jcm14114007", "2025", "J Clin Med", "Oxidative Stress and Risk Factors in Adult Patients with Bronchial Asthma: A Clinical Analysis of Representative Biomarkers.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B35-jcm-14-04007;ctx=1", "no", "Ref B35-jcm-14-04007 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "40566616", "PMC12194581", "10.3390/life15060964", "2025", "Life (Basel)", "The Junction of Allergic Inflammation and Atherosclerosis: Pathways and Clinical Implications-A Review.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B57-life-15-00964;ctx=1", "no", "Ref B57-life-15-00964 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "41398807", "PMC12708083", "10.1097/MD.0000000000046312", "2025", "Medicine (Baltimore)", "Causal effects of glutamine and lipid-related metabolites on alopecia areata: A 2-sample Mendelian randomization study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R26;ctx=1", "no", "Ref R26 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "42032193", "", "10.1038/s41390-026-05027-y", "2026", "Pediatr Res", "Pediatric asthma: positive correlation between platelet-to-HDL-C ratio and blood eosinophil counts.", "200", "", "", "no_pmcid_abstract_only", "0", "false", "ref=;ctx=0", "no", "No PMCID in PubMed; abstract checked only (no flagged value in abstract)"),
    ("citing_article", "PMC11243052", "42118762", "PMC13166926", "10.1371/journal.pone.0343182", "2026", "PLoS One", "Identification of a diagnostic metabolomic fingerprint in plasma for eosinophilic granulomatosis with polyangiitis.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=pone.0343182.ref036;ctx=1", "no", "Ref pone.0343182.ref036 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "42227257", "PMC13238992", "10.1530/EOR-2025-0066", "2026", "EFORT Open Rev", "Pathological changes and therapeutic strategies for sarcopenia.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bib167;ctx=1", "no", "Ref bib167 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "42278463", "PMC13256881", "10.3390/ijms27114937", "2026", "Int J Mol Sci", "Raman Spectroscopy Combined with Machine Learning Reveals Myalgic Encephalomyelitis-Associated Biomolecular Signatures at Rest and After Standardized Stress.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B35-ijms-27-04937;ctx=1", "no", "Ref B35-ijms-27-04937 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "42356284", "PMC13305537", "10.3390/nu18121885", "2026", "Nutrients", "Sex-Stratified Correlates of Pulmonary Function in Mexican Children and Adolescents (6-17 Years) with Asthma: An Exploratory Analysis of HDL Cholesterol, BMI, and Pubertal Stage.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B37-nutrients-18-01885;ctx=1", "no", "Ref B37-nutrients-18-01885 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "42445460", "PMC13357908", "10.3389/falgy.2026.1876509", "2026", "Front Allergy", "Routine lipid profiles in allergic disease: a mini review.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B17;ctx=4", "no", "Ref B17 matched (4 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11243052", "42529701", "PMC13417970", "10.18332/tid/222393", "2026", "Tob Induc Dis", "Association of the high-density lipoprotein cholesterol to C-reactive protein ratio with chronic cough in US adults: Effect modification by smoking status.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CIT0015;ctx=0", "no", "Ref CIT0015 matched in bibliography; no inline body xref matched; full-text scan negative"),
    ("citing_article", "PMC11252059", "39834452", "PMC11743723", "10.3389/fnut.2024.1496379", "2024", "Front Nutr", "Association between the healthy eating index 2020 and heart failure among the U.S. middle-aged and older adults from NHANES 2005-2020: a cross-sectional study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ref18;ctx=1", "no", "Keyword match in unrelated table/prose values only; does not repeat flagged target value"),
    ("citing_article", "PMC11252059", "39939646", "PMC11822003", "10.1038/s41598-025-89028-7", "2025", "Sci Rep", "Adherence to combined healthy lifestyle and odds of metabolic syndrome in Iranian adults: the PERSIAN Dena cohort study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR59;ctx=1", "no", "Ref CR59 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11252059", "39991052", "PMC11844003", "10.3389/fmed.2025.1481213", "2025", "Front Med (Lausanne)", "Association of lung health and cardiovascular health (Life's Essential 8).", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B31;ctx=0", "no", "Ref B31 matched in bibliography; no inline body xref matched; full-text scan negative"),
    ("citing_article", "PMC11252059", "40271435", "PMC12014457", "10.3389/fnut.2025.1564197", "2025", "Front Nutr", "Associations of healthy eating index 2020 and its components with non-alcoholic fatty liver disease in type 2 diabetes patients and the mediating roles of metabolic indicators: NHANES 2007-2018.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ref15;ctx=0", "no", "Ref ref15 matched in bibliography; no inline body xref matched; full-text scan negative"),
    ("citing_article", "PMC11252059", "40584096", "PMC12202417", "10.3389/fnut.2025.1578124", "2025", "Front Nutr", "Healthy Eating Index-2020 and bowel habits: a cross-sectional analysis of NHANES.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ref10;ctx=1", "no", "Ref ref10 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11252059", "40857327", "PMC12380332", "10.1371/journal.pntd.0013463", "2025", "PLoS Negl Trop Dis", "Multiscale environmental drivers of human brucellosis transmission in Xinjiang: A spatiotemporal analysis integrating GAM and MaxEnt modeling (2015-2023).", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=pntd.0013463.ref013;ctx=1", "no", "Ref pntd.0013463.ref013 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11252059", "41249977", "PMC12625171", "10.1186/s12887-025-06233-z", "2025", "BMC Pediatr", "Association between five dietary indices and childhood asthma: the mediating role of visceral adiposity indicators using NHANES data.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR20;ctx=2", "no", "Ref CR20 matched (2 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11252059", "41550130", "PMC12811587", "10.1016/j.ijcrp.2025.200567", "2026", "Int J Cardiol Cardiovasc Risk Prev", "Life's Essential 8 and cardiovascular health: Protective effects on chronic respiratory diseases.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bib23;ctx=1", "no", "Ref bib23 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC11252059", "41749189", "PMC13041202", "10.1186/s12883-026-04763-2", "2026", "BMC Neurol", "Association of Healthy Eating Index-2020 scores and its components with epilepsy in US adults: a cross-sectional study of NHANES 2005-2020.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR17;ctx=1", "no", "Keyword match in unrelated table/prose values only; does not repeat flagged target value"),
    ("citing_article", "PMC11252059", "41767114", "PMC12937990", "10.18332/tid/215944", "2026", "Tob Induc Dis", "Association of smoking behavior and time to first cigarette with all-cause and cause-specific mortality: A cohort analysis from the NHANES 2001-2018.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=cit0011;ctx=1", "no", "Ref cit0011 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC12584834", "42011880", "PMC13367243", "10.1093/ehjcvp/pvag025", "2026", "Eur Heart J Cardiovasc Pharmacother", "Monoclonal antibodies targeting IL-5/5R or IL-4/13 pathways in eosinophilic myocarditis: a single-centre experience and systematic literature review.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=pvag025-B10;ctx=1", "no", "Ref pvag025-B10 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC12584834", "42210991", "PMC13212445", "10.3389/fcvm.2026.1818565", "2026", "Front Cardiovasc Med", "Eosinophilic myocarditis: diagnostic pitfalls and therapeutic challenges. A Case Series.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B19;ctx=1", "no", "Ref B19 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC12584834", "42375373", "PMC13310669", "10.3389/fimmu.2026.1844354", "2026", "Front Immunol", "Comparative real-world effectiveness and safety of benralizumab and two mepolizumab dosing regimens in eosinophilic granulomatosis with polyangiitis: a 24-month prospective single-center cohort study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B12;ctx=1", "no", "Ref B12 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC12584834", "42403856", "PMC13332705", "10.7759/cureus.110239", "2026", "Cureus", "Antineutrophil Cytoplasmic Antibody (ANCA)-Positive Eosinophilic Granulomatosis With Polyangiitis Presenting With Refractory Asthma, Mononeuritis Multiplex, and Cutaneous Vasculitis: A Case Report.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=REF20;ctx=1", "yes", "Cites PMC12584834 as '90.9% to 15.4% in 33 patients' (Table 2 36m OCS is 3/20 = 15.0%; 15.4% appears in Table 4 Primary failure 2/12)"),
    ("citing_article", "PMC12584834", "42493505", "", "10.1038/s41572-026-00723-9", "2026", "Nat Rev Dis Primers", "Eosinophilic gastrointestinal diseases.", "200", "", "", "no_pmcid_abstract_only", "0", "false", "ref=;ctx=0", "no", "No PMCID in PubMed; abstract checked only (no flagged value in abstract)"),
    ("citing_article", "PMC12584834", "42741441", "PMC13573855", "10.2147/JIR.S560082", "2026", "J Inflamm Res", "Benralizumab in Severe Eosinophilic Asthma: Toward Disease Control and Evolving Treatment Paradigms.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=cit0050;ctx=1", "no", "Ref cit0050 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6875483", "32400136", "PMC7225005", "10.4168/aair.2020.12.4.729", "2020", "Allergy Asthma Immunol Res", "Impact of Grilling Meat or Fish at Home on Peak Expiratory Flow Rate in Adults With Asthma.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B17;ctx=1", "no", "Ref B17 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6875483", "33102407", "PMC7546904", "10.3389/fped.2020.563093", "2020", "Front Pediatr", "A Suggested Approach for Management of Pediatric Asthma During the COVID-19 Pandemic.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B44;ctx=1", "yes", "Repeats PMC6875483 Table 3 Total mean age 9.47 +/- 4.23 years (vs Table 2 8.90 +/- 2.59; subgroup weighted mean 8.96 +/- 2.59)"),
    ("citing_article", "PMC6875483", "33191676", "PMC7680825", "10.4168/aair.2021.13.1.42", "2021", "Allergy Asthma Immunol Res", "Heterogeneity of Childhood Asthma in Korea: Cluster Analysis of the Korean Childhood Asthma Study Cohort.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B4;ctx=1", "no", "Ref B4 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6875483", "34017764", "PMC8132793", "10.4103/jfmpc.jfmpc_1517_20", "2021", "J Family Med Prim Care", "Prevalence and risk factors of asthma among school going children in urban area of North India.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ref16;ctx=1", "no", "Ref ref16 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6875483", "34212551", "PMC8255342", "10.4168/aair.2021.13.4.655", "2021", "Allergy Asthma Immunol Res", "Exposure to Polyhexamethylene Guanidine Exacerbates Bronchial Hyperresponsiveness and Lung Inflammation in a Mouse Model of Ovalbumin-Induced Asthma.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B15;ctx=1", "no", "Ref B15 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6875483", "36229025", "PMC9650355", "10.3345/cep.2022.00759", "2022", "Clin Exp Pediatr", "Management of patients with allergic diseases in the era of COVID-19.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=b20-cep-2022-00759;ctx=1", "no", "Keyword match in unrelated table/prose values only; does not repeat flagged target value"),
    ("citing_article", "PMC6875483", "38167981", "PMC10762174", "10.1038/s41598-023-50226-w", "2024", "Sci Rep", "Association of exposure to indoor molds and dampness with allergic diseases at water-damaged dwellings in Korea.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=CR19;ctx=2", "no", "Ref CR19 matched (2 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6875483", "39895597", "PMC11791363", "10.4168/aair.2025.17.1.1", "2025", "Allergy Asthma Immunol Res", "Navigating the Asthma Maze in Children Through Trajectories With Allergic Comorbidities.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B22;ctx=1", "no", "Ref B22 matched (1 ctx); does not repeat flagged value"),
    ("citing_article", "PMC6875483", "41332449", "PMC12480151", "10.56786/PHWR.2023.16.26.4", "2023", "Jugan Geongang Gwa Jilbyeong", "[Lessons from Korean Childhood Asthma Study Cohort and Needs for Long-term Prospective Study].", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ref11;ctx=2", "no", "KAS cohort overview (n=674): reports Age 9.0 +/- 2.6 and Male 445/674 (66.0%), echoing PMC6875483 Table 2 (445 male) rather than Table 3 sum (442)"),
]


def build_notices_and_citations() -> list[list[str]]:
    targets = [
        ("target_summary", "PMC11243052", "38999820", "PMC11243052", "10.3390/nu16132070", "2024", "Nutrients", "Association between Serum Lipids and Asthma in Adults-A Systematic Review", "200", "200", "429", "sole_v1", "0", "false", "PM=12; CR=22", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 11/12 PM citers checked in PMC OA S3 full text; OpenAlex HTTP 429"),
        ("target_summary", "PMC11252059", "39021605", "PMC11252059", "10.3389/fnut.2024.1402635", "2024", "Front Nutr", "Association of the Healthy Dietary Index 2020 and its components with chronic respiratory disease among U.S. adults", "200", "200", "429", "sole_v1", "0", "false", "PM=10; CR=13", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 10/10 PM citers checked in PMC OA S3 full text; OpenAlex HTTP 429"),
        ("target_summary", "PMC12584834", "41178590", "PMC12584834", "10.1080/07853890.2025.2581812", "2025", "Ann Med", "Long-term effectiveness and safety of benralizumab in EGPA: a 3-year single-center experience", "200", "200", "429", "sole_v1", "0", "false", "PM=6; CR=8", "yes", "Zero retractions/errata/EOCs in PubMed or CrossRef; 5/6 PM citers checked in full text; 1 citer (PMC13332705) cites '15.4%' OCS rate vs Table 2 15.0%; OpenAlex HTTP 429"),
        ("target_summary", "PMC4807945", "27051275", "PMC4807945", "10.2147/PPA.S98637", "2016", "Patient Prefer Adherence", "Development and validation of a predictive model of failed stepping-down of inhaled corticosteroids in adult asthmatics", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=3", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC6875483", "31743966", "PMC6875483", "10.4168/aair.2020.12.1.86", "2020", "Allergy Asthma Immunol Res", "Associated Factors for Asthma Severity in Korean Children: A Korean Childhood Asthma Study", "200", "200", "429", "sole_v1", "0", "false", "PM=9; CR=14", "yes", "Zero retractions/errata/EOCs in PubMed or CrossRef; 9/9 PM citers checked in full text; 1 citer (PMC7546904) repeats Table 3 mean age 9.47 +/- 4.23; OpenAlex HTTP 429"),
    ]
    return [list(r) for r in targets] + [list(r) for r in CITERS]


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate CSV outputs for direct-asthma-multiflag-4.")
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
