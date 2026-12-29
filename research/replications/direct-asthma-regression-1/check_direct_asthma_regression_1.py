#!/usr/bin/env python3
"""Standalone verification script for five direct-asthma PMC articles (regression set 1).

Regenerates:
  - table_checks.csv
  - alternative_explanations.csv
  - notices_and_citations.csv

Uses Python 3 standard library only and reads no external or cached files at runtime.
All printed values are transcribed directly from the cached PMC OA XML v1 records
and PDF supplement verified on 2026-12-28.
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
  """Exact two-sided Student t p-value via regularized incomplete beta function."""
  return ibeta(df / 2.0, 0.5, df / (df + t_val * t_val))


def f_p_exact(f_val: float, df1: int, df2: int) -> float:
  """Exact upper-tail F(df1, df2) p-value via regularized incomplete beta function."""
  return ibeta(df2 / 2.0, df1 / 2.0, df2 / (df2 + df1 * f_val))


def t_pooled(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> Tuple[float, float]:
  """Two-sample equal-variance t statistic with exact two-sided Student t p-value."""
  df = n1 + n2 - 2
  sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df
  t_val = (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
  return t_val, t_p_exact(t_val, df)


def t_welch(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> Tuple[float, float, float]:
  """Two-sample Welch t statistic, Welch-Satterthwaite df, and exact two-sided p-value."""
  v1 = s1 * s1 / n1
  v2 = s2 * s2 / n2
  t_val = (m1 - m2) / math.sqrt(v1 + v2)
  df = (v1 + v2) ** 2 / (v1 * v1 / (n1 - 1) + v2 * v2 / (n2 - 1))
  return t_val, df, t_p_exact(t_val, df)


def anova_summary(groups: List[Tuple[int, float, float]]) -> Tuple[float, float]:
  """One-way ANOVA F statistic and exact p-value from group (n, mean, sd) tuples."""
  k = len(groups)
  n_tot = sum(n for n, _, _ in groups)
  gm = sum(n * m for n, m, _ in groups) / n_tot
  ssb = sum(n * (m - gm) ** 2 for n, m, _ in groups)
  ssw = sum((n - 1) * s * s for n, _, s in groups)
  f_val = (ssb / (k - 1)) / (ssw / (n_tot - k))
  return f_val, f_p_exact(f_val, k - 1, n_tot - k)


def or_2x2(a: int, b: int, c: int, d: int) -> Tuple[float, float, float, float, float]:
  """Odds ratio, Wald 95% CI, Pearson chi-square(1), and exact two-sided p-value."""
  o = (a * d) / (b * c)
  se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
  lo = math.exp(math.log(o) - 1.96 * se)
  hi = math.exp(math.log(o) + 1.96 * se)
  n = a + b + c + d
  chi2 = n * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))
  return o, lo, hi, chi2, p_two_sided(math.sqrt(chi2))


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, object]]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
      writer.writerow({k: "" if row.get(k) is None else str(row[k]) for k in fieldnames})


def build_pmc11406832() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Serum Rac1 and pediatric asthma (BMC Pulm Med 2024, PMC11406832.1, PMID:39285415)."""
  meta = {
      "study_id": "S1",
      "pmcid": "PMC11406832.1",
      "pmid": "39285415",
      "doi": "10.1186/s12890-024-03266-5",
  }
  p_il5 = p_two_sided(math.sqrt(14.704))
  p_il6 = p_two_sided(math.sqrt(14.461))
  p_il33 = p_two_sided(math.sqrt(15.336))

  eb_pef = math.exp(-1.802)
  w_pef = (-1.802 / 0.921) ** 2
  p_pef_prw = p_two_sided(math.sqrt(3.811))
  p_pef_calw = p_two_sided(math.sqrt(w_pef))
  lo_pef, hi_pef = math.exp(-1.802 - 1.96 * 0.921), math.exp(-1.802 + 1.96 * 0.921)

  eb_mmef = math.exp(-0.112)
  w_mmef = (-0.112 / 0.042) ** 2
  lo_mmef, hi_mmef = math.exp(-0.112 - 1.96 * 0.042), math.exp(-0.112 + 1.96 * 0.042)

  t_tnf, p_tnf = t_pooled(11.19, 3.51, 36, 24.47, 6.36, 79)
  p_tnf_pr = t_p_exact(1.723, 113)
  f_il33_t3, p_il33_t3 = anova_summary([(42, 1.58, 0.27), (25, 1.89, 0.35), (12, 2.26, 0.75)])

  lo_fvc, hi_fvc = math.exp(-1.249 - 1.96 * 0.554), math.exp(-1.249 + 1.96 * 0.554)
  lo_rac, hi_rac = math.exp(-1.062 - 1.96 * 0.501), math.exp(-1.062 + 1.96 * 0.501)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 5 r4 c5",
          "row_label": "IL-5",
          "col_label": "beta, SE, Wald, P",
          "source": "baseline_flag",
          "review_id": "REV7500-38",
          "printed_value": "b=0.220, SE=0.057, W=14.704, P=0.001",
          "recomputed_value": f"Wald P={p_il5:.2e} (<0.001)",
          "metric_delta": "omitted '<' symbol",
          "classification": "benign_omitted_less_than",
          "mechanism_summary": f"Wald chi2(1)=14.704 yields P={p_il5:.5f} (<0.001); printed 0.001 omits '<'",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 5 r5 c5",
          "row_label": "IL-6",
          "col_label": "beta, SE, Wald, P",
          "source": "baseline_flag",
          "review_id": "REV7500-39",
          "printed_value": "b=1.281, SE=0.326, W=14.461, P=0.001",
          "recomputed_value": f"Wald P={p_il6:.2e} (<0.001)",
          "metric_delta": "omitted '<' symbol",
          "classification": "benign_omitted_less_than",
          "mechanism_summary": f"Wald chi2(1)=14.461 yields P={p_il6:.5f} (<0.001); printed 0.001 omits '<'",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 5 r6 c5",
          "row_label": "IL-33",
          "col_label": "beta, SE, Wald, P",
          "source": "baseline_flag",
          "review_id": "REV7500-40",
          "printed_value": "b=1.237, SE=0.316, W=15.336, P=0.001",
          "recomputed_value": f"Wald P={p_il33:.2e} (<0.001)",
          "metric_delta": "omitted '<' symbol",
          "classification": "benign_omitted_less_than",
          "mechanism_summary": f"Wald chi2(1)=15.336 yields P={p_il33:.2e} (<0.001); printed 0.001 omits '<'",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 5 r9 c6",
          "row_label": "PEF",
          "col_label": "beta, SE, Wald, P, OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV7500-41",
          "printed_value": "b=-1.802, SE=0.921, W=3.811, P=0.040, OR=0.172 (0.035-0.972)",
          "recomputed_value": (
              f"exp(b)={eb_pef:.3f}; (b/SE)^2={w_pef:.3f} (p={p_pef_calw:.4f}); "
              f"p(W=3.811)={p_pef_prw:.4f}; CI=[{lo_pef:.3f}-{hi_pef:.3f}]"
          ),
          "metric_delta": f"OR diff={eb_pef - 0.172:+.3f}; P crosses 0.05 ({p_pef_prw:.4f} vs 0.040)",
          "classification": "confirmed_beta_exp_and_wald_p_mismatch",
          "mechanism_summary": (
              "Printed W=3.811 and (b/SE)^2=3.828 both give P>0.05 and recomputed CI [0.027-1.003] spans 1.0, "
              "while Abstract/Results group PEF among P<0.05 protective factors"
          ),
          "affects_conclusion": "yes_pef_threshold_crossed",
      },
      {
          **meta,
          "table_ref": "Table 5 r10 c6",
          "row_label": "MMEF",
          "col_label": "beta, SE, Wald, P, OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV7500-42",
          "printed_value": "b=-0.112, SE=0.042, W=5.915, P=0.014, OR=0.893 (0.725-0.968)",
          "recomputed_value": (
              f"exp(b)={eb_mmef:.3f}; (b/SE)^2={w_mmef:.3f}; CI=[{lo_mmef:.3f}-{hi_mmef:.3f}]"
          ),
          "metric_delta": f"OR diff={eb_mmef - 0.893:+.3f}; W diff={w_mmef - 5.915:+.3f}",
          "classification": "confirmed_beta_exp_and_ci_mismatch",
          "mechanism_summary": (
              "Small exp(b) gap (0.894 vs 0.893) consistent with rounding of beta, but (b/SE)^2=7.111 exceeds "
              "printed W=5.915 and printed lower CI 0.725 lies below 0.823 (significant either way)"
          ),
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 r2 c5",
          "row_label": "TNF-alpha (control vs observation)",
          "col_label": "t, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "11.19±3.51 (n=36) vs 24.47±6.36 (n=79), t=1.723, P<0.001",
          "recomputed_value": f"M/SD t={t_tnf:.3f} (p={p_tnf:.2e}); p(|t|=1.723, df=113)={p_tnf_pr:.3f}",
          "metric_delta": "missing leading '1' and '-' (-11.723 vs 1.723)",
          "classification": "additional_t_digit_drop",
          "mechanism_summary": (
              "All 8 other Table 1 rows match pooled |t| to 3 decimals; TNF-alpha prints 1.723 instead of -11.723"
          ),
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 3 r5 c6",
          "row_label": "IL-33 across control levels",
          "col_label": "F, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "1.58±0.27 (n=42), 1.89±0.35 (n=25), 2.26±0.75 (n=12); F=16.89, P<0.001",
          "recomputed_value": f"ANOVA F(2,76)={f_il33_t3:.2f}, p={p_il33_t3:.2e}",
          "metric_delta": f"F diff={f_il33_t3 - 16.89:+.2f}",
          "classification": "additional_f_mismatch",
          "mechanism_summary": "All 17 other Table 2/3 ANOVA rows match within 0.05; Table 3 IL-33 gives 14.89 vs printed 16.89",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 4 r6-r8",
          "row_label": "Variable coding units (FVC, FEV1/FVC, PEF)",
          "col_label": "Assignments",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "X6 FVC >=80.33 L; X7 FEV1/FVC >=0.10; X8 PEF >=0.90 L/s",
          "recomputed_value": "Tables 1-3 report FVC%pred (~60-100), FEV1/FVC% (~58-75), PEF%pred (~66-95)",
          "metric_delta": "unit/cutoff label mismatch",
          "classification": "additional_coding_label_error",
          "mechanism_summary": "X7 cutoff 0.10 duplicates X1 Rac1 mRNA (>=0.10); X6 prints L instead of %pred",
          "affects_conclusion": "no_reporting_clarity",
      },
      {
          **meta,
          "table_ref": "Table 5 r2 & r7",
          "row_label": "Rac1 mRNA and FVC 95% CI",
          "col_label": "95% CI",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Rac1: 0.125~0.774 (P=0.034); FVC: 0.115-1.725 (P=0.024)",
          "recomputed_value": f"Rac1 [{lo_rac:.3f}-{hi_rac:.3f}]; FVC [{lo_fvc:.3f}-{hi_fvc:.3f}]",
          "metric_delta": "FVC upper CI spans 1.0 (1.725 vs 0.849)",
          "classification": "additional_ci_mismatch",
          "mechanism_summary": "Printed FVC CI 0.115-1.725 crosses 1.0 despite P=0.024 and recomputed upper bound 0.849",
          "affects_conclusion": "no_table_ci_only",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H1_T1_TNFA_DIGIT_DROP",
          "scope": "Table 1 TNF-alpha",
          "tested_explanation": "Printed t=1.723 drops '-' and leading '1' from pooled t=-11.723",
          "quantitative_test": f"Exact pooled t={t_tnf:.3f} (p={p_tnf:.2e}) vs printed t=1.723 (p={p_tnf_pr:.3f})",
          "expected_or_recomputed": "-11.723 matches digits '.723' and printed P<0.001",
          "printed_value": "t=1.723, P<0.001",
          "fit_assessment": "consistent_with_dropped_leading_digit_and_sign",
      },
      {
          **meta,
          "hypothesis_id": "H1_T5_PEF_ROUNDING",
          "scope": "Table 5 PEF",
          "tested_explanation": "3-decimal rounding of b and SE explains OR=0.172 and P=0.040",
          "quantitative_test": f"exp(-1.802)={eb_pef:.3f}; W_calc={w_pef:.3f} (p={p_pef_calw:.4f}); CI=[{lo_pef:.3f}-{hi_pef:.3f}]",
          "expected_or_recomputed": "Max rounding shift in exp(b) <=0.0001; W=3.811 implies p=0.0509",
          "printed_value": "OR=0.172, W=3.811, P=0.040, CI=0.035-0.972",
          "fit_assessment": "rejected_exceeds_rounding_tolerance",
      },
  ]
  return checks, alts


def build_pmc4935459() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """miRNA regulation in pediatric asthma (Int J Mol Med 2016, PMC4935459.1, PMID:27277384)."""
  meta = {
      "study_id": "S2",
      "pmcid": "PMC4935459.1",
      "pmid": "27277384",
      "doi": "10.3892/ijmm.2016.2634",
  }
  t_age, p_age = t_pooled(6.05, 2.15, 62, 7.83, 3.30, 62)

  t_il13_m, p_il13_m = t_pooled(6.24, 3.58, 62, 7.59, 5.04, 62)
  p_il13_pr = t_p_exact(1.528, 122)
  t_il10_m, p_il10_m = t_pooled(2.39, 2.47, 62, 3.74, 1.98, 62)
  p_il10_pr = t_p_exact(2.598, 122)
  t_il4_m, p_il4_m = t_pooled(0.83, 0.64, 62, 0.91, 0.78, 62)
  p_il4_pr = t_p_exact(6.920, 122)
  t_il6_m, p_il6_m = t_pooled(19.83, 18.79, 62, 18.79, 12.64, 62)
  p_il6_pr = t_p_exact(10.717, 122)
  t_tnf_m, p_tnf_m = t_pooled(93.80, 83.41, 62, 221.06, 150.33, 62)
  p_tnf_pr = t_p_exact(6.767, 122)
  t_il12_m, p_il12_m = t_pooled(1.50, 0.66, 62, 3.43, 1.37, 62)
  p_il12_pr = t_p_exact(2.898, 122)
  t_ifn_m, p_ifn_m = t_pooled(3.44, 2.87, 62, 7.08, 4.30, 62)

  # Table V df=18 check
  p_4312_df18 = t_p_exact(0.999, 18)
  p_4312_df22 = t_p_exact(0.999, 22)
  se_ci_126 = (-0.639 - (-0.957)) / (2.0 * 2.101)
  t_ci_126 = (0.992 - 1.790) / se_ci_126
  se_513_typo = math.sqrt((0.140 ** 2 + 0.02565 ** 2) / 10)
  se_513_02565 = math.sqrt((0.140 ** 2 + 0.2565 ** 2) / 10)
  se_ci_513 = (-1.070 - (-1.445)) / (2.0 * 2.101)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table VII r3",
          "row_label": "IL-13 (n=62 vs 62)",
          "col_label": "t-value, p-value",
          "source": "baseline_flag",
          "review_id": "REV30000-010",
          "printed_value": "6.24±3.58 vs 7.59±5.04, t=1.528, p=0.109",
          "recomputed_value": f"p(t=1.528, df=122)={p_il13_pr:.3f}; M/SD t={t_il13_m:.3f} (p={p_il13_m:.3f})",
          "metric_delta": f"p_t-p_pr={p_il13_pr - 0.109:+.3f}",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "Two-sided p for t=1.528 (df=122) is 0.129 vs printed 0.109; M/SD give t=-1.719 (p=0.088)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table VII r7",
          "row_label": "IL-10 (n=62 vs 62)",
          "col_label": "t-value, p-value",
          "source": "baseline_flag",
          "review_id": "REV30000-011",
          "printed_value": "2.39±2.47 vs 3.74±1.98, t=2.598, p=0.006",
          "recomputed_value": f"p(t=2.598, df=122)={p_il10_pr:.3f}; M/SD t={t_il10_m:.3f} (p={p_il10_m:.3f})",
          "metric_delta": f"p_t-p_pr={p_il10_pr - 0.006:+.3f}",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "Two-sided p for t=2.598 (df=122) is 0.011 vs printed 0.006; M/SD give t=-3.358 (p=0.001)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table I r1-r2 & foot",
          "row_label": "Age balance (n=62 vs 62)",
          "col_label": "Age, footnote",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Asthma 6.05±2.15 vs Control 7.83±3.30; footnote: chi2=0.667, p=0.414 (gender and age)",
          "recomputed_value": f"M/SD t={t_age:.3f} (df=122, p={p_age:.2e})",
          "metric_delta": "crosses 0.05 (5.3e-4 vs 0.414)",
          "classification": "additional_baseline_age_imbalance",
          "mechanism_summary": "chi2=0.667, p=0.414 tests sex only; printed age means/SDs differ significantly (p=5.32e-04)",
          "affects_conclusion": "yes_matching_claim",
      },
      {
          **meta,
          "table_ref": "Table V r1-r10",
          "row_label": "miRNA RT-qPCR (implied df)",
          "col_label": "t-value, p-value, 95% CI",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Header n=12 vs 12; miR-4312 t=0.999, p=0.331; miR-513a-5p Ctrl 2.288±.02565; miR-126-3p t=-24.619",
          "recomputed_value": (
              f"9/10 rows t_crit=2.097-2.104 (t_0.025,df18=2.101); miR-4312 p18={p_4312_df18:.4f} (p22={p_4312_df22:.4f}); "
              f"miR-126-3p diff/se_CI={t_ci_126:.2f}"
          ),
          "metric_delta": "df=18 (n=10/group) vs header n=12; miR-126-3p t 2.3x CI-implied",
          "classification": "additional_df_typo_and_t_outlier",
          "mechanism_summary": (
              "Printed CIs and miR-4312 p=0.331 match df=18 (n=10/group), not n=12; miR-513a-5p prints ±.02565 "
              f"(se_CI={se_ci_513:.4f} matches SD=0.2565 se={se_513_02565:.4f} vs {se_513_typo:.4f}); "
              "miR-126-3p prints t=-24.619 vs CI-implied -10.54"
          ),
          "affects_conclusion": "no_significant_either_way",
      },
      {
          **meta,
          "table_ref": "Table VII r5",
          "row_label": "IL-4 (n=62 vs 62)",
          "col_label": "t-value, p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "0.83±0.64 vs 0.91±0.78, t=6.920, p=0.623",
          "recomputed_value": f"p(t=6.920, df=122)={p_il4_pr:.2e}; M/SD t={t_il4_m:.3f} (p={p_il4_m:.3f})",
          "metric_delta": "p(t)=2.3e-10 vs printed 0.623",
          "classification": "additional_t_p_mismatch",
          "mechanism_summary": "Printed t=6.920 is incompatible with printed p=0.623 and M/SD t=-0.624",
          "affects_conclusion": "no_conclusion_follows_msd_null",
      },
      {
          **meta,
          "table_ref": "Table VII r6",
          "row_label": "IL-6 (n=62 vs 62)",
          "col_label": "t-value, p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "19.83±18.79 vs 18.79±12.64, t=10.717, p=0.918",
          "recomputed_value": f"p(t=10.717, df=122)={p_il6_pr:.2e}; M/SD t={t_il6_m:.3f} (p={p_il6_m:.3f})",
          "metric_delta": "p(t)=2.7e-19 vs printed 0.918",
          "classification": "additional_t_p_mismatch",
          "mechanism_summary": "Printed t=10.717 is incompatible with printed p=0.918 and M/SD t=0.362; Asthma SD repeats Control mean (18.79)",
          "affects_conclusion": "no_conclusion_follows_msd_null",
      },
      {
          **meta,
          "table_ref": "Table VII r1, r2, r4",
          "row_label": "gamma-IFN, TNF-alpha, IL-12 (n=62 vs 62)",
          "col_label": "t-value, p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "g-IFN t=8.178 p=0.000; TNF-a t=6.767 p=0.045; IL-12 t=2.898 p=0.007",
          "recomputed_value": (
              f"M/SD t: g-IFN={t_ifn_m:.3f} (p={p_ifn_m:.2e}); TNF-a={t_tnf_m:.3f} (p={p_tnf_m:.2e}, p_t={p_tnf_pr:.2e}); "
              f"IL-12={t_il12_m:.3f} (p={p_il12_m:.2e}, p_t={p_il12_pr:.4f})"
          ),
          "metric_delta": "all 3 rows disagree with M/SD t and p(t)",
          "classification": "additional_t_p_mismatch",
          "mechanism_summary": "All 7/7 rows of Table VII show disagreement between printed t, printed p, and M/SD-recomputed t",
          "affects_conclusion": "no_all_remain_below_0.05",
      },
  ]
  tw_il13, dfw_il13, pw_il13 = t_welch(6.24, 3.58, 62, 7.59, 5.04, 62)
  tw_il10, dfw_il10, pw_il10 = t_welch(2.39, 2.47, 62, 3.74, 1.98, 62)
  alts = [
      {
          **meta,
          "hypothesis_id": "H2_T5_DF18_CHECK",
          "scope": "Table V (all 10 miRNA rows)",
          "tested_explanation": "Table V CIs and p-values come from df=18 (n=10/group) rather than header n=12/group (df=22)",
          "quantitative_test": f"9/10 rows yield t_crit=2.097-2.104 (t_0.025,df18=2.101); miR-4312 p18={p_4312_df18:.4f} vs p22={p_4312_df22:.4f}",
          "expected_or_recomputed": "t_crit=2.101 and miR-4312 p=0.3310 match df=18 exactly",
          "printed_value": "Header n=12 vs 12; miR-4312 p=0.331",
          "fit_assessment": "supported_for_9_of_10_rows_except_miR126",
      },
      {
          **meta,
          "hypothesis_id": "H2_T7_WELCH_ONESIDED",
          "scope": "Table VII (IL-13, IL-10, IL-4, IL-6, TNF-alpha)",
          "tested_explanation": "Welch t-test or one-sided p-values reconcile Table VII printed t and p",
          "quantitative_test": (
              f"IL-13 Welch p={pw_il13:.3f} (df={dfw_il13:.1f}), 1-sided p(t)={p_il13_pr/2:.3f}; "
              f"IL-10 Welch p={pw_il10:.4f} (df={dfw_il10:.1f}), 1-sided p(t)={p_il10_pr/2:.4f}; "
              f"IL-4 1-sided p(t)={p_il4_pr/2:.2e}; IL-6 1-sided p(t)={p_il6_pr/2:.2e}"
          ),
          "expected_or_recomputed": "Neither Welch nor one-sided tests reconcile IL-4, IL-6, TNF-alpha, or IL-13",
          "printed_value": "IL-13 p=0.109; IL-10 p=0.006; IL-4 p=0.623; IL-6 p=0.918",
          "fit_assessment": "rejected_all_7_rows_discordant",
      },
  ]
  return checks, alts


def build_pmc7313451() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Air pollution and asthma ER visits in Taiwan (IJERPH 2020, PMC7313451.1, PMID:32512940)."""
  meta = {
      "study_id": "S3",
      "pmcid": "PMC7313451.1",
      "pmid": "32512940",
      "doi": "10.3390/ijerph17114010",
  }
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 5 r14 c2",
          "row_label": "12-17y Male: O3",
          "col_label": "OR (95% CI), p-value",
          "source": "baseline_flag",
          "review_id": "REV22500-012",
          "printed_value": "1.011 (0.997-1.005), p=0.123",
          "recomputed_value": "OR 1.011 > upper bound 1.005",
          "metric_delta": "OR-upper=+0.006",
          "classification": "confirmed_ci_outside",
          "mechanism_summary": "Point estimate 1.011 lies above printed upper 95% CI bound 1.005",
          "affects_conclusion": "no_secondary_covariate_row",
      },
      {
          **meta,
          "table_ref": "Table 5 r15 c2",
          "row_label": "12-17y Male: PM10",
          "col_label": "OR (95% CI), p-value",
          "source": "baseline_flag",
          "review_id": "REV22500-013",
          "printed_value": "0.998 (0.990-0.123), p=0.550",
          "recomputed_value": "reversed CI (0.990 > 0.123); 0.123 duplicates O3 row p-value",
          "metric_delta": "copied adjacent cell value 0.123",
          "classification": "confirmed_ci_reversed",
          "mechanism_summary": "Upper bound 0.123 repeats the p-value (0.123) from the O3 row directly above",
          "affects_conclusion": "no_secondary_covariate_row",
      },
      {
          **meta,
          "table_ref": "Table 5 r20 c2",
          "row_label": "12-17y Male: Relative humidity",
          "col_label": "OR (95% CI), p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "1.007 (0.990-1.0.24), p=0.432",
          "recomputed_value": "malformed upper bound '1.0.24' (extra decimal point for 1.024)",
          "metric_delta": "typographical extra dot",
          "classification": "additional_malformed_ci",
          "mechanism_summary": "Extra dot inside 1.0.24; symmetric around OR=1.007 matches 1.024 (geom(0.990,1.024)=1.007)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Supp PDF Table S2-S4",
          "row_label": "Supplementary tables S2, S3, S4 audit",
          "col_label": "totals, F-values, OR/CI",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "S2 total=25,379 (M=14,383, F=10,996); S3 6 ANOVAs; S4 24 OR/CI rows",
          "recomputed_value": "S2 sums match exactly; S3 F within 0.8; S4 0/24 ORs outside CI",
          "metric_delta": "0/24 S4 OR-outside-CI errors",
          "classification": "additional_supplement_verified",
          "mechanism_summary": "Supplementary PDF (3 pp) checks out apart from minor MS rounding in S3 (PM2.5 98.34 vs 97.57)",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H3_T5_CELL_SHIFT",
          "scope": "Table 5 r14-r15 (12-17y Male O3/PM10)",
          "tested_explanation": "Upper CI 0.123 on PM10 row is a cell-shift copy of the O3 p-value (0.123)",
          "quantitative_test": "O3 row p=0.123 matches PM10 upper bound 0.123 verbatim; symmetric PM10 upper ~1.006",
          "expected_or_recomputed": "Exact match to adjacent cell 0.123",
          "printed_value": "PM10 CI 0.990-0.123",
          "fit_assessment": "consistent_with_transcription_error",
      },
  ]
  return checks, alts


def build_pmc4899882() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """GP utilisation in COPD/asthma (NPJ Prim Care Respir Med 2016, PMC4899882.1, PMID:27279354)."""
  meta = {
      "study_id": "S4",
      "pmcid": "PMC4899882.1",
      "pmid": "27279354",
      "doi": "10.1038/npjpcrm.2016.27",
  }
  sym_hi = (2.03 ** 2) / 1.72
  geom_gp = math.sqrt(1.01 * 1.03)
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 4 r11 c8",
          "row_label": "Asthma >=60y: Medium-low spirometry quartile",
          "col_label": "OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV30000-008",
          "printed_value": "2.03*** (1.72-1.39)",
          "recomputed_value": f"reversed CI (1.72 > 1.39); symmetric upper=2.03^2/1.72={sym_hi:.3f}",
          "metric_delta": "typo 1.39 vs ~2.39/2.40",
          "classification": "confirmed_ci_reversed",
          "mechanism_summary": "Reversed bounds 1.72-1.39; log-symmetric upper bound 2.396 suggests digit typo '1' for '2'",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 4 r19 c6",
          "row_label": "COPD >=60y: GP list size (per 100)",
          "col_label": "OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV30000-009",
          "printed_value": "0.99** (1.01-1.03)",
          "recomputed_value": f"OR 0.99 < lower bound 1.01; geom(1.01,1.03)={geom_gp:.3f}",
          "metric_delta": "geom-OR=+0.030 (direction conflict with **)",
          "classification": "confirmed_ci_outside_opposite_direction",
          "mechanism_summary": "OR=0.99 lies below CI (1.01-1.03) while ** indicates P<0.01 above 1.0",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 4 r4 c4",
          "row_label": "Asthma 40-59y: Low education",
          "col_label": "95% CI",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "1.05 (0.97-1-13)",
          "recomputed_value": "en-dash instead of decimal point ('1-13' for '1.13'); geom(0.97,1.13)=1.047",
          "metric_delta": "typographical separator",
          "classification": "additional_malformed_ci",
          "mechanism_summary": "Printed en-dash in '1-13' replaces decimal point in upper bound 1.13",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 vs Table 2",
          "row_label": "COPD >=60y Basic education N",
          "col_label": "N",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Table 1: 18,391 (COPD) + 5,566 (both) = 23,957; Table 2: 23,961",
          "recomputed_value": "23,961 - 23,957 = 4",
          "metric_delta": "+4 patients (0.017%)",
          "classification": "additional_minor_n_mismatch",
          "mechanism_summary": "All other 5 diagnosis/education sums match exactly; >=60y Basic COPD differs by 4 patients",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H4_T4_DIGIT_TYPO",
          "scope": "Table 4 r11 (Asthma >=60y med-low)",
          "tested_explanation": "Printed upper bound 1.39 is a single-digit typo for 2.39",
          "quantitative_test": f"Symmetric upper bound 2.03^2/1.72 = {sym_hi:.3f}",
          "expected_or_recomputed": "2.396 (rounds to 2.40 or 2.39)",
          "printed_value": "1.39",
          "fit_assessment": "consistent_with_single_digit_typo",
      },
      {
          **meta,
          "hypothesis_id": "H4_T4_GPLIST_SIGN",
          "scope": "Table 4 r19 (COPD >=60y GP list size)",
          "tested_explanation": "1.02 (center of 1.01-1.03) was misprinted as 0.99",
          "quantitative_test": f"geom(1.01,1.03)={geom_gp:.3f}; adjacent Asthma >=60y prints 1.04*** (1.02-1.06)",
          "expected_or_recomputed": "OR ~1.02 consistent with CI (1.01-1.03) and **",
          "printed_value": "0.99** (1.01-1.03)",
          "fit_assessment": "consistent_with_point_estimate_typo_or_swap",
      },
  ]
  return checks, alts


def build_pmc10676224() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """IL-4 (C590T) polymorphism and asthma severity (J Asthma Allergy 2023, PMC10676224.1, PMID:38022750)."""
  meta = {
      "study_id": "S5",
      "pmcid": "PMC10676224.1",
      "pmid": "38022750",
      "doi": "10.2147/JAA.S429981",
  }
  o_p1, lo_p1, hi_p1, _, p_p1 = or_2x2(197, 55, 126, 78)
  o_p2, lo_p2, hi_p2, _, p_p2 = or_2x2(197, 55, 164, 62)
  o_p3, lo_p3, hi_p3, _, p_p3 = or_2x2(164, 62, 126, 78)
  _, _, _, x_ao, p_ao = or_2x2(62, 40, 86, 27)
  g_ct = math.sqrt(0.4609 * 1.8166)
  g_co = math.sqrt(0.2226 * 1.0189)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 4 r5",
          "row_label": "Female-Sex (adjusted)",
          "col_label": "OR (95% CI), P",
          "source": "baseline_flag",
          "review_id": "REV10000-29",
          "printed_value": "2.01 (0.4609, 1.8166), p=0.052",
          "recomputed_value": f"geom={g_ct:.3f}; exact verbatim copy of Table 4 r9 CT+TT CI (0.4609, 1.8166)",
          "metric_delta": "OR 2.01 > upper bound 1.8166",
          "classification": "confirmed_ci_outside_and_copied",
          "mechanism_summary": (
              "Printed CI (0.4609, 1.8166) duplicates Table 4 r9 CT+TT (OR=0.92, p=0.80) verbatim; "
              "Abstract/Results cite OR=2.01, p=0.05 as a severe asthma predictor"
          ),
          "affects_conclusion": "yes_predictor_claim_in_abstract",
      },
      {
          **meta,
          "table_ref": "Table 4 r6",
          "row_label": "Child-onset (adjusted)",
          "col_label": "OR (95% CI), P",
          "source": "baseline_flag",
          "review_id": "REV10000-30",
          "printed_value": "2.36 (0.2226, 1.0189), p=0.052",
          "recomputed_value": f"geom={g_co:.3f}; 1/OR={1.0/2.36:.3f} (inside CI [0.2226, 1.0189])",
          "metric_delta": "OR 2.36 > upper bound 1.0189; 1/OR=0.424",
          "classification": "confirmed_ci_outside_direction_flip",
          "mechanism_summary": (
              "Table 3 shows Adult-onset is more common in severe asthma (76.11% vs 60.78%, p=0.015), "
              "matching CI (0.2226, 1.0189) for Child-onset; Abstract/Results report OR=2.36, p=0.05 as a risk factor"
          ),
          "affects_conclusion": "yes_direction_reversed_in_abstract",
      },
      {
          **meta,
          "table_ref": "Table 2 r5-r6 P1",
          "row_label": "C and T allele (Mild vs Control)",
          "col_label": "OR (95% CI), p",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "C: 3.56 (1.94-6.51) p=0.001*; T: 2.35 (1.30-3.54) p=0.002*",
          "recomputed_value": f"2x2 exact: OR={o_p1:.3f} ({lo_p1:.3f}-{hi_p1:.3f}), chi2 p={p_p1:.2e}",
          "metric_delta": f"C OR diff={o_p1 - 3.56:+.3f}; T OR diff={o_p1 - 2.35:+.3f}",
          "classification": "additional_allele_2x2_mismatch",
          "mechanism_summary": "In a 2x2 allele table C and T share identical OR magnitude; printed C and T ORs disagree with each other and exact counts",
          "affects_conclusion": "no_both_significant",
      },
      {
          **meta,
          "table_ref": "Table 2 r5-r6 P2",
          "row_label": "C and T allele (Severe vs Control)",
          "col_label": "OR (95% CI), p",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "C: 2.48 (1.08-4.10) p=0.04; T: 1.49 (0.95-2.32) p=0.12",
          "recomputed_value": f"2x2 exact: OR={o_p2:.3f} ({lo_p2:.3f}-{hi_p2:.3f}), chi2 p={p_p2:.3f}",
          "metric_delta": f"C p crosses 0.05 ({p_p2:.3f} vs 0.04)",
          "classification": "additional_allele_2x2_mismatch",
          "mechanism_summary": "Exact 2x2 comparison (197/55 vs 164/62) is non-significant (p=0.155), contradicting C allele OR=2.48 (1.08-4.10), p=0.04",
          "affects_conclusion": "minor_p2_c_allele_null",
      },
      {
          **meta,
          "table_ref": "Table 2 r5-r6 P3",
          "row_label": "C and T allele (Mild vs Severe)",
          "col_label": "OR (95% CI), p",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "C: 1.76 (0.460-1.372) p=0.003*; T: 3.41 (1.75-6.69) p<0.001*",
          "recomputed_value": f"2x2 exact: OR={o_p3:.3f} ({lo_p3:.3f}-{hi_p3:.3f}), chi2 p={p_p3:.3f}",
          "metric_delta": f"C OR 1.76 > 1.372; p={p_p3:.3f} > Bonferroni 0.01",
          "classification": "additional_allele_ci_outside_and_bonferroni_crossed",
          "mechanism_summary": (
              "Printed C allele OR=1.76 lies above CI (0.460-1.372), which spans 1.0 despite p=0.003*; "
              "exact p=0.017 fails the paper's Bonferroni threshold (p<=0.01); Table 3 Adult-onset p="
              f"{p_ao:.3f}"
          ),
          "affects_conclusion": "yes_bonferroni_threshold_crossed",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H5_T4_FEMALE_CI_COPY",
          "scope": "Table 4 r5 vs r9",
          "tested_explanation": "Female-Sex CI (0.4609, 1.8166) is copied verbatim from CT+TT row (r9)",
          "quantitative_test": "Exact 4-decimal match on both bounds (0.4609, 1.8166); geom=0.915 vs CT+TT OR=0.92",
          "expected_or_recomputed": "OR=0.92 matches CI center; OR=2.01 does not",
          "printed_value": "Female-Sex 2.01 (0.4609, 1.8166); CT+TT 0.92 (0.4609, 1.8166)",
          "fit_assessment": "consistent_with_verbatim_row_copy",
      },
      {
          **meta,
          "hypothesis_id": "H5_T4_CHILD_REF_FLIP",
          "scope": "Table 4 r6 vs Table 3 r6",
          "tested_explanation": "Child-onset CI (0.2226, 1.0189) belongs to 1/2.36=0.424 (reversed reference group)",
          "quantitative_test": f"1/2.36={1.0/2.36:.3f} inside (0.2226, 1.0189); geom={g_co:.3f}; Table 3 Adult-onset 60.8% vs 76.1%",
          "expected_or_recomputed": "Severe asthma has higher Adult-onset (lower Child-onset, OR<1)",
          "printed_value": "Child-onset 2.36 (0.2226, 1.0189), p=0.052",
          "fit_assessment": "consistent_with_inverted_reference_and_conclusion_flip",
      },
  ]
  return checks, alts


CITING_RECORDS: List[Tuple[str, str, str, str, str, str, str, str]] = [
    ("PMC11406832.1", "PMC13687695", "42923491", "10.62347/KKJG5734", "Am J Transl Res", "2026", "abstract_only_s3_404", "S3 HTTP 404; abstract scanned"),
    ("PMC11406832.1", "PMC12709860", "41408315", "10.1186/s13098-025-01983-3", "Diabetol Metab Syndr", "2025", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4935459.1", "PMC13725841", "42974022", "10.1183/23120541.00314-2026", "ERJ Open Res", "2026", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC13308724", "42368184", "10.2147/JAA.S534454", "J Asthma Allergy", "2026", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC13117330", "42042546", "10.3390/jpm16040179", "J Pers Med", "2026", "full_xml_scanned", "ref_matched; contexts=2"),
    ("PMC4935459.1", "PMC13079121", "41994413", "10.3389/fmolb.2026.1768239", "Front Mol Biosci", "2026", "full_xml_scanned", "ref_matched; contexts=3"),
    ("PMC4935459.1", "PMC12841210", "41596548", "10.3390/ijms27020902", "Int J Mol Sci", "2026", "full_xml_scanned", "ref_matched; contexts=0"),
    ("PMC4935459.1", "", "39754769", "10.2174/0113816128304401241031094647", "Curr Pharm Des", "2025", "abstract_only_no_pmcid", "no PMCID in PubMed; abstract scanned"),
    ("PMC4935459.1", "PMC11493008", "39440058", "10.7150/jca.98829", "J Cancer", "2024", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4935459.1", "PMC10820670", "38256371", "10.3390/medicina60010110", "Medicina (Kaunas)", "2024", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4935459.1", "PMC10695615", "38050261", "10.1097/MD.0000000000036343", "Medicine (Baltimore)", "2023", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4935459.1", "PMC10578345", "37321621", "10.1183/13993003.00502-2023", "Eur Respir J", "2023", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC9904474", "36749775", "10.1371/journal.pone.0281536", "PLoS One", "2023", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC9526920", "36184652", "10.1186/s13223-022-00724-9", "Allergy Asthma Clin Immunol", "2022", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC9467798", "36105239", "10.1155/2022/7364126", "Comput Math Methods Med", "2022", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC9262987", "35798800", "10.1038/s41598-022-15331-2", "Sci Rep", "2022", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC9152219", "35656293", "10.3389/fphar.2022.856104", "Front Pharmacol", "2022", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4935459.1", "PMC9082180", "35611384", "10.1159/000519626", "Transfus Med Hemother", "2022", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC8798158", "35116366", "10.21037/tcr-21-1468", "Transl Cancer Res", "2021", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC8810091", "34903127", "10.1080/21655979.2021.2011014", "Bioengineered", "2021", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC8445954", "34531437", "10.1038/s41598-021-97471-5", "Sci Rep", "2021", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "", "34239066", "10.1038/s41390-021-01630-3", "Pediatr Res", "2022", "abstract_only_no_pmcid", "no PMCID in PubMed; abstract scanned"),
    ("PMC4935459.1", "PMC7957649", "33673725", "10.3390/ijms22052412", "Int J Mol Sci", "2021", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4935459.1", "PMC7862687", "33542430", "10.1038/s41598-021-82735-x", "Sci Rep", "2021", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC7768876", "33357010", "10.1177/1753466620981863", "Ther Adv Respir Dis", "2020", "full_xml_scanned", "ref_matched; contexts=2"),
    ("PMC4935459.1", "PMC7652948", "33168819", "10.1038/s41389-020-00281-z", "Oncogenesis", "2020", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC8246745", "33128813", "10.1111/all.14646", "Allergy", "2021", "full_xml_scanned", "ref_matched; contexts=0"),
    ("PMC4935459.1", "PMC7268257", "32412059", "10.1042/BSR20200527", "Biosci Rep", "2020", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "", "32152961", "10.1007/s12013-020-00904-7", "Cell Biochem Biophys", "2020", "abstract_only_no_pmcid", "no PMCID in PubMed; abstract scanned"),
    ("PMC4935459.1", "PMC6988691", "32015750", "10.1155/2020/1875980", "Evid Based Complement Alternat Med", "2020", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC6949842", "31934172", "", "Int J Clin Exp Pathol", "2019", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC6875476", "31743961", "10.4168/aair.2020.12.1.4", "Allergy Asthma Immunol Res", "2020", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4935459.1", "PMC6597590", "31139837", "10.1007/s00005-019-00547-4", "Arch Immunol Ther Exp (Warsz)", "2019", "full_xml_scanned", "ref_matched; contexts=2"),
    ("PMC4935459.1", "PMC6348592", "30509139", "10.1177/1535370218816653", "Exp Biol Med (Maywood)", "2018", "abstract_only_s3_404", "S3 HTTP 404; abstract scanned"),
    ("PMC4935459.1", "PMC5823020", "28987030", "10.1002/biot.201700342", "Biotechnol J", "2018", "abstract_only_not_fetched", "non-review citing article (cap focused on reviews/MAs for PMC4935459); abstract scanned"),
    ("PMC4935459.1", "PMC5519536", "28785260", "10.3389/fimmu.2017.00826", "Front Immunol", "2017", "full_xml_scanned", "ref_matched; contexts=3"),
    ("PMC7313451.1", "PMC12464509", "40934499", "10.2196/70517", "JMIR Res Protoc", "2025", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC12406941", "40887129", "10.1136/bmjopen-2024-091855", "BMJ Open", "2025", "full_xml_scanned", "ref_matched; contexts=0"),
    ("PMC7313451.1", "PMC11653192", "39698036", "10.3389/fendo.2024.1482063", "Front Endocrinol (Lausanne)", "2024", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC11545045", "39517336", "10.3390/healthcare12212123", "Healthcare (Basel)", "2024", "full_xml_scanned", "ref_matched; contexts=3"),
    ("PMC7313451.1", "PMC11330245", "39157425", "10.2147/JAA.S471964", "J Asthma Allergy", "2024", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC10820562", "38248721", "10.3390/jpm14010020", "J Pers Med", "2023", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC10141842", "37118792", "10.1186/s12889-023-15731-7", "BMC Public Health", "2023", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC9073776", "35530953", "10.21037/atm-22-1755", "Ann Transl Med", "2022", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC9133359", "34929408", "10.1016/j.bj.2021.12.004", "Biomed J", "2022", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC8627495", "34555607", "10.1016/j.scitotenv.2021.150352", "Sci Total Environ", "2022", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC8401456", "34442463", "10.3390/jpm11080819", "J Pers Med", "2021", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC7313451.1", "PMC7640529", "33173836", "10.1136/bmjpo-2020-000876", "BMJ Paediatr Open", "2020", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4899882.1", "PMC13706375", "42937740", "10.1097/MD.0000000000051094", "Medicine (Baltimore)", "2026", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4899882.1", "PMC13096182", "41803492", "10.1038/s41598-026-43633-2", "Sci Rep", "2026", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4899882.1", "PMC13032650", "41731545", "10.1186/s13023-026-04284-8", "Orphanet J Rare Dis", "2026", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4899882.1", "PMC12229238", "40621491", "10.2147/COPD.S515649", "Int J Chron Obstruct Pulmon Dis", "2025", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4899882.1", "PMC11393512", "39207843", "10.2196/58455", "JMIR AI", "2024", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4899882.1", "PMC11075343", "38241509", "10.15326/jcopdf.2023.0441", "Chronic Obstr Pulm Dis", "2024", "abstract_only_s3_404", "S3 HTTP 404; abstract scanned"),
    ("PMC4899882.1", "PMC7788752", "33407306", "10.1186/s12889-020-10042-7", "BMC Public Health", "2021", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC4899882.1", "PMC7024866", "32103931", "10.2147/COPD.S235106", "Int J Chron Obstruct Pulmon Dis", "2020", "full_xml_scanned", "ref_matched; contexts=2"),
    ("PMC4899882.1", "PMC6260571", "30477507", "10.1186/s12913-018-3714-5", "BMC Health Serv Res", "2018", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC10676224.1", "PMC13631653", "42828135", "10.1016/j.waojou.2026.101462", "World Allergy Organ J", "2026", "full_xml_scanned", "ref_matched; contexts=2"),
    ("PMC10676224.1", "PMC13381607", "42518874", "10.2147/JAA.S613179", "J Asthma Allergy", "2026", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC10676224.1", "PMC13399323", "42497191", "10.1371/journal.pone.0354597", "PLoS One", "2026", "full_xml_scanned", "ref_matched; contexts=3"),
    ("PMC10676224.1", "PMC13256612", "42278241", "10.3390/ijms27114711", "Int J Mol Sci", "2026", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC10676224.1", "PMC12145107", "40487797", "10.2147/JAA.S525643", "J Asthma Allergy", "2025", "full_xml_scanned", "ref_matched; contexts=1"),
    ("PMC10676224.1", "PMC11929188", "40119276", "10.1186/s12890-025-03578-0", "BMC Pulm Med", "2025", "full_xml_scanned", "ref_matched; contexts=3"),
]


def build_notices_and_citations() -> List[Dict[str, object]]:
  rows: List[Dict[str, object]] = [
      {"target_pmcid": "PMC11406832.1", "record_role": "target_status", "record_pmcid": "PMC11406832.1",
       "record_pmid": "39285415", "record_doi": "10.1186/s12890-024-03266-5", "journal": "BMC Pulm Med", "year": "2024",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=2; CrossRef=4; OpenAlex=4; is_retracted=False",
       "evidence_limit": "1/2 PMC OA XMLs fetched (PMC13687695 HTTP 404); 2 CrossRef/OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC4935459.1", "record_role": "target_status", "record_pmcid": "PMC4935459.1",
       "record_pmid": "27277384", "record_doi": "10.3892/ijmm.2016.2634", "journal": "Int J Mol Med", "year": "2016",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=34; CrossRef=48; OpenAlex=60; is_retracted=False",
       "evidence_limit": "13/14 review/MA PMCIDs fetched (PMC6348592 HTTP 404); 17 non-review PMCIDs and 3 no-PMCID PMIDs abstract-scanned; 14 CrossRef/26 OpenAlex absent from PubMed citedin"},
      {"target_pmcid": "PMC7313451.1", "record_role": "target_status", "record_pmcid": "PMC7313451.1",
       "record_pmid": "32512940", "record_doi": "10.3390/ijerph17114010", "journal": "IJERPH", "year": "2020",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=12; CrossRef=27; OpenAlex=36; is_retracted=False",
       "evidence_limit": "12/12 PMC OA XMLs fetched; 15 CrossRef/24 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC4899882.1", "record_role": "target_status", "record_pmcid": "PMC4899882.1",
       "record_pmid": "27279354", "record_doi": "10.1038/npjpcrm.2016.27", "journal": "NPJ Prim Care Respir Med", "year": "2016",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=9; CrossRef=12; OpenAlex=18; is_retracted=False",
       "evidence_limit": "8/9 PMC OA XMLs fetched (PMC11075343 HTTP 404); 3 CrossRef/9 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC10676224.1", "record_role": "target_status", "record_pmcid": "PMC10676224.1",
       "record_pmid": "38022750", "record_doi": "10.2147/JAA.S429981", "journal": "J Asthma Allergy", "year": "2023",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=6; CrossRef=5; OpenAlex=6; is_retracted=False",
       "evidence_limit": "6/6 PMC OA XMLs fetched"},
  ]
  for target, cpmc, pmid, doi, journal, year, mode, note in CITING_RECORDS:
    rows.append({
        "target_pmcid": target,
        "record_role": "citing_article",
        "record_pmcid": cpmc,
        "record_pmid": pmid,
        "record_doi": doi,
        "journal": journal,
        "year": year,
        "notice_or_citation_type": mode,
        "flagged_numbers_present": "none" if mode == "full_xml_scanned" else "none_in_abstract",
        "mentions_or_uses_target": (
            "No flagged target numerical values reused"
            if mode == "full_xml_scanned"
            else "No flagged target numerical values in abstract"
        ),
        "evidence_limit": note,
    })
  return rows


def main() -> None:
  parser = argparse.ArgumentParser(description="Regenerate direct-asthma-regression-1 audit CSVs.")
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
      build_pmc11406832,
      build_pmc4935459,
      build_pmc7313451,
      build_pmc4899882,
      build_pmc10676224,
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
