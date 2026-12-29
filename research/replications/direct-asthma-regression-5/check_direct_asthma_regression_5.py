#!/usr/bin/env python3
"""Standalone verification script for five direct-asthma PMC articles (regression set 5).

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


def f_p_exact(f_val: float, df1: int, df2: int) -> float:
  return ibeta(df2 / 2.0, df1 / 2.0, df2 / (df2 + df1 * f_val))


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


def anova_summary(groups: List[Tuple[int, float, float]]) -> Tuple[float, float]:
  k = len(groups)
  n_tot = sum(n for n, _, _ in groups)
  gm = sum(n * m for n, m, _ in groups) / n_tot
  ssb = sum(n * (m - gm) ** 2 for n, m, _ in groups)
  ssw = sum((n - 1) * s * s for n, _, s in groups)
  f_val = (ssb / (k - 1)) / (ssw / (n_tot - k))
  return f_val, f_p_exact(f_val, k - 1, n_tot - k)


def chi2_2xk(obs: List[List[int]]) -> Tuple[float, float]:
  k = len(obs[0])
  rt = [sum(r) for r in obs]
  ct = [sum(obs[i][j] for i in range(2)) for j in range(k)]
  n = sum(rt)
  stat = sum((obs[i][j] - rt[i] * ct[j] / n) ** 2 / (rt[i] * ct[j] / n) for i in range(2) for j in range(k))
  p_val = p_two_sided(math.sqrt(stat)) if k == 2 else math.exp(-stat / 2.0)
  return stat, p_val


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, object]]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
      writer.writerow({k: "" if row.get(k) is None else str(row[k]) for k in fieldnames})


def build_pmc4257759() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Early life environmental predictors of asthma age-of-onset (IID 2014, PMC4257759.1, PMID:25505548)."""
  meta = {
      "study_id": "S1",
      "pmcid": "PMC4257759.1",
      "pmid": "25505548",
      "doi": "10.1002/iid3.27",
  }
  p_mom = t_p_exact(0.863, 56)
  p_carp = t_p_exact(5.152, 1000)
  p_dfath = t_p_exact(-4.148, 375)
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 2 r12 c3-c4",
          "row_label": "Mother cigarettes/day (n=58)",
          "col_label": "t-Statistic, P-value (uncorrected)",
          "source": "baseline_flag",
          "review_id": "REV32500-006",
          "printed_value": "t=0.863, p=0.3119",
          "recomputed_value": f"p(|t|=0.863, df=56)={p_mom:.4f}",
          "metric_delta": f"p gap={p_mom - 0.3119:+.4f} (both non-significant)",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "Exact two-sided p for t=0.863 (df=56) is 0.3918 vs printed 0.3119; remains non-significant (corrected P=1)",
          "affects_conclusion": "no_nonsignificant_symptom_row",
      },
      {
          **meta,
          "table_ref": "Table 2 r2 & r4",
          "row_label": "Carpet exposure & direct father smoking",
          "col_label": "t-Statistic, P-value (uncorrected)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Carpet n=1002 t=5.152 p=6.2e-5; Direct father n=377 t=-4.148 p=2.6e-4",
          "recomputed_value": f"Carpet p(df=1000)={p_carp:.2e}; Direct father p(df=375)={p_dfath:.2e}",
          "metric_delta": "200x and 6.3x smaller exact p (both significant)",
          "classification": "additional_t_p_mismatch",
          "mechanism_summary": "All 14 other Table 2 rows match within 5%; Carpet and Direct father differ markedly from exact Student t p-values",
          "affects_conclusion": "no_both_highly_significant",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H1_T2_DF_ADJUSTMENT",
          "scope": "Table 2 (Carpet, Direct father, Mother cigs/day)",
          "tested_explanation": "Small df shift from model covariates accounts for the p-value differences",
          "quantitative_test": f"df=56 p={p_mom:.4f} (vs 0.3119); df=1000 p={p_carp:.2e} (vs 6.2e-5); df=375 p={p_dfath:.2e} (vs 2.6e-4)",
          "expected_or_recomputed": "Adjusting df by 1-5 changes p by <0.002 on n=58..1002",
          "printed_value": "0.3119, 6.2e-5, 2.6e-4",
          "fit_assessment": "rejected_exceeds_df_shift",
      },
  ]
  return checks, alts


def build_pmc6074323() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Outcome of severe asthma in the ICU (Ann Saudi Med 2006, PMC6074323.1, PMID:17143023)."""
  meta = {
      "study_id": "S2",
      "pmcid": "PMC6074323.1",
      "pmid": "17143023",
      "doi": "10.5144/0256-4947.2006.461",
  }
  p_dur_t = t_p_exact(-0.67, 59)
  t_dur_m, p_dur_m = t_pooled(8.6, 7.0, 38, 9.8, 6.7, 23)
  t_dur_w, df_dur_w, p_dur_w = t_welch(8.6, 7.0, 38, 9.8, 6.7, 23)
  p_att_t = t_p_exact(-0.52, 59)
  t_att_m, p_att_m = t_pooled(70.3, 93.0, 38, 87.4, 166.0, 23)
  t_att_w, df_att_w, p_att_w = t_welch(70.3, 93.0, 38, 87.4, 166.0, 23)
  t_ph_m, p_ph_m = t_pooled(7.3, 0.096, 38, 7.0, 0.095, 23)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 2 r1 c4",
          "row_label": "Duration of asthma (years, n=38 vs 23)",
          "col_label": "t, P value",
          "source": "baseline_flag",
          "review_id": "REV40000-003",
          "printed_value": "8.6±7 vs 9.8±6.7, t=-0.67, P=0.463",
          "recomputed_value": f"p(|t|=0.67, df=59)={p_dur_t:.4f}; pooled t={t_dur_m:.2f} (p={p_dur_m:.3f}); Welch t={t_dur_w:.2f} (df={df_dur_w:.1f}, p={p_dur_w:.3f})",
          "metric_delta": f"p gap={p_dur_t - 0.463:+.3f} (non-significant either way)",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "Exact two-sided p for t=-0.67 (df=59) is 0.506 vs printed 0.463 (SBP row below prints P=0.46)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 2 r2 & r5",
          "row_label": "Duration of attacks & arterial pH",
          "col_label": "t, P value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Attacks 70.3±93 vs 87.4±166, t=-0.52, P=0.762; pH 7.3±0.096 vs 7.0±0.095, t=10.13, P<0.0001",
          "recomputed_value": f"Attacks p(|t|)={p_att_t:.3f}, pooled={p_att_m:.3f}, Welch={p_att_w:.3f} (df={df_att_w:.1f}); pH pooled t={t_ph_m:.2f} (p={p_ph_m:.2e})",
          "metric_delta": "Attacks p gap=-0.157; pH t gap=+1.74",
          "classification": "additional_t_p_mismatch",
          "mechanism_summary": "All 7 other Table 2 rows match pooled t closely; Table 1 categorical rows match Yates chi2(1) to 2-3 decimals",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H2_T2_WELCH_CHECK",
          "scope": "Table 2 (Duration of asthma & attacks)",
          "tested_explanation": "Welch unequal-variance t-test accounts for printed P=0.463 and P=0.762",
          "quantitative_test": f"Duration Welch p={p_dur_w:.3f} (vs 0.463); Attacks Welch p={p_att_w:.3f} (vs 0.762)",
          "expected_or_recomputed": "Welch p differs from printed p by +0.045 and -0.108",
          "printed_value": "P=0.463 and P=0.762",
          "fit_assessment": "rejected_welch_does_not_match",
      },
  ]
  return checks, alts


def build_pmc9020248() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Oral health in children with asthma (Tzu-Chi Med J 2022, PMC9020248.1, PMID:35465277)."""
  meta = {
      "study_id": "S3",
      "pmcid": "PMC9020248.1",
      "pmid": "35465277",
      "doi": "10.4103/tcmj.tcmj_74_21",
  }
  p_cpi_pr = t_p_exact(0.23, 198)
  t_cpi_m, p_cpi_m = t_pooled(3.24, 1.91, 146, 3.17, 1.60, 54)
  t_dmf6_m, p_dmf6_m = t_pooled(2.07, 1.67, 146, 2.38, 1.60, 54)
  t_def7_m, p_def7_m = t_pooled(1.10, 0.34, 166, 0.76, 0.12, 34)
  t_dmf1_m, _ = t_pooled(2.29, 1.65, 200, 1.24, 1.13, 200)
  t_def1_m, _ = t_pooled(1.02, 0.39, 200, 0.74, 0.39, 200)
  f_t3_cpi, _ = anova_summary([(88, 2.55, 1.58), (63, 3.63, 1.50), (49, 3.77, 1.68)])
  f_t4_cpi, _ = anova_summary([(58, 2.37, 1.72), (89, 3.24, 1.46), (53, 4.00, 1.60)])
  f_t5_cpi, _ = anova_summary([(56, 2.03, 1.59), (57, 3.26, 1.52), (45, 3.80, 1.32), (42, 4.00, 1.54)])
  f_t3_def, _ = anova_summary([(88, 0.77, 0.25), (63, 1.17, 0.26), (49, 1.21, 0.28)])
  f_t4_def, _ = anova_summary([(58, 0.40, 0.13), (89, 0.99, 0.26), (53, 1.21, 0.29)])
  f_t4_dmf, _ = anova_summary([(58, 1.17, 1.21), (89, 2.52, 1.17), (53, 3.51, 0.87)])
  f_t5_dmf, _ = anova_summary([(56, 1.14, 1.54), (57, 2.31, 0.94), (45, 2.89, 1.06), (42, 3.63, 1.02)])

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 6 r5 c4",
          "row_label": "CPI Score (MDI n=146 vs DPI n=54)",
          "col_label": "t, P",
          "source": "baseline_flag",
          "review_id": "REV17500-30",
          "printed_value": "3.24±1.91 vs 3.17±1.60, t=0.23, P=0.66",
          "recomputed_value": f"p(|t|=0.23, df=198)={p_cpi_pr:.3f}; M/SD t={t_cpi_m:+.3f} (p={p_cpi_m:.3f})",
          "metric_delta": f"p gap={p_cpi_pr - 0.66:+.3f} (duplicates DMF P=0.66)",
          "classification": "confirmed_t_p_mismatch_and_duplicate_p",
          "mechanism_summary": "Exact two-sided p for t=0.23 is 0.818 (M/SD p=0.811); printed P=0.66 repeats Table 6 DMF row",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Tables 3, 4, 5 CPI row",
          "row_label": "CPI score ANOVA F copied across 3 tables",
          "col_label": "F, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "T3 F=12.69, T4 F=12.69, T5 F=12.69 (all P=0.001*)",
          "recomputed_value": f"T3 F={f_t3_cpi:.2f}; T4 F={f_t4_cpi:.2f}; T5 F={f_t5_cpi:.2f}",
          "metric_delta": "identical F=12.69 across 3 distinct groupings",
          "classification": "additional_duplicated_anova_f",
          "mechanism_summary": "All three tables (severity k=3, dose k=3, duration k=4) print the exact same F=12.69 despite distinct means/SDs and df",
          "affects_conclusion": "no_all_p_below_0.001",
      },
      {
          **meta,
          "table_ref": "Tables 3, 4, 5 DMF/def rows",
          "row_label": "ANOVA F mismatches (def and DMF)",
          "col_label": "F",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "T3 def=27.11; T4 def=38.77, DMF=93.8; T5 DMF=65.50",
          "recomputed_value": f"T3 def={f_t3_def:.2f}; T4 def={f_t4_def:.2f}, DMF={f_t4_dmf:.2f}; T5 DMF={f_t5_dmf:.2f}",
          "metric_delta": "large F gaps across 3 tables (all p<1e-15)",
          "classification": "additional_anova_f_mismatch",
          "mechanism_summary": "Published means/SDs produce markedly different F statistics across Tables 3-5, though all remain P<0.001",
          "affects_conclusion": "no_all_p_below_0.001",
      },
      {
          **meta,
          "table_ref": "Table 1, Table 6 DMF, Table 7 def",
          "row_label": "Two-sample t-test mismatches",
          "col_label": "t, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "T1 DMFT t=8.24, deft t=6.38; T6 DMF t=0.43 P=0.66; T7 def t=2.14 P=0.02",
          "recomputed_value": f"T1 DMFT={t_dmf1_m:.2f}, deft={t_def1_m:.2f}; T6 DMF={t_dmf6_m:+.2f} (p={p_dmf6_m:.3f}); T7 def={t_def7_m:+.2f} (p={p_def7_m:.2e})",
          "metric_delta": "repeated stat/M/SD mismatches",
          "classification": "additional_t_p_mismatch",
          "mechanism_summary": "Multiple two-sample t statistics disagree with reported means/SDs across Tables 1, 6, and 7 (no alpha=0.05 flips)",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H3_T6_CPI_DUP_P",
          "scope": "Table 6 r2 vs r5",
          "tested_explanation": "CPI P=0.66 is duplicated from Table 6 DMF row (t=0.43 -> p=0.668)",
          "quantitative_test": f"p(|t|=0.43, df=198)={t_p_exact(0.43, 198):.3f} vs p(|t|=0.23, df=198)={p_cpi_pr:.3f}",
          "expected_or_recomputed": "0.66 matches DMF t=0.43, not CPI t=0.23",
          "printed_value": "DMF P=0.66; CPI P=0.66",
          "fit_assessment": "consistent_with_copied_p_value",
      },
      {
          **meta,
          "hypothesis_id": "H3_T345_CPI_DUP_F",
          "scope": "Tables 3, 4, 5 CPI row",
          "tested_explanation": "Identical F=12.69 across Tables 3, 4, and 5 reflects a copied cell rather than independent ANOVAs",
          "quantitative_test": f"Exact ANOVAs: T3={f_t3_cpi:.2f}, T4={f_t4_cpi:.2f}, T5={f_t5_cpi:.2f}",
          "expected_or_recomputed": "Three distinct values (12.95, 14.89, 17.71)",
          "printed_value": "12.69, 12.69, 12.69",
          "fit_assessment": "consistent_with_copied_cell",
      },
  ]
  return checks, alts


def build_pmc9577550() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """RIT plus anti-IgE in children (Front Immunol 2022, PMC9577550.1, PMID:36268011)."""
  meta = {
      "study_id": "S4",
      "pmcid": "PMC9577550.1",
      "pmid": "36268011",
      "doi": "10.3389/fimmu.2022.1024319",
  }
  p_cost_t = t_p_exact(0.837, 108)
  t_cost_p, p_cost_p = t_pooled(325.85, 55.21, 40, 313.93, 71.19, 70)
  t_cost_w, df_cost_w, p_cost_w = t_welch(325.85, 55.21, 40, 313.93, 71.19, 70)
  t_age_p, p_age_p = t_pooled(9.85, 3.37, 40, 8.4, 2.40, 81)
  t_age_w, df_age_w, p_age_w = t_welch(9.85, 3.37, 40, 8.4, 2.40, 81)
  x_sex, p_sex = chi2_2xk([[26, 14], [59, 22]])
  x_diag, p_diag = chi2_2xk([[32, 6, 2], [64, 6, 11]])

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 7 r1 c4",
          "row_label": "Cost/injection (RIT n=40 vs CIT n=70)",
          "col_label": "t value, p value",
          "source": "baseline_flag",
          "review_id": "REV15000-36",
          "printed_value": "325.85±55.21 vs 313.93±71.19, t=0.837, p=0.330",
          "recomputed_value": f"p(|t|=0.837, df=108)={p_cost_t:.4f}; pooled t={t_cost_p:.3f} (p={p_cost_p:.3f}); Welch t={t_cost_w:.3f} (df={df_cost_w:.1f}, p={p_cost_w:.4f})",
          "metric_delta": f"p(|t|) gap={p_cost_t - 0.330:+.3f}; Welch p={p_cost_w:.4f} matches 0.330",
          "classification": "confirmed_t_p_mismatch_welch_explains_p",
          "mechanism_summary": "Welch t-test from printed M/SD gives p=0.3306 (matching printed 0.330), whereas printed t=0.837 gives p=0.404",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 2 r2",
          "row_label": "Baseline age (RIT n=40 vs CIT n=81)",
          "col_label": "t/x2 value, p value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "9.85±3.37 vs 8.4±2.40, t=1.653, p=0.103",
          "recomputed_value": f"pooled t={t_age_p:.3f} (p={p_age_p:.4f}); Welch t={t_age_w:.3f} (df={df_age_w:.1f}, p={p_age_w:.4f})",
          "metric_delta": f"crosses 0.05 (p={p_age_p:.4f}/{p_age_w:.4f} vs 0.103)",
          "classification": "additional_baseline_age_imbalance",
          "mechanism_summary": "Both pooled and Welch t-tests from Table 2 means/SDs reach p<0.02, contradicting printed non-significant p=0.103",
          "affects_conclusion": "yes_baseline_imbalance",
      },
      {
          **meta,
          "table_ref": "Table 2 r1 & r7-r10",
          "row_label": "Baseline sex and diagnosis chi-square",
          "col_label": "t/x2 value, p value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Sex 26/14 vs 59/22 (x2=1.791, p=0.181); Diag [[32,6,2],[64,6,11]] (x2=6.982, p=0.065)",
          "recomputed_value": f"Sex chi2={x_sex:.3f} (p={p_sex:.3f}); Diag chi2={x_diag:.3f} (p={p_diag:.3f})",
          "metric_delta": "printed chi2 ~2x exact Pearson (both NS)",
          "classification": "additional_chi2_mismatch",
          "mechanism_summary": "Sex and Diagnosis chi-square values disagree with printed 2x2 and 2x3 counts (all remain non-significant)",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H4_T7_WELCH_P",
          "scope": "Table 7 Cost/injection",
          "tested_explanation": "Printed p=0.330 matches Welch unequal-variance t-test from printed M/SD",
          "quantitative_test": f"Welch t={t_cost_w:.3f} (df={df_cost_w:.1f}, p={p_cost_w:.4f}) vs printed t=0.837 (p={p_cost_t:.4f})",
          "expected_or_recomputed": "p=0.3306 matches printed p=0.330",
          "printed_value": "t=0.837, p=0.330",
          "fit_assessment": "consistent_with_welch_p_and_wrong_printed_t",
      },
  ]
  return checks, alts


def build_pmc9936195() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Asthma, brain connectivity, and cognitive decline (Front Neurol 2023, PMC9936195.1, PMID:36818725)."""
  meta = {
      "study_id": "S5",
      "pmcid": "PMC9936195.1",
      "pmid": "36818725",
      "doi": "10.3389/fneur.2022.1065942",
  }
  p_age_t = t_p_exact(0.258, 60)
  t_age_m, p_age_m = t_pooled(51.52, 5.20, 31, 51.24, 5.17, 31)
  p_bmi_t = t_p_exact(0.15, 60)
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 1 r2 c4",
          "row_label": "Age (n=31 vs 31)",
          "col_label": "t, P-value",
          "source": "baseline_flag",
          "review_id": "REV12500-70",
          "printed_value": "51.52±5.20 vs 51.24±5.17, t=0.258, P=0.794",
          "recomputed_value": f"p(|t|=0.258, df=60)={p_age_t:.4f}; M/SD t={t_age_m:.3f} (p={p_age_m:.3f})",
          "metric_delta": f"p gap={p_age_t - 0.794:+.4f} (minor rounding)",
          "classification": "confirmed_minor_t_p_gap",
          "mechanism_summary": "Exact two-sided p for t=0.258 (df=60) is 0.7973 vs printed 0.794 (non-significant either way; M/SD p=0.832)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 r4 c4",
          "row_label": "BMI (SDs omitted, n=31 vs 31)",
          "col_label": "t, P-value",
          "source": "baseline_flag",
          "review_id": "REV12500-71",
          "printed_value": "22.6 vs 21.7, t=0.15, P=0.821",
          "recomputed_value": f"p(|t|=0.15, df=60)={p_bmi_t:.4f}",
          "metric_delta": f"p gap={p_bmi_t - 0.821:+.4f} (SDs omitted)",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "Exact two-sided p for t=0.15 (df=60) is 0.8813 vs printed 0.821 (non-significant either way; SDs not printed)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 r1 c5",
          "row_label": "Men/women (17/14 vs 17/14)",
          "col_label": "P-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "17/14 vs 17/14, P=0.708",
          "recomputed_value": "chi2(1)=0.000, p=1.000",
          "metric_delta": "p gap=+0.292 (identical counts)",
          "classification": "additional_sex_p_mismatch",
          "mechanism_summary": "Identical sex distributions (17/14 vs 17/14) yield p=1.000 rather than printed P=0.708",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H5_T1_AGE_BMI_DF",
          "scope": "Table 1 Age & BMI",
          "tested_explanation": "Small df shift or rounding reconciles Age (P=0.794) and BMI (P=0.821)",
          "quantitative_test": f"Age p(t=0.258, df=60)={p_age_t:.4f} (df=58: {t_p_exact(0.258,58):.4f}); BMI p(t=0.15, df=60)={p_bmi_t:.4f}",
          "expected_or_recomputed": "Age within 0.003 (minor); BMI gap 0.060 persists across df=20..200",
          "printed_value": "Age P=0.794; BMI P=0.821",
          "fit_assessment": "minor_for_age_rejected_for_bmi",
      },
  ]
  return checks, alts


CITING_RECORDS: List[Tuple[str, str, str, str, str, str, str, str, str, str]] = [
    ("PMC4257759.1", "PMC7017391", "32055099", "10.1016/j.buildenv.2019.106589", "Build Environ", "2019", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC4257759.1", "PMC6678431", "31336954", "10.3390/ijerph16142495", "Int J Environ Res Public Health", "2019", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC4257759.1", "PMC6451732", "30929738", "10.1016/j.ajhg.2019.02.022", "Am J Hum Genet", "2019", "abstract_only_s3_404", "none_in_abstract", "No flagged target numerical values in abstract", "S3 HTTP 404; abstract scanned"),
    ("PMC4257759.1", "PMC5858259", "29360764", "10.3390/ijerph15020184", "Int J Environ Res Public Health", "2018", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=2"),
    ("PMC6074323.1", "PMC8449635", "34548811", "10.2147/IJGM.S329881", "Int J Gen Med", "2021", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC6074323.1", "PMC6718855", "31423514", "10.15537/smj.2019.8.24447", "Saudi Med J", "2019", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=3"),
    ("PMC6074323.1", "PMC3912685", "24551016", "10.4103/1817-1737.124441", "Ann Thorac Med", "2014", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC6074323.1", "PMC3780316", "24056484", "10.1136/bmjopen-2013-003420", "BMJ Open", "2013", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC6074323.1", "PMC2801049", "19881170", "10.4103/1817-1737.56001", "Ann Thorac Med", "2009", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9020248.1", "PMC13237811", "42246314", "10.7189/jogh.16.04223", "J Glob Health", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=3"),
    ("PMC9020248.1", "PMC13217853", "42151960", "10.1186/s12903-026-08537-7", "BMC Oral Health", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=0"),
    ("PMC9020248.1", "PMC10650117", "37959214", "10.3390/jcm12216747", "J Clin Med", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9020248.1", "PMC9958628", "36833618", "10.3390/ijerph20042921", "Int J Environ Res Public Health", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9577550.1", "PMC13039665", "41929649", "10.2147/IJN.S581228", "Int J Nanomedicine", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9577550.1", "PMC12907656", "41704787", "10.1016/j.waojou.2026.101334", "World Allergy Organ J", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9577550.1", "PMC12745253", "41473841", "10.3389/falgy.2025.1717446", "Front Allergy", "2025", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=3"),
    ("PMC9577550.1", "PMC12695863", "41394156", "10.3389/fphar.2025.1693357", "Front Pharmacol", "2025", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9577550.1", "PMC12289100", "40718126", "10.5415/apallergy.0000000000000181", "Asia Pac Allergy", "2025", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=2"),
    ("PMC9577550.1", "PMC10801290", "38260178", "10.3389/falgy.2023.1324844", "Front Allergy", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9577550.1", "PMC10493265", "37701629", "10.1016/j.waojou.2023.100811", "World Allergy Organ J", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC13666528", "42882219", "10.3390/jcm15197761", "J Clin Med", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC13647628", "42449394", "10.1186/s12974-026-03955-4", "J Neuroinflammation", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=5"),
    ("PMC9936195.1", "PMC13180586", "42158011", "10.3389/fneur.2026.1759585", "Front Neurol", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC13181030", "41922478", "10.1038/s41598-026-44794-w", "Sci Rep", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC13063630", "41776637", "10.1186/s12974-026-03721-6", "J Neuroinflammation", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=2"),
    ("PMC9936195.1", "PMC12871055", "41638876", "10.1183/16000617.0159-2025", "Eur Respir Rev", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC12245930", "40640398", "10.1007/s00415-025-13220-y", "J Neurol", "2025", "full_xml_scanned", "none", "No flagged target numerical values reused", "XML scanned; ref string lacked DOI/PMID"),
    ("PMC9936195.1", "PMC12139513", "40349572", "10.1016/j.dcn.2025.101564", "Dev Cogn Neurosci", "2025", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=3"),
    ("PMC9936195.1", "PMC11868436", "40017059", "10.1002/brb3.70048", "Brain Behav", "2025", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC11685908", "39738366", "10.1038/s41598-024-83559-1", "Sci Rep", "2024", "full_xml_scanned", "none", "No flagged target numerical values reused", "XML scanned; ref string lacked DOI/PMID"),
    ("PMC9936195.1", "PMC11224666", "38974208", "10.4110/in.2024.24.e20", "Immune Netw", "2024", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=3"),
    ("PMC9936195.1", "PMC11144428", "38828396", "10.2147/JAA.S462262", "J Asthma Allergy", "2024", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC10719853", "38098762", "10.3389/fnhum.2023.1228541", "Front Hum Neurosci", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC10604786", "37887495", "10.3390/bs13100842", "Behav Sci (Basel)", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC9936195.1", "PMC10484342", "37691955", "10.3389/fimmu.2023.1240248", "Front Immunol", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=2"),
]


def build_notices_and_citations() -> List[Dict[str, object]]:
  rows: List[Dict[str, object]] = [
      {"target_pmcid": "PMC4257759.1", "record_role": "target_status", "record_pmcid": "PMC4257759.1",
       "record_pmid": "25505548", "record_doi": "10.1002/iid3.27", "journal": "Immun Inflamm Dis", "year": "2014",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=4; CrossRef=11; OpenAlex=14; is_retracted=False",
       "evidence_limit": "3/4 PMC OA XMLs fetched (PMC6451732 HTTP 404); 7 CrossRef/10 OpenAlex absent from PubMed citedin"},
      {"target_pmcid": "PMC6074323.1", "record_role": "target_status", "record_pmcid": "PMC6074323.1",
       "record_pmid": "17143023", "record_doi": "10.5144/0256-4947.2006.461", "journal": "Ann Saudi Med", "year": "2006",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=5; CrossRef=4; OpenAlex=6; is_retracted=False",
       "evidence_limit": "5/5 PMC OA XMLs fetched; 1 OpenAlex citation absent from PubMed citedin"},
      {"target_pmcid": "PMC9020248.1", "record_role": "target_status", "record_pmcid": "PMC9020248.1",
       "record_pmid": "35465277", "record_doi": "10.4103/tcmj.tcmj_74_21", "journal": "Tzu-Chi Med J", "year": "2022",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=4; CrossRef=12; OpenAlex=19; is_retracted=False",
       "evidence_limit": "4/4 PMC OA XMLs fetched; 8 CrossRef/15 OpenAlex absent from PubMed citedin"},
      {"target_pmcid": "PMC9577550.1", "record_role": "target_status", "record_pmcid": "PMC9577550.1",
       "record_pmid": "36268011", "record_doi": "10.3389/fimmu.2022.1024319", "journal": "Front Immunol", "year": "2022",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=7; CrossRef=10; OpenAlex=12; is_retracted=False",
       "evidence_limit": "7/7 PMC OA XMLs fetched; 3 CrossRef/5 OpenAlex absent from PubMed citedin"},
      {"target_pmcid": "PMC9936195.1", "record_role": "target_status", "record_pmcid": "PMC9936195.1",
       "record_pmid": "36818725", "record_doi": "10.3389/fneur.2022.1065942", "journal": "Front Neurol", "year": "2023",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=15; CrossRef=24; OpenAlex=34; is_retracted=False",
       "evidence_limit": "15/15 PMC OA XMLs fetched (13/15 ref matched by DOI/PMID); 9 CrossRef/19 OpenAlex absent from PubMed citedin"},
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
  parser = argparse.ArgumentParser(description="Regenerate direct-asthma-regression-5 audit CSVs.")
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
      build_pmc4257759,
      build_pmc6074323,
      build_pmc9020248,
      build_pmc9577550,
      build_pmc9936195,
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
