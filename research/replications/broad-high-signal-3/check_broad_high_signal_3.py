#!/usr/bin/env python3
"""Reproduce table checks, alternative-explanation tests, and citation tracking for broad-high-signal-3."""

import argparse
import csv
import math
from pathlib import Path


def chi2_1_p(x: float) -> float:
    return math.erfc(math.sqrt(x / 2.0))


def chi2_2x2(a: int, b: int, c: int, d: int, yates: bool = False) -> float:
    n = a + b + c + d
    num = abs(a * d - b * c) - (0.5 * n if yates else 0.0)
    if num < 0.0:
        num = 0.0
    return (n * num * num) / ((a + b) * (c + d) * (a + c) * (b + d))


def log_comb(n: int, k: int) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    p0 = math.exp(log_comb(r1, a) + log_comb(r2, c) - log_comb(n, c1))
    total = 0.0
    for x in range(max(0, c1 - r2), min(r1, c1) + 1):
        px = math.exp(log_comb(r1, x) + log_comb(r2, c1 - x) - log_comb(n, c1))
        if px <= p0 + 1e-12:
            total += px
    return total


def pooled_t(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> float:
    sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / (n1 + n2 - 2)
    return (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))


def build_table_checks() -> list[list[str]]:
    rows: list[list[str]] = []

    def add(cid, sid, sec, loc, var, printed_sum, rep, rec, status, affects, notes):
        rows.append([cid, sid, sec, loc, var, printed_sum, rep, rec, status, affects, notes])

    # 1. PMC13433181.1 (Front Cardiovasc Med 2026, PMID:42553073, DOI:10.3389/fcvm.2026.1884303)
    t34 = [
        ("C1-T3-R2", "Table 3", "T3 tr2", "Smoking", 0.817, 0.336, 5.960, 0.005, 2.264, 1.171, 4.377, "no",
         "SE printed as '0336' (missing decimal); P=0.005 vs Wald P=0.015"),
        ("C1-T3-R5", "Table 3", "T3 tr5", "Coronary stenosis", 1.530, 0.390, 15.414, 0.0005, 0.217, 0.101, 0.465, "no",
         "B missing minus sign; exp(-1.530)=0.217 matches OR"),
        ("C1-T3-R8", "Table 3", "T3 tr8", "MAS", 2.775, 0.692, 16.998, 0.0005, 15.235, 4.447, 60.369, "no",
         "OR=15.235 disagrees with exp(2.775)=16.039"),
        ("C1-T3-R13", "Table 3", "T3 tr13", "CACS", 0.865, 0.225, 14.780, 0.005, 2.375, 1.371, 3.379, "no",
         "Printed P=0.005 disagrees with Wald=14.780 (P=0.00012)"),
        ("C1-T4-R5", "Table 4", "T4 tr5", "Coronary stenosis", 0.816, 0.643, 1.613, 0.024, 0.442, 0.125, 1.558, "yes",
         "Printed P=0.024 crosses 0.05 vs Wald=1.613 (P=0.204); B also missing minus sign vs OR=0.442"),
        ("C1-T4-R8", "Table 4", "T4 tr8", "MAS", 1.859, 0.536, 10.369, 0.0005, 5.569, 1.258, 10.642, "no",
         "OR=5.569 disagrees with exp(1.859)=6.417"),
        ("C1-T4-R12", "Table 4", "T4 tr12", "PB", 2.994, 1.100, 7.414, 0.006, 9.967, 2.314, 72.318, "no",
         "OR=9.967 appears missing leading digit 1 vs exp(2.994)=19.965"),
        ("C1-T4-R13", "Table 4", "T4 tr13", "CACS", 0.941, 0.369, 6.503, 0.025, 2.563, 1.273, 3.852, "no",
         "Printed P=0.025 disagrees with Wald=6.503 (P=0.011)"),
    ]
    for cid, sec, loc, var, b, se, w_pr, p_pr, or_p, lo, hi, affects, note in t34:
        expb = math.exp(b)
        wb = (b / se) ** 2
        p_disp = "<0.001" if p_pr == 0.0005 else f"{p_pr:.3f}"
        add(
            cid, "PMC13433181.1", sec, loc, var,
            "Derivation cohort n=280 (46 MACE, 234 non-MACE)",
            f"B={b:.3f}, SE={se:.3f}, Wald={w_pr:.3f}, P={p_disp}, OR={or_p:.3f} ({lo:.3f}-{hi:.3f})",
            f"exp(B)={expb:.3f}; exp(-B)={math.exp(-b):.3f}; (B/SE)^2={wb:.3f}; P(B/SE)={chi2_1_p(wb):.5f}; P(pr_W)={chi2_1_p(w_pr):.5f}",
            "wald_p_crosses_0_05" if affects == "yes" else "beta_or_or_wald_mismatch",
            affects, note,
        )
    add(
        "C1-T1T6-DUP", "PMC13433181.1", "Table 6 vs Table 1 & Supp S1", "T6 tr2-4 vs T1 tr2-4",
        "External validation Age, BMI, Height verbatim duplicated from Derivation",
        "T1 n=46/234; T6 n=91/197; Supp S1 ext n=288",
        "Age 58.93+/-7.20 vs 56.32+/-6.41 (t=2.29, P=0.026); BMI 24.87+/-3.09 vs 23.98+/-2.90; Height 168.70+/-5.32 vs 170.24+/-6.37",
        f"T1 Age weighted mean={(46*58.93+234*56.32)/280:.2f} (S1 deriv=56.75 vs S1 ext=57.14); T6 Age pooled t={pooled_t(58.93,7.20,91,56.32,6.41,197):.3f}",
        "verbatim_cross_cohort_duplication", "yes",
        "Supplemental Table S1 (Table1.docx) lists distinct external cohort means (Age 57.14+/-6.89, BMI 24.26+/-3.01, Height 169.08+/-6.11)",
    )
    add(
        "C1-T2T5T7-EXTRA", "PMC13433181.1", "Tables 2, 5 & 7", "T2 tr7; T5 tr8; T7 tr1-2",
        "Additional t, AUC-CI, SE, and Youden mismatches",
        "T2/T5 derivation n=280; T7 external n=288",
        "T2 Plaque t=19.557; T5 MAS AUC=0.689 (0.750-0.892); T7 Stenosis SE=6.484, Youden=0.729; Plaque SE=395.765",
        f"T2 Plaque pooled t={pooled_t(22.42,4.67,46,17.37,3.43,234):.3f}; MAS in CI={str(0.750<=0.689<=0.892).lower()}; T7 Stenosis Youden={0.729+0.924-1:.3f}",
        "roc_and_t_mismatch", "yes",
        "External validation ROC SE values (6.484 and 395.765) are incompatible with valid AUC standard errors",
    )

    # 2. PMC12323848.1 (Braz Oral Res 2025, PMID:40767661, DOI:10.1590/1807-3107bor-2025.vol39.078)
    shifts = [
        ("C2-T3-ALL", "Table 3", "T3 tr2-8", "Oral manifestations (7 predictors)",
         "Sex OR=14.149 (100.497-1.992); Dep/Anx OR=18.550 (126.667-2.717); Symptoms OR=100.235 (132.054-76.083)",
         f"exp(0.347)={math.exp(0.347):.4f} vs 14.149/10={14.149/10:.4f}; 100.497/100={100.497/100:.4f}; exp(0.618)={math.exp(0.618):.4f} vs 18.550/10={18.550/10:.4f}",
         "Abstract prints unshifted OR=1.855 (1.267-2.717), 1.729 (1.189-2.516), 1.630 (1.123-2.367)"),
        ("C2-T4-ALL", "Table 4", "T4 tr1-7", "Taste disorder (Intercept + 6 predictors)",
         "Intercept Z=-97.863; Sex Z=21.432, CI 10.350-2.161; Headache Z=56.302, CI 18.581-3.601",
         f"0.402/0.188={0.402/0.188:.3f} (21.432/10={21.432/10:.3f}); 10.350/10={10.350/10:.3f}; exp(0.402)={math.exp(0.402):.4f}",
         "Systemic 10x shift on Z and lower CI bound across 7/7 Table 4 rows (6 reversed CIs)"),
        ("C2-T5-ALL", "Table 5", "T5 tr2-6", "Xerostomia (5 predictors)",
         "Sex OR=16.643 (10.361-26.734); Fever OR=17.918 (11.996-26.763); Hygiene OR=21.400 (12.628-36.264)",
         f"exp(0.509)={math.exp(0.509):.4f} vs 16.643/10={16.643/10:.4f}; CI/10=1.036-2.673",
         "Both OR and both 95% CI bounds shifted 10x across all 5 predictor rows"),
        ("C2-T6-ALL", "Table 6", "T6 tr1, tr3-8", "Halitosis (Intercept + 6 predictors)",
         "Intercept B=-27.127; Malaise B=12.494, OR=34.883 (17.655-6.892); Chronic OR=18.786 (11.703-3.016)",
         f"exp(-2.7127)={math.exp(-2.7127):.4f}; exp(1.2494)={math.exp(1.2494):.4f} vs 34.883/10={34.883/10:.4f}; 17.655/10={17.655/10:.4f}",
         "10x shift on Intercept B, Malaise B, all 6 ORs, and all 6 lower CI bounds (6 reversed CIs)"),
    ]
    for cid, sec, loc, var, rep, rec, note in shifts:
        add(cid, "PMC12323848.1", sec, loc, var, "47/47 broad-review-35000 confirmed errors across T3-T6", rep, rec, "decimal_shift_10x_100x", "no", note)
    add(
        "C2-T2-BG", "PMC12323848.1", "Table 2", "T2 tr143-144",
        "Bleeding gum percentage & Burning sensation CI",
        "Sample n=846",
        "Bleeding gum: 24 (3.9%); Burning sensation: 30 (3.55%, CI 3.19-5.97)",
        f"24/846={100*24/846:.2f}% (diff={3.9-100*24/846:+.2f} pp); Burning CI duplicates Salivary gland row (37, 4.37%)",
        "percentage_and_ci_dup", "no",
        "Minor descriptive-table errors; prose/abstract conclusions cite unshifted regression ORs",
    )

    # 3. PMC12384857.1 (Medicine 2025, PMID:40859527, DOI:10.1097/MD.0000000000043765)
    add(
        "C3-T2-ALL35", "PMC12384857.1", "Table 2", "T2 tr1-tr35",
        "ALL 35 MR rows: P value column equals upper 95% CI bound",
        "7 exposures x 5 methods = 35 rows (23 flagged p>1 in broad-review-35000)",
        "CRS 3-HB IVW: OR=0.6721 (0.5074-0.8903), P=.8903; MR-Egger UL=2.2279, P=2.2279; NP TG/PG IVW: UL=.9685, P=.9685",
        "35/35 rows copy upper 95% CI bound into P value column (23 > 1.0; 12 <= 1.0)",
        "column_copied_upper_ci_into_p", "no",
        "Results prose prints real P values (e.g., 3-HB P=.0056, Histidine P=.0034, VLDL TC/TL P=.0461, NP TG/PG P=.0091); s001.pdf has leave-one-out plots only",
    )

    # 4. PMC11869749.1 (BMC Sports Sci Med Rehabil 2025, PMID:40022256, DOI:10.1186/s13102-025-01082-w)
    add(
        "C4-T2-ALL", "PMC11869749.1", "Table 2", "T2 tr2-13",
        "26/29 confirmed CI errors (sign/dash-fusion, reversed, duplicate)",
        "3 arms x n=15 (N=45)",
        "6-MWT CG MD=8.67 (-14.65-2.68); 6PBRT F-IMT MD=17.19 (19.60-14.78); QF R IMT MD=13.70 (-7.34-0.25); HG R F-IMT MD=-5.32 (-7.62-7.62)",
        "6-MWT sign-flipped CI (-14.65 to -2.68) vs MD=+8.67; QF R IMT copies CG CI (-7.34-0.25) verbatim; HG R F-IMT symmetric (-7.62-7.62)",
        "ci_sign_fusion_dup_and_outside", "no",
        "26 Table 2 flags (25 ci_outside, 1 ci_reversed) in broad-review-55000; Results prose summarizes group differences without citing malformed CIs",
    )
    add(
        "C4-T2-TUG", "PMC11869749.1", "Table 2", "T2 tr7",
        "TUG mean differences vs baseline/post means",
        "3 arms x n=15",
        "CG 7.98->7.62, MD=1.35 (0.63-2.07); IMT 15.28->11.78, MD=2.17 (1.35-2.98); F-IMT 10.02->8.11, MD=2.25 (1.60-2.84)",
        f"Raw diffs: CG={7.98-7.62:.2f}, IMT={15.28-11.78:.2f}, F-IMT={10.02-8.11:.2f} (covariate-adjusted ANCOVA possible)",
        "possible_ancova_adjustment_note", "no",
        "Table footnote notes ANCOVA test; large baseline TUG imbalance (7.98 vs 15.28 s) can shift adjusted MDs away from raw diffs",
    )
    add(
        "C4-T3-ALL", "PMC11869749.1", "Table 3", "T3 tr2-11",
        "3/29 confirmed CI errors + IPAQ vigorous IMT 0.00->0.00",
        "3 arms x n=15",
        "FEV1/FVC F-IMT -1.08 (-2.19-0.29); SF-36 PH IMT -2.70 (-2.08-7.49); IPAQ tot CG -146.51 (257.09-35.93); IPAQ vig IMT 0.00->0.00 MD=-75.73",
        "SF-36 PH CI (-2.08-7.49) excludes MD=-2.70; IPAQ tot CG CI reversed (257.09-35.93); IPAQ vig IMT raw diff=0.00 vs MD=-75.73",
        "ci_outside_reversed_and_zero_arm", "no",
        "3 Table 3 flags (2 ci_outside, 1 ci_reversed) in broad-review-55000; IPAQ vig MD=-75.73 (p=0.341) could reflect ANCOVA baseline adjustment",
    )

    # 5. PMC10926337.1 (Indian J Anaesth 2024, PMID:38476546, DOI:10.4103/ija.ija_620_23)
    c_ext = chi2_2x2(16, 14, 24, 6, False)
    c_ext_y = chi2_2x2(16, 14, 24, 6, True)
    p_fish = fisher_two_sided(16, 14, 24, 6)
    add(
        "C5-T3-PRIM", "PMC10926337.1", "Table 3", "T3 tr1-tr2",
        "Primary outcome: Successful extubation vs Reintubation (complements)",
        "Group H n=30, Group B n=30",
        "Successful extubation: 16 vs 24 (P=0.044); Reintubation: 14 vs 6 (P=0.305)",
        f"Exact complement chi2={c_ext:.3f} (P={chi2_1_p(c_ext):.4f}); Yates={c_ext_y:.3f} (P={chi2_1_p(c_ext_y):.4f}); Fisher={p_fish:.4f}",
        "complementary_p_contradiction", "yes",
        "Complementary 2x2 tables must share identical P; P=0.044 is repeated by citing article PMC12338465",
    )
    add(
        "C5-T3-TIME", "PMC10926337.1", "Table 3 vs Prose", "T3 tr4-tr5",
        "Time of reintubation counts vs prose and total",
        "Reintubated total: 14+6=20",
        "T3: Within 24h 5 vs 4; 24-48h 5 vs 4; Prose: 9/14 (H) and 2/6 (B) within 24h",
        f"T3 sum={(5+4)+(5+4)} (vs 20); Prose within-24h sum={9+2} (vs T3 {5+4})",
        "count_and_prose_mismatch", "yes",
        "Table 3 duplicates '5 | 4 | 0.336' across both time-of-reintubation rows",
    )
    add(
        "C5-T3-CIs", "PMC10926337.1", "Tables 2 & 3", "T2 tr10; T3 tr7-45",
        "18/18 broad-review-55000 CI errors (sign-flipped & detached CIs)",
        "1 in Table 2 + 17 in Table 3",
        "HR 1h MD=-10.8 (3.8, 17.8); HR 24h MD=-10.6 (0.8, 6.7); SpO2 24h MD=0.4 (4.6, 6.6); pCO2 1h MD=0.2 (-5.2, 2.8); Comfort P='0/005'",
        f"HR 24h raw diff=90.9-90.3={90.9-90.3:.1f} (vs -10.6); HR 36/48h raw diff=82.5-89.9={82.5-89.9:.1f} (vs 0.6)",
        "sign_flipped_and_detached_cis", "no",
        "Most rows negate the CI sign relative to Group H - Group B MD; SpO2 24h CI (4.6, 6.6) is completely detached from MD=0.4",
    )
    add(
        "C5-T3-DUP", "PMC10926337.1", "Table 3 & Table 2", "T3 tr10-11, tr19-20, tr25-26; T2 tr12",
        "Duplicate rows, missing 12h rows, and Cough count",
        "Group H n=30, Group B n=30",
        "HR 36h==48h; SpO2 1h printed twice (12h missing); MAP 1h printed twice (12h missing); T2 Cough B=2/8",
        f"T2 Cough Group B sum={2+8} vs n=30; Prose says 'RR and MAP higher in Group B' while T3 RR is higher in Group H (27.6 vs 21.4, 29.2 vs 21.6, 25.1 vs 22.0)",
        "duplicate_rows_and_direction_flip", "yes",
        "Exact row duplication drops 12h SpO2 and MAP; Cough Group B likely missing leading digit (22/8)",
    )

    return rows


def build_alternatives() -> list[list[str]]:
    return [
        [
            "ALT-C1-T6", "PMC13433181.1", "Tables 1, 6 & Supp S1",
            "Test whether Table 6 Age/BMI/Height match External Validation (n=288) vs Derivation (n=280)",
            f"T1 weighted Age={(46*58.93+234*56.32)/280:.2f} (Supp S1 deriv=56.75); BMI={(46*24.87+234*23.98)/280:.2f} (S1 deriv=24.13)",
            f"Supp S1 ext n=288: Age=57.14+/-6.89, BMI=24.26+/-3.01, Height=169.08+/-6.11; T6 Age t(91,197)={pooled_t(58.93,7.20,91,56.32,6.41,197):.3f} vs 2.29",
            "derivation_rows_copied_into_t6",
            "Table 6 copies Derivation Table 1 rows verbatim for Age, BMI, and Height, contradicting External Validation means in Supplemental Table S1",
        ],
        [
            "ALT-C1-STENOSIS", "PMC13433181.1", "Table 4 tr5",
            "Test whether Coronary stenosis P=0.024 matches Wald=1.613 or (B/SE)^2",
            f"P(printed Wald=1.613)={chi2_1_p(1.613):.5f}; P((0.816/0.643)^2={((0.816/0.643)**2):.3f})={chi2_1_p((0.816/0.643)**2):.5f}",
            f"exp(-0.816)={math.exp(-0.816):.3f} vs printed OR=0.442; CI (0.125-1.558) spans 1.0",
            "non_significant_confirmed",
            "Both printed Wald and B/SE yield P=0.204 and the 95% CI includes 1.0, contradicting printed P=0.024",
        ],
        [
            "ALT-C2-SHIFT", "PMC12323848.1", "Tables 3-6",
            "Test whether systematic 10x / 100x decimal shifts explain all 47 errors",
            f"T3 Sex: exp(0.347)={math.exp(0.347):.4f} vs 14.149/10={14.149/10:.4f}, 100.497/100={100.497/100:.4f}",
            f"T4 Sex Z: 0.402/0.188={0.402/0.188:.3f} vs 21.432/10={21.432/10:.3f}; T6 Malaise: exp(1.2494)={math.exp(1.2494):.4f} vs 34.883/10={34.883/10:.4f}",
            "decimal_shift_explains_all_47",
            "Consistent with locale decimal-separator parsing during typesetting (e.g., Abstract retains unshifted ORs 1.855, 1.729, 1.630)",
        ],
        [
            "ALT-C3-UL", "PMC12384857.1", "Table 2 (35 rows)",
            "Test whether Table 2 P-value column copies upper 95% CI bound across all rows",
            "35/35 rows have P value == upper 95% CI bound (23 > 1.0; 12 <= 1.0)",
            "Results prose prints distinct valid P values (3-HB P=.0056, Histidine P=.0034, VLDL TC/TL P=.0461, NP TG/PG P=.0091)",
            "column_overwrite_confirmed",
            "Confirmed typesetting/column-mapping error affecting 100% of Table 2 rows, not just the 23 values exceeding 1.0",
        ],
        [
            "ALT-C4-DASH", "PMC11869749.1", "Tables 2 & 3",
            "Test whether dash-fusion explains the CI flags vs separate duplicate/ANCOVA anomalies",
            "Sign-restoring upper bounds reconciles many rows (e.g., 6-MWT CG -14.65 to -2.68)",
            "Does NOT explain QF R IMT verbatim copying CG CI (-7.34-0.25) for MD=13.70, HG R F-IMT (-7.62-7.62), or SF-36 PH IMT (-2.08-7.49) vs MD=-2.70",
            "partial_explanation_only",
            "Dash-fusion accounts for negative-bound formatting, while duplicate/detached CIs remain unexplained table errors",
        ],
        [
            "ALT-C5-COMP", "PMC10926337.1", "Table 3 tr1-tr2",
            "Test Pearson chi2, Yates chi2, and Fisher exact P on 16/30 vs 24/30 (complements 14/30 vs 6/30)",
            f"Pearson chi2={chi2_2x2(16,14,24,6,False):.3f} (P={chi2_1_p(chi2_2x2(16,14,24,6,False)):.4f}); Yates P={chi2_1_p(chi2_2x2(16,14,24,6,True)):.4f}",
            f"Fisher exact two-sided P={fisher_two_sided(16,14,24,6):.4f} vs printed P=0.044 and P=0.305",
            "neither_matches_printed_pair",
            "No standard 2x2 test produces P=0.044 for success and P=0.305 for its exact complement reintubation; sign-flip explains separate CI flags in T2/T3",
        ],
    ]


def build_notices_and_citations() -> list[list[str]]:
    targets = [
        ("target_summary", "PMC13433181", "42553073", "PMC13433181", "10.3389/fcvm.2026.1884303", "2026", "Front Cardiovasc Med", "Development of a MACE risk prediction model based on CCTA-derived quantitative parameters: a proof-of-concept study", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=0", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC12323848", "40767661", "PMC12323848", "10.1590/1807-3107bor-2025.vol39.078", "2025", "Braz Oral Res", "Oral manifestations of COVID-19 vaccinated individuals, post-infection, and different variants: a Brazilian population study", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=0", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC12384857", "40859527", "PMC12384857", "10.1097/MD.0000000000043765", "2025", "Medicine", "Mendelian randomization analysis of 233 metabolites in chronic rhinosinusitis and nasal polyps", "200", "200", "429", "sole_v1", "0", "false", "PM=0; CR=1", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 0 PubMed citers; OpenAlex HTTP 429"),
        ("target_summary", "PMC11869749", "40022256", "PMC11869749", "10.1186/s13102-025-01082-w", "2025", "BMC Sports Sci Med Rehabil", "The effectiveness of functional inspiratory muscle training on exercise capacity and peripheral muscle strength in patients with essential hypertension: a three-arm randomized controlled trial", "200", "200", "429", "sole_v1", "0", "false", "PM=3; CR=6", "no", "Zero retractions/errata/EOCs in PubMed or CrossRef; 2/3 PM citers checked in PMC OA S3 full text (1 no PMCID); OpenAlex HTTP 429"),
        ("target_summary", "PMC10926337", "38476546", "PMC10926337", "10.4103/ija.ija_620_23", "2024", "Indian J Anaesth", "Effectiveness of high flow nasal cannula (HFNC) versus bilevel positive airway pressure (BiPAP) in preventing tracheal reintubation in patients with high risk of extubation failure in intensive care unit - A randomised comparative trial", "200", "200", "429", "sole_v1", "0", "false", "PM=5; CR=13", "yes", "Zero retractions/errata/EOCs in PubMed or CrossRef; 4/5 PM citers checked in PMC OA S3 full text (1 HTTP 404); PMC12338465 repeats 16/30 vs 24/30, P=0.044; OpenAlex HTTP 429"),
    ]
    citers = [
        ("citing_article", "PMC10926337", "40800695", "PMC12338465", "10.4103/ija.ija_559_25", "2025", "Indian J Anaesth", "Enhancing clinical decision-making: The imperative of reporting number needed to treat in anaesthesia research.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R5;ctx=1", "yes", "Repeats '16/30 vs 24/30, P=0.044' (exact Pearson P=0.0285, Yates P=0.0552, Fisher P=0.0539; T3 complement prints P=0.305)"),
        ("citing_article", "PMC10926337", "42307314", "PMC13155773", "10.62675/2965-2774.20260371", "2026", "Crit Care Sci", "The efficacy of high-flow nasal cannula versus non-invasive mechanical ventilation in preventing reintubation in patients at high risk of extubation failure: systematic review and meta-analysis with trial sequential analysis.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B11,B32;ctx=7", "no", "Systematic review citing Kumari 2024 (n=30/30, age 53+/-16 vs 53+/-18); does not repeat flagged P=0.044/0.305 or detached CIs"),
        ("citing_article", "PMC10926337", "42371750", "PMC13519360", "10.1093/ajrccm/aamag302", "2026", "Am J Respir Crit Care Med", "Noninvasive respiratory support for adult patients with acute respiratory failure: an official American Thoracic Society Clinical Practice Guideline.", "200", "", "", "pmc_s3_404", "0", "false", "ref=;ctx=0", "no", "PMC OA S3 returned HTTP 404 (no flagged value in PubMed abstract)"),
        ("citing_article", "PMC10926337", "42554971", "PMC13446969", "10.1097/CCE.0000000000001452", "2026", "Crit Care Explor", "High-Flow Nasal Cannula Versus Noninvasive Ventilation for Prevention of Reintubation in High-Risk Critically Ill Patients (HIGH-FLOW OXY): An Informative Systematic Review and Meta-Analysis.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R34;ctx=4", "no", "Systematic review citing Kumari 2024 for BMI 27-28 subgroup; does not repeat flagged CI or P=0.305"),
        ("citing_article", "PMC10926337", "43142026", "PMC13838005", "10.4103/ija.ija_398_26", "2026", "Indian J Anaesth", "Comparison of ROX index versus HACOR scale in predicting failure of non-invasive ventilation in patients with acute hypoxaemic respiratory failure: A retrospective observational study.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=R2;ctx=1", "no", "Ref matched (1 ctx); general NIV context only, no flagged value repeated"),
        ("citing_article", "PMC11869749", "41595943", "PMC12837156", "10.3390/bioengineering13010011", "2025", "Bioengineering (Basel)", "Respiratory Muscle Training Combinations in Amateur Runners: A Randomized Trial of Pulmonary Function, Respiratory Muscle Strength, and Exercise Capacity.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=B55-bioengineering-13-00011;ctx=1", "no", "Ref matched (1 ctx); general RMT context only, no flagged value repeated"),
        ("citing_article", "PMC11869749", "42173128", "PMC13240225", "10.1002/ejsc.70139", "2026", "Eur J Sport Sci", "The Effects of Inspiratory Muscle Training on Diaphragm Thickness, Respiratory Muscle Strength, Balance, and Core Stability in Professional Dancers: A Randomized Controlled Trial.", "200", "", "", "pmc_s3_v1_200", "0", "false", "ref=ejsc70139-bib-0018;ctx=1", "no", "Ref matched (1 ctx); diaphragm/core context only, no flagged value repeated"),
        ("citing_article", "PMC11869749", "42557424", "", "10.1007/s11255-026-05312-z", "2026", "Int Urol Nephrol", "Does the choice of inspiratory muscle training modality affect respiratory and peripheral muscle function in chronic kidney disease?", "200", "", "", "no_pmcid_abstract_only", "0", "false", "ref=;ctx=0", "no", "No PMCID in PubMed; abstract checked only (no flagged value in abstract)"),
    ]
    return [list(r) for r in targets + citers]


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate CSV outputs for broad-high-signal-3.")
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
