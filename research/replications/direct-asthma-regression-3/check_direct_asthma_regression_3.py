#!/usr/bin/env python3
"""Standalone verification script for five direct-asthma PMC articles (regression set 3).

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
  """Exact two-sided Student t p-value via regularized incomplete beta function."""
  return ibeta(df / 2.0, 0.5, df / (df + t_val * t_val))


def t_pooled(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> Tuple[float, float]:
  """Two-sample equal-variance t statistic with exact two-sided Student t p-value."""
  df = n1 + n2 - 2
  sp2 = ((n1 - 1) * s1 * s1 + (n2 - 1) * s2 * s2) / df
  t_val = (m1 - m2) / math.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
  return t_val, t_p_exact(t_val, df)


def t_pooled_sem(m1: float, e1: float, n1: int, m2: float, e2: float, n2: int) -> Tuple[float, float]:
  """Two-sample equal-variance t statistic from means and SEMs."""
  return t_pooled(m1, e1 * math.sqrt(n1), n1, m2, e2 * math.sqrt(n2), n2)


def chi2_2x2(a: int, b: int, c: int, d: int) -> Tuple[float, float]:
  """Pearson chi-square(1) and exact two-sided p-value."""
  n = a + b + c + d
  stat = n * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))
  return stat, p_two_sided(math.sqrt(stat))


def chi2_2x2_yates(a: int, b: int, c: int, d: int) -> Tuple[float, float]:
  """Yates continuity-corrected chi-square(1) and exact two-sided p-value."""
  n = a + b + c + d
  stat = n * (max(0.0, abs(a * d - b * c) - n / 2.0)) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))
  return stat, p_two_sided(math.sqrt(stat))


def r_to_p(r_val: float, n: int) -> Tuple[float, float]:
  """Pearson correlation t statistic and exact two-sided p-value for sample size n."""
  df = n - 2
  t_val = r_val * math.sqrt(df / (1.0 - r_val * r_val))
  return t_val, t_p_exact(t_val, df)


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, object]]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
      writer.writerow({k: "" if row.get(k) is None else str(row[k]) for k in fieldnames})


def build_pmc3150333() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Serum IgE reactivity profiling in asthma (PLoS ONE 2011, PMC3150333.1, PMID:21829614)."""
  meta = {
      "study_id": "S1",
      "pmcid": "PMC3150333.1",
      "pmid": "21829614",
      "doi": "10.1371/journal.pone.0022319",
  }
  w_calc = (0.530 / 0.217) ** 2
  p_w = p_two_sided(math.sqrt(5.984))
  p_wc = p_two_sided(math.sqrt(w_calc))
  eb = math.exp(0.530)
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 3 r34 c6",
          "row_label": "Derp 1 (X904 - score 1)",
          "col_label": "B, SE, Wald, p, OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV37500-002",
          "printed_value": "B=0.530, SE=0.217, W=5.984, p=0.003, OR=1.699 (1.11-2.60)",
          "recomputed_value": f"exp(B)={eb:.3f}; (B/SE)^2={w_calc:.3f} (p={p_wc:.4f}); p(W=5.984)={p_w:.4f}",
          "metric_delta": f"p gap={p_w - 0.003:+.4f} (both <0.05)",
          "classification": "confirmed_wald_p_mismatch",
          "mechanism_summary": "All 26 other Table 3 rows match cleanly; only Derp 1 score 1 prints p=0.003 instead of 0.014",
          "affects_conclusion": "no_secondary_covariate_row",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H1_T3_WALD_ROUNDING",
          "scope": "Table 3 r34 (Derp 1 X904 - score 1)",
          "tested_explanation": "Rounding of B and SE explains printed p=0.003",
          "quantitative_test": f"W=5.984 -> p={p_w:.4f}; (0.530/0.217)^2={w_calc:.3f} -> p={p_wc:.4f}",
          "expected_or_recomputed": "p=0.0144 (0.014-0.015), remains <0.05",
          "printed_value": "p=0.003",
          "fit_assessment": "rejected_exceeds_rounding_tolerance",
      },
  ]
  return checks, alts


def build_pmc10710229() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Kantakari Avaleha RCT in bronchial asthma (Ayu 2022, PMC10710229.1, PMID:38075186)."""
  meta = {
      "study_id": "S2",
      "pmcid": "PMC10710229.1",
      "pmid": "38075186",
      "doi": "10.4103/ayu.AYU_311_20",
  }
  p_rr_pr = t_p_exact(-0.224, 64)
  t_rr_sem, p_rr_sem = t_pooled_sem(3.438, 0.320, 32, 2.973, 0.224, 34)
  t_rr_t8, p_rr_t8 = t_pooled_sem(3.44, 0.32, 32, 3.23, 0.18, 34)
  t_br_pr, p_br_pr = t_pooled_sem(2.44, 0.10, 32, 2.56, 0.19, 34)
  t_br_t3, p_br_t3 = t_pooled_sem(2.438, 0.0998, 32, 2.559, 0.0962, 34)
  t_wh, p_wh = t_pooled_sem(2.56, 0.13, 32, 2.62, 0.10, 34)
  t_acq, p_acq = t_pooled_sem(13.16, 0.42, 32, 12.38, 0.43, 34)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 13 r1 c4",
          "row_label": "Respiratory rate change (unpaired t)",
          "col_label": "t, P",
          "source": "baseline_flag",
          "review_id": "REV15000-93",
          "printed_value": "3.438±0.320 (n=32) vs 2.973±0.224 (n=34), t=-0.224, P=0.230",
          "recomputed_value": f"p(|t|=0.224, df=64)={p_rr_pr:.4f}; M/SEM t={t_rr_sem:+.3f} (p={p_rr_sem:.4f}); T8 M/SEM t={t_rr_t8:+.3f} (p={p_rr_t8:.3f})",
          "metric_delta": f"p(|t|) gap={p_rr_pr - 0.230:+.3f} (non-significant either way)",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "Printed P=0.230 matches T13 M/SEM t=+1.202 (p=0.234), not printed t=-0.224 (p=0.824); T8 lists Group B change as 3.23±0.18",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 10 r1",
          "row_label": "Breathlessness (Group B SEM)",
          "col_label": "Mean±SEM, t, P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "2.44±0.10 vs 2.56±0.19, t=-0.88, P=0.38",
          "recomputed_value": f"from T10 t={t_br_pr:.2f} (p={p_br_pr:.3f}); from T3 SEM=0.0962 t={t_br_t3:.2f} (p={p_br_t3:.3f})",
          "metric_delta": "T10 SEM 0.19 vs T3 0.0962 (0.10)",
          "classification": "additional_sem_typo",
          "mechanism_summary": "Printed t=-0.88 matches Table 3 Group B SEM 0.0962 (~0.10), indicating 0.19 in Table 10 is a digit typo",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 10 r3 & Table 12 r1",
          "row_label": "Wheezing and ACQ t-value signs",
          "col_label": "t",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "T10 Wheezing 2.56 vs 2.62, t=+0.33; T12 ACQ 13.16 vs 12.38, t=-1.29",
          "recomputed_value": f"Wheezing t={t_wh:+.2f} (p={p_wh:.3f}); ACQ t={t_acq:+.3f} (p={p_acq:.3f})",
          "metric_delta": "reversed t signs on both rows",
          "classification": "additional_t_sign_flip",
          "mechanism_summary": "Both rows invert the sign of (Group A - Group B) relative to the table convention; p-values remain non-significant",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 11 r21, r26, r30",
          "row_label": "CV table SD/mean discrepancies",
          "col_label": "Mean difference, SD, CV (%)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Night awake A: 3.06, SD=0.10, CV=32.61%; Hoarseness B: 3.45 (T10 2.71); Congestion B: 5.36 (T10 3.00)",
          "recomputed_value": "1.00/3.06=32.68% (0.10/3.06=3.27%); Group B means differ between T10 and T11",
          "metric_delta": "SD 0.10 vs ~1.00; T10 vs T11 mean gaps",
          "classification": "additional_sd_and_cross_table_mismatch",
          "mechanism_summary": "Night awakening SD=0.10 omits a zero relative to CV=32.61%; Hoarseness and Congestion Group B means disagree with T10",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H2_T13_RR_P_SOURCE",
          "scope": "Table 13 r1 (Respiratory rate)",
          "tested_explanation": "Printed P=0.230 comes from the printed M/SEM values (t=+1.202) rather than printed t=-0.224",
          "quantitative_test": f"M/SEM t={t_rr_sem:+.3f} (p={p_rr_sem:.4f}) vs p(|t|=0.224)={p_rr_pr:.4f}",
          "expected_or_recomputed": "p=0.234 matches printed 0.230 within 0.004",
          "printed_value": "t=-0.224, P=0.230",
          "fit_assessment": "consistent_with_wrong_printed_t_and_matching_p",
      },
      {
          **meta,
          "hypothesis_id": "H2_T10_SEM_TYPO",
          "scope": "Table 10 r1 vs Table 3 r2",
          "tested_explanation": "Table 10 Group B Breathlessness SEM=0.19 is a typo for 0.10 (Table 3: 0.0962)",
          "quantitative_test": f"Using T3 SEM=0.0962 yields t={t_br_t3:.2f} vs printed t=-0.88 (using 0.19 yields {t_br_pr:.2f})",
          "expected_or_recomputed": "-0.87 matches printed -0.88",
          "printed_value": "SEM=0.19, t=-0.88",
          "fit_assessment": "consistent_with_single_digit_typo",
      },
  ]
  return checks, alts


def build_pmc5772657() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Vitamin D and pediatric asthma (Exp Ther Med 2018, PMC5772657.1, PMID:29399078)."""
  meta = {
      "study_id": "S3",
      "pmcid": "PMC5772657.1",
      "pmid": "29399078",
      "doi": "10.3892/etm.2017.5436",
  }
  p_fvc_pr = t_p_exact(1.933, 94)
  t_fvc_m, p_fvc_m = t_pooled(2.35, 0.73, 48, 2.69, 0.87, 48)
  x_all, p_all = chi2_2x2(31, 17, 33, 15)
  x_mp, p_mp = chi2_2x2(16, 32, 18, 30)
  _, p_fev_r = r_to_p(-0.568, 96)
  _, p_fvc_r = r_to_p(0.601, 96)
  _, p_rat_r = r_to_p(0.345, 96)
  _, p_mef25_r = r_to_p(0.679, 96)
  _, p_mef50_r = r_to_p(0.457, 96)

  x_ctrl, p_ctrl = chi2_2x2(44, 4, 35, 13)
  xy_ctrl, py_ctrl = chi2_2x2_yates(44, 4, 35, 13)
  x_rec, p_rec = chi2_2x2(4, 44, 14, 34)
  xy_rec, py_rec = chi2_2x2_yates(4, 44, 14, 34)
  x_reh, p_reh = chi2_2x2(3, 45, 11, 37)
  xy_reh, py_reh = chi2_2x2_yates(3, 45, 11, 37)

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table IV r3-r4 c3",
          "row_label": "FVC (L) after treatment (n=48 vs 48)",
          "col_label": "t-value, P-value",
          "source": "baseline_flag",
          "review_id": "REV27500-014",
          "printed_value": "2.35±0.73 vs 2.69±0.87, t=1.933, P=0.041",
          "recomputed_value": f"p(t=1.933, df=94)={p_fvc_pr:.4f}; M/SD t={t_fvc_m:.3f} (p={p_fvc_m:.4f})",
          "metric_delta": f"p(t)={p_fvc_pr:.4f} vs printed 0.041 (crosses 0.05)",
          "classification": "confirmed_t_p_mismatch",
          "mechanism_summary": "Printed P=0.041 matches pooled M/SD t=-2.074 (p=0.0408), whereas printed t=1.933 gives two-sided p=0.0562",
          "affects_conclusion": "no_msd_supports_p_below_0.05",
      },
      {
          **meta,
          "table_ref": "Table I r5-r6",
          "row_label": "Baseline Allergy and Mycoplasma chi-square",
          "col_label": "chi2, P-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Allergy 31/48 vs 33/48 (chi2=0.001, P=0.998); MP 16/48 vs 18/48 (chi2=0.047, P=0.827)",
          "recomputed_value": f"Allergy chi2={x_all:.3f} (p={p_all:.3f}); MP chi2={x_mp:.3f} (p={p_mp:.3f})",
          "metric_delta": "printed chi2 below exact Pearson (both NS)",
          "classification": "additional_chi2_mismatch",
          "mechanism_summary": "Printed chi-square values are smaller than exact Pearson chi-square(1) for the 2x2 counts; baseline remains balanced",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table III r1-r6",
          "row_label": "Correlations with VitD (n=96)",
          "col_label": "r, P-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "FEV1 r=-0.568 P=0.103; FVC r=0.601 P=0.214; FEV1/FVC r=0.345 P=0.317; MEF25 r=0.679 P=0.005; MEF50 r=0.457 P=0.016; IgE r=-0.568 P=0.024",
          "recomputed_value": f"df=94 p: FEV1={p_fev_r:.2e}; FVC={p_fvc_r:.2e}; FEV1/FVC={p_rat_r:.2e}; MEF25={p_mef25_r:.2e}; MEF50={p_mef50_r:.2e}; IgE={p_fev_r:.2e}",
          "metric_delta": "all 6/6 r-to-p mismatch; identical r=-0.568 has two P values",
          "classification": "additional_correlation_p_and_duplicate_r",
          "mechanism_summary": "FEV1 and IgE both print r=-0.568 yet report P=0.103 and P=0.024; all six |r|>=0.345 yield p<=5.8e-4 at n=96",
          "affects_conclusion": "yes_propagated_to_PMC6781357_meta_analysis",
      },
      {
          **meta,
          "table_ref": "Table V r1-r2",
          "row_label": "Post-treatment cytokines (row labels vs prose)",
          "col_label": "Group labels",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Control: IL-2 56.57, IFN-g 18.57, IL-4 24.45, IL-6 19.72; Obs: IL-2 51.36, IFN-g 14.25, IL-4 31.64, IL-6 23.48",
          "recomputed_value": "Results prose states IL-2/IFN-g higher and IL-4/IL-6 lower in Observation group",
          "metric_delta": "all 4/4 cytokines inverted vs prose",
          "classification": "additional_swapped_group_labels",
          "mechanism_summary": "Table V Control and Observation row labels are swapped relative to Results prose (all 4 P<=0.001)",
          "affects_conclusion": "yes_table_direction_inverted",
      },
      {
          **meta,
          "table_ref": "Table VI r1-r4",
          "row_label": "6-month outcomes (chi2 values and row labels)",
          "col_label": "Group labels, chi2, P-value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Control: 44/48 ctrl, 4/48 rec, 3/48 reh; Obs: 35/48, 14/48, 11/48; chi2=59.54 (P=0.032), 58.73 (0.018), 59.82 (0.042)",
          "recomputed_value": (
              f"Pearson chi2={x_ctrl:.2f}/{x_rec:.2f}/{x_reh:.2f} (p={p_ctrl:.3f}/{p_rec:.3f}/{p_reh:.3f}); "
              f"Yates chi2={xy_ctrl:.3f}/{xy_rec:.3f}/{xy_reh:.3f} (p={py_ctrl:.4f}/{py_rec:.4f}/{py_reh:.4f})"
          ),
          "metric_delta": "printed chi2 ~10-15x Yates; Control/Obs labels inverted vs prose",
          "classification": "additional_chi2_magnitude_and_swapped_labels",
          "mechanism_summary": "Printed P values (0.032, 0.018, 0.042) match Yates chi2(1) exactly, while printed chi2 (58.73-59.82) is incompatible and row labels invert prose",
          "affects_conclusion": "yes_table_direction_inverted",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H3_T4_FVC_P_MATCHES_MSD",
          "scope": "Table IV FVC (L)",
          "tested_explanation": "Printed P=0.041 matches pooled two-sample t from Table IV means and SDs (not printed t=1.933)",
          "quantitative_test": f"M/SD pooled t={t_fvc_m:.3f} (df=94, p={p_fvc_m:.4f}) vs printed t=1.933 (p={p_fvc_pr:.4f})",
          "expected_or_recomputed": "p=0.0408 rounds to printed 0.041",
          "printed_value": "t=1.933, P=0.041",
          "fit_assessment": "consistent_with_correct_msd_p_and_wrong_printed_t",
      },
      {
          **meta,
          "hypothesis_id": "H3_T6_YATES_CHECK",
          "scope": "Table VI 6-month outcomes",
          "tested_explanation": "Yates continuity-corrected chi-square(1) explains printed P=0.032, 0.018, 0.042",
          "quantitative_test": f"Yates: {xy_ctrl:.3f} (p={py_ctrl:.4f}), {xy_rec:.3f} (p={py_rec:.4f}), {xy_reh:.3f} (p={py_reh:.4f})",
          "expected_or_recomputed": "Truncated Yates p values match 0.032, 0.018, 0.042; printed chi2 (58.73-59.82) does not",
          "printed_value": "chi2=59.54 (0.032), 58.73 (0.018), 59.82 (0.042)",
          "fit_assessment": "p_matches_yates_but_chi2_column_erroneous",
      },
  ]
  return checks, alts


def build_pmc12704180() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Breathomics in controlled asthma (ERJ Open Res 2025, PMC12704180.1, PMID:41403414)."""
  meta = {
      "study_id": "S4",
      "pmcid": "PMC12704180.1",
      "pmid": "41403414",
      "doi": "10.1183/23120541.00435-2025",
  }
  z_age = -0.010 / 0.016
  p_age = p_two_sided(z_age)
  imp_b = -6.159 * 0.016
  z_pyi = 0.069 / 0.017
  exp_pyi = math.exp(0.069)
  exp_prop = math.exp(-1.492)
  exp_nona = math.exp(0.960)
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 4 r2 c2-c4",
          "row_label": "Age range (stepwise predictor table)",
          "col_label": "Estimate, se, z-value, Pr(>|z|)",
          "source": "baseline_flag",
          "review_id": "REV2500-83",
          "printed_value": "Estimate=-0.010, se=0.016, z=-6.159, p<0.001",
          "recomputed_value": f"Estimate/se={z_age:.3f} (p={p_age:.3f}); implied Estimate=z*se={imp_b:.3f}",
          "metric_delta": "10x shift (-0.010 vs ~-0.099)",
          "classification": "confirmed_estimate_se_z_mismatch",
          "mechanism_summary": "All 5 other Table 4 rows match Estimate/se==z within 0.025; Age range drops a factor of ~10 (-0.010 vs -0.099)",
          "affects_conclusion": "unclear_covariate_estimate_mismatch",
      },
      {
          **meta,
          "table_ref": "Table 4 r4 vs Table 3 r6",
          "row_label": "Pack-year index sign/direction",
          "col_label": "Estimate vs OR",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "T4: Estimate=+0.069, se=0.017, z=+4.084, p<0.001; T3 adj OR=0.9 (0.9-0.9), p<0.001",
          "recomputed_value": f"exp(+0.069)={exp_pyi:.3f}; T4 Propanoic exp(-1.492)={exp_prop:.3f} (T3 OR=0.2); Nonanoic exp(0.960)={exp_nona:.3f} (T3 OR=4.5)",
          "metric_delta": f"z_calc={z_pyi:.3f}; opposite direction vs T3 (1.07 vs 0.9)",
          "classification": "additional_sign_conflict_across_tables",
          "mechanism_summary": "Pack-year index is positive in T4 (OR=1.071) while Table 3 reports protective OR=0.9 (and asthma mean is lower: 7.5 vs 17.4)",
          "affects_conclusion": "no_covariate_direction_unclear",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H4_T4_DECIMAL_SHIFT",
          "scope": "Table 4 r2 (Age range)",
          "tested_explanation": "Estimate=-0.010 is a 10x decimal-shift or rounding error for ~-0.099",
          "quantitative_test": f"z*se = -6.159*0.016 = {imp_b:.4f}; all 5 other rows match Estimate/se==z (<=0.025)",
          "expected_or_recomputed": "-0.099 matches z=-6.159 and p<0.001",
          "printed_value": "-0.010",
          "fit_assessment": "consistent_with_10x_decimal_shift",
      },
  ]
  return checks, alts


def build_pmc12275991() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Risk factors for pediatric asthma attack (Int J Gen Med 2025, PMC12275991.1, PMID:40688461)."""
  meta = {
      "study_id": "S5",
      "pmcid": "PMC12275991.1",
      "pmid": "40688461",
      "doi": "10.2147/IJGM.S530736",
  }
  eb = math.exp(0.515)
  wc = (0.515 / 0.255) ** 2
  pw = p_two_sided(math.sqrt(3.401))
  pwc = p_two_sided(math.sqrt(wc))
  lo, hi = math.exp(0.515 - 1.96 * 0.255), math.exp(0.515 + 1.96 * 0.255)
  geom = math.sqrt(0.906 * 2.309)
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 4 r13 c2-c7",
          "row_label": "Influenza B virus infection",
          "col_label": "B, SE, Wald, p, OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV5000-39",
          "printed_value": "B=0.515, SE=0.255, W=3.401, p=0.061, OR=1.362 (0.906-2.309)",
          "recomputed_value": f"exp(B)={eb:.3f}; (B/SE)^2={wc:.3f} (p={pwc:.4f}); p(W=3.401)={pw:.4f}; CI=[{lo:.3f}-{hi:.3f}]; geom(CI)={geom:.3f}",
          "metric_delta": f"OR diff={eb - 1.362:+.3f}; W p={pwc:.4f} crosses 0.05 vs printed 0.061",
          "classification": "confirmed_beta_exp_wald_and_ci_mismatch",
          "mechanism_summary": "All 22 other Table 4/5 rows match cleanly; Influenza B disagrees across exp(B), Wald, p (0.043 vs 0.061), and 95% CI (geom 1.446 vs OR 1.362)",
          "affects_conclusion": "no_univariate_only_excluded_from_T5",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H5_T4_INFB_ROUNDING",
          "scope": "Table 4 r13 (Influenza B)",
          "tested_explanation": "3-decimal rounding of B and SE explains OR=1.362, W=3.401, and CI 0.906-2.309",
          "quantitative_test": f"exp(0.515)={eb:.3f} vs 1.362; (B/SE)^2={wc:.3f} (p={pwc:.4f}) vs 3.401 (0.061); CI=[{lo:.3f}-{hi:.3f}]",
          "expected_or_recomputed": "Rounding shifts OR by <=0.001, not 0.312",
          "printed_value": "OR=1.362, W=3.401, p=0.061, CI=0.906-2.309",
          "fit_assessment": "rejected_exceeds_rounding_and_ci_center",
      },
  ]
  return checks, alts


CITING_RECORDS: List[Tuple[str, str, str, str, str, str, str, str, str, str]] = [
    ("PMC3150333.1", "PMC11275078", "39056629", "10.3390/bios14070353", "Biosensors (Basel)", "2024", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC3150333.1", "PMC10814376", "32167403", "10.1177/1098612X20907178", "J Feline Med Surg", "2020", "abstract_only_s3_404", "none_in_abstract", "No flagged target numerical values in abstract", "S3 HTTP 404; abstract scanned"),
    ("PMC3150333.1", "PMC6275558", "30519536", "10.5662/wjm.v8.i3.17", "World J Methodol", "2018", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC3150333.1", "PMC7099698", "26732679", "10.1038/mi.2015.130", "Mucosal Immunol", "2016", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC3150333.1", "PMC4778093", "26437695", "10.1111/cei.12721", "Clin Exp Immunol", "2016", "abstract_only_s3_404", "none_in_abstract", "No flagged target numerical values in abstract", "S3 HTTP 404; abstract scanned"),
    ("PMC3150333.1", "PMC3704048", "23706399", "10.1016/j.jaci.2013.03.044", "J Allergy Clin Immunol", "2013", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC5772657.1", "PMC13210331", "42197022", "10.3390/nu18101560", "Nutrients", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC5772657.1", "PMC11492411", "39421966", "10.1080/07853890.2024.2400313", "Ann Med", "2024", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=3"),
    ("PMC5772657.1", "PMC11225331", "38970116", "10.1186/s13690-024-01321-5", "Arch Public Health", "2024", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=4"),
    ("PMC5772657.1", "PMC10698450", "38078144", "10.12998/wjcc.v11.i31.7610", "World J Clin Cases", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC5772657.1", "PMC10619920", "37920579", "10.3389/fpubh.2023.1172391", "Front Public Health", "2023", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=0"),
    ("PMC5772657.1", "PMC9462539", "36133422", "10.1515/biol-2022-0104", "Open Life Sci", "2022", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC5772657.1", "PMC9483459", "36117182", "10.1186/s12931-022-02147-x", "Respir Res", "2022", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC5772657.1", "PMC9378376", "35991242", "10.12669/pjms.38.6.5718", "Pak J Med Sci", "2022", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC5772657.1", "PMC8403027", "34466017", "10.2147/JIR.S321642", "J Inflamm Res", "2021", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC5772657.1", "PMC7724425", "33284716", "10.1177/0300060520974242", "J Int Med Res", "2020", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC5772657.1", "PMC6819500", "31709259", "10.3389/fnut.2019.00166", "Front Nutr", "2019", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=0"),
    ("PMC5772657.1", "PMC6781357", "31590675", "10.1186/s12931-019-1072-4", "Respir Res", "2019", "full_xml_scanned", "yes_table1_r_extracted", "Extracts Table III r values (-0.568, 0.601, 0.345) into meta-analysis Table 1 (Kang, Q. 2018); FVC pooled r=0.33 drops to 0.17 after removing [6,30,42]", "ref_matched; contexts=5; Fig 3/4 forest plot not in XML"),
    ("PMC12704180.1", "PMC13808107", "43083621", "10.3390/toxics14111011", "Toxics", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=3"),
    ("PMC12704180.1", "PMC13580980", "42748054", "10.1111/pai.70483", "Pediatr Allergy Immunol", "2026", "abstract_only_s3_404", "none_in_abstract", "No flagged target numerical values in abstract", "S3 HTTP 404; abstract scanned"),
    ("PMC12275991.1", "PMC13655408", "42845227", "10.4168/aair.2026.18.5.721", "Allergy Asthma Immunol Res", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC12275991.1", "PMC13213459", "42203233", "10.1183/16000617.0040-2025", "Eur Respir Rev", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC12275991.1", "PMC13128869", "42056204", "10.1038/s41598-026-49247-y", "Sci Rep", "2026", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
    ("PMC12275991.1", "PMC12739653", "41458088", "10.3389/fped.2025.1680620", "Front Pediatr", "2025", "full_xml_scanned", "none", "No flagged target numerical values reused", "ref_matched; contexts=1"),
]


def build_notices_and_citations() -> List[Dict[str, object]]:
  rows: List[Dict[str, object]] = [
      {"target_pmcid": "PMC3150333.1", "record_role": "target_status", "record_pmcid": "PMC3150333.1",
       "record_pmid": "21829614", "record_doi": "10.1371/journal.pone.0022319", "journal": "PLoS ONE", "year": "2011",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=6; CrossRef=15; OpenAlex=21; is_retracted=False",
       "evidence_limit": "4/6 PMC OA XMLs fetched (PMC10814376, PMC4778093 HTTP 404); 9 CrossRef/15 OpenAlex absent from PubMed citedin"},
      {"target_pmcid": "PMC10710229.1", "record_role": "target_status", "record_pmcid": "PMC10710229.1",
       "record_pmid": "38075186", "record_doi": "10.4103/ayu.AYU_311_20", "journal": "Ayu", "year": "2022",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=0; CrossRef=1; OpenAlex=6; is_retracted=False",
       "evidence_limit": "1 CrossRef/6 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC5772657.1", "record_role": "target_status", "record_pmcid": "PMC5772657.1",
       "record_pmid": "29399078", "record_doi": "10.3892/etm.2017.5436", "journal": "Exp Ther Med", "year": "2018",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=12; CrossRef=10; OpenAlex=33; is_retracted=False",
       "evidence_limit": "12/12 PMC OA XMLs fetched; 21 OpenAlex citations absent from PubMed citedin; propagation confirmed in PMC6781357"},
      {"target_pmcid": "PMC12704180.1", "record_role": "target_status", "record_pmcid": "PMC12704180.1",
       "record_pmid": "41403414", "record_doi": "10.1183/23120541.00435-2025", "journal": "ERJ Open Res", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=2; CrossRef=4; OpenAlex=5; is_retracted=False",
       "evidence_limit": "1/2 PMC OA XMLs fetched (PMC13580980 HTTP 404); 2 CrossRef/3 OpenAlex absent from PubMed citedin"},
      {"target_pmcid": "PMC12275991.1", "record_role": "target_status", "record_pmcid": "PMC12275991.1",
       "record_pmid": "40688461", "record_doi": "10.2147/IJGM.S530736", "journal": "Int J Gen Med", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a",
       "mentions_or_uses_target": "PubMed citedin=4; CrossRef=5; OpenAlex=5; is_retracted=False",
       "evidence_limit": "4/4 PMC OA XMLs fetched; 1 CrossRef/OpenAlex citation absent from PubMed citedin"},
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
  parser = argparse.ArgumentParser(description="Regenerate direct-asthma-regression-3 audit CSVs.")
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
      build_pmc3150333,
      build_pmc10710229,
      build_pmc5772657,
      build_pmc12704180,
      build_pmc12275991,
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
