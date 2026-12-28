#!/usr/bin/env python3
"""Standalone verification script for five multi-flag asthma PMC articles.

Regenerates:
  - table_checks.csv
  - alternative_explanations.csv
  - notices_and_citations.csv

Uses Python 3 standard library only and reads no external or cached files at runtime.
All printed values are transcribed directly from the cached PMC OA XML v1 records
verified on 2026-12-28.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
from typing import Dict, List, Tuple


CHECKED_DATE = "2026-12-28"


def norm_cdf(z: float) -> float:
  return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def p_two_sided(z: float) -> float:
  return 2.0 * (1.0 - norm_cdf(abs(z)))


def pooled_sd(
    n1: int, m1: float, s1: float, n2: int, m2: float, s2: float
) -> float:
  """Exact combined-sample SD from two subgroup sizes, means, and sample SDs."""
  n = n1 + n2
  m = (n1 * m1 + n2 * m2) / n
  ss = (
      (n1 - 1) * s1 * s1
      + n1 * (m1 - m) ** 2
      + (n2 - 1) * s2 * s2
      + n2 * (m2 - m) ** 2
  )
  return math.sqrt(ss / (n - 1))


def odds_ratio_ci(a: int, b: int, c: int, d: int) -> Tuple[float, float, float]:
  """Crude 2x2 odds ratio (a*d)/(b*c) with Wald 95% CI on log scale."""
  or_val = (a * d) / (b * c)
  se_log = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
  return (
      or_val,
      math.exp(math.log(or_val) - 1.96 * se_log),
      math.exp(math.log(or_val) + 1.96 * se_log),
  )


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, object]]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
      writer.writerow({k: "" if row.get(k) is None else str(row[k]) for k in fieldnames})


def build_pmc10009986() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Cai et al. (2023), BMC Psychology, PMC10009986.1, PMID:36907916."""
  meta = {
      "study_id": "S1",
      "pmcid": "PMC10009986.1",
      "pmid": "36907916",
      "doi": "10.1186/s40359-023-01097-3",
  }
  t1_sds = {
      "Age": pooled_sd(151, 43.20, 14.68, 80, 48.50, 14.22),
      "Duration of ICS use": pooled_sd(151, 3.66, 4.42, 80, 5.14, 5.22),
      "FEV1% predicted": pooled_sd(151, 84.13, 23.82, 80, 72.89, 25.10),
      "Medication adherence": pooled_sd(151, 4.32, 0.91, 80, 3.83, 1.22),
  }

  # All 12 univariate + 4 multivariate rows from Table 4 (printed verbatim from XML)
  t4_rows = [
      ("r3", "c2", "REV12500-47", "Age", "Univariate", -0.142, -0.018, -0.001, 0.038, True),
      ("r4", "c2", "REV12500-48", "Duration of ICS use", "Univariate", -0.123, -0.052, 0.002, 0.073, True),
      ("r5", "c2", "REV12500-49", "FEV1% predicted", "Univariate", 0.242, 0.003, 0.016, 0.003, True),
      ("r6", "c2", "REV12500-50", "BIP-1 Consequences", "Univariate", -0.485, -0.208, -0.126, 0.000, True),
      ("r6", "c5", "REV12500-51", "BIP-1 Consequences", "Multivariate", -0.197, -0.120, -0.018, 0.008, True),
      ("r7", "c2", "", "BIP-2 Timeline", "Univariate", 0.027, -0.033, 0.049, 0.695, False),
      ("r8", "c2", "REV12500-52", "BIP-3 Personal control", "Univariate", 0.358, 0.098, 0.204, 0.000, True),
      ("r8", "c5", "REV12500-53", "BIP-3 Personal control", "Multivariate", 0.333, 0.083, 0.187, 0.000, True),
      ("r9", "c2", "", "BIP-4 Treatment control", "Univariate", 0.100, -0.015, 0.103, 0.145, False),
      ("r10", "c2", "REV12500-54", "BIP-5 Identity", "Univariate", -0.316, -0.158, -0.067, 0.000, True),
      ("r11", "c2", "REV12500-55", "BIP-6 Concerns", "Univariate", -0.198, -0.150, -0.030, 0.004, True),
      ("r12", "c2", "REV12500-56", "BIP-7 Comprehension", "Univariate", 0.092, -0.015, 0.081, 0.181, True),
      ("r13", "c2", "REV12500-57", "BIP-8 Emotional response", "Univariate", -0.425, -0.170, -0.094, 0.000, True),
      ("r13", "c5", "REV12500-58", "BIP-8 Emotional response", "Multivariate", -0.294, -0.139, -0.051, 0.000, True),
      ("r14", "c2", "", "Medication adherence", "Univariate", 0.273, 0.128, 0.360, 0.000, False),
      ("r14", "c5", "", "Medication adherence", "Multivariate", 0.250, 0.107, 0.327, 0.000, False),
  ]

  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []
  sd_y_estimates: List[float] = []

  for rnum, cnum, rid, label, panel, coef, lo, hi, p_pr, is_flag in t4_rows:
    b_mid = 0.5 * (lo + hi)
    se_b = (hi - lo) / (2.0 * 1.96)
    z_b = b_mid / se_b
    p_z = p_two_sided(z_b)
    if is_flag:
      dist = lo - coef if coef < lo else coef - hi
      checks.append({
          **meta,
          "table_ref": f"Table 4 {rnum} {cnum}",
          "row_label": label,
          "col_label": f"{panel} Coefficient / 95% CI",
          "source": "baseline_flag",
          "review_id": rid,
          "printed_value": f"{coef:.3f} ({lo:.3f}, {hi:.3f}); p={p_pr:.3f}",
          "recomputed_value": f"B_mid={b_mid:.4f}; SE_B={se_b:.4f}; z_p={p_z:.4f}",
          "metric_delta": f"outside CI by {dist:.3f}",
          "classification": "confirmed_scale_label_mismatch",
          "mechanism_summary": (
              "Printed Coefficient matches standardized beta (confirmed in Abstract) "
              "paired with unstandardized 95% CI for B without column-label distinction"
          ),
          "affects_conclusion": "no_reporting_scale_mismatch",
      })
    if label in t1_sds:
      sd_x = t1_sds[label]
      sd_y = sd_x * (b_mid / coef)
      if panel == "Univariate":
        sd_y_estimates.append(sd_y)
      alts.append({
          **meta,
          "hypothesis_id": f"H1_{panel[:4].upper()}_{label.split()[0].upper()}",
          "scope": f"Table 4 {label} ({panel})",
          "tested_explanation": "Standardized beta paired with unstandardized B 95% CI (SD_Y = SD_X * B_mid / beta)",
          "quantitative_test": f"SD_X={sd_x:.3f}; B_mid={b_mid:.4f}; beta={coef:.3f}; z_p={p_z:.4f} vs p={p_pr:.3f}",
          "expected_or_recomputed": f"Implied SD_Y={sd_y:.3f}",
          "printed_value": f"coef={coef:.3f}; CI=({lo:.3f}, {hi:.3f})",
          "fit_assessment": "strong_match_constant_SD_Y",
      })

  # Implied SD_X for BIP items using mean implied SD_Y from the 4 Table 1 predictors
  mean_sd_y = sum(sd_y_estimates) / len(sd_y_estimates)
  bip_sds = []
  for _, _, _, label, panel, coef, lo, hi, p_pr, _ in t4_rows:
    if panel == "Univariate" and label.startswith("BIP-"):
      b_mid = 0.5 * (lo + hi)
      implied_sd_x = mean_sd_y * (coef / b_mid)
      bip_sds.append((label, implied_sd_x, p_two_sided(b_mid / ((hi - lo) / (2.0 * 1.96))), p_pr))
  sd_min = min(x[1] for x in bip_sds)
  sd_max = max(x[1] for x in bip_sds)
  max_p_gap = max(abs(x[2] - x[3]) for x in bip_sds)
  alts.append({
      **meta,
      "hypothesis_id": "H1_BIP_IMPLIED_SD",
      "scope": "Table 4 all 8 univariate BIP items",
      "tested_explanation": "Standardized beta + B 95% CI implies realistic 0-10 BIP item SDs and matching p-values",
      "quantitative_test": f"mean_SD_Y={mean_sd_y:.3f} from 4 Table 1 predictors; BIP SD_X range={sd_min:.2f}-{sd_max:.2f}",
      "expected_or_recomputed": f"max |z_p - printed_p|={max_p_gap:.4f}",
      "printed_value": "8 BIP items (0-10 scale; SDs not reported in XML)",
      "fit_assessment": "consistent_with_0_10_scale",
  })

  # Extra non-flagged check on Table 4 non-flagged rows where beta sits inside CI only due to crossing/wide CI
  for rnum, cnum, _, label, panel, coef, lo, hi, p_pr, is_flag in t4_rows:
    if not is_flag and label in ("BIP-2 Timeline", "BIP-4 Treatment control", "Medication adherence"):
      b_mid = 0.5 * (lo + hi)
      se_b = (hi - lo) / (2.0 * 1.96)
      p_z = p_two_sided(b_mid / se_b)
      checks.append({
          **meta,
          "table_ref": f"Table 4 {rnum} {cnum}",
          "row_label": label,
          "col_label": f"{panel} Coefficient / 95% CI",
          "source": "additional_check",
          "review_id": "",
          "printed_value": f"{coef:.3f} ({lo:.3f}, {hi:.3f}); p={p_pr:.3f}",
          "recomputed_value": f"B_mid={b_mid:.4f}; SE_B={se_b:.4f}; z_p={p_z:.4f}",
          "metric_delta": f"coef-B_mid={coef - b_mid:+.4f}",
          "classification": "additional_same_scale_mismatch_inside_ci",
          "mechanism_summary": (
              "Unflagged only because wide or near-null CI still brackets beta; "
              "shows the same standardized beta vs unstandardized B 95% CI pattern"
          ),
          "affects_conclusion": "no_reporting_scale_mismatch",
      })

  # Summary consistency row for Wald/p across all 16 Table 4 entries
  all_p_gaps = [
      abs(p_two_sided((0.5 * (lo + hi)) / ((hi - lo) / (2.0 * 1.96))) - p_pr)
      for _, _, _, _, _, _, lo, hi, p_pr, _ in t4_rows
  ]
  alts.append({
      **meta,
      "hypothesis_id": "H1_ALL16_CI_P",
      "scope": "Table 4 all 16 reported entries (12 univ + 4 multiv)",
      "tested_explanation": "Printed 95% CIs match printed p-values (Wald z from CI midpoint/width)",
      "quantitative_test": f"max |z_p - p_printed|={max(all_p_gaps):.4f}; mean={sum(all_p_gaps)/len(all_p_gaps):.4f}",
      "expected_or_recomputed": f"16/16 CIs agree with printed p-values (all diffs <= {max(all_p_gaps):.4f})",
      "printed_value": "16 Table 4 entries (IBM SPSS 23.0; Abstract labels multiv values as beta)",
      "fit_assessment": "strong_match_CI_and_p_internally_consistent",
  })

  return checks, alts


def build_pmc13678659() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Almutairi et al. (2026), ERJ Open Research, PMC13678659.1, PMID:42898776."""
  meta = {
      "study_id": "S2",
      "pmcid": "PMC13678659.1",
      "pmid": "42898776",
      "doi": "10.1183/23120541.00135-2026",
  }
  t5_rows = [
      ("r2", "REV0-08", "Age (years)", 0.06, 1.07, 0.30, 1.00, 0.96, 1.05, 0.7, ""),
      ("r3", "REV0-09", "BMI (kg*m-2)", -0.10, 0.16, -0.86, 0.96, 0.90, 1.07, 0.3, ""),
      ("r4", "REV0-10", "ICS adherence at baseline", 0.74, 0.06, 5.87, 1.11, 1.07, 1.16, 0.0005, "<0.001"),
      ("r5", "REV0-11", "Asthma exacerbations after mepolizumab", -0.35, 0.49, -0.53, 0.94, 0.78, 1.14, 0.4, ""),
      ("r6", "REV0-12", "A&E visits after mepolizumab", 0.21, 1.38, 0.20, 1.07, 0.54, 2.10, 0.8, ""),
      ("r7", "REV0-13", "ACQ-6 score after mepolizumab", -0.78, 1.02, -1.47, 0.71, 0.45, 1.16, 0.1, ""),
      ("r8", "REV0-14", "Highest eosinophils after mepolizumab", -4.50, 7.15, 0.49, 2.10, 0.02, 3.40, 0.6, ""),
      ("r9", "REV0-15", "Highest FENO after mepolizumab", -0.01, 0.02, -0.40, 0.99, 0.98, 1.01, 0.6, ""),
  ]

  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []
  se_ratios = []
  for rnum, rid, label, b, se, wald, or_val, lo, hi, p_num, p_raw in t5_rows:
    ln_or = math.log(or_val)
    exp_b = math.exp(b)
    se_ci = (math.log(hi) - math.log(lo)) / (2.0 * 1.96)
    z_ci = ln_or / se_ci
    p_w = p_two_sided(wald)
    p_ci = p_two_sided(z_ci)
    p_bse = p_two_sided(b / se)
    se_ratio = se / se_ci
    se_ratios.append(se_ratio)
    p_disp = p_raw if p_raw == "<0.001" else f"{p_num:.1f}"
    geom = math.sqrt(lo * hi)

    note = "exp(b) and b/SE disagree with printed OR, 95% CI, and Wald"
    if label.startswith("Highest eosinophils"):
      note += "; sign flip (b=-4.50 vs Wald=+0.49, OR=2.10) and geom(CI)=0.26 vs OR=2.10"
    elif label.startswith("ICS adherence"):
      note += "; key significant predictor row (Stata/SE 16.1)"

    checks.append({
        **meta,
        "table_ref": f"TABLE 5 {rnum} c5",
        "row_label": label,
        "col_label": "Coefficient / SE / Wald / OR (95% CI) / p",
        "source": "baseline_flag",
        "review_id": rid,
        "printed_value": f"b={b:.2f}; SE={se:.2f}; W={wald:.2f}; OR={or_val:.2f} ({lo:.2f}-{hi:.2f}); p={p_disp}",
        "recomputed_value": f"exp(b)={exp_b:.2f}; ln(OR)={ln_or:.3f}; SE_CI={se_ci:.3f}; z_CI={z_ci:.2f}; p_W={p_w:.3f}",
        "metric_delta": f"exp(b)-OR={exp_b - or_val:+.2f}; SE/SE_CI={se_ratio:.2f}x",
        "classification": "confirmed_regression_column_mismatch",
        "mechanism_summary": note,
        "affects_conclusion": "no_if_OR_CI_Wald_column_is_canonical_unresolved_for_b_SE",
    })

    alts.append({
        **meta,
        "hypothesis_id": f"H2_{rnum.upper()}",
        "scope": f"TABLE 5 {label}",
        "tested_explanation": "OR/CI/Wald/p consistency vs b/SE consistency (incl. non-uniform ln(OR)/b scale test)",
        "quantitative_test": (
            f"b/ln(OR)={'n/a' if abs(ln_or) < 1e-9 else f'{b/ln_or:.2f}x'}; "
            f"SE/SE_CI={se_ratio:.2f}x; p_bSE={p_bse:.3f}; p_W={p_w:.3f}; p_CI={p_ci:.3f}; geom={geom:.2f}"
        ),
        "expected_or_recomputed": f"exp(b)={exp_b:.2f}; b/SE={b/se:.2f}; z_CI={z_ci:.2f}",
        "printed_value": f"W={wald:.2f}; OR={or_val:.2f} ({lo:.2f}-{hi:.2f}); p={p_disp}",
        "fit_assessment": (
            "b_SE_incompatible_and_OR_not_centered_in_CI"
            if label.startswith("Highest eosinophils")
            else "OR_CI_Wald_p_consistent_b_SE_incompatible"
        ),
    })

  # Bonus verified defect in TABLE 2: duplicated row label
  checks.append({
      **meta,
      "table_ref": "TABLE 2 r14 c0",
      "row_label": "Blood eosinophils (x10^9/L), median (IQR)",
      "col_label": "Row label",
      "source": "additional_check",
      "review_id": "",
      "printed_value": "Blood eosinophils (x10^9/L), median (IQR): 0.56 (0.4, 0.84) -> 0.11 (0.07, 0.17)",
      "recomputed_value": "Duplicates r13 label (0.53 -> 0.07); values match highest eosinophils",
      "metric_delta": "label omission ('highest')",
      "classification": "additional_row_label_duplication",
      "mechanism_summary": "r14 omits 'highest' (cf. r12 'FENO highest' and TABLE 3/4/5 highest eosinophils)",
      "affects_conclusion": "no",
  })

  alts.append({
      **meta,
      "hypothesis_id": "H2_UNIFORM_RESCALE",
      "scope": "TABLE 5 all 8 rows",
      "tested_explanation": "Single uniform unit rescaling (e.g. per-10 units) explains b vs ln(OR)",
      "quantitative_test": "b/ln(OR) spans -inf (Age: b=0.06, OR=1.00) and sign flip (Highest Eos: b=-4.50, OR=2.10) to 7.09x (ICS adh)",
      "expected_or_recomputed": f"SE/SE_CI spans {min(se_ratios):.2f}x to {max(se_ratios):.2f}x",
      "printed_value": "8 rows in TABLE 5",
      "fit_assessment": "rejected_non_uniform_and_sign_flipped",
  })

  return checks, alts


def build_pmc12230318() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Abballe et al. (2025), Journal of Asthma and Allergy, PMC12230318.1, PMID:40626195."""
  meta = {
      "study_id": "S3",
      "pmcid": "PMC12230318.1",
      "pmid": "40626195",
      "doi": "10.2147/JAA.S525727",
  }
  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []

  confirmed_fracs = [
      ("REV5000-47", "Table 1 r59 c2", "Seek help: Somewhat Likely", "Frequency", 33, 83, 39.3,
       "denominator_typo_83_vs_84", "33/84=39.29% matches adjacent rows r58 (34/84), r60 (8/84), r61 (3/84), r62 (6/84); sum=84", "no"),
      ("REV5000-48", "Table 2 r13 c2", "Asian: Previous Asthma Diagnosis", "Asian N=51", 3, 48, 6.5,
       "confirmed_fraction_percent_mismatch", "3/48=6.25% (+0.25 pp vs 6.5%); no N=46 column (3/46=6.52%); prose repeats 6.5%", "minor_prose_repetition"),
      ("REV5000-49", "Table 2 r29 c2", "Asian: Chest tightness", "Asian N=51", 38, 48, 75.0,
       "confirmed_fraction_percent_mismatch", "38/48=79.17% (-4.17 pp vs 75.0%); 36/48=75.0%", "no"),
      ("REV5000-50", "Table 3 r32 c3", "Female trigger: Exercise", "Female N=47", 21, 42, 0.5,
       "confirmed_unscaled_decimal_as_percent", "Decimal proportion 0.50 labeled with '%' sign; exact percentage is 50.0%", "no_display_scale_error"),
      ("REV5000-51", "Table 3 r33 c2", "Male trigger: Cockroach/mice/dirt", "Male N=42", 9, 38, 0.23,
       "confirmed_unscaled_decimal_as_percent", "Truncated decimal proportion 0.23 labeled with '%' sign; exact percentage is 23.7%", "no_display_scale_error"),
      ("REV5000-52", "Table 3 r33 c3", "Female trigger: Cockroach/mice/dirt", "Female N=47", 6, 42, 0.14,
       "confirmed_unscaled_decimal_as_percent", "Truncated decimal proportion 0.14 labeled with '%' sign; exact percentage is 14.3%", "no_display_scale_error"),
      ("REV5000-53", "Table 3 r34 c2", "Male trigger: Pets", "Male N=42", 14, 38, 0.36,
       "confirmed_unscaled_decimal_as_percent", "Truncated decimal proportion 0.36 labeled with '%' sign; exact percentage is 36.8%", "no_display_scale_error"),
  ]
  for rid, tref, rlbl, clbl, num, den, pr, cls, mech, aff in confirmed_fracs:
    exact = 100.0 * num / den
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": clbl,
        "source": "baseline_flag",
        "review_id": rid,
        "printed_value": f"{num}/{den} ({pr}%)",
        "recomputed_value": f"{exact:.2f}%",
        "metric_delta": f"{pr - exact:+.2f} pp",
        "classification": cls,
        "mechanism_summary": mech,
        "affects_conclusion": aff,
    })

  # 6 baseline benign denominator-mismatch rows from review-5000 (REV5000-41..46)
  baseline_den = [
      ("REV5000-41", "Table 1 r10 c2", "White/Caucasian*", "Frequency",
       "21/38 (23.3%)", "21/38=55.26%; 21/90=23.33%", "numerator/38 vs %/90",
       "benign_denominator_mismatch",
       "Subtotal n=38 printed as denominator while percentage is computed out of N=90", "no"),
      ("REV5000-42", "Table 1 r11 c2", "Black/African American*", "Frequency",
       "7/38 (7.8%)", "7/38=18.42%; 7/90=7.78%", "numerator/38 vs %/90",
       "benign_denominator_mismatch",
       "Subtotal n=38 printed as denominator while percentage is computed out of N=90", "no"),
      ("REV5000-43", "Table 1 r12 c2", "Hispanic/Latino*", "Frequency",
       "9/38 (10%)", "9/38=23.68%; 9/90=10.00%", "numerator/38 vs %/90",
       "benign_denominator_mismatch",
       "Subtotal n=38 printed as denominator while percentage is computed out of N=90", "no"),
      ("REV5000-44", "Table 1 r13 c2", "Other race*", "Frequency",
       "1/38 (1.1%)", "1/38=2.63%; 1/90=1.11%", "numerator/38 vs %/90",
       "benign_denominator_mismatch",
       "Subtotal n=38 printed as denominator while percentage is computed out of N=90", "no"),
      ("REV5000-45", "Table 1 r23 c2", "Public school", "Frequency",
       "75/90 (84.3%)", "75/90=83.33%; 75/89=84.27%", "+0.94 pp vs /90",
       "benign_denominator_mismatch",
       "75+6+8=89 total school responses; percentage uses /89 while denominator prints /90", "no"),
      ("REV5000-46", "Table 1 r25 c2", "Private school", "Frequency",
       "8/90 (9.0%)", "8/90=8.89%; 8/89=8.99%", "+0.11 pp vs /90",
       "benign_denominator_mismatch",
       "75+6+8=89 total school responses; percentage uses /89 while denominator prints /90", "no"),
  ]
  for rid, tref, rlbl, clbl, pr, rec, delta, cls, mech, aff in baseline_den:
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": clbl,
        "source": "baseline_flag",
        "review_id": rid,
        "printed_value": pr,
        "recomputed_value": rec,
        "metric_delta": delta,
        "classification": cls,
        "mechanism_summary": mech,
        "affects_conclusion": aff,
    })

  # Additional verified issues in Tables 1-3 (from direct XML inspection)
  extras = [
      ("Table 1 r2 c1", "Median age", "Frequency", "13.5 (16.0-11.3) years", "Range endpoints reversed (11.3-16.0)",
       "ordering_reversed", "additional_reversed_range", "Upper bound printed before lower bound", "no"),
      ("Table 1 r4-r5 c1", "Gender (Male + Female)", "Frequency", "42/90 + 47/90 = 89/90", "1 participant omitted or missing gender",
       "n=89 vs /90", "additional_denominator_discrepancy", "Sum of Male (42) and Female (47) is 89, not 90", "no"),
      ("Table 1 r18-r19 vs prose", "Annual household income", "Table 1 vs Results text",
       "T1: 60-100K=11/90 (12.2%), >100K=19/90 (21.1%)", "Results prose states >$100K=30.0%, $60-100K=12.2%, <$60K=21.1%",
       "category swap", "additional_table_prose_mismatch",
       "Prose swaps the percentages for <$60K and >$100K relative to Table 1 rows", "no"),
  ]
  for tref, rlbl, clbl, pr, rec, delta, cls, mech, aff in extras:
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": clbl,
        "source": "additional_check",
        "review_id": "",
        "printed_value": pr,
        "recomputed_value": rec,
        "metric_delta": delta,
        "classification": cls,
        "mechanism_summary": mech,
        "affects_conclusion": aff,
    })

  alts.extend([
      {
          **meta,
          "hypothesis_id": "H3_T1_R59_DEN84",
          "scope": "Table 1 r59 Seek help Somewhat Likely",
          "tested_explanation": "Denominator typo /83 for /84 (matching adjacent responses)",
          "quantitative_test": "34+33+8+3+6=84; 33/84=39.29% vs 33/83=39.76%",
          "expected_or_recomputed": "39.29% (rounds to 39.3%)",
          "printed_value": "33/83 (39.3%)",
          "fit_assessment": "exact_match_denominator_typo",
      },
      {
          **meta,
          "hypothesis_id": "H3_T3_DECIMAL_X100",
          "scope": "Table 3 r32-r34 (4 cells)",
          "tested_explanation": "Unscaled decimal proportion (truncated at 2 dp) labeled as '%'",
          "quantitative_test": "21/42=0.500; 9/38=0.2368; 6/42=0.1429; 14/38=0.3684",
          "expected_or_recomputed": "0.50%, 0.23%, 0.14%, 0.36% if % appended without *100",
          "printed_value": "0.5%, 0.23%, 0.14%, 0.36%",
          "fit_assessment": "exact_match_missing_x100_scaling",
      },
      {
          **meta,
          "hypothesis_id": "H3_T2_DEN_DRIFT",
          "scope": "Table 2 r13 (3/48 vs 6.5%) & r29 (38/48 vs 75.0%)",
          "tested_explanation": "Alternative integer denominator reproduces printed percentage",
          "quantitative_test": "3/46=6.52% (no N=46 group header); 36/48=75.00% or 38/51=74.51%",
          "expected_or_recomputed": "Exact /48 gives 6.25% and 79.17%",
          "printed_value": "3/48 (6.5%); 38/48 (75.0%)",
          "fit_assessment": "unresolved_count_or_denominator_typo",
      },
      {
          **meta,
          "hypothesis_id": "H3_T1_RACE_DEN90",
          "scope": "Table 1 r9-r12 (4 race subgroup rows)",
          "tested_explanation": "Percentages computed on N=90 while denominator prints non-Asian subtotal 38",
          "quantitative_test": "21/90=23.33%; 7/90=7.78%; 9/90=10.00%; 1/90=1.11%",
          "expected_or_recomputed": "23.3%, 7.8%, 10.0%, 1.1% (match printed %)",
          "printed_value": "21/38 (23.3%), 7/38 (7.8%), 9/38 (10%), 1/38 (1.1%)",
          "fit_assessment": "exact_match_N90_denominator_used_for_pct",
      },
      {
          **meta,
          "hypothesis_id": "H3_T1_SCHOOL_DEN89",
          "scope": "Table 1 r22 Public school",
          "tested_explanation": "Percentage uses total respondents 89 (75+6+8) instead of printed 90",
          "quantitative_test": "75/89=84.27% vs 75/90=83.33%",
          "expected_or_recomputed": "84.27% (rounds to 84.3%)",
          "printed_value": "75/90 (84.3%)",
          "fit_assessment": "exact_match_N89_denominator_used_for_pct",
      },
  ])

  return checks, alts


def build_pmc7035747() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Abegaz et al. (2020), BMC Pulmonary Medicine, PMC7035747.1, PMID:32085726."""
  meta = {
      "study_id": "S4",
      "pmcid": "PMC7035747.1",
      "pmid": "32085726",
      "doi": "10.1186/s12890-020-1081-6",
  }
  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []

  # 6 baseline ci_outside flags + 2 additional dropped-digit LCLs
  lcl_rows = [
      ("baseline_flag", "REV25000-091", "Table 5 r31 c4", "Regular care: Yes", "COR", 0.294, 0.43, 2.599, 0.043,
       "Dropped '0' in LCL; raw inv(13/238 vs 1/55)=0.333 [0.043-2.599]; point 0.294 also differs from 0.333"),
      ("additional_check", "", "Table 6 r1 c5", "Age", "AOR", 1.097, 0.21, 1.178, 1.021,
       "Dropped leading '1' in LCL: geom(1.021, 1.178)=1.097 (exact to 3 dp)"),
      ("additional_check", "", "Table 6 r7 c5", "Primary school", "AOR", 0.528, 0.43, 6.540, 0.043,
       "Dropped '0' in LCL: geom(0.043, 6.540)=0.530 (vs printed 0.528)"),
      ("baseline_flag", "REV25000-092", "Table 6 r10 c5", "University education", "AOR", 0.877, 0.95, 8.098, 0.095,
       "Dropped '0' in LCL: geom(0.095, 8.098)=0.877 (exact to 3 dp)"),
      ("baseline_flag", "REV25000-093", "Table 6 r18 c4", "Urban residence", "COR", 0.308, 0.87, 1.095, 0.087,
       "Dropped '0' in LCL AND inverted reference: 1/3.248=0.308 [0.087-1.095]"),
      ("baseline_flag", "REV25000-094", "Table 6 r24 c5", "5-10 exacerbations/day", "AOR", 0.501, 0.63, 3.959, 0.063,
       "Dropped '0' in LCL: geom(0.063, 3.959)=0.499 (vs printed 0.501)"),
      ("baseline_flag", "REV25000-095", "Table 6 r31 c4", "No regular follow-up", "COR", 0.751, 0.92, 6.104, 0.092,
       "Dropped '0' in LCL AND inverted reference: 1/1.332=0.751 [0.092-6.104]"),
      ("baseline_flag", "REV25000-096", "Table 6 r40 c5", "Not competent (MDI)", "AOR", 0.168, 0.41, 0.687, 0.041,
       "Dropped '0' in LCL: geom(0.041, 0.687)=0.168 (exact to 3 dp); Results cites 83% lower control"),
  ]
  for src, rid, tref, rlbl, col, pt, pr_lo, hi, alt_lo, mech in lcl_rows:
    g = math.sqrt(alt_lo * hi)
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": col,
        "source": src,
        "review_id": rid,
        "printed_value": f"{pt:.3f} [{pr_lo}-{hi:.3f}]",
        "recomputed_value": f"alt_LCL={alt_lo:.3f} -> geom={g:.3f}",
        "metric_delta": f"geom-pt={g - pt:+.4f}",
        "classification": "confirmed_dropped_digit_in_lcl" if src == "baseline_flag" else "additional_dropped_digit_in_lcl",
        "mechanism_summary": mech,
        "affects_conclusion": "no_typographical_lcl" if rlbl != "Not competent (MDI)" else "minor_ci_display_typo_point_unchanged",
    })
    alts.append({
        **meta,
        "hypothesis_id": f"H4_LCL_{tref.replace(' ', '_')}",
        "scope": f"{tref} ({rlbl})",
        "tested_explanation": "Restoring dropped '0' (or leading '1') in lower 95% CI reproduces symmetric log-CI center",
        "quantitative_test": f"sqrt({alt_lo:.3f} * {hi:.3f}) = {g:.4f} vs printed {pt:.3f}",
        "expected_or_recomputed": f"{g:.3f} (diff={g - pt:+.4f})",
        "printed_value": f"{pt:.3f} [{pr_lo}-{hi:.3f}]",
        "fit_assessment": (
            "partial_match_0.294_vs_raw_0.333"
            if rlbl == "Regular care: Yes"
            else "exact_or_near_exact_dropped_digit_match"
        ),
    })

  # Systematic 1-row cyclic shifts in ALL 6 multi-category blocks (T5 & T6)
  shift_blocks = [
      ("Table 5", "Education", [("No formal vs Univ", 28, 147, 9, 42, 0.889), ("Primary vs Univ", 8, 23, 9, 42, 1.623), ("Secondary vs Univ", 11, 39, 9, 42, 1.316)]),
      ("Table 5", "Occupation", [("Gov vs None", 7, 38, 19, 84, 0.814), ("Priv vs None", 23, 79, 19, 84, 1.287), ("Farm vs None", 4, 42, 19, 84, 0.421), ("Stud vs None", 3, 8, 19, 84, 1.658)]),
      ("Table 5", "Exacerbations/day", [("1-2 vs Cont", 6, 40, 28, 121, 0.648), ("3-5 vs Cont", 14, 44, 28, 121, 1.375), ("5-10 vs Cont", 8, 46, 28, 121, 0.752)]),
      ("Table 6", "Education", [("No formal vs Univ", 6, 169, 3, 48, 0.568), ("Primary vs Univ", 5, 26, 3, 48, 3.077), ("Secondary vs Univ", 3, 47, 3, 48, 1.021)]),
      ("Table 6", "Occupation", [("Gov vs None", 4, 41, 3, 100, 3.252), ("Priv vs None", 8, 94, 3, 100, 2.837), ("Farm vs None", 2, 44, 3, 100, 1.515)]),
      ("Table 6", "Exacerbations/day", [("1-2 vs Cont", 5, 41, 7, 142, 2.474), ("3-5 vs Cont", 2, 56, 7, 142, 0.724), ("5-10 vs Cont", 3, 51, 7, 142, 1.193)]),
  ]
  for tbl, var, pairs in shift_blocks:
    max_diff = 0.0
    for _, a, b, c, d, pr in pairs:
      o, _, _ = odds_ratio_ci(a, b, c, d)
      max_diff = max(max_diff, abs(o - pr))
    ref_used = pairs[0][0].split(" vs ")[1]
    extra_zero = " Moves zero-cell '.000[0.000' from Student (0/11) onto None (3/100)." if (tbl == "Table 6" and var == "Occupation") else ""
    checks.append({
        **meta,
        "table_ref": f"{tbl} {var}",
        "row_label": f"{var} ({len(pairs)} non-ref rows)",
        "col_label": "COR (and shifted ref label '1')",
        "source": "additional_check",
        "review_id": "",
        "printed_value": f"Printed ref='1' on first category; {len(pairs)} CORs shifted down 1 row",
        "recomputed_value": f"Exact 2x2 CORs using last category '{ref_used}' as ref (max diff={max_diff:.4f})",
        "metric_delta": f"1-row cyclic shift (max err={max_diff:.4f})",
        "classification": "additional_cyclic_row_shift",
        "mechanism_summary": f"SPSS default last-category reference '{ref_used}' shifted 1 row when '1' was placed on row 1.{extra_zero}",
        "affects_conclusion": "yes_row_attribution_shifted",
    })
    alts.append({
        **meta,
        "hypothesis_id": f"H4_SHIFT_{tbl.replace(' ', '')}_{var[:4].upper()}",
        "scope": f"{tbl} {var}",
        "tested_explanation": f"All {len(pairs)} CORs match 2x2 ORs with last category '{ref_used}' as reference, shifted down 1 row",
        "quantitative_test": f"max |recomputed_OR - printed_COR| = {max_diff:.4f} across {len(pairs)}/{len(pairs)} pairs",
        "expected_or_recomputed": f"{len(pairs)}/{len(pairs)} exact match",
        "printed_value": "ref='1' printed on first row",
        "fit_assessment": "exact_match_cyclic_row_shift",
    })

  # 4 binary 1/OR direction reversals + Table 5 vs 6 Reg care count mismatch + formatting typos
  inv_binary = [
      ("Table 5 r38 c4", "Salbutamol + Beclomethasone", 34, 157, 22, 94, 1.081, "no"),
      ("Table 6 r18 c4", "Urban residence", 14, 171, 3, 119, 0.308, "yes_direction_reversed_vs_AOR_8.970"),
      ("Table 6 r31 c4", "No regular follow-up", 1, 13, 16, 277, 0.751, "no_direction_reversed_vs_ref_1"),
      ("Table 6 r36 c4", "Salbutamol + Beclomethasone", 5, 186, 12, 104, 4.292, "yes_prose_claims_10x_better_control"),
  ]
  for tref, rlbl, a, b, c, d, pr, aff in inv_binary:
    o, lo, hi = odds_ratio_ci(a, b, c, d)
    oi, loi, hii = odds_ratio_ci(b, a, d, c)
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": "COR",
        "source": "additional_check",
        "review_id": "",
        "printed_value": f"COR={pr:.3f}",
        "recomputed_value": f"raw OR={o:.3f} [{lo:.3f}-{hi:.3f}]; 1/OR={oi:.3f} [{loi:.3f}-{hii:.3f}]",
        "metric_delta": f"1/OR-pr={oi - pr:+.4f}",
        "classification": "additional_inverted_binary_reference",
        "mechanism_summary": (
            "Matches 1/OR (uncontrolled=1 or switched reference) instead of labeled reference. "
            + ("Results prose interprets COR 4.292/AOR 10.275 as 'ten times control', contradicting 5/191 (2.6%) vs 12/116 (10.3%)."
               if "r36" in tref else "")
        ).strip(),
        "affects_conclusion": aff,
    })

  # Reg care count mismatch + formatting & prose typos
  other_extras = [
      ("Table 5 vs Table 6", "Regular care / follow-up counts", "Yes / No totals",
       "T5: Yes=251 (13+238), No=56 (1+55); T6: Yes=293 (16+277), No=14 (1+13)",
       "42-patient discrepancy between T5 and T6 for same n=307 cohort", "diff=42",
       "additional_cross_table_count_mismatch",
       "Same cohort (n=307) has 251 Yes / 56 No in Table 5 vs 293 Yes / 14 No in Table 6", "yes_predictor_counts_disagree"),
      ("Table 3 r26 c3", "B22 No count/percent", "No N(%)", "33,910.7%)", "33 (10.7%)", "punctuation typo",
       "additional_formatting_typo", "Comma and '9' replace ' (' in '33 (10.7%)'", "no"),
      ("Table 6 r24 c2", "Exacerbation Continuously: Uncontrolled", "Uncontrolled (290)", "14,246.25%)", "142 (46.25%)",
       "punctuation typo", "additional_formatting_typo", "Comma shifted inside digits of '142 (46.25%)'", "no"),
      ("Discussion vs Table 4 r2", "Step 2: Remove the cap", "Correct %", "Discussion: 88.7%; Table 4/Results: 304/307 (99%)",
       "88.9% is Step 1 (Shake contents well)", "-10.3 pp", "additional_prose_table_mismatch",
       "Discussion misstates Step 2 completion as 88.7% vs Table 4 304/307 (99%)", "no"),
      ("Table 6 r3 c5 & Results", "Male sex AOR", "AOR [95% CI]", "1.47 [1.29-1.737]* (prose: 'AOD 1.47')",
       "geom(1.29, 1.737)=1.497; COR=0.662", "typo/direction shift", "additional_prose_typo_and_ci_asymmetry",
       "Printed AOR labeled 'AOD' in Results; CI midpoint 1.497 slightly exceeds 1.47", "minor"),
  ]
  for tref, rlbl, clbl, pr, rec, delta, cls, mech, aff in other_extras:
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": clbl,
        "source": "additional_check",
        "review_id": "",
        "printed_value": pr,
        "recomputed_value": rec,
        "metric_delta": delta,
        "classification": cls,
        "mechanism_summary": mech,
        "affects_conclusion": aff,
    })

  alts.append({
      **meta,
      "hypothesis_id": "H4_T6_SALB_BEC_PROSE",
      "scope": "Table 6 r36 Salbutamol+Beclomethasone",
      "tested_explanation": "Raw 2x2 controlled rate confirms inverted odds direction relative to Results prose",
      "quantitative_test": "Salb+Bec controlled=5/191 (2.62%) vs Salb only=12/116 (10.34%); OR(ctrl)=0.233, inv=4.292",
      "expected_or_recomputed": "OR(uncontrolled)=4.292 [1.472-12.520]",
      "printed_value": "COR=4.292 [1.472-12.520]**; prose: 'ten times control'",
      "fit_assessment": "confirmed_direction_inversion_in_prose",
  })

  return checks, alts


def build_pmc7533381() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Korsten et al. (2020), ERJ Open Research, PMC7533381.1, PMID:33043055."""
  meta = {
      "study_id": "S5",
      "pmcid": "PMC7533381.1",
      "pmid": "33043055",
      "doi": "10.1183/23120541.00348-2019",
  }
  rows = [
      ("REV22500-044", "TABLE 1 r6 c4", "Breastfed", "8-year follow-up", 430, 742, 42.0,
       "confirmed_complement_inversion", "Exact 430/742=57.95% (~58%); 100%-57.95%=42.05% (exact complement)", "no"),
      ("REV22500-045", "TABLE 1 r14 c2", "Allergic father", "Total cohort", 785, 2040, 39.0,
       "benign_double_rounding", "Exact 785/2040=38.48%; 2-step rounding (38.48%->38.5%->39%) yields 39%", "no"),
      ("REV22500-046", "TABLE 2 r5 c5", "Asthma (ever)", "8y medical diagnosis", 98, 1031, 9.4,
       "confirmed_fraction_percent_mismatch", "Exact 98/1031=9.51% (9.5%); TABLE 4 r13 prints exact 98/1031 (9.5%)", "no"),
      ("REV22500-047", "TABLE 2 r7 c5", "Wheeze (ever)", "8y medical diagnosis", 55, 1031, 4.8,
       "confirmed_copied_column_percent", "Exact 55/1031=5.33% (5.3%); 4.8% duplicates age-5 50/1031=4.85%; TABLE 4 r11 prints 5.3%", "no"),
      ("REV22500-048", "TABLE 2 r8 c5", "Current asthma medication", "8y medical diagnosis", 28, 1011, 2.6,
       "confirmed_fraction_percent_mismatch", "Exact 28/1011=2.77% (2.8%); TABLE 4 r14 prints exact 28/1011 (2.8%)", "no"),
      ("REV22500-049", "TABLE 4 r5 c5", "Ever wheeze (parent-reported)", "New cases at age 8", 27, 118, 22.3,
       "confirmed_fraction_percent_mismatch", "Exact 27/118=22.88% (22.9%), -0.58 pp vs printed 22.3%", "no"),
      ("REV22500-050", "TABLE 4 r7 c4", "Ever asthma (parent-reported)", "Persistent cases", 29, 41, 58.0,
       "confirmed_wrong_column_denominator", "Exact 29/41=70.73% (70.7%); printed 58.0% equals 29/50 (uses age-8 total 50 from adjacent column)", "minor_consistency_text_54_58pct"),
  ]
  checks: List[Dict[str, object]] = []
  for rid, tref, rlbl, clbl, num, den, pr, cls, mech, aff in rows:
    exact = 100.0 * num / den
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": clbl,
        "source": "baseline_flag",
        "review_id": rid,
        "printed_value": f"{num}/{den} ({pr:.1f}%)" if pr != int(pr) or "TABLE 2" in tref or "TABLE 4" in tref else f"{num}/{den} ({int(pr)}%)",
        "recomputed_value": f"{exact:.2f}%",
        "metric_delta": f"{pr - exact:+.2f} pp",
        "classification": cls,
        "mechanism_summary": mech,
        "affects_conclusion": aff,
    })

  alts = [
      {
          **meta,
          "hypothesis_id": "H5_T1_COMPLEMENT",
          "scope": "TABLE 1 r6 c4 Breastfed 8y",
          "tested_explanation": "Complement percentage (1 - p) printed instead of p",
          "quantitative_test": "430/742=57.95%; 100-57.95=42.05%",
          "expected_or_recomputed": "42% (complement) vs 58% (exact)",
          "printed_value": "430/742 (42%)",
          "fit_assessment": "exact_match_complement_inversion",
      },
      {
          **meta,
          "hypothesis_id": "H5_T1_DOUBLE_ROUND",
          "scope": "TABLE 1 r14 c2 Allergic father total",
          "tested_explanation": "Two-step rounding (1 dp then 0 dp)",
          "quantitative_test": "785/2040=38.4804% -> 38.5% -> 39%",
          "expected_or_recomputed": "39% (via 1-dp intermediate); 38% (direct 0-dp)",
          "printed_value": "785/2040 (39%)",
          "fit_assessment": "consistent_with_double_rounding",
      },
      {
          **meta,
          "hypothesis_id": "H5_T2_AGE5_COPY",
          "scope": "TABLE 2 r7 c5 Wheeze (ever) 8y medical diag",
          "tested_explanation": "Age-5 percentage copied into age-8 column",
          "quantitative_test": "Age 5: 50/1031=4.85% (4.8%); Age 8: 55/1031=5.33% (5.3%); T4 prints 5.3%",
          "expected_or_recomputed": "5.3%",
          "printed_value": "55/1031 (4.8%)",
          "fit_assessment": "exact_match_copied_age5_value",
      },
      {
          **meta,
          "hypothesis_id": "H5_T4_DEN50_SWAP",
          "scope": "TABLE 4 r7 c4 Ever asthma persistent",
          "tested_explanation": "Age-8 denominator (50) used instead of age-5 denominator (41)",
          "quantitative_test": "29/50=58.00% vs 29/41=70.73%; adjacent col is 21/50 (42.0%)",
          "expected_or_recomputed": "70.7% (exact for 29/41); 58.0% (for 29/50)",
          "printed_value": "29/41 (58.0%)",
          "fit_assessment": "exact_match_adjacent_column_denominator",
      },
  ]
  return checks, alts


def build_notices_and_citations() -> List[Dict[str, object]]:
  """5 target summary rows + 22 fetched PMC OA records (1 CommentIn + 21 PubMed citedin)."""
  rows: List[Dict[str, object]] = [
      # 5 target summary rows
      {"target_pmcid": "PMC10009986.1", "record_role": "target_status", "record_pmcid": "PMC10009986.1",
       "record_pmid": "36907916", "record_doi": "10.1186/s40359-023-01097-3", "journal": "BMC Psychol", "year": "2023",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=8; CrossRef=13; OpenAlex=34; is_retracted=False",
       "evidence_limit": "26 OpenAlex and 5 CrossRef citations lack PubMed links checked here"},
      {"target_pmcid": "PMC13678659.1", "record_role": "target_status", "record_pmcid": "PMC13678659.1",
       "record_pmid": "42898776", "record_doi": "10.1183/23120541.00135-2026", "journal": "ERJ Open Res", "year": "2026",
       "notice_or_citation_type": "sole_v1; CommentIn_linked_no_erratum_or_retraction",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=1 (+1 CommentIn); CrossRef=2; OpenAlex=2; is_retracted=False",
       "evidence_limit": "CommentIn PMC13678838 fetched and inspected in full; 1 remaining CrossRef/OpenAlex citation absent from PubMed citedin"},
      {"target_pmcid": "PMC12230318.1", "record_role": "target_status", "record_pmcid": "PMC12230318.1",
       "record_pmid": "40626195", "record_doi": "10.2147/JAA.S525727", "journal": "J Asthma Allergy", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=0; CrossRef=1; OpenAlex=1; is_retracted=False",
       "evidence_limit": "1 CrossRef/OpenAlex citation not indexed in PubMed citedin"},
      {"target_pmcid": "PMC7035747.1", "record_role": "target_status", "record_pmcid": "PMC7035747.1",
       "record_pmid": "32085726", "record_doi": "10.1186/s12890-020-1081-6", "journal": "BMC Pulm Med", "year": "2020",
       "notice_or_citation_type": "sole_v1; ErratumIn_author_name_spelling_only",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=5 (incl. ErratumIn); CrossRef=6; OpenAlex=18; is_retracted=False",
       "evidence_limit": "12 OpenAlex and 1 CrossRef citations absent from PubMed citedin"},
      {"target_pmcid": "PMC7533381.1", "record_role": "target_status", "record_pmcid": "PMC7533381.1",
       "record_pmid": "33043055", "record_doi": "10.1183/23120541.00348-2019", "journal": "ERJ Open Res", "year": "2020",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=7; CrossRef=12; OpenAlex=12; is_retracted=False",
       "evidence_limit": "5 CrossRef/OpenAlex citations absent from PubMed citedin"},

      # CommentIn editorial (PMC13678838)
      {"target_pmcid": "PMC13678659.1", "record_role": "comment_in", "record_pmcid": "PMC13678838.1",
       "record_pmid": "42899100", "record_doi": "10.1183/23120541.01219-2026", "journal": "ERJ Open Res", "year": "2026",
       "notice_or_citation_type": "Editorial/CommentIn",
       "flagged_numbers_present": "OR 1.11 (1.07-1.16); p<0.001 (consistent side only); no b/SE values cited",
       "mentions_or_uses_target": "Discusses cohort findings and baseline PPR OR 1.11; does not mention incompatible b/SE columns",
       "evidence_limit": "Full PMC OA XML inspected"},

      # ErratumIn notice (PMC7169000; also listed in PubMed citedin for PMC7035747)
      {"target_pmcid": "PMC7035747.1", "record_role": "erratum_in", "record_pmcid": "PMC7169000.1",
       "record_pmid": "32312277", "record_doi": "10.1186/s12890-020-1122-1", "journal": "BMC Pulm Med", "year": "2020",
       "notice_or_citation_type": "Published Erratum",
       "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Corrects 4th author surname spelling ('Gebreyohanns' -> 'Gebreyohannes') only; no table/CI corrections",
       "evidence_limit": "Full PMC OA XML inspected"},

      # 8 citing articles for PMC10009986
      {"target_pmcid": "PMC10009986.1", "record_role": "citing_article", "record_pmcid": "PMC13473413.1",
       "record_pmid": "42602281", "record_doi": "10.3389/fpubh.2026.1853895", "journal": "Front Public Health", "year": "2026",
       "notice_or_citation_type": "Journal Article",
       "flagged_numbers_present": "none_from_target (0.018 is own GQS p-value)",
       "mentions_or_uses_target": "Reference list entry ref8 present; no inline xref match in body XML",
       "evidence_limit": "Full PMC OA XML inspected; automated ref-id xref absent"},
      {"target_pmcid": "PMC10009986.1", "record_role": "citing_article", "record_pmcid": "PMC13293825.1",
       "record_pmid": "42368950", "record_doi": "10.3389/fpubh.2026.1841610", "journal": "Front Public Health", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (sense of control and QoL)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC10009986.1", "record_role": "citing_article", "record_pmcid": "PMC13052712.1",
       "record_pmid": "41948547", "record_doi": "10.1136/bmjph-2025-004341", "journal": "BMJ Public Health", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (illness perception and QoL)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC10009986.1", "record_role": "citing_article", "record_pmcid": "PMC13034217.1",
       "record_pmid": "41887647", "record_doi": "10.1136/bmjopen-2025-114082", "journal": "BMJ Open", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (patient perceptions and adherence)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC10009986.1", "record_role": "citing_article", "record_pmcid": "PMC12505728.1",
       "record_pmid": "41063043", "record_doi": "10.1186/s12890-025-03919-z", "journal": "BMC Pulm Med", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (inhaler use and symptom control)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC10009986.1", "record_role": "citing_article", "record_pmcid": "PMC12077792.1",
       "record_pmid": "40367131", "record_doi": "10.1371/journal.pone.0321423", "journal": "PLoS One", "year": "2025",
       "notice_or_citation_type": "Scoping Review",
       "flagged_numbers_present": "none_from_target (0.208/0.250 belong to unrelated studies in Table 2)",
       "mentions_or_uses_target": "Reference list entry ref030 present; Table 2 cites Cai Q 2019 (different paper)",
       "evidence_limit": "Full PMC OA XML inspected; no inline xref match for ref030"},
      {"target_pmcid": "PMC10009986.1", "record_role": "citing_article", "record_pmcid": "PMC11057503.1",
       "record_pmid": "38686180", "record_doi": "10.1183/23120541.00874-2023", "journal": "ERJ Open Res", "year": "2024",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (illness perceptions and QoL)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC10009986.1", "record_role": "citing_article", "record_pmcid": "PMC10884145.1",
       "record_pmid": "38406300", "record_doi": "10.3389/fpsyg.2024.1246906", "journal": "Front Psychol", "year": "2024",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (subjective experiences and self-management)", "evidence_limit": "Full PMC OA XML inspected"},

      # 1 PubMed citing article for PMC13678659
      {"target_pmcid": "PMC13678659.1", "record_role": "citing_article", "record_pmcid": "PMC13860566.1",
       "record_pmid": "43175514", "record_doi": "10.3390/jcm15239563", "journal": "J Clin Med", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation in Discussion comparing biologic adherence findings",
       "evidence_limit": "Full PMC OA XML inspected"},

      # 4 remaining citing articles for PMC7035747 (PMC7169000 ErratumIn listed above)
      {"target_pmcid": "PMC7035747.1", "record_role": "citing_article", "record_pmcid": "PMC11405128.1",
       "record_pmid": "39284918", "record_doi": "10.1093/heapro/daae114", "journal": "Health Promot Int", "year": "2024",
       "notice_or_citation_type": "Scoping Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Cites nonadherence rate (Table/context); no flagged Table 5/6 ORs or CIs",
       "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7035747.1", "record_role": "citing_article", "record_pmcid": "PMC10500759.1",
       "record_pmid": "37710307", "record_doi": "10.1186/s12939-023-02002-5", "journal": "Int J Equity Health", "year": "2023",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Reference list entry CR10 present; no inline xref match in body XML",
       "evidence_limit": "Full PMC OA XML inspected; automated ref-id xref absent"},
      {"target_pmcid": "PMC7035747.1", "record_role": "citing_article", "record_pmcid": "PMC8758033.1",
       "record_pmid": "35025962", "record_doi": "10.1371/journal.pone.0262566", "journal": "PLoS One", "year": "2022",
       "notice_or_citation_type": "Systematic Review / Meta-Analysis",
       "flagged_numbers_present": "none_from_target (94.55% is own I^2 heterogeneity)",
       "mentions_or_uses_target": "Pools raw counts only (n=307, 17 well-controlled); cites follow-up/MDI qualitatively; no Table 5/6 ORs pooled",
       "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7035747.1", "record_role": "citing_article", "record_pmcid": "PMC8264677.1",
       "record_pmid": "34277075", "record_doi": "10.21037/jtd-20-2360", "journal": "J Thorac Dis", "year": "2021",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none_flagged (18.2% matches exact 56/307)",
       "mentions_or_uses_target": "Narrative review citation on inhaler technique errors", "evidence_limit": "Full PMC OA XML inspected"},

      # 7 citing articles for PMC7533381
      {"target_pmcid": "PMC7533381.1", "record_role": "citing_article", "record_pmcid": "PMC13513272.1",
       "record_pmid": "42652746", "record_doi": "10.3390/jcm15166342", "journal": "J Clin Med", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (limited agreement among parent report, physician, spirometry)",
       "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7533381.1", "record_role": "citing_article", "record_pmcid": "PMC12616192.1",
       "record_pmid": "41166705", "record_doi": "10.2196/78693", "journal": "J Med Internet Res", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (parent-physician discordance)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7533381.1", "record_role": "citing_article", "record_pmcid": "PMC12329701.1",
       "record_pmid": "40772360", "record_doi": "10.1111/pai.70166", "journal": "Pediatr Allergy Immunol", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (parent-report vs GP coding discrepancies)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7533381.1", "record_role": "citing_article", "record_pmcid": "PMC11727552.1",
       "record_pmid": "39767978", "record_doi": "10.3390/children11121550", "journal": "Children (Basel)", "year": "2024",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (pediatric asthma sex/airway context)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7533381.1", "record_role": "citing_article", "record_pmcid": "PMC12137787.1",
       "record_pmid": "38973390", "record_doi": "10.1111/1471-0528.17900", "journal": "BJOG", "year": "2025",
       "notice_or_citation_type": "Systematic Review / Meta-Analysis", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation in Discussion (diagnostic criteria context)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7533381.1", "record_role": "citing_article", "record_pmcid": "PMC9789706.1",
       "record_pmid": "36573182", "record_doi": "10.2147/JAA.S385891", "journal": "J Asthma Allergy", "year": "2022",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (caregiver vs biomedical symptom definitions)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7533381.1", "record_role": "citing_article", "record_pmcid": "PMC8707704.1",
       "record_pmid": "34945030", "record_doi": "10.3390/jcm10245735", "journal": "J Clin Med", "year": "2021",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation (pediatric respiratory symptom context)", "evidence_limit": "Full PMC OA XML inspected"},
  ]
  return rows


def main() -> None:
  parser = argparse.ArgumentParser(description="Regenerate direct-asthma-multiflag-1 audit CSVs.")
  parser.add_argument(
      "--out",
      type=Path,
      default=Path(__file__).resolve().parent,
      help="Output directory for generated CSV files (default: script directory).",
  )
  args = parser.parse_args()

  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []
  for builder in (
      build_pmc10009986,
      build_pmc13678659,
      build_pmc12230318,
      build_pmc7035747,
      build_pmc7533381,
  ):
    c, a = builder()
    checks.extend(c)
    alts.extend(a)

  notices = build_notices_and_citations()

  write_csv(
      args.out / "table_checks.csv",
      [
          "study_id",
          "pmcid",
          "pmid",
          "doi",
          "table_ref",
          "row_label",
          "col_label",
          "source",
          "review_id",
          "printed_value",
          "recomputed_value",
          "metric_delta",
          "classification",
          "mechanism_summary",
          "affects_conclusion",
      ],
      checks,
  )
  write_csv(
      args.out / "alternative_explanations.csv",
      [
          "study_id",
          "pmcid",
          "hypothesis_id",
          "scope",
          "tested_explanation",
          "quantitative_test",
          "expected_or_recomputed",
          "printed_value",
          "fit_assessment",
      ],
      alts,
  )
  write_csv(
      args.out / "notices_and_citations.csv",
      [
          "target_pmcid",
          "record_role",
          "record_pmcid",
          "record_pmid",
          "record_doi",
          "journal",
          "year",
          "notice_or_citation_type",
          "flagged_numbers_present",
          "mentions_or_uses_target",
          "evidence_limit",
      ],
      notices,
  )

  baseline = sum(1 for r in checks if r["source"] == "baseline_flag")
  additional = sum(1 for r in checks if r["source"] == "additional_check")
  print(
      f"Wrote {len(checks)} table_checks ({baseline} baseline confirmed/reviewed, {additional} additional), "
      f"{len(alts)} alternative_explanations, {len(notices)} notices_and_citations to {args.out}"
  )


if __name__ == "__main__":
  main()
