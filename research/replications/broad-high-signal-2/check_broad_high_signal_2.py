#!/usr/bin/env python3
"""Standalone verification script for five broad high-signal PMC articles (Set 2).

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


def norm_cdf(z: float) -> float:
  return 0.5 * math.erfc(-z / math.sqrt(2.0))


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


def chi2_2xk(obs: List[List[int]]) -> float:
  """Pearson chi-square statistic for a 2 x k contingency table."""
  k = len(obs[0])
  r_tot = [sum(row) for row in obs]
  c_tot = [sum(obs[i][j] for i in range(2)) for j in range(k)]
  n = sum(r_tot)
  stat = 0.0
  for i in range(2):
    for j in range(k):
      exp = r_tot[i] * c_tot[j] / n
      stat += (obs[i][j] - exp) ** 2 / exp
  return stat


def chi2_p_df(stat: float, df: int) -> float:
  """Exact upper-tail p-value for df=1 or df=2."""
  if df == 1:
    return p_two_sided(math.sqrt(stat))
  if df == 2:
    return math.exp(-stat / 2.0)
  raise ValueError(f"Unsupported df={df}")


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, object]]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
      writer.writerow({k: "" if row.get(k) is None else str(row[k]) for k in fieldnames})


def build_pmc12276770() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Perceived stress and fatigue in chronic illness (Cureus 2025, PMC12276770.1, PMID:40688846)."""
  meta = {
      "study_id": "S1",
      "pmcid": "PMC12276770.1",
      "pmid": "40688846",
      "doi": "10.7759/cureus.86444",
  }
  t_pss, p_pss = t_pooled(28.9, 3.8, 266, 29.1, 3.7, 120)
  t_fss, p_fss = t_pooled(31.2, 4.9, 266, 30.3, 5.4, 120)
  p_t5_pss_t = t_p_exact(-0.177, 384)
  p_t5_fss_t = t_p_exact(1.590, 384)
  p_t6_pss_t = t_p_exact(-0.044, 384)
  p_t7_fss = f_p_exact(1.404, 5, 380)
  p_t8_pss = f_p_exact(1.284, 3, 382)
  t_reg = 0.064 / 0.068
  p_reg = t_p_exact(t_reg, 384)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 5 r2 c4",
          "row_label": "Smoking: Perceived Stress Scale",
          "col_label": "t, P, 95% CI",
          "source": "baseline_flag",
          "review_id": "BREV20000-237",
          "printed_value": "t=-0.177, P=0.006, CI[-0.895, 0.747]",
          "recomputed_value": f"p_from_t={p_t5_pss_t:.3f}; from M/SD t={t_pss:.3f}, p={p_pss:.3f}",
          "metric_delta": f"p gap={p_t5_pss_t - 0.006:+.3f} (crosses 0.05)",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "CI spans 0 and t=-0.177 corresponds to p=0.860, contradicting printed P=0.006 and Results claim of significance",
          "affects_conclusion": "yes_subgroup_claim",
      },
      {
          **meta,
          "table_ref": "Table 5 r3 c4",
          "row_label": "Smoking: Fatigue Severity Scale",
          "col_label": "t, P, 95% CI",
          "source": "baseline_flag",
          "review_id": "BREV20000-238",
          "printed_value": "t=1.590, P=0.001, CI[-0.209, 1.985]",
          "recomputed_value": f"p_from_t={p_t5_fss_t:.3f}; from M/SD t={t_fss:.3f}, p={p_fss:.3f}",
          "metric_delta": f"p gap={p_t5_fss_t - 0.001:+.3f} (crosses 0.05)",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "CI spans 0 and t=1.590 corresponds to p=0.113, contradicting printed P=0.001 and Results/Discussion claims",
          "affects_conclusion": "yes_subgroup_claim",
      },
      {
          **meta,
          "table_ref": "Table 6 r2 c4",
          "row_label": "Alcohol: Perceived Stress Scale",
          "col_label": "t, P, 95% CI",
          "source": "baseline_flag",
          "review_id": "BREV20000-239",
          "printed_value": "t=-0.044, P=0.964, CI[-0.796, 0.760]",
          "recomputed_value": f"p_from_t={p_t6_pss_t:.4f}",
          "metric_delta": "+0.0009 (rounding/truncation)",
          "classification": "confirmed_minor_p_rounding",
          "mechanism_summary": "Exact two-sided p for t=-0.044 is 0.9649 (0.0009 gap from printed 0.964; non-significant either way)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 7 r2 c7-c8",
          "row_label": "Chronic illness ANOVA: FSS",
          "col_label": "F(5,380), p",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "F(5,380)=1.404, p=0.02",
          "recomputed_value": f"p(F=1.404, 5, 380)={p_t7_fss:.3f}",
          "metric_delta": f"p gap={p_t7_fss - 0.02:+.3f} (crosses 0.05)",
          "classification": "additional_f_p_mismatch",
          "mechanism_summary": f"Printed F(5,380)=1.404 is non-significant (p={p_t7_fss:.3f}), contradicting printed p=0.02",
          "affects_conclusion": "yes_anova_claim",
      },
      {
          **meta,
          "table_ref": "Table 8 r1 c5-c6",
          "row_label": "Sleep duration ANOVA: PSS",
          "col_label": "F(3,382), p",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "F(3,382)=1.284, p=0.028",
          "recomputed_value": f"p(F=1.284, 3, 382)={p_t8_pss:.3f}",
          "metric_delta": f"p gap={p_t8_pss - 0.028:+.3f} (crosses 0.05)",
          "classification": "additional_f_p_mismatch",
          "mechanism_summary": f"Printed F(3,382)=1.284 is non-significant (p={p_t8_pss:.3f}), contradicting printed p=0.028",
          "affects_conclusion": "yes_anova_claim",
      },
      {
          **meta,
          "table_ref": "Table 9 r3",
          "row_label": "Linear regression PSS -> FSS",
          "col_label": "B, SE, CI, beta, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "B=0.064, SE=0.068, CI[-0.070, 0.199], beta=0.481, P=0.003",
          "recomputed_value": f"t=B/SE={t_reg:.3f}, p={p_reg:.3f}",
          "metric_delta": "p gap=+0.344; beta matches Table 4 r=0.481",
          "classification": "additional_regression_p_and_beta_mismatch",
          "mechanism_summary": "B/SE=0.941 (p=0.347) and CI spans 0; printed beta=0.481 matches Table 4 Pearson r=0.481**",
          "affects_conclusion": "yes_main_regression_claim",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H1_T5_T_VS_P",
          "scope": "Table 5 Smoking PSS & FSS",
          "tested_explanation": "Printed means/SDs and printed t-values support P=0.006 and P=0.001",
          "quantitative_test": f"PSS: t_msd={t_pss:.3f} (p={p_pss:.3f}), p_t={p_t5_pss_t:.3f}; FSS: t_msd={t_fss:.3f} (p={p_fss:.3f}), p_t={p_t5_fss_t:.3f}",
          "expected_or_recomputed": "Both non-significant (p>0.10) with CIs crossing 0",
          "printed_value": "P=0.006 and P=0.001",
          "fit_assessment": "rejected_both_t_and_msd_non_significant",
      },
      {
          **meta,
          "hypothesis_id": "H1_T9_BETA_COPY",
          "scope": "Table 9 PSS -> FSS",
          "tested_explanation": "beta=0.481 is copied from Table 4 Pearson r=0.481** while B/SE/CI indicate a null slope",
          "quantitative_test": f"B/SE=0.064/0.068={t_reg:.3f} (p={p_reg:.3f}); CI=[-0.070, 0.199]",
          "expected_or_recomputed": "beta=0.481 inconsistent with B=0.064 and SD ratio (3.8/5.0)",
          "printed_value": "beta=0.481, P=0.003",
          "fit_assessment": "consistent_with_r_copied_as_beta_and_wrong_p",
      },
  ]
  return checks, alts


def build_pmc12331818() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Indoor radon and health risks near gold mine tailings (Environ Geochem Health 2025, PMC12331818.1, PMID:40772984)."""
  meta = {
      "study_id": "S2",
      "pmcid": "PMC12331818.1",
      "pmid": "40772984",
      "doi": "10.1007/s10653-025-02677-5",
  }
  baseline = [
      ("BREV25000-040", "Table 5 r6 c4", "Lung cancer: Occupational adj OR", 7.545, 1.799, 2.013, "0.031", "confirmed_ci_outside", "no"),
      ("BREV25000-041", "Table 6 r6 c2", "Leukemia: Occupational crude OR", 1.438, 0.781, 0.645, "0.243", "confirmed_ci_reversed_and_outside", "no"),
      ("BREV25000-042", "Table 7 r2 c2", "COPD: Dwelling location crude OR", 2.440, 0.133, 0.396, "<=0.001*", "confirmed_ci_outside_opposite_direction", "yes_direction_conflict"),
      ("BREV25000-043", "Table 7 r3 c2", "COPD: Indoor radon crude OR", 1.003, 0.996, 1.001, "0.404", "confirmed_ci_outside", "no"),
      ("BREV25000-044", "Table 7 r5 c2", "COPD: Passive smoking crude OR", 3.327, 0.299, 3.087, "0.328", "confirmed_ci_outside", "no"),
      ("BREV25000-045", "Table 7 r5 c4", "COPD: Passive smoking adj OR", 2.652, 0.135, 1.963, "0.520", "confirmed_ci_outside", "no"),
      ("BREV25000-046", "Table 7 r6 c2", "COPD: Occupational crude OR", 1.243, 0.146, 0.788, "0.311", "confirmed_ci_outside", "no"),
      ("BREV25000-047", "Table 7 r6 c4", "COPD: Occupational adj OR", 0.001, 2.201, 2.662, "0.214", "confirmed_ci_outside_opposite_direction", "no"),
  ]
  checks: List[Dict[str, object]] = []
  for rid, tref, rlbl, o, lo, hi, p_pr, cls, aff in baseline:
    g = math.sqrt(lo * hi)
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": "OR (95% CI), P",
        "source": "baseline_flag",
        "review_id": rid,
        "printed_value": f"{o:.3f} ({lo:.3f}-{hi:.3f}), P={p_pr}",
        "recomputed_value": f"geom={g:.3f}; 1/OR={1.0/o:.3f}",
        "metric_delta": f"geom-OR={g - o:+.3f}",
        "classification": cls,
        "mechanism_summary": (
            (
                "CI bounds are reversed (0.781-0.645) and point estimate lies outside printed 95% CI."
                if lo > hi
                else "Point estimate outside printed 95% CI."
            )
            + (" Table 4 reports only 1 COPD case total (1/166 vs 0/165)." if "COPD" in rlbl else "")
        ).strip(),
        "affects_conclusion": aff,
    })

  checks.extend([
      {
          **meta,
          "table_ref": "Table 4 r12 vs Table 7",
          "row_label": "COPD case count vs regression table",
          "col_label": "n cases",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Table 4: Riverlea 1/166, Orlando East 0/165; Table 7: 5-predictor multivariable ORs",
          "recomputed_value": "1 total COPD event (zero-cell separation)",
          "metric_delta": "1 event vs 5 predictors",
          "classification": "additional_sparse_data_separation",
          "mechanism_summary": "A single COPD case across 331 participants cannot support standard unpenalized 5-predictor logistic regression",
          "affects_conclusion": "yes_table7_unstable",
      },
      {
          **meta,
          "table_ref": "Table 4 r3 c2",
          "row_label": "Riverlea: Access to health care (Easy)",
          "col_label": "n (%)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "57 (26.6%)",
          "recomputed_value": "57/166=34.34%; 57/165=34.55% (sum=92.0%)",
          "metric_delta": "-7.74 pp vs /166",
          "classification": "additional_fraction_percent_mismatch",
          "mechanism_summary": "70+38+57=165 (vs header 166); printed percentages 42.4+23.0+26.6=92.0%",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 6 r4 c2 vs Table 5 r4 c2",
          "row_label": "Leukemia Passive smoking crude CI",
          "col_label": "95% CI",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "T6: 1.531 (.746-3.447) vs T5: 1.604 (0.746-3.447)",
          "recomputed_value": "geom(0.746, 3.447)=1.604",
          "metric_delta": "verbatim CI copied from Table 5",
          "classification": "additional_copied_ci",
          "mechanism_summary": "Table 6 leukemia passive-smoking CI (.746-3.447) matches Table 5 lung-cancer row (geom=1.604) verbatim",
          "affects_conclusion": "no",
      },
  ])
  recip_in_ci = 0
  for _, _, _, o, lo, hi, _, _, _ in baseline:
    a, b = sorted([lo, hi])
    if a <= (1.0 / o) <= b:
      recip_in_ci += 1

  alts = [
      {
          **meta,
          "hypothesis_id": "H2_RECIPROCAL_TEST",
          "scope": "Tables 5, 6, 7 (8 flagged OR/CI rows)",
          "tested_explanation": "Reciprocal OR (1/OR) reconciles printed OR, sorted 95% CI, and printed P",
          "quantitative_test": (
              f"1/OR inside sorted CI in {recip_in_ci}/8 rows (T6 r6, T7 r3/r5 crude/r5 adj); "
              "4/8 remain outside (T5 r6 adj 0.133 vs [1.799,2.013]; T7 r2 0.410 vs [0.133,0.396]; "
              "T7 r6 crude 0.805 vs [0.146,0.788]; T7 r6 adj 1000 vs [2.201,2.662]); "
              "T6 r6 CI-implied p<0.0001 contradicts printed P=0.243"
          ),
          "expected_or_recomputed": "1/OR centered inside CI with matching p-value",
          "printed_value": "8 baseline ci_outside/ci_reversed rows",
          "fit_assessment": "rejected_4_outside_and_T6_p_mismatch",
      },
      {
          **meta,
          "hypothesis_id": "H2_COPD_ZERO_CELL",
          "scope": "Table 4 COPD vs Table 7",
          "tested_explanation": "Standard logistic regression estimates in Table 7 arise from sparse 1-event data",
          "quantitative_test": "1 COPD case in Riverlea (n=166), 0 in Orlando East (n=165)",
          "expected_or_recomputed": "Complete/quasi-complete separation in 5-predictor model",
          "printed_value": "Dwelling crude OR=2.440 (0.133-0.396), P<=0.001*",
          "fit_assessment": "consistent_with_severe_separation_and_reporting_errors",
      },
  ]
  return checks, alts


def build_pmc13483684() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Sublingual immunotherapy efficacy predictors (BMC Pulm Med 2026, PMC13483684.1, PMID:42265665)."""
  meta = {
      "study_id": "S3",
      "pmcid": "PMC13483684.1",
      "pmid": "42265665",
      "doi": "10.1186/s12890-026-04394-w",
  }
  p_dur = p_two_sided(math.sqrt(22.073))
  p_sym = p_two_sided(math.sqrt(2.705))
  p_rat = p_two_sided(math.sqrt(15.558))
  se_sym_ci = (math.log(1.572) - math.log(1.031)) / (2.0 * 1.96)
  lo_sym_b = math.exp(0.242 - 1.96 * 0.147)
  hi_sym_b = math.exp(0.242 + 1.96 * 0.147)
  t_il4, p_il4 = t_pooled(15.12, 6.78, 242, 17.11, 7.34, 104)
  t_rat, p_rat1 = t_pooled(0.06, 0.03, 242, 0.06, 0.04, 104)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 3 r2 c5",
          "row_label": "Disease duration",
          "col_label": "B, SE, Wald, P",
          "source": "baseline_flag",
          "review_id": "BREV20000-084",
          "printed_value": "B=0.481, SE=0.102, W=22.073, P=0.001",
          "recomputed_value": f"Wald P={p_dur:.2e} (<0.001)",
          "metric_delta": "omitted '<' symbol",
          "classification": "benign_omitted_less_than",
          "mechanism_summary": "Exact Wald P=2.62e-6; printed 0.001 omits '<'",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 3 r3 c5",
          "row_label": "Baseline symptom score",
          "col_label": "B, SE, Wald, P, OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "BREV20000-085",
          "printed_value": "B=0.242, SE=0.147, W=2.705, P=0.020, OR=1.274 (1.031-1.572)",
          "recomputed_value": f"Wald P={p_sym:.3f}; exp(B±1.96*SE)=[{lo_sym_b:.3f}-{hi_sym_b:.3f}]; SE_CI={se_sym_ci:.3f}",
          "metric_delta": "p gap=+0.080 (crosses 0.05); SE 0.147 vs 0.108",
          "classification": "confirmed_wald_p_and_ci_mismatch",
          "mechanism_summary": "W=2.705=(0.242/0.147)^2 gives P=0.100 and CI [0.955-1.699] spanning 1.0, contradicting printed P=0.020 and CI [1.031-1.572]",
          "affects_conclusion": "yes_predictor_significance_claim",
      },
      {
          **meta,
          "table_ref": "Table 3 r6 c5",
          "row_label": "sIgE/tIgE ratio",
          "col_label": "B, SE, Wald, P",
          "source": "baseline_flag",
          "review_id": "BREV20000-086",
          "printed_value": "B=-1.897, SE=0.481, W=15.558, P=0.001",
          "recomputed_value": f"Wald P={p_rat:.2e} (<0.001)",
          "metric_delta": "omitted '<' symbol",
          "classification": "benign_omitted_less_than",
          "mechanism_summary": "Exact Wald P=8.00e-5; printed 0.001 omits '<'",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 r18 c3-c4",
          "row_label": "sIgE/tIgE ratio (train vs val)",
          "col_label": "Statistic, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "0.06±0.03 vs 0.06±0.04, t=1.295, P=0.196",
          "recomputed_value": f"t={t_rat:.3f}, p={p_rat1:.3f} (1.295/0.196 duplicates Age r1)",
          "metric_delta": "duplicates Age statistic",
          "classification": "additional_duplicated_test_statistic",
          "mechanism_summary": "Identical means (0.06 vs 0.06) yield t=0.000, p=1.000; printed t=1.295, P=0.196 duplicates Table 1 Age row",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 r20 c3-c4",
          "row_label": "IL-4 (train vs val)",
          "col_label": "Statistic, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "15.12±6.78 vs 17.11±7.34, t=1.215, P=0.225",
          "recomputed_value": f"t={abs(t_il4):.3f}, p={p_il4:.3f}",
          "metric_delta": "crosses 0.05 (0.015 vs 0.225)",
          "classification": "additional_t_p_mismatch",
          "mechanism_summary": "Printed means/SDs (n=242 vs n=104) yield t=2.441, p=0.015, contradicting printed t=1.215, P=0.225",
          "affects_conclusion": "minor_train_val_balance",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H3_T3_SYMPTOM_SE",
          "scope": "Table 3 r3 Baseline symptom score",
          "tested_explanation": "Printed CI [1.031-1.572] and P=0.020 align with SE~0.108 rather than printed SE=0.147",
          "quantitative_test": f"SE_CI={se_sym_ci:.3f} -> z=0.242/{se_sym_ci:.3f}={0.242/se_sym_ci:.2f} (p={p_two_sided(0.242/se_sym_ci):.3f}) vs printed SE=0.147 -> W=2.705 (p={p_sym:.3f})",
          "expected_or_recomputed": "SE~0.108 yields p~0.025; printed SE=0.147 yields p=0.100",
          "printed_value": "SE=0.147, W=2.705, P=0.020, CI[1.031-1.572]",
          "fit_assessment": "partial_match_if_SE_was_0.108_but_W_matches_0.147",
      },
  ]
  return checks, alts


def build_pmc12640629() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Single vs multiple respiratory viruses in children (Cureus 2025, PMC12640629.1, PMID:41287684)."""
  meta = {
      "study_id": "S4",
      "pmcid": "PMC12640629.1",
      "pmid": "41287684",
      "doi": "10.7759/cureus.95319",
  }
  t_los_s, p_los_s = t_pooled(2.86, 1.698, 240, 3.36, 1.376, 57)
  t_los_w, df_los_w, p_los_w = t_welch(2.86, 1.698, 240, 3.36, 1.376, 57)
  p_from_t = t_p_exact(-1.736, 295)
  x3 = chi2_2xk([[43, 16, 9], [197, 41, 340]])
  x4 = chi2_2xk([[39, 52, 14], [201, 5, 335]])
  x6 = chi2_2xk([[13, 12, 9], [184, 29, 331]])

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 1 r1-r2",
          "row_label": "Length of stay (days)",
          "col_label": "t-value, p-value",
          "source": "baseline_flag",
          "review_id": "BREV15000-031",
          "printed_value": "2.86±1.698 (n=240) vs 3.36±1.376 (n=57), t=-1.736, p=0.077",
          "recomputed_value": f"p(|t|=1.736, df=295)={p_from_t:.3f}; Student t={t_los_s:.3f} (p={p_los_s:.3f}); Welch t={t_los_w:.3f} (df={df_los_w:.2f}, p={p_los_w:.3f})",
          "metric_delta": f"crosses 0.05 (p={p_los_s:.3f}/{p_los_w:.3f} vs 0.077)",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "Both Student and Welch t-tests from Table 1 means/SDs reach p<0.05, contradicting Abstract/Results claim of non-significance (p=0.077)",
          "affects_conclusion": "yes_los_significance_crossed",
      },
      {
          **meta,
          "table_ref": "Table 3 r1-r2",
          "row_label": "Respiratory support on admission",
          "col_label": "Chi-square, p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "[[43,16,9],[197,41,340]], chi2=27.458, p<0.001",
          "recomputed_value": f"chi2(2)={x3:.3f}, p={chi2_p_df(x3, 2):.2e}",
          "metric_delta": f"diff={x3 - 27.458:+.3f}",
          "classification": "additional_chi2_mismatch",
          "mechanism_summary": "Printed chi-square is half the exact Pearson chi-square(2) for the printed 2x3 counts (both p<0.001)",
          "affects_conclusion": "no_both_p_below_0.001",
      },
      {
          **meta,
          "table_ref": "Table 4 r1-r2",
          "row_label": "ICU transfer",
          "col_label": "Chi-square, p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "[[39,52,14],[201,5,335]], chi2=7.360, p=0.025",
          "recomputed_value": f"chi2(2)={x4:.3f}, p={chi2_p_df(x4, 2):.2e}",
          "metric_delta": f"diff={x4 - 7.360:+.3f}",
          "classification": "additional_chi2_mismatch",
          "mechanism_summary": "Multiple-virus ICU rate is 52/57 (91.2%) vs 39/240 (16.3%) and 14/349 (4.0%); actual chi2(2)=273.81 (p=3.5e-60), vs printed 7.360 (p=0.025)",
          "affects_conclusion": "yes_magnitude_grossly_understated",
      },
      {
          **meta,
          "table_ref": "Table 6 r1-r2",
          "row_label": "Escalation of care within 24 h",
          "col_label": "Chi-square, p-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "[[13,12,9],[184,29,331]], chi2=3.693, p=0.158",
          "recomputed_value": f"chi2(2)={x6:.3f}, p={chi2_p_df(x6, 2):.2e}",
          "metric_delta": "crosses 0.05 (p=5.9e-11 vs 0.158)",
          "classification": "additional_chi2_mismatch",
          "mechanism_summary": "Escalation rate is 12/41 (29.3%) vs 13/197 (6.6%) and 9/340 (2.6%); actual chi2(2)=47.11 (p=5.9e-11), contradicting printed non-significant p=0.158",
          "affects_conclusion": "yes_significance_reversed",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H4_T1_EQUAL_VS_WELCH",
          "scope": "Table 1 Length of stay",
          "tested_explanation": "Equal-variance vs Welch t-test reconciles Table 1 means/SDs with printed t=-1.736, p=0.077",
          "quantitative_test": f"Student t={t_los_s:.3f} (p={p_los_s:.3f}); Welch t={t_los_w:.3f} (p={p_los_w:.3f})",
          "expected_or_recomputed": "Both tests give p<0.05",
          "printed_value": "t=-1.736, p=0.077",
          "fit_assessment": "rejected_both_tests_significant",
      },
      {
          **meta,
          "hypothesis_id": "H4_T346_CHI2",
          "scope": "Tables 3, 4, 6 (2x3 contingency tables)",
          "tested_explanation": "Exact Pearson chi-square(2) matches printed test statistics",
          "quantitative_test": f"T3: {x3:.2f} vs 27.46; T4: {x4:.2f} vs 7.36; T6: {x6:.2f} vs 3.69",
          "expected_or_recomputed": "All three printed chi-square values are far below exact values",
          "printed_value": "27.458, 7.360, 3.693",
          "fit_assessment": "rejected_all_three_tables_mismatch",
      },
  ]
  return checks, alts


def build_pmc11881604() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Nutritional management in COPD (Int J Chron Obstruct Pulmon Dis 2025, PMC11881604.1, PMID:40046826)."""
  meta = {
      "study_id": "S5",
      "pmcid": "PMC11881604.1",
      "pmid": "40046826",
      "doi": "10.2147/COPD.S494323",
  }
  base_t = [
      ("BREV15000-122", "Table 3 r2 c5", "HAMA Before intervention", 13.37, 2.10, 13.19, 2.01, 0.523, 0.096, "no"),
      ("BREV15000-123", "Table 3 r6 c5", "HAMD Before intervention", 12.67, 2.37, 12.31, 2.09, 0.545, 0.272, "no"),
      ("BREV15000-124", "Table 4 r6 c5", "FEV1/FVC Before intervention", 56.63, 5.64, 58.07, 5.62, 0.189, 0.845, "no"),
      ("BREV15000-125", "Table 5 r6 c5", "Social function Before intervention", 64.26, 0.98, 65.26, 0.98, 1.056, 0.098, "yes_baseline_imbalance"),
  ]
  checks: List[Dict[str, object]] = []
  for rid, tref, label, m1, s1, m2, s2, pr_t, pr_p, aff in base_t:
    tm, pm = t_pooled(m1, s1, 43, m2, s2, 57)
    pt = t_p_exact(pr_t, 98)
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": label,
        "col_label": "t, P",
        "source": "baseline_flag",
        "review_id": rid,
        "printed_value": f"{m1:.2f}±{s1:.2f} vs {m2:.2f}±{s2:.2f}, t={pr_t:.3f}, P={pr_p:.3f}",
        "recomputed_value": f"p_from_t={pt:.3f}; from M/SD t={tm:.3f} (p={pm:.2e})",
        "metric_delta": f"p_t-p_pr={pt - pr_p:+.3f}",
        "classification": "confirmed_t_p_mismatch",
        "mechanism_summary": (
            "Printed t, printed P, and M/SD-recomputed t disagree"
            + (f"; baseline Social function differs strongly (p={pm:.1e})" if "Social" in label else "")
        ),
        "affects_conclusion": aff,
    })

  # Additional high-impact catches in Table 1, Table 2, and Table 5
  x_sex = chi2_2xk([[32, 11], [30, 27]])
  x_ast = chi2_2xk([[15, 28], [20, 37]])
  x_tot = chi2_2xk([[38, 5], [49, 8]])
  x_mrk = chi2_2xk([[24, 19], [24, 33]])
  x_eff = chi2_2xk([[14, 29], [25, 32]])
  t_age, p_age = t_pooled(51.05, 7.91, 43, 50.35, 7.19, 57)
  t_phys, p_phys = t_pooled(63.23, 1.06, 43, 61.27, 1.08, 57)
  t_psyc, p_psyc = t_pooled(61.23, 1.09, 43, 62.38, 1.08, 57)
  t_mat, p_mat = t_pooled(63.54, 1.08, 43, 64.58, 1.08, 57)

  checks.extend([
      {
          **meta,
          "table_ref": "Table 1 r2-r4",
          "row_label": "Sex (Male/Female)",
          "col_label": "chi2, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "32/11 (74.4%) vs 30/27 (52.6%), chi2=3.281, P=0.421",
          "recomputed_value": f"chi2(1)={x_sex:.3f}, p={chi2_p_df(x_sex, 1):.3f}",
          "metric_delta": "crosses 0.05 (0.026 vs 0.421)",
          "classification": "additional_baseline_chi2_mismatch",
          "mechanism_summary": "Sex is significantly imbalanced between arms (p=0.026), contradicting printed P=0.421",
          "affects_conclusion": "yes_baseline_imbalance",
      },
      {
          **meta,
          "table_ref": "Table 1 r1 & r14",
          "row_label": "Age & Asthma (baseline)",
          "col_label": "t/chi2, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Age t=3.251, P=0.342; Asthma chi2=5.722, P=0.412",
          "recomputed_value": f"Age t={t_age:.3f} (p={p_age:.3f}); Asthma chi2={x_ast:.3f} (p={chi2_p_df(x_ast,1):.3f})",
          "metric_delta": "stats/p mutually incompatible",
          "classification": "additional_baseline_stat_mismatch",
          "mechanism_summary": "Age t=3.251 (df=98) implies p=0.002 (not 0.342); nearly identical Asthma rates (34.88% vs 35.09%) give chi2=0.0004 (not 5.722)",
          "affects_conclusion": "no_baseline_balanced",
      },
      {
          **meta,
          "table_ref": "Table 2 r1-r4 (all 4 cols)",
          "row_label": "Clinical efficacy (Marked/Eff/Ineff/Total)",
          "col_label": "t, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Total eff 38/43 (88.37%) vs 49/57 (85.96%), t=12.348, P=0.006 (all 4 cols P<=0.031)",
          "recomputed_value": f"chi2(1): Total={x_tot:.3f} (p={chi2_p_df(x_tot,1):.3f}); Marked={x_mrk:.3f} (p={chi2_p_df(x_mrk,1):.3f}); Eff={x_eff:.3f} (p={chi2_p_df(x_eff,1):.3f})",
          "metric_delta": "all 4 cols cross 0.05 (0.174-0.723 vs 0.003-0.031)",
          "classification": "additional_efficacy_table_mismatch",
          "mechanism_summary": "Abstract highlights 88.37% total effective rate; none of the 4 categorical comparisons approach p<0.05 by Pearson chi-square",
          "affects_conclusion": "yes_primary_efficacy_reversed",
      },
      {
          **meta,
          "table_ref": "Table 5 r1, r3, r7",
          "row_label": "Baseline QoL (Phys/Psyc/Mat)",
          "col_label": "t, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Printed P=0.087, 0.077, 0.076",
          "recomputed_value": f"M/SD t: Phys={t_phys:+.2f} (p={p_phys:.1e}); Psyc={t_psyc:+.2f} (p={p_psyc:.1e}); Mat={t_mat:+.2f} (p={p_mat:.1e})",
          "metric_delta": "all 4/4 baseline QoL p<=6.5e-6 vs 0.076-0.098",
          "classification": "additional_baseline_qol_imbalance",
          "mechanism_summary": "All four baseline QoL domains (incl. baseline flag Social function) show highly significant group differences from printed means/SDs",
          "affects_conclusion": "yes_baseline_imbalance",
      },
  ])
  alts = [
      {
          **meta,
          "hypothesis_id": "H5_T2_CHI2_VS_PRINTED",
          "scope": "Table 2 all 4 efficacy columns",
          "tested_explanation": "Standard 2x2 Pearson chi-square tests support printed P=0.003-0.031",
          "quantitative_test": f"Marked p={chi2_p_df(x_mrk,1):.3f}; Eff p={chi2_p_df(x_eff,1):.3f}; Ineff/Total p={chi2_p_df(x_tot,1):.3f}",
          "expected_or_recomputed": "0/4 significant at alpha=0.05",
          "printed_value": "4/4 printed P<=0.031 (using row label 't')",
          "fit_assessment": "rejected_all_four_columns_non_significant",
      },
      {
          **meta,
          "hypothesis_id": "H5_T5_BASELINE_QOL",
          "scope": "Table 5 all 4 baseline QoL domains",
          "tested_explanation": "Printed baseline P=0.076-0.098 match two-sample t-tests from reported means and SDs",
          "quantitative_test": f"|t_msd|: Phys={abs(t_phys):.2f}, Psyc={abs(t_psyc):.2f}, Soc=5.05, Mat={abs(t_mat):.2f}",
          "expected_or_recomputed": "all p <= 6.5e-6",
          "printed_value": "P=0.087, 0.077, 0.098, 0.076",
          "fit_assessment": "rejected_large_baseline_imbalances",
      },
  ]
  return checks, alts


def build_notices_and_citations() -> List[Dict[str, object]]:
  """5 target status rows + 5 unique PubMed citedin rows (3 PMC OA XMLs + 2 abstract-only)."""
  return [
      {"target_pmcid": "PMC12276770.1", "record_role": "target_status", "record_pmcid": "PMC12276770.1",
       "record_pmid": "40688846", "record_doi": "10.7759/cureus.86444", "journal": "Cureus", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=0; CrossRef=0; OpenAlex=2; is_retracted=False",
       "evidence_limit": "2 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC12331818.1", "record_role": "target_status", "record_pmcid": "PMC12331818.1",
       "record_pmid": "40772984", "record_doi": "10.1007/s10653-025-02677-5", "journal": "Environ Geochem Health", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=1; CrossRef=2; OpenAlex=4; is_retracted=False",
       "evidence_limit": "1/1 PMC OA XML fetched; 1 CrossRef and 3 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC13483684.1", "record_role": "target_status", "record_pmcid": "PMC13483684.1",
       "record_pmid": "42265665", "record_doi": "10.1186/s12890-026-04394-w", "journal": "BMC Pulm Med", "year": "2026",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=0; CrossRef=1; OpenAlex=1; is_retracted=False",
       "evidence_limit": "1 CrossRef/OpenAlex citation absent from PubMed citedin"},
      {"target_pmcid": "PMC12640629.1", "record_role": "target_status", "record_pmcid": "PMC12640629.1",
       "record_pmid": "41287684", "record_doi": "10.7759/cureus.95319", "journal": "Cureus", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=2; CrossRef=1; OpenAlex=2; is_retracted=False",
       "evidence_limit": "1/2 PMC OA XMLs fetched (PMID:43123453 lacks PMCID)"},
      {"target_pmcid": "PMC11881604.1", "record_role": "target_status", "record_pmcid": "PMC11881604.1",
       "record_pmid": "40046826", "record_doi": "10.2147/COPD.S494323", "journal": "Int J Chron Obstruct Pulmon Dis", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=2; CrossRef=3; OpenAlex=6; is_retracted=False",
       "evidence_limit": "1/2 PMC OA XMLs fetched (PMID:41247577 lacks PMCID); 1 CrossRef and 4 OpenAlex citations absent from PubMed citedin"},

      # 5 PubMed citing articles
      {"target_pmcid": "PMC12331818.1", "record_role": "citing_article", "record_pmcid": "PMC13517712.1",
       "record_pmid": "42646952", "record_doi": "10.3390/toxics14080670", "journal": "Toxics", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation on residential radon studies", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC12640629.1", "record_role": "citing_article", "record_pmcid": "",
       "record_pmid": "43123453", "record_doi": "10.1007/s13312-026-00452-y", "journal": "Indian Pediatr", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none_in_abstract",
       "mentions_or_uses_target": "PubMed abstract scanned only", "evidence_limit": "No PMCID assigned in PubMed"},
      {"target_pmcid": "PMC12640629.1", "record_role": "citing_article", "record_pmcid": "PMC12947030.1",
       "record_pmid": "41746644", "record_doi": "10.1001/jamanetworkopen.2026.0129", "journal": "JAMA Netw Open", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation comparing viral coinfection length of stay", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11881604.1", "record_role": "citing_article", "record_pmcid": "",
       "record_pmid": "41247577", "record_doi": "10.1007/s11845-025-04125-w", "journal": "Ir J Med Sci", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none_in_abstract",
       "mentions_or_uses_target": "PubMed abstract scanned only", "evidence_limit": "No PMCID assigned in PubMed"},
      {"target_pmcid": "PMC11881604.1", "record_role": "citing_article", "record_pmcid": "PMC12428546.1",
       "record_pmid": "40941257", "record_doi": "10.3390/foods14173141", "journal": "Foods", "year": "2025",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative background citation", "evidence_limit": "Full PMC OA XML inspected"},
  ]


def main() -> None:
  parser = argparse.ArgumentParser(description="Regenerate broad-high-signal-2 audit CSVs.")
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
      build_pmc12276770,
      build_pmc12331818,
      build_pmc13483684,
      build_pmc12640629,
      build_pmc11881604,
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
