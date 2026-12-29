#!/usr/bin/env python3
"""Standalone verification script for five direct-asthma PMC articles (p-range set 2).

Output files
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


def p_two_sided(z: float) -> float:
  return math.erfc(abs(z) / math.sqrt(2.0))


def _betacf(a: float, b: float, x: float) -> float:
  qab, qap, qam = a + b, a + 1.0, a - 1.0
  c = 1.0
  d = 1.0 - qab * x / qap
  if abs(d) < 1e-30:
    d = 1e-30
  d = 1.0 / d
  h = d
  for m in range(1, 200):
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
    del_ = d * c
    h *= del_
    if abs(del_ - 1.0) < 1e-12:
      break
  return h


def ibeta(a: float, b: float, x: float) -> float:
  if x <= 0.0:
    return 0.0
  if x >= 1.0:
    return 1.0
  bt = math.exp(
      math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
  )
  if x < (a + 1.0) / (a + b + 2.0):
    return bt * _betacf(a, b, x) / a
  return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_p_exact(t_val: float, df: float) -> float:
  return ibeta(df / 2.0, 0.5, df / (df + t_val * t_val))


def t_pooled(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> Tuple[float, float]:
  df = n1 + n2 - 2
  sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df
  t_val = (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
  return t_val, t_p_exact(t_val, df)


def t_welch(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> Tuple[float, float, float]:
  v1 = s1 * s1 / n1
  v2 = s2 * s2 / n2
  t_val = (m1 - m2) / math.sqrt(v1 + v2)
  df = (v1 + v2) ** 2 / (v1 * v1 / (n1 - 1) + v2 * v2 / (n2 - 1))
  return t_val, df, t_p_exact(t_val, df)


def chi2_2xk(obs: List[List[int]]) -> Tuple[float, float]:
  if len(obs) != 2 or len(obs[0]) not in (2, 3) or len(obs[1]) != len(obs[0]):
    raise ValueError("Expected a 2 by 2 or 2 by 3 table")
  k = len(obs[0])
  rt = [sum(r) for r in obs]
  ct = [sum(obs[i][j] for i in range(2)) for j in range(k)]
  n = sum(rt)
  stat = sum((obs[i][j] - rt[i] * ct[j] / n) ** 2 / (rt[i] * ct[j] / n) for i in range(2) for j in range(k))
  p_val = p_two_sided(math.sqrt(stat)) if k == 2 else math.exp(-stat / 2.0)
  return stat, p_val


def wald_ci_p(est: float, lo: float, hi: float) -> Tuple[float, float]:
  se = (math.log(hi) - math.log(lo)) / (2.0 * 1.96)
  z = math.log(est) / se
  return z, p_two_sided(z)


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, object]]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
      writer.writerow({k: "" if row.get(k) is None else str(row[k]) for k in fieldnames})


def build_pmc13646851() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Ultra-processed food and childhood allergic diseases (Allergy 2026, PMC13646851.1, PMID:42086485)."""
  meta = {
      "study_id": "S1",
      "pmcid": "PMC13646851.1",
      "pmid": "42086485",
      "doi": "10.1111/all.70378",
  }
  z_aa, p_aa = wald_ci_p(2.06, 0.49, 8.89)
  z_at, p_at = wald_ci_p(1.21, 0.76, 1.91)
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 3 r7 c3",
          "row_label": "Allergic Asthma crude T3 RR p-value",
          "col_label": "p value",
          "source": "baseline_flag",
          "review_id": "REV0-32",
          "printed_value": "RR=2.06 (0.49-8.89), p=1.04",
          "recomputed_value": f"Wald z={z_aa:.2f}, p={p_aa:.3f}",
          "metric_delta": "p=1.04 exceeds valid [0, 1] bound",
          "classification": "confirmed_p_out_of_range",
          "mechanism_summary": "The crude allergic asthma estimate has a wide interval spanning 1. A log-Wald calculation from its width is illustrative only.",
          "affects_conclusion": "secondary_row_impact_unclear",
      },
      {
          **meta,
          "table_ref": "Table 5 r9 c5",
          "row_label": "Atopy crude HR (T2+T3 vs T1) p-value",
          "col_label": "p",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "HR=1.21 (0.76-1.91), p=0.81",
          "recomputed_value": f"Wald z={z_at:+.2f}, p={p_at:.3f}",
          "metric_delta": "Reported 0.81 matches the approximate absolute z score to two decimals.",
          "classification": "additional_possible_statistic_label_mismatch",
          "mechanism_summary": "A symmetric log-Wald calculation suggests p near 0.42. Other tests or a different estimation method could matter.",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H1_T5_Z_AS_P",
          "scope": "Table 5 r9 c5 (atopy, crude HR)",
          "tested_explanation": "Could the reported value be the absolute Wald statistic?",
          "quantitative_test": f"z=ln(1.21)/((ln(1.91)-ln(0.76))/3.92)={z_at:.2f} -> p={p_at:.3f}",
          "expected_or_recomputed": "The reconstructed statistic rounds to 0.81.",
          "printed_value": "p=0.81",
          "fit_assessment": "plausible_not_identified",
      },
  ]
  return checks, alts


def build_pmc5673723() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Vitamin D supplementation and FEV1 in asthma (Pak J Med Sci 2017, PMC5673723.1, PMID:29142554)."""
  meta = {
      "study_id": "S2",
      "pmcid": "PMC5673723.1",
      "pmid": "29142554",
      "doi": "10.12669/pjms.335.12990",
  }
  t_age, p_age = t_pooled(26.50, 5.50, 50, 27.60, 6.50, 50)
  t_bmi, p_bmi = t_pooled(24.75, 3.20, 50, 26.70, 6.40, 50)
  t_dur, p_dur = t_pooled(12.40, 3.50, 50, 11.66, 3.05, 50)
  t_vitd, p_vitd = t_pooled(14.23, 1.66, 50, 15.30, 2.05, 50)
  t_fev0, p_fev0 = t_pooled(64.35, 3.16, 50, 62.35, 2.16, 50)
  t_fev1, p_fev1 = t_pooled(65.65, 3.05, 50, 66.28, 1.10, 50)
  t_fev2, p_fev2 = t_pooled(65.84, 2.95, 50, 71.44, 2.78, 50)
  t_fev3, p_fev3 = t_pooled(66.13, 2.75, 50, 75.15, 2.04, 50)
  x_sex, p_sex = chi2_2xk([[26, 24], [29, 21]])

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table I r3 c4",
          "row_label": "Age (years, n=50 vs 50)",
          "col_label": "p-value",
          "source": "baseline_flag",
          "review_id": "REV27500-008",
          "printed_value": "26.50±5.50 vs 27.60±6.50, p=1.04",
          "recomputed_value": f"pooled t={t_age:.3f}, p={p_age:.3f}",
          "metric_delta": "p=1.04 exceeds valid [0, 1] bound",
          "classification": "confirmed_p_out_of_range",
          "mechanism_summary": "The same invalid value appears in Results. The pooled test from the printed age summaries gives no clear separation.",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table I r6 and r7",
          "row_label": "Pre-treatment vit D & FEV1 (n=50 vs 50)",
          "col_label": "p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "VitD 14.23±1.66 vs 15.30±2.05 (p=0.23), FEV1 64.35±3.16 vs 62.35±2.16 (p=0.95)",
          "recomputed_value": f"VitD t={t_vitd:.3f} (p={p_vitd:.4f}), FEV1 t={t_fev0:+.3f} (p={p_fev0:.2e})",
          "metric_delta": "Both estimates give p below 0.05, versus 0.23 and 0.95 printed.",
          "classification": "additional_baseline_comparison_discrepancy",
          "mechanism_summary": "Ordinary between-group comparisons suggest baseline differences if the reported spreads are SDs. The methods and design labels leave uncertainty.",
          "affects_conclusion": "baseline_comparability_affected",
      },
      {
          **meta,
          "table_ref": "Table I r2, r4 and r5",
          "row_label": "Baseline Sex, BMI, and Duration",
          "col_label": "p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Sex 26/24 vs 29/21 (p=0.87), BMI 24.75±3.20 vs 26.70±6.40 (p=0.96), Dur 12.40±3.50 vs 11.66±3.05 (p=0.66)",
          "recomputed_value": f"Sex chi2={x_sex:.3f} (p={p_sex:.3f}), BMI t={t_bmi:.3f} (p={p_bmi:.3f}), Dur t={t_dur:+.3f} (p={p_dur:.3f})",
          "metric_delta": "The three comparisons differ under the specified tests.",
          "classification": "additional_t_and_chi2_p_mismatch",
          "mechanism_summary": "Neither the Pearson test for sex nor the pooled tests of the printed BMI and duration summaries reproduce the displayed probabilities.",
          "affects_conclusion": "baseline_description_only",
      },
      {
          **meta,
          "table_ref": "Table II r3 to r5",
          "row_label": "FEV1 at 1, 2, 3 months (n=50 vs 50)",
          "col_label": "Significance",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "1mo p=0.32, 2mo p=0.04, 3mo p=0.001",
          "recomputed_value": f"1mo t={t_fev1:.2f} (p={p_fev1:.3f}), 2mo t={t_fev2:.2f} (p={p_fev2:.2e}), 3mo t={t_fev3:.2f} (p={p_fev3:.2e})",
          "metric_delta": "The three numerical values differ, with matching decisions at 0.05.",
          "classification": "additional_t_p_mismatch",
          "mechanism_summary": "The separate visit comparisons do not estimate a baseline-adjusted treatment effect or account for repeated measurements.",
          "affects_conclusion": "same_threshold_decisions",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H2_T1_WELCH_CHECK",
          "scope": "Table-I Pre-treatment vit D & FEV1",
          "tested_explanation": "Does allowing unequal variances restore the two printed baseline results?",
          "quantitative_test": (
              f"VitD Welch p={t_welch(14.23,1.66,50,15.30,2.05,50)[2]:.4f} (vs 0.23), "
              f"FEV1 Welch p={t_welch(64.35,3.16,50,62.35,2.16,50)[2]:.2e} (vs 0.95)"
          ),
          "expected_or_recomputed": "Both probabilities are below 0.006.",
          "printed_value": "p=0.23 and p=0.95",
          "fit_assessment": "does_not_reproduce_printed_probabilities",
      },
  ]
  return checks, alts


def build_pmc7764376() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Derivation of respiratory metrics in health and asthma (Sensors 2020, PMC7764376.1, PMID:33322776)."""
  meta = {
      "study_id": "S3",
      "pmcid": "PMC7764376.1",
      "pmid": "33322776",
      "doi": "10.3390/s20247134",
  }
  sd_diff = (1.13 - (-1.42)) / (2.0 * 1.96)
  t_pair = -0.14 / (sd_diff / math.sqrt(550))
  p_pair = t_p_exact(t_pair, 549)
  t_unp, df_unp, p_unp = t_welch(0.96, 0.19, 550, 1.11, 0.62, 550)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 2 r5 c6",
          "row_label": "I:E ratio, second method vs reference, 550 windows",
          "col_label": "p-Value",
          "source": "baseline_flag",
          "review_id": "REV22500-062",
          "printed_value": "Second method 0.96 (0.19) vs reference 1.11 (0.62), p = 2.63",
          "recomputed_value": f"from Table 3 Bias=-0.14/LoA[-1.42,1.13] gives t_paired={t_pair:.2f} (p={p_pair:.2e}), unpaired Welch t={t_unp:.2f} (df={df_unp:.1f}, p={p_unp:.2e})",
          "metric_delta": "p=2.63 exceeds valid [0, 1] bound",
          "classification": "confirmed_p_out_of_range",
          "mechanism_summary": "A missing exponent is possible. Table 3 supports a small probability under independent-window assumptions. It cannot identify a replacement value.",
          "affects_conclusion": "inference_depends_on_repeated_windows",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H3_T2_MISSING_EXPONENT",
          "scope": "Table 2 r5 c6 (I:E ratio, second method)",
          "tested_explanation": "Could a negative exponent have been lost?",
          "quantitative_test": f"Table 3 gives SD of differences {sd_diff:.3f} and naive paired p={p_pair:.2e} assuming 550 independent differences.",
          "expected_or_recomputed": "Small conditional p under either simple test.",
          "printed_value": "p = 2.63",
          "fit_assessment": "possible_magnitude_not_identified",
      },
  ]
  return checks, alts


def build_pmc8103044() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Sex-based differences in BHR in adolescents (Clin Exp Pediatr 2021, PMC8103044.1, PMID:33445828)."""
  meta = {
      "study_id": "S4",
      "pmcid": "PMC8103044.1",
      "pmid": "33445828",
      "doi": "10.3345/cep.2020.01585",
  }
  t_bmi, p_bmi = t_pooled(21.7, 4.1, 113, 21.9, 6.7, 102)
  t_fev_sh, p_fev_sh = t_pooled(91.0, 14.4, 113, 96.0, 13.7, 102)
  t_fvc_sh, p_fvc_sh = t_pooled(94.0, 13.7, 113, 94.0, 15.9, 102)
  t_rat_sh, p_rat_sh = t_pooled(84.0, 10.5, 113, 86.0, 8.0, 102)
  x_lt90, p_lt90 = chi2_2xk([[87, 26], [58, 44]])

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 1 r24 c4",
          "row_label": "Body mass index (kg/m2, n=113 vs 102)",
          "col_label": "P value",
          "source": "baseline_flag",
          "review_id": "REV20000-034",
          "printed_value": "21.7±4.1 vs 21.9±6.7, P=1.002",
          "recomputed_value": f"pooled t={t_bmi:.3f}, p={p_bmi:.3f}",
          "metric_delta": "p=1.002 exceeds valid [0, 1] bound",
          "classification": "confirmed_p_out_of_range",
          "mechanism_summary": "The displayed BMI summaries give no clear between-group difference by a pooled test. The printed p is invalid.",
          "affects_conclusion": "secondary_baseline_comparison",
      },
      {
          **meta,
          "table_ref": "Table 1 r26 to r31 c3",
          "row_label": "Possible row offset in the BHR-negative lung function column",
          "col_label": "BHR (-) column",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Header 'PFT' has 96±13.7, FEV1 has 94±15.9, FVC has 86±8.0, FEV1/FVC has 58 (57), <90 has 44 (43), >=90 has NA",
          "recomputed_value": (
              f"Shifted down 1 row: FEV1 p={p_fev_sh:.3f} (pr 0.013), FVC p={p_fvc_sh:.3f} (pr 1.000), "
              f"FEV1/FVC p={p_rat_sh:.3f} (pr 0.042), <90 chi2={x_lt90:.2f}, p={p_lt90:.3f} (pr 0.002)"
          ),
          "metric_delta": "The first number sits on a heading and the final row shows NA.",
          "classification": "additional_possible_column_offset",
          "mechanism_summary": "Moving the column down one row fits the measurement types and accounts for both count cells. The displayed ratio means do not reproduce the reported comparison exactly.",
          "affects_conclusion": "uncertain_alignment",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H4_T1_PFT_SHIFT",
          "scope": "Table 1 r26 to r31 (BHR-negative group)",
          "tested_explanation": "Does moving this column down by one row reconcile the neighboring comparisons?",
          "quantitative_test": f"FVC {t_fvc_sh:.2f} (p={p_fvc_sh:.3f} vs 1.000), FEV1 {t_fev_sh:.2f} (p={p_fev_sh:.3f} vs 0.013), <90% p={p_lt90:.4f} (vs 0.002)",
          "expected_or_recomputed": "The five values fit their units. Differences remain for some tests at displayed precision.",
          "printed_value": "Heading has 96±13.7 and final category has NA.",
          "fit_assessment": "plausible_requires_original_table",
      },
  ]
  return checks, alts


def build_pmc8169780() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Age, BMI, and vitamin D in children with asthma (Sci Rep 2021, PMC8169780.1, PMID:34075181)."""
  meta = {
      "study_id": "S5",
      "pmcid": "PMC8169780.1",
      "pmid": "34075181",
      "doi": "10.1038/s41598-021-91108-3",
  }
  x_oth, p_oth = chi2_2xk([[8, 8, 6], [21, 8, 9]])
  x_sup, p_sup = chi2_2xk([[5, 0, 4], [24, 16, 11]])
  x_fed, p_fed = chi2_2xk([[16, 5, 8], [13, 11, 7]])
  _, p_sex = chi2_2xk([[20, 7, 6], [9, 9, 9]])
  _, p_med = chi2_2xk([[17, 6, 4], [12, 10, 11]])

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 3 r10 c6",
          "row_label": "Other diseases yes (29/16/15)",
          "col_label": "P value",
          "source": "baseline_flag",
          "review_id": "REV20000-042",
          "printed_value": "8/29 (27.5%), 8/16 (50%), 6/15 (40%), P=1.20",
          "recomputed_value": f"2x3 Pearson chi2(2)={x_oth:.3f}, p={p_oth:.3f}",
          "metric_delta": "p=1.20 exceeds valid [0, 1] bound",
          "classification": "confirmed_p_out_of_range",
          "mechanism_summary": "The two-sided fixed-margin test gives 0.3281. Other standard checks of the printed counts also fail to reproduce the reported value.",
          "affects_conclusion": "secondary_categorical_comparison",
      },
      {
          **meta,
          "table_ref": "Table 2 r4 and Table 3 r4, r7, r9",
          "row_label": "Sex, parent education and vitamin D supplementation",
          "col_label": "P value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Sex 0.107, father education 0.051, mother education 0.252 and supplement use 0.499",
          "recomputed_value": f"Sex Pearson p={p_sex:.3f}, father education p={p_fed:.3f}, mother education p={p_med:.3f}, supplements p={p_sup:.3f}",
          "metric_delta": "The sex result matches Pearson. The other three differ across the four tests in categories.csv.",
          "classification": "additional_categorical_test_mismatch",
          "mechanism_summary": "The proportions in Table 3 change from within-group to within-row after other diseases. The recalculation uses counts.",
          "affects_conclusion": "descriptive_differences",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H5_T3_OTHER_CHI2",
          "scope": "Table 3 r10 c6 (other diseases)",
          "tested_explanation": "Does Pearson testing reproduce 1.20?",
          "quantitative_test": f"chi2(2)={x_oth:.3f} -> p={p_oth:.3f}",
          "expected_or_recomputed": "The chi-square reference distribution gives about 0.3125.",
          "printed_value": "P=1.20",
          "fit_assessment": "invalid_probability",
      },
  ]
  return checks, alts


CITING_RECORDS: List[Tuple[str, str, str, str, str, str, str, str, str, str]] = [
    ("PMC13646851.1", "PMC13753702", "42713891", "10.1111/all.70512", "Allergy", "2026", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC13646851.1", "", "42507279", "10.1007/s13668-026-00787-9", "Curr Nutr Rep", "2026", "abstract_only_no_pmcid", "none_in_abstract", "No reuse of the invalid p detected in the abstract", "No PMCID in PubMed. Abstract scanned."),
    ("PMC5673723.1", "PMC10619920", "37920579", "10.3389/fpubh.2023.1172391", "Front Public Health", "2023", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC5673723.1", "PMC10276459", "37330474", "10.1186/s12890-023-02514-4", "BMC Pulm Med", "2023", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC5673723.1", "PMC9899558", "36744416", "10.1002/14651858.CD011511.pub3", "Cochrane Database Syst Rev", "2023", "abstract_then_exclusion_table", "no_target_p_reuse_detected", "Babar 2017 excluded. The abstract odds ratio of 1.04 measures a different quantity.", "See vitamin-d-overlap/citations.csv"),
    ("PMC5673723.1", "PMC9566642", "36231487", "10.3390/ijerph191912187", "Int J Environ Res Public Health", "2022", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC5673723.1", "PMC9378376", "35991242", "10.12669/pjms.38.6.5718", "Pak J Med Sci", "2022", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC5673723.1", "PMC6986465", "32025417", "10.7759/cureus.6495", "Cureus", "2019", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC5673723.1", "PMC6936938", "31909377", "10.14744/nci.2019.82195", "North Clin Istanb", "2019", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=2"),
    ("PMC7764376.1", "PMC10686289", "37494945", "10.1088/1361-6579/acead2", "Physiol Meas", "2023", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=2"),
    ("PMC8103044.1", "PMC11808944", "39930511", "10.1186/s13075-025-03496-w", "Arthritis Res Ther", "2025", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC8103044.1", "PMC9714292", "36466722", "10.4081/mrm.2022.883", "Multidiscip Respir Med", "2022", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC8103044.1", "PMC8928689", "35300646", "10.1186/s12887-022-03198-1", "BMC Pediatr", "2022", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC8103044.1", "PMC8783601", "34789462", "10.1183/16000617.0067-2021", "Eur Respir Rev", "2021", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC8169780.1", "PMC12527659", "40443373", "10.13201/j.issn.2096-7993.2025.06.004", "Lin Chuang Er Bi Yan Hou Tou Jing Wai Ke Za Zhi", "2025", "abstract_only_s3_404", "none_in_abstract", "No reuse of the invalid p detected in the abstract", "XML request returned 404. Abstract scanned."),
    ("PMC8169780.1", "PMC11663989", "39717072", "10.2147/IJGM.S503293", "Int J Gen Med", "2024", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=4"),
    ("PMC8169780.1", "PMC10857490", "38344540", "10.7759/cureus.52040", "Cureus", "2024", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=10"),
    ("PMC8169780.1", "PMC10588639", "37867510", "10.3389/fendo.2023.1243906", "Front Endocrinol (Lausanne)", "2023", "full_xml_scanned", "no_target_p_reuse_detected", "No reuse of the invalid p detected in the scanned context", "ref_matched, contexts=1"),
    ("PMC8169780.1", "", "35352189", "10.1007/s00467-022-05512-6", "Pediatr Nephrol", "2022", "abstract_only_no_pmcid", "none_in_abstract", "No reuse of the invalid p detected in the abstract", "No PMCID in PubMed. Abstract scanned."),
]


def build_notices_and_citations() -> List[Dict[str, object]]:
  rows: List[Dict[str, object]] = [
      {"target_pmcid": "PMC13646851.1", "record_role": "target_status", "record_pmcid": "PMC13646851.1",
       "record_pmid": "42086485", "record_doi": "10.1111/all.70378", "journal": "Allergy", "year": "2026",
       "notice_or_citation_type": "v1_only_in_snapshot_no_linked_notice_seen",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=2, CrossRef=2, OpenAlex=3, is_retracted=False",
       "evidence_limit": "One XML, one abstract. Other indexes count citations differently."},
      {"target_pmcid": "PMC5673723.1", "record_role": "target_status", "record_pmcid": "PMC5673723.1",
       "record_pmid": "29142554", "record_doi": "10.12669/pjms.335.12990", "journal": "Pak J Med Sci", "year": "2017",
       "notice_or_citation_type": "v1_only_in_snapshot_no_linked_notice_seen",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=7, CrossRef=4, OpenAlex=18, is_retracted=False",
       "evidence_limit": "Six XMLs, one abstract initially. Cochrane exclusion verified separately in the vitamin D review trace."},
      {"target_pmcid": "PMC7764376.1", "record_role": "target_status", "record_pmcid": "PMC7764376.1",
       "record_pmid": "33322776", "record_doi": "10.3390/s20247134", "journal": "Sensors", "year": "2020",
       "notice_or_citation_type": "v1_only_in_snapshot_no_linked_notice_seen",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=1, CrossRef=7, OpenAlex=9, is_retracted=False",
       "evidence_limit": "One XML. Other indexes count citations differently."},
      {"target_pmcid": "PMC8103044.1", "record_role": "target_status", "record_pmcid": "PMC8103044.1",
       "record_pmid": "33445828", "record_doi": "10.3345/cep.2020.01585", "journal": "Clin Exp Pediatr", "year": "2021",
       "notice_or_citation_type": "v1_only_in_snapshot_no_linked_notice_seen",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=4, CrossRef=6, OpenAlex=9, is_retracted=False",
       "evidence_limit": "Four XMLs. Other indexes count citations differently."},
      {"target_pmcid": "PMC8169780.1", "record_role": "target_status", "record_pmcid": "PMC8169780.1",
       "record_pmid": "34075181", "record_doi": "10.1038/s41598-021-91108-3", "journal": "Sci Rep", "year": "2021",
       "notice_or_citation_type": "v1_only_in_snapshot_no_linked_notice_seen",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=5, CrossRef=5, OpenAlex=16, is_retracted=False",
       "evidence_limit": "Three XMLs, two abstracts. One XML address returned 404 and one record had no PMCID."},
  ]
  for target, cpmc, pmid, doi, journal, year, mode, flag, use, lim in CITING_RECORDS:
    rows.append({
        "target_pmcid": target,
        "record_role": "citing_article",
        "record_pmcid": cpmc,
        "record_pmid": pmid,
        "record_doi": doi,
        "journal": journal,
        "year": year,
        "notice_or_citation_type": mode,
        "flagged_numbers_present": flag,
        "mentions_or_uses_target": use,
        "evidence_limit": lim,
    })
  return rows


def main() -> None:
  parser = argparse.ArgumentParser(description="Regenerate direct-asthma-p-range-2 audit CSVs.")
  parser.add_argument(
      "--out",
      type=Path,
      default=Path(__file__).resolve().parent,
      help="Output directory for generated CSV files in the script directory by default.",
  )
  args = parser.parse_args()
  args.out.mkdir(parents=True, exist_ok=True)

  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []
  for builder in (
      build_pmc13646851,
      build_pmc5673723,
      build_pmc7764376,
      build_pmc8103044,
      build_pmc8169780,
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
      f"Wrote {len(checks)} table_checks ({baseline} baseline, {additional} additional), "
      f"{len(alts)} alternative_explanations, {len(notices)} notices_and_citations to {args.out}"
  )


if __name__ == "__main__":
  main()
