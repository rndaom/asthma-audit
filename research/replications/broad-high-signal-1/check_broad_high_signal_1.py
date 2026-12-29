#!/usr/bin/env python3
"""Reproduce table checks, alternative-explanation tests, and citation tracking for broad-high-signal-1."""

import argparse
import csv
import math
from pathlib import Path

Z95 = 1.959963984540054


def norm_p(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def chi2_1_p(x: float) -> float:
    return math.erfc(math.sqrt(x / 2.0))


def chi2_2x2(a: int, b: int, c: int, d: int, yates: bool = False) -> float:
    n = a + b + c + d
    num = abs(a * d - b * c) - (0.5 * n if yates else 0.0)
    if num < 0.0:
        num = 0.0
    den = (a + b) * (c + d) * (a + c) * (b + d)
    return (n * num * num) / den


def pooled_t(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> float:
    sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / (n1 + n2 - 2)
    return (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))


def anova_f(groups: list[tuple[int, float, float]]) -> tuple[float, int, int]:
    total_n = sum(g[0] for g in groups)
    k = len(groups)
    gm = sum(g[0] * g[1] for g in groups) / total_n
    ssb = sum(g[0] * (g[1] - gm) ** 2 for g in groups)
    ssw = sum((g[0] - 1) * (g[2] ** 2) for g in groups)
    return (ssb / (k - 1)) / (ssw / (total_n - k)), k - 1, total_n - k


def t_two_sided_p(t: float, df: int) -> float:
    steps = 4000
    a, b = 0.0, abs(t)
    h = (b - a) / steps
    coeff = math.exp(math.lgamma((df + 1) / 2.0) - math.lgamma(df / 2.0)) / math.sqrt(df * math.pi)

    def pdf(x: float) -> float:
        return coeff * (1.0 + (x * x) / df) ** (-(df + 1) / 2.0)

    total = pdf(a) + pdf(b)
    total += 4.0 * sum(pdf(a + (2 * i + 1) * h) for i in range(steps // 2))
    total += 2.0 * sum(pdf(a + 2 * i * h) for i in range(1, steps // 2))
    return max(0.0, 1.0 - 2.0 * (total * h / 3.0))


def log_wald_from_ci(est: float, lo: float, hi: float) -> tuple[float, float, float]:
    geom = math.sqrt(lo * hi)
    se = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
    return geom, se, norm_p(math.log(est) / se)


def build_table_checks() -> list[list[str]]:
    rows: list[list[str]] = []

    def add(cid, sid, sec, loc, var, printed_sum, rep, rec, status, affects, notes):
        rows.append([cid, sid, sec, loc, var, printed_sum, rep, rec, status, affects, notes])

    # 1. PMC12558242.1 (Medicine 2025, PMID:41137299, DOI:10.1097/MD.0000000000044772)
    t35_dup = [
        ("R1", "Recurrent URTI (T3) / WBC (T5)", 0.749, 0.121, 10.682, 1.137, 1.286, 1.773),
        ("R2", "Collective life (T3) / CRP (T5)", 0.701, 0.037, 9.004, 1.213, 1.679, 1.681),
        ("R3", "Malnutrition (T3) / PCT (T5)", 0.758, 0.109, 8.889, 1.009, 1.692, 1.825),
        ("R4", "IL-6 (T3 & T5)", 0.607, 0.183, 10.984, 1.835, 1.282, 2.628),
        ("R5", "STAT3 (T3 & T5)", 0.009, 0.004, 6.213, 1.009, 1.002, 1.017),
    ]
    for tbl in ("Table 3", "Table 5"):
        prefix = "T3" if tbl == "Table 3" else "T5"
        for rcode, var, b, se, wald, or_p, lo, hi in t35_dup[:3]:
            expb = math.exp(b)
            w_bse = (b / se) ** 2
            in_ci = lo <= or_p <= hi
            geom = math.sqrt(lo * hi)
            add(
                f"B1-{prefix}-{rcode}",
                "PMC12558242.1",
                tbl,
                f"{prefix} tr{rcode[1]}",
                var,
                "T3 & T5 share identical numeric grid (5/5 rows)",
                f"B={b:.3f}, SE={se:.3f}, Wald={wald:.3f}, OR={or_p:.3f} ({lo:.3f}-{hi:.3f})",
                f"exp(B)={expb:.3f}; (B/SE)^2={w_bse:.3f}; OR_in_CI={str(in_ci).lower()}; geom={geom:.3f}",
                "verbatim_table_dup_and_or_outside_ci",
                "yes",
                "Matches prior broad-review-30000 12/12 yes flags (both ci_outside and beta_exp on T3 & T5 rows 1-3)",
            )
    add(
        "B1-T3T5-R4R5",
        "PMC12558242.1",
        "Tables 3 & 5",
        "T3/T5 tr4-tr5",
        "IL-6 & STAT3 rows",
        "Identical in both tables",
        "IL-6 B=0.607, OR=1.835; STAT3 B=0.009, OR=1.009",
        f"IL-6 exp(B)={math.exp(0.607):.3f}, (B/SE)^2={(0.607/0.183)**2:.3f}; STAT3 exp(B)={math.exp(0.009):.3f}, (B/SE)^2={(0.009/0.004)**2:.3f}",
        "verbatim_table_duplication",
        "yes",
        "IL-6/STAT3 rows are internally plausible on exp(B) but duplicated verbatim across two distinct regression tables",
    )

    c_gender_73 = chi2_2x2(39, 34, 40, 33)
    c_gender_730 = chi2_2x2(390, 340, 400, 330)
    c_rurti_73 = chi2_2x2(23, 50, 11, 62)
    c_coll_73 = chi2_2x2(28, 45, 17, 56)
    c_maln_73 = chi2_2x2(23, 50, 12, 61)
    add(
        "B1-T1-SCALE",
        "PMC12558242.1",
        "Table 1",
        "T1 tr2-tr14",
        "10x scaled group counts vs chi2",
        "Abstract: n=73 vs n=730; Methods/T1: n=730 vs n=730",
        "Gender 390/400 chi2=0.028; RURTI 230/110 chi2=5.521; Coll 280/170 chi2=3.887; Maln 230/120 chi2=4.547",
        f"At n=73/group: chi2={c_gender_73:.3f}, {c_rurti_73:.3f}, {c_coll_73:.3f}, {c_maln_73:.3f}; at n=730 Gender chi2={c_gender_730:.3f}",
        "tenfold_count_scaling",
        "yes",
        "Printed chi2 values reproduce exact n=73 per group counts; T1/T4 headers and Methods print 730 for both arms",
    )
    add(
        "B1-T4-TS",
        "PMC12558242.1",
        "Table 4",
        "T4 tr2-tr6",
        "Biomarker t-statistics (n=73/group)",
        "Header prints n=730 vs n=730",
        "t: WBC=8.217, CRP=6.334, PCT=8.513, IL-6=28.657, STAT3=6.647",
        (
            f"n=73 pooled t: WBC={pooled_t(11.25,3.84,73,7.17,2.93,73):.3f}, "
            f"CRP={pooled_t(12.28,4.09,73,8.58,2.86,73):.3f}, "
            f"PCT={pooled_t(1.22,0.04,73,0.75,0.25,73):.3f}, "
            f"IL-6={pooled_t(55.21,26.60,73,30.71,13.13,73):.3f}, "
            f"STAT3={pooled_t(2.01,0.99,73,1.14,0.52,73):.3f}"
        ),
        "partial_t_mismatch_and_10x_n",
        "yes",
        "CRP and STAT3 match n=73 exactly; WBC differs by 1.000, PCT and IL-6 diverge sharply even at n=73",
    )
    add(
        "B1-T2-SUMS",
        "PMC12558242.1",
        "Table 2",
        "T2 tr2-tr23",
        "Summer infection rate and total counts",
        "Season sum=730; infected sum=140 (vs Abstract n=73)",
        "Summer 20/100 (17.68%); Chest sum=729; Imaging sum=729; WBC sum=728",
        f"20/100={100*20/100:.2f}% (diff={17.68-20.0:+.2f} pp); Abstract also cites OR=1.988, 2.123 absent from T3/T5",
        "percentage_and_abstract_mismatch",
        "yes",
        "Table 2 also contains translation artifacts ('Bedroom symptoms', 'Increase in height')",
    )

    # 2. PMC13265645.1 (Eur J Obstet Gynecol Reprod Biol X 2026, PMID:42305418, DOI:10.1016/j.eurox.2026.100465)
    t4_1326 = [
        ("R1", "Age", 0.054, 0.023, 1.054, 1.008, 1.100, 0.062, "yes", "Wald P crosses 0.05"),
        ("R4", "Smoking history (Yes)", 1.052, 0.467, 2.881, 1.167, 7.364, 0.083, "yes", "Wald P crosses 0.05"),
        ("R7", "Supine sleeping position", 1.426, 0.357, 1.044, 0.508, 1.142, 0.034, "yes", "OR fails exp(B) and CI-consistency"),
        ("R8", "Uterine height", 1.063, 0.412, 3.136, 1.183, 5.671, 0.097, "yes", "Wald P crosses 0.05"),
        ("R9", "Neck circumference", 1.359, 0.489, 2.986, 1.516, 4.319, 0.007, "no_multivar_row_discrepancy", "OR fails exp(B)"),
        ("R10", "Size of tongue", 1.836, 0.528, 2.883, 1.016, 3.892, 0.004, "yes", "OR fails exp(B); LASSO T3 sign is -0.839"),
        ("R13", "Berlin Questionnaire (High risk)", 1.112, 0.629, 1.534, 1.085, 2.035, 0.028, "yes", "OR fails exp(B) and Wald P crosses 0.05; LASSO T3 sign is -2.009"),
        ("R14", "ESS", 2.262, 0.596, 4.105, 2.030, 9.336, 0.0005, "yes", "OR fails exp(B); T1 p=0.249 vs T2 p<0.001"),
    ]
    for rcode, var, b, se, or_p, lo, hi, p_pr, affects, note in t4_1326:
        expb = math.exp(b)
        _, se_ci, _ = log_wald_from_ci(or_p, lo, hi)
        z = b / se
        pw = norm_p(z)
        p_disp = "<0.001" if rcode == "R14" else f"{p_pr:.3f}"
        add(
            f"B2-T4-{rcode}",
            "PMC13265645.1",
            "Table 4",
            f"T4 tr{rcode[1:]}",
            var,
            "Multivariate logistic model (n=828; 302 events)",
            f"B={b:.3f}, SE={se:.3f}, OR={or_p:.3f} ({lo:.3f}-{hi:.3f}), P={p_disp}",
            f"exp(B)={expb:.3f}; SE_ci={se_ci:.3f}; z={z:.3f}; Wald P={pw:.5f}",
            "beta_or_and_or_wald_mismatch",
            affects,
            note,
        )
    add(
        "B2-T2-SUMMARY",
        "PMC13265645.1",
        "Table 2",
        "T2 all rows (121 flags)",
        "Univariate logistic regression summary",
        "121/135 broad-review-20000 confirmed errors",
        "55 beta_exp, 51 beta_stat, 14 beta_wald_p (6 cross 0.05), 1 ci_outside",
        f"Poverty ci_outside: OR=0.956 vs CI (0.972-1.016), in_CI={str(0.972 <= 0.956 <= 1.016).lower()}",
        "systemic_regression_inconsistency",
        "no_univariate_table_2_only",
        "All 135 prior confirmed flags verified as 121 Table 2 + 14 Table 4 (8 beta_exp, 6 beta_wald_p); TC/TG print B=-1.963/-3.966 with z=-0.014/-0.020",
    )
    add(
        "B2-T3T4-COUNT",
        "PMC13265645.1",
        "Tables 1, 3, 4 & prose",
        "T3 tr1-tr9; T1 tr33-34",
        "Predictor count, sign flips, and T1 Alcohol %",
        "Abstract/Results claim 'five variables' selected",
        "T3/T4 list 8 non-zero predictors; Tongue -0.839->+1.836; Berlin -2.009->+1.112",
        f"T1 Alcohol (abnormal n=302): 212/302={100*212/302:.2f}% (printed 71.2%), 90/302={100*90/302:.2f}% (printed 28.8%)",
        "prose_table_mismatch_and_sign_flip",
        "yes",
        "HDP also flips direction between T1 (26.0% vs 16.9%, p=0.010) and T2 (OR=1.083, p=0.668)",
    )

    # 3. PMC13037103.1 (BMC Pediatrics 2026, PMID:41735905, DOI:10.1186/s12887-026-06603-1)
    t4_1303 = [
        ("R1", "Constant", -164.35, 5.964, -32.051, 0.020, "no"),
        ("R2", "Children's age", -1.915, 1.031, -1.754, 0.014, "yes"),
        ("R3", "Only child of family", 2.006, 1.183, 1.402, 0.017, "yes"),
        ("R4", "Caregivers' age", 1.804, 1.009, 1.156, 0.024, "yes"),
        ("R5", "Educational background", -2.655, 1.104, -1.774, 0.008, "yes"),
        ("R6", "Household residence", 2.826, 1.546, 2.001, 0.001, "no"),
    ]
    for rcode, var, b, se, t_pr, p_pr, affects in t4_1303:
        t_bse = b / se
        p_t = t_two_sided_p(t_pr, 208)
        p_bse = t_two_sided_p(t_bse, 208)
        note = "Cited in Abstract/Conclusion as significant (P<0.05) despite non-significant t(208) P" if affects == "yes" else "Matches broad-review-20000 beta_stat/bound check"
        if rcode == "R4":
            note += "; sign flips vs T3 r=-0.585 and Abstract ('younger caregiver age')"
        add(
            f"B3-T4-{rcode}",
            "PMC13037103.1",
            "Table 4",
            f"T4 tr{rcode[1]}",
            var,
            "Multiple linear regression (n=214, df=208)",
            f"B={b:.3f}, SE={se:.3f}, t={t_pr:.3f}, P={p_pr:.3f}",
            f"B/SE={t_bse:.3f}; P(printed t, df=208)={p_t:.4f}; P(B/SE, df=208)={p_bse:.4f}",
            "t_and_p_inconsistent" if affects == "yes" else "b_se_t_mismatch",
            affects,
            note,
        )
    f_age, _, _ = anova_f([(126, 49.08, 8.87), (74, 45.13, 9.07), (14, 43.27, 9.15)])
    f_edu, _, _ = anova_f([(39, 49.96, 9.19), (84, 46.25, 8.42), (66, 43.21, 9.85), (25, 41.06, 8.87)])
    f_rel, _, _ = anova_f([(37, 45.06, 9.20), (165, 46.26, 8.74), (12, 46.19, 9.08)])
    t_gen = pooled_t(46.14, 8.85, 202, 47.81, 9.68, 12)
    t_res = pooled_t(44.96, 9.44, 158, 49.02, 8.37, 56)
    add(
        "B3-T1-STATS",
        "PMC13037103.1",
        "Table 1",
        "T1 tr2/tr5/tr20/tr27/tr48",
        "Univariate t and F statistics",
        "n=214 caregivers",
        "Gender t=4.270 (P=0.143); Age F=1.668 (P=0.012); Rel F=1.775; Educ F=1.270 (P=0.009); Res t=4.771 (P=0.034)",
        f"Gender t={t_gen:.3f}; Age F={f_age:.3f}; Rel F={f_rel:.3f}; Educ F={f_edu:.3f}; Res t={t_res:.3f}",
        "univariate_stat_mismatch",
        "yes",
        "Summary-derived t/F statistics diverge sharply from printed Table 1 values",
    )
    add(
        "B3-T2-SUM",
        "PMC13037103.1",
        "Table 2",
        "T2 tr1-tr4",
        "FoP-Q dimension mean sum vs Total",
        "n=214; 6+4+2=12 items",
        "24.02 + 14.48 + 7.15 vs Total 46.18",
        f"sum={24.02+14.48+7.15:.2f} (diff={46.18-(24.02+14.48+7.15):+.2f})",
        "subscale_sum_mismatch",
        "no",
        "Check of supplementary MOESM1 (figures) and MOESM2 (qualitative table) found no macros or additional regression tables",
    )

    # 4. PMC13433200.1 (Front Immunol 2026, PMID:42553150, DOI:10.3389/fimmu.2026.1831585)
    t11_1343 = [
        ("R1", "Combination therapy", -0.389, 0.735, 0.435, 0.002, 0.516, 0.106, 0.915,
         "Not flagged in prior broad-review-45000 (en-dash minus sign); cited in Results/Discussion as protective factor"),
        ("R2", "Age", 1.463, 0.792, 4.156, 0.016, 3.594, 1.836, 8.354,
         "Matches prior broad-review-45000 (BREV45000-252/253); cited in Results/Discussion as risk factor"),
        ("R3", "Basal oxygenation status", 1.265, 0.673, 3.269, 0.024, 2.843, 1.433, 5.192,
         "Matches prior broad-review-45000 (BREV45000-254/255); cited in Results/Discussion as risk factor"),
    ]
    for rcode, var, b, se, w_pr, p_pr, or_p, lo, hi, note in t11_1343:
        expb = math.exp(b)
        w_bse = (b / se) ** 2
        p_bse = chi2_1_p(w_bse)
        p_wpr = chi2_1_p(w_pr)
        geom = math.sqrt(lo * hi)
        add(
            f"B4-T11-{rcode}",
            "PMC13433200.1",
            "Table 11",
            f"T11 tr{rcode[1]}",
            var,
            "Multivariate logistic model (n=152)",
            f"B={b:.3f}, SE={se:.3f}, Wald={w_pr:.3f}, P={p_pr:.3f}, OR={or_p:.3f} ({lo:.3f}-{hi:.3f})",
            f"exp(B)={expb:.3f}; (B/SE)^2={w_bse:.3f}; P(B/SE)={p_bse:.4f}; P(pr_W)={p_wpr:.4f}; geom={geom:.3f}",
            "or_wald_and_p_mismatch",
            "yes",
            note,
        )
    c_t2 = chi2_2x2(68, 8, 50, 26, False)
    c_t2y = chi2_2x2(68, 8, 50, 26, True)
    c_t10 = chi2_2x2(6, 70, 10, 66, False)
    c_t10y = chi2_2x2(6, 70, 10, 66, True)
    add(
        "B4-T2T10-CHI2",
        "PMC13433200.1",
        "Tables 2 & 10",
        "T2 tr3-4; T10 tr3-4",
        "Total effectiveness & adverse reactions chi2",
        "n=76 vs n=76",
        "T2 68/76 vs 50/76: chi2=8.102 (P=0.004); T10 6/76 vs 10/76: chi2=0.140 (P=0.709)",
        f"T2 chi2={c_t2:.3f} (Yates={c_t2y:.3f}, P={chi2_1_p(c_t2):.5f}); T10 chi2={c_t10:.3f} (Yates={c_t10y:.3f})",
        "chi2_statistic_mismatch",
        "no",
        "T2 remains significant (smaller P than printed); T10 remains non-significant",
    )

    # 5. PMC12189655.1 (Biomedicines 2025, PMID:40564119, DOI:10.3390/biomedicines13061401)
    t4_1218 = [
        ("R2", "Relapse: CRP", 0.072, 0.053, -1.351, 0.176, 0.93, 0.837, 1.033, "no", "B missing minus sign; exp(-0.072)=0.931"),
        ("R8", "Relapse: Pulmonary", 1.918, 0.625, 3.07, 0.002, 3.82, 2.06, 22.61, "no", "OR=3.82 mismatches exp(1.918) and CI"),
        ("R10", "Relapse: Age", 0.061, 0.091, -0.669, 0.502, 0.940, 0.78, 1.12, "no", "B missing minus sign; exp(-0.061)=0.941"),
        ("R13", "Death: ESR", 0.010, 0.013, 0.775, 0.438, 0.010, 0.98, 1.03, "no", "OR=0.010 duplicates B=0.010 and falls outside CI"),
        ("R14", "Death: CRP", 0.009, 0.007, 1.40, 0.003, 1.01, 1.00, 1.023, "yes_secondary_claim", "Printed P=0.003 crosses 0.05 vs z=1.40 (P=0.1615)"),
        ("R15", "Death: Creatinine", 0.33, 0.19, 1.75, 0.028, 1.418, 1.03, 1.93, "yes_secondary_claim", "Printed P=0.028 crosses 0.05 vs z=1.75 (P=0.0801)"),
        ("R16", "Death: Albumin", -0.64, 0.81, -0.79, 0.046, 0.237, 0.05, 0.97, "yes_secondary_claim", "Printed P=0.046 crosses 0.05 vs z=-0.79 (P=0.4295); OR mismatches exp(-0.64)=0.527"),
        ("R20", "Death: Pulmonary", 2.220, 0.743, 2.99, 0.003, 3.21, 2.23, 38.10, "no", "OR=3.21 mismatches exp(2.220) and CI"),
        ("R21", "Death: Age", 0.061, 0.091, -0.669, 0.402, 0.540, 0.60, 2.42, "no", "Duplicates Relapse Age B/SE/z; OR=0.540 outside CI"),
    ]
    for rcode, var, b, se, z_pr, p_pr, or_p, lo, hi, affects, note in t4_1218:
        expb = math.exp(b)
        p_zpr = norm_p(z_pr)
        p_bse = norm_p(b / se)
        in_ci = lo <= or_p <= hi
        add(
            f"B5-T4-{rcode}",
            "PMC12189655.1",
            "Table 4",
            f"T4 tr{rcode[1:]}",
            var,
            "Cohort n=78 (16 deaths, 10 relapses)",
            f"B={b:.3f}, SE={se:.3f}, z={z_pr:.3f}, P={p_pr:.3f}, OR={or_p:.3f} ({lo:.3f}-{hi:.3f})",
            f"exp(B)={expb:.3f}; OR_in_CI={str(in_ci).lower()}; P(pr_z)={p_zpr:.4f}; P(B/SE)={p_bse:.4f}",
            "wald_p_crosses_0_05" if affects == "yes_secondary_claim" else "beta_or_ci_mismatch",
            affects,
            note,
        )
    add(
        "B5-T1T2T3-COUNTS",
        "PMC12189655.1",
        "Tables 1, 2, 3",
        "T1 tr30/tr34; T2 tr4; T3 tr2/tr6/tr11",
        "Doubled counts & cross-table count mismatches",
        "GPA n=44, MPA n=30, EGPA n=4, Total n=78 (16 deaths)",
        "T1 CS GPA=88, MPA=60; MMF Total=27 (23.1%); T2 Arthritis GPA=16 (18.2%), MPA=4 (6.7%); T3 Mort RI=30 (51.7%), Non-RI=2 (5%)",
        f"MMF sum=18/78 ({100*18/78:.2f}%); Arthritis sum=20 vs Total 10 (8/44={100*8/44:.1f}%, 2/30={100*2/30:.1f}%); Mort sum=32 vs Total 16 (2/20={100*2/20:.1f}%)",
        "impossible_or_doubled_counts",
        "yes",
        "T3 also prints MPO Total=32 (vs T1 33) and Non-PI male 4/22 (22.2% vs 18.2%; 4/18=22.2%)",
    )

    return rows


def build_alternatives() -> list[list[str]]:
    return [
        [
            "ALT-B1-N73",
            "PMC12558242.1",
            "Tables 1 & 4",
            "Test whether Table 1 and Table 4 chi2/t values come from n=73 vs n=730 per group",
            f"n=73/group chi2: Gender={chi2_2x2(39,34,40,33):.3f}, RURTI={chi2_2x2(23,50,11,62):.3f}, Coll={chi2_2x2(28,45,17,56):.3f}, Maln={chi2_2x2(23,50,12,61):.3f}",
            f"n=730/group Gender chi2={chi2_2x2(390,340,400,330):.3f}; T4 CRP t={pooled_t(12.28,4.09,73,8.58,2.86,73):.3f}, STAT3 t={pooled_t(2.01,0.99,73,1.14,0.52,73):.3f}",
            "tenfold_scaling_confirmed",
            "Printed T1 chi2 (0.028, 5.521, 3.887, 4.547) and T4 CRP/STAT3 t match n=73 per group, not printed n=730; Abstract states 73 cases vs 730 controls",
        ],
        [
            "ALT-B1-DUP",
            "PMC12558242.1",
            "Tables 3 & 5",
            "Test whether Table 3 and Table 5 represent separate models with coincidentally rounded numbers",
            "All 30 numeric cells (5 rows x 6 columns: B, SE, Wald, P, OR, 95% CI) match verbatim",
            f"Rows 1-3 fail exp(B)=OR (2.115/2.016/2.134 vs 1.137/1.213/1.009) and OR lies outside 95% CI",
            "separate_models_ruled_out",
            "Identical 3-decimal statistics across distinct clinical vs biomarker predictors cannot reflect independent model outputs",
        ],
        [
            "ALT-B2-LASSO",
            "PMC13265645.1",
            "Tables 2, 3, 4",
            "Test whether Table 4 OR mismatches reflect rounding or adjusted coding vs structural mismatch",
            f"Supine OR=1.044 vs exp(1.426)={math.exp(1.426):.3f}; Tongue OR=2.883 vs exp(1.836)={math.exp(1.836):.3f}",
            f"ESS OR=4.105 vs exp(2.262)={math.exp(2.262):.3f}; Berlin OR=1.534 vs exp(1.112)={math.exp(1.112):.3f}",
            "rounding_ruled_out",
            "Discrepancies span up to 5.5x on OR scale and 0.00006 vs 0.034 on P scale; 135 total confirmed errors across Tables 2 and 4",
        ],
        [
            "ALT-B3-DF",
            "PMC13037103.1",
            "Table 4",
            "Test whether smaller df (or one-sided p) reconciles printed Table 4 P values with printed t statistics",
            f"Child age t=-1.754: two-sided P(df=208)={t_two_sided_p(-1.754,208):.4f} (one-sided={t_two_sided_p(-1.754,208)/2:.4f}) vs printed 0.014",
            f"Caregiver age t=1.156: two-sided P={t_two_sided_p(1.156,208):.4f} (one-sided={t_two_sided_p(1.156,208)/2:.4f}) vs printed 0.024",
            "one_sided_and_df_ruled_out",
            "Even one-sided P values remain far above printed 0.008-0.024 on four predictors cited as significant in Abstract and Conclusion",
        ],
        [
            "ALT-B4-WALD",
            "PMC13433200.1",
            "Table 11",
            "Test whether printed P values match either (B/SE)^2 or the printed Wald column",
            f"Combo: P(B/SE)={chi2_1_p((-0.389/0.735)**2):.4f}, P(pr_W=0.435)={chi2_1_p(0.435):.4f} vs printed 0.002",
            f"Age: P(B/SE)={chi2_1_p((1.463/0.792)**2):.4f}, P(pr_W=4.156)={chi2_1_p(4.156):.4f} vs 0.016; Oxygen: P(B/SE)={chi2_1_p((1.265/0.673)**2):.4f}, P(pr_W=3.269)={chi2_1_p(3.269):.4f} vs 0.024",
            "neither_wald_reproduces_p",
            "None of the three rows reproduces its printed P from B/SE or printed Wald, and none reproduces OR from exp(B)",
        ],
        [
            "ALT-B5-SIGN",
            "PMC12189655.1",
            "Table 4",
            "Test sign/rounding vs genuine P-threshold crossings in Death model rows",
            f"Relapse CRP/Age match exp(-B) (0.931/0.941); Death ESR OR=0.010 equals B=0.010",
            f"Death CRP z=1.40 -> P={norm_p(1.40):.4f} (pr 0.003); Creat z=1.75 -> P={norm_p(1.75):.4f} (pr 0.028); Alb z=-0.79 -> P={norm_p(-0.79):.4f} (pr 0.046)",
            "mixed_transcription_and_p_crossings",
            "Several Relapse rows are simple missing-minus typos, whereas all three Death rows (CRP, Creatinine, Albumin) cross 0.05 under Wald z",
        ],
    ]


def build_notices_and_citations() -> list[list[str]]:
    targets = [
        ("target_summary", "PMC12558242", "41137299", "PMC12558242", "10.1097/MD.0000000000044772", "2025", "Medicine", "Risk factors analysis of Mycoplasma pneumoniae infection in children and diagnostic value of IL-6 and STAT3", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=0", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC13265645", "42305418", "PMC13265645", "10.1016/j.eurox.2026.100465", "2026", "Eur J Obstet Gynecol Reprod Biol X", "A sophisticated predictive framework for identifying obstructive sleep apnea syndrome in women with obesity during pregnancy", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=0", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC13037103", "41735905", "PMC13037103", "10.1186/s12887-026-06603-1", "2026", "BMC Pediatr", "Fear of disease progression among caregivers of outpatient children with perianal abscess: a cross-sectional survey", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=0", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC13433200", "42553150", "PMC13433200", "10.3389/fimmu.2026.1831585", "2026", "Front Immunol", "Efficacy of voriconazole combined with caspofungin in treating Chronic Obstructive Pulmonary Disease patients with invasive pulmonary aspergillosis: impacts on clinical outcomes, inflammatory cytokines, and immune markers", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=0", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC12189655", "40564119", "PMC12189655", "10.3390/biomedicines13061401", "2025", "Biomedicines", "Pulmonary and Renal Predictors of Mortality in ANCA-Associated Vasculitis: A Regional Experience from Turkiye", "200", "200", "429", "sole_v1", "0", "false", "PM=3; CR=7", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 3/3 PM citers checked in PMC OA S3 full text; OpenAlex HTTP 429"),
    ]
    citers = [
        ("citing_article", "PMC12189655", "41992585", "PMC13098294", "10.12659/AJCR.951159", "2026", "Am J Case Rep", "Cocaine-Levamisole-Associated Vasculopathy Mimicking ANCA-Associated Vasculitis and Presenting With Pulmonary-Renal Syndrome Requiring VV-ECMO Support.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=b8-amjcaserep-27-e951159;ctx=1", "no", "Ref matched (1 ctx); cites NET/endothelial context only, no flagged value repeated"),
        ("citing_article", "PMC12189655", "42634225", "PMC13500893", "10.1155/genr/3406375", "2026", "Genet Res (Camb)", "Impact of Infection-Related Immune Responses on ANCA-Associated Vasculitis in Finns: A Mendelian Randomization Study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bib-0013;ctx=1", "no", "Ref matched (1 ctx); cites general pulmonary/renal complication risk only, no flagged value repeated"),
        ("citing_article", "PMC12189655", "42715905", "PMC13573694", "10.1016/j.clinsp.2026.101126", "2026", "Clinics (Sao Paulo)", "Predictors of survival and renal replacement therapy in anca-associated vasculitis with renal involvement: An 11-year real-world cohort from North Macedonia.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=bib0024;ctx=1", "no", "Ref matched (1 ctx); cites general pulmonary/outcome link only, no flagged value repeated"),
    ]
    return [list(r) for r in targets + citers]


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate CSV outputs for broad-high-signal-1.")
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
