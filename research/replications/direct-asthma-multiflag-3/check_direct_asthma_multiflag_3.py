#!/usr/bin/env python3
"""Standalone verification script for five multi-flag asthma PMC articles (Set 3).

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
  return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def p_two_sided(z: float) -> float:
  return 2.0 * (1.0 - norm_cdf(abs(z)))


def inv_norm_two_sided(p: float) -> float:
  """Inverse of two-sided normal tail probability: returns z > 0."""
  lo, hi = 0.0, 12.0
  for _ in range(90):
    mid = 0.5 * (lo + hi)
    if p_two_sided(mid) > p:
      lo = mid
    else:
      hi = mid
  return 0.5 * (lo + hi)


def odds_ratio_ci(a: int, b: int, c: int, d: int) -> Tuple[float, float, float]:
  """Crude 2x2 odds ratio (a*d)/(b*c) with Wald 95% CI on log scale."""
  or_val = (a * d) / (b * c)
  se_log = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
  return (
      or_val,
      math.exp(math.log(or_val) - 1.96 * se_log),
      math.exp(math.log(or_val) + 1.96 * se_log),
  )


def welch_z(m1: float, s1: float, n1: int, m2: float, s2: float, n2: int) -> Tuple[float, float]:
  """Two-sample Welch statistic and normal-approximation two-sided p-value."""
  se = math.sqrt(s1 * s1 / n1 + s2 * s2 / n2)
  t = (m1 - m2) / se
  return t, p_two_sided(t)


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, object]]) -> None:
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
      writer.writerow({k: "" if row.get(k) is None else str(row[k]) for k in fieldnames})


def build_pmc7408982() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Sprio et al. (2020), J Clin Med, PMC7408982.1, PMID:32674292."""
  meta = {
      "study_id": "S1",
      "pmcid": "PMC7408982.1",
      "pmid": "32674292",
      "doi": "10.3390/jcm9072226",
  }
  fracs = [
      ("baseline_flag", "REV22500-033", "Table 1 r11 c5", "Mild asthma (GINA 1-2)", "OE (n=119)",
       26, 119, 21.9, 119, "benign_double_rounding",
       "26/119=21.8487%; 2-dp-then-1-dp rounding (21.85%->21.9%) or sum-to-100% (21.9+52.9+25.2=100.0%)", "no"),
      ("baseline_flag", "REV22500-034", "Table 2 r18 c2", "Osteoporosis", "nFE (n=367)",
       31, 397, 8.4, 367, "confirmed_denominator_typo",
       "Printed /397 gives 7.81%; 31/367=8.45% (8.4%) matches header nFE=367 and NE+OE=20+11=31", "no"),
      ("baseline_flag", "REV22500-035", "Table 2 r20 c2", "Chronic pain", "nFE (n=367)",
       23, 367, 5.9, 367, "confirmed_fraction_percent_mismatch",
       "23/367=6.27% (NE+OE=13+10=23); 22/367 would give 5.99%", "no"),
      ("baseline_flag", "REV22500-036", "Table 3 r4 c2", "LABA", "nFE (n=367)",
       265, 397, 72.2, 367, "confirmed_denominator_typo",
       "Printed /397 gives 66.75%; 265/367=72.21% (72.2%) matches header nFE=367 and NE+OE=172+93=265", "no"),
      ("baseline_flag", "REV22500-037", "Table 3 r7 c3", "Omalizumab", "FE (n=97)",
       9, 88, 9.3, 97, "confirmed_denominator_typo",
       "Printed /88 gives 10.23%; 9/97=9.28% (9.3%) matches header FE=97 and mFE+hFE=6+3=9", "no"),
      ("additional_check", "", "Table 2 r13 c6", "Heart failure", "hFE (n=54)",
       1, 53, 1.8, 54, "additional_denominator_typo",
       "Printed /53 (header hFE n=54); 1/54=1.85% and mFE+hFE=1+1=2 (FE=2/97)", "no"),
  ]
  checks: List[Dict[str, object]] = []
  for src, rid, tref, rlbl, clbl, num, den, pr, hdr_n, cls, mech, aff in fracs:
    ex_pr = 100.0 * num / den
    ex_hdr = 100.0 * num / hdr_n
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": clbl,
        "source": src,
        "review_id": rid,
        "printed_value": f"{num}/{den} ({pr:.1f}%)",
        "recomputed_value": f"/{den}={ex_pr:.2f}%; /{hdr_n}={ex_hdr:.2f}%",
        "metric_delta": f"{pr - ex_pr:+.2f} pp vs printed den",
        "classification": cls,
        "mechanism_summary": mech,
        "affects_conclusion": aff,
    })

  # Additional unit/formatting checks in Table 1
  checks.extend([
      {
          **meta,
          "table_ref": "Table 1 r19-r21 c0",
          "row_label": "WBC, eosinophils, neutrophils",
          "col_label": "Units",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "cells/mm2",
          "recomputed_value": "cells/mm3 (or /uL)",
          "metric_delta": "exponent 2 vs 3",
          "classification": "additional_unit_typo",
          "mechanism_summary": "Volumetric blood cell counts labeled area unit mm2 instead of mm3",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 r5 c5",
          "row_label": "Former smokers (>=10 PY)",
          "col_label": "mFE (n=43)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "7/43 (16.3)",
          "recomputed_value": "7/43 (16.3%)",
          "metric_delta": "missing '%'",
          "classification": "additional_formatting_typo",
          "mechanism_summary": "Trailing '%' symbol omitted (7/43=16.28%)",
          "affects_conclusion": "no",
      },
  ])

  alts = [
      {
          **meta,
          "hypothesis_id": "H1_DEN_TRANSPOSE_397",
          "scope": "Table 2 Osteoporosis & Table 3 LABA (nFE)",
          "tested_explanation": "Typographical denominator 397 for header nFE=367",
          "quantitative_test": "31/367=8.45% (vs 31/397=7.81%); 265/367=72.21% (vs 265/397=66.75%); NE+OE matches 31 and 265",
          "expected_or_recomputed": "8.4% and 72.2% (exact for n=367)",
          "printed_value": "31/397 (8.4%); 265/397 (72.2%)",
          "fit_assessment": "exact_match_denominator_typo_397_for_367",
      },
      {
          **meta,
          "hypothesis_id": "H1_DEN_TYPO_88_53",
          "scope": "Table 3 Omalizumab (FE) & Table 2 Heart failure (hFE)",
          "tested_explanation": "Typographical denominators 88 for FE=97 and 53 for hFE=54",
          "quantitative_test": "9/97=9.28% (vs 9/88=10.23%); 1/54=1.85% (vs 1/53=1.89%); subgroups sum to 9 and 2",
          "expected_or_recomputed": "9.3% and 1.8%/1.9%",
          "printed_value": "9/88 (9.3%); 1/53 (1.8%)",
          "fit_assessment": "exact_match_denominator_typos",
      },
      {
          **meta,
          "hypothesis_id": "H1_CHRONIC_PAIN_59",
          "scope": "Table 2 Chronic pain (nFE)",
          "tested_explanation": "Numerator/count typo (22 vs 23) or alternative denominator explains 5.9%",
          "quantitative_test": "23/367=6.27%; 22/367=5.99%; 23/390=5.90%; NE+OE=13+10=23",
          "expected_or_recomputed": "6.3% for 23/367",
          "printed_value": "23/367 (5.9%)",
          "fit_assessment": "unresolved_percentage_error_minus_0.37pp",
      },
  ]
  return checks, alts


def build_pmc7654393() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Gorris et al. (2020), Immun Inflamm Dis, PMC7654393.1, PMID:33128350."""
  meta = {
      "study_id": "S2",
      "pmcid": "PMC7654393.1",
      "pmid": "33128350",
      "doi": "10.1002/iid3.368",
  }
  t2_flags = [
      ("REV22500-056", "Table 2 r4 c2", "Asthma: Age (y)", "Crude OR (95% CI)", 1.12, 0.81, 1.02,
       "confirmed_ci_outside",
       "OR 1.12 lies above UCL 1.02; 1/1.12=0.893 is close to geom(0.81,1.02)=0.909 (consistent with inverted CI direction)", "no"),
      ("REV22500-057", "Table 2 r12 c2", "Asthma: Father with diagnosed allergy", "Crude OR (95% CI)", 0.32, 0.92, 1.12,
       "confirmed_ci_outside",
       "OR 0.32 lies below LCL 0.92; geom(0.92,1.12)=1.015 (not explained by 1/0.32=3.125; resembles neighboring Age CI)", "no"),
      ("REV22500-058", "Table 2 r34 c2", "Eczema: Father with dg. allergy", "Crude OR (95% CI)", 0.37, 1.14, 0.98,
       "confirmed_ci_reversed_and_outside",
       "Reversed CI (1.14>0.98) and OR 0.37 outside both bounds; geom(0.98,1.14)=1.057 (not explained by 1/0.37=2.703)", "no"),
      ("REV22500-059", "Table 2 r42 c4", "Food allergy ever: Daycare attendance", "Crude OR (95% CI)", 1.67, 0.67, 1.12,
       "confirmed_ci_outside",
       "OR 1.67 lies above UCL 1.12; geom(0.67,1.12)=0.866 (1/1.67=0.599 also below LCL)", "no"),
  ]
  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []
  for rid, tref, rlbl, clbl, o, lo, hi, cls, mech, aff in t2_flags:
    g = math.sqrt(lo * hi)
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": clbl,
        "source": "baseline_flag",
        "review_id": rid,
        "printed_value": f"{o:.2f} ({lo:.2f}-{hi:.2f})",
        "recomputed_value": f"geom={g:.3f}; 1/OR={1.0/o:.3f}",
        "metric_delta": f"geom-OR={g - o:+.3f}",
        "classification": cls,
        "mechanism_summary": mech,
        "affects_conclusion": aff,
    })
    alts.append({
        **meta,
        "hypothesis_id": f"H2_{rid.split('-')[1]}",
        "scope": tref,
        "tested_explanation": "Reciprocal OR (1/OR) matches geometric midpoint of printed 95% CI",
        "quantitative_test": f"1/OR={1.0/o:.3f} vs sqrt({lo:.2f}*{hi:.2f})={g:.3f}",
        "expected_or_recomputed": f"diff(1/OR - geom)={1.0/o - g:+.3f}",
        "printed_value": f"{o:.2f} ({lo:.2f}-{hi:.2f})",
        "fit_assessment": (
            "partial_reciprocal_match"
            if rid == "REV22500-056"
            else "rejected_reciprocal_does_not_match_ci"
        ),
    })

  # Additional verified catches in Table 2 & Table 3
  checks.extend([
      {
          **meta,
          "table_ref": "Table 3 footnote vs header",
          "row_label": "All 12 reported ORs (stratified by SES)",
          "col_label": "OR simple (IC 95%)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Footnote: 'multivariate logistic regression ... adjusted for 9 factors'",
          "recomputed_value": "12/12 match unadjusted 2x2 crude ORs (max diff <= 0.01)",
          "metric_delta": "crude vs adjusted label mismatch",
          "classification": "additional_footnote_method_mismatch",
          "mechanism_summary": "Column header 'OR simple' is accurate; footnote describes an adjusted model that was not used for Table 3",
          "affects_conclusion": "yes_table3_adjustment_status_misstated",
      },
      {
          **meta,
          "table_ref": "Table 3 r21 c1-c2",
          "row_label": "Cesarean, Med/high SES: Eczema Without",
          "col_label": "Without (%)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "15 (27.3%), 40 (59.7%)",
          "recomputed_value": "40/55=72.73% (row sum=87.0%)",
          "metric_delta": "-13.03 pp",
          "classification": "additional_fraction_percent_mismatch",
          "mechanism_summary": "Row percentages sum to 87.0% instead of 100.0%",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 3 r12 c4-c5",
          "row_label": "Vaginal, Low SES: Rhinitis Without",
          "col_label": "Without (%)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "5 (6.6%), 71 (94.4%)",
          "recomputed_value": "71/76=93.42% (row sum=101.0%)",
          "metric_delta": "+0.98 pp",
          "classification": "additional_fraction_percent_mismatch",
          "mechanism_summary": "Row percentages sum to 101.0% instead of 100.0%",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 2 r22 c2",
          "row_label": "Rhinitis: Father with diagnosed allergy",
          "col_label": "Crude OR (95% CI)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": ".30 (0.12-0.76)",
          "recomputed_value": "0.30 (geom=0.302)",
          "metric_delta": "missing leading '0'",
          "classification": "additional_formatting_typo",
          "mechanism_summary": "Leading zero omitted before decimal point",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 2 r40 c2, c4",
          "row_label": "Food allergy: Breastfeeding minimal",
          "col_label": "Crude OR (95% CI)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "O/A",
          "recomputed_value": "N/A",
          "metric_delta": "character typo",
          "classification": "additional_formatting_typo",
          "mechanism_summary": "Both food-allergy columns print 'O/A' instead of 'N/A'",
          "affects_conclusion": "no",
      },
  ])

  t3_pairs = [
      ("Med/high Asthma", 9, 46, 1, 36, 7.04),
      ("Med/high Wheezing", 16, 39, 4, 34, 3.49),
      ("Low Wheezing", 3, 14, 6, 71, 2.53),
      ("Med/high Rhinitis", 15, 37, 10, 27, 1.09),
      ("Med/high Runny nose", 29, 27, 16, 22, 1.48),
      ("Low Runny nose", 5, 12, 22, 54, 1.02),
      ("Med/high Eczema", 15, 40, 9, 27, 1.12),
      ("Low Eczema", 1, 15, 3, 75, 1.66),
      ("Med/high Itching", 21, 34, 5, 33, 4.08),
      ("Low Itching", 3, 12, 14, 63, 1.12),
      ("Med/high Food allergy dx", 9, 47, 3, 35, 2.23),
      ("Med/high Food allergy ever", 13, 43, 5, 33, 1.99),
  ]
  max_t3_diff = max(abs(odds_ratio_ci(a, b, c, d)[0] - pr) for _, a, b, c, d, pr in t3_pairs)
  alts.append({
      **meta,
      "hypothesis_id": "H2_T3_CRUDE_VS_ADJ",
      "scope": "Table 3 all 12 reported ORs",
      "tested_explanation": "Reported Table 3 ORs are unadjusted 2x2 crude ORs despite footnote stating multivariate adjustment",
      "quantitative_test": f"max |crude_2x2_OR - printed_OR| = {max_t3_diff:.4f} across 12/12 comparisons",
      "expected_or_recomputed": "12/12 exact match to unadjusted 2x2 OR",
      "printed_value": "Header: 'OR simple'; Footnote: 'adjusted for 9 factors'",
      "fit_assessment": "exact_match_crude_2x2_unadjusted",
  })

  return checks, alts


def build_pmc11331196() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Park et al. (2024), Allergy Asthma Immunol Res, PMC11331196.1, PMID:39155735."""
  meta = {
      "study_id": "S3",
      "pmcid": "PMC11331196.1",
      "pmid": "39155735",
      "doi": "10.4168/aair.2024.16.4.338",
  }
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 2 r10 c4",
          "row_label": "Family history*",
          "col_label": "ProAR",
          "source": "baseline_flag",
          "review_id": "REV7500-83",
          "printed_value": "285/996 (28.60)",
          "recomputed_value": "28.61%",
          "metric_delta": "-0.01 pp",
          "classification": "benign_rounding_truncation",
          "mechanism_summary": "Exact 285/996=28.614% (minor truncation/rounding)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 2 r10 c5",
          "row_label": "Family history*",
          "col_label": "COREA",
          "source": "baseline_flag",
          "review_id": "REV7500-84",
          "printed_value": "1,608/1,228 (58.22)",
          "recomputed_value": "1,608/1,228=130.94%; 1,608/2,762=58.22%",
          "metric_delta": "impossible num>den",
          "classification": "confirmed_impossible_denominator",
          "mechanism_summary": "Denominator 1,228 < numerator 1,608; 1,608/2,762=58.219% matches COREA n=2,762 in onset/duration rows",
          "affects_conclusion": "no_percentage_matches_n2762",
      },
      {
          **meta,
          "table_ref": "Table 2 r11 c3",
          "row_label": "Allergic rhinitis",
          "col_label": "U-BIOPRED",
          "source": "baseline_flag",
          "review_id": "REV7500-85",
          "printed_value": "248/509 (48.91)",
          "recomputed_value": "248/509=48.72%; 248/507=48.92%",
          "metric_delta": "+0.19 pp vs /509",
          "classification": "confirmed_denominator_mismatch",
          "mechanism_summary": "Printed % matches /507 (48.915%), suggesting 2 missing observations vs header n=509",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 2 r12 c3",
          "row_label": "Atopy",
          "col_label": "U-BIOPRED",
          "source": "baseline_flag",
          "review_id": "REV7500-86",
          "printed_value": "349/509 (68.84)",
          "recomputed_value": "349/509=68.57%; 349/507=68.84%",
          "metric_delta": "+0.27 pp vs /509",
          "classification": "confirmed_denominator_mismatch",
          "mechanism_summary": "Printed % matches /507 (68.836%), same 2-observation offset as Allergic rhinitis row",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 3 r13 c4",
          "row_label": "Atopy (severe asthma)",
          "col_label": "ProAR",
          "source": "baseline_flag",
          "review_id": "REV7500-87",
          "printed_value": "313/491 (63.8)",
          "recomputed_value": "63.75%",
          "metric_delta": "+0.05 pp",
          "classification": "benign_rounding",
          "mechanism_summary": "Exact 313/491=63.747% (minor 1-dp rounding)",
          "affects_conclusion": "no",
      },
  ]

  # Additional major catches verified directly from XML
  t_eos, p_eos = welch_z(11.61, 18.15, 159, 11.92, 17.03, 729)
  t_neu, p_neu = welch_z(51.59, 26.79, 159, 27.61, 30.00, 709)
  t_eos3, p_eos3 = welch_z(12.09, 18.29, 181, 15.49, 18.93, 40)
  t_neu3, p_neu3 = welch_z(53.72, 25.62, 181, 27.14, 27.00, 37)

  checks.extend([
      {
          **meta,
          "table_ref": "Table 2 r27 c5",
          "row_label": "Sputum eosinophil (%)",
          "col_label": "P value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "< 0.001 (11.61±18.15 n=159 vs 11.92±17.03 n=729)",
          "recomputed_value": f"Welch z={t_eos:.3f}, p={p_eos:.3f}",
          "metric_delta": "swapped with r28",
          "classification": "additional_swapped_p_values",
          "mechanism_summary": "Matches swapped P-value from r28 (sputum neutrophil); Table 3 r23 reports p=0.292 for similar means",
          "affects_conclusion": "yes_sputum_eosinophil_significance_inverted",
      },
      {
          **meta,
          "table_ref": "Table 2 r28 c5",
          "row_label": "Sputum neutrophil (%)",
          "col_label": "P value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "0.396 (51.59±26.79 n=159 vs 27.61±30.00 n=709)",
          "recomputed_value": f"Welch z={t_neu:.3f}, p<0.0001",
          "metric_delta": "swapped with r27",
          "classification": "additional_swapped_p_values",
          "mechanism_summary": "Matches swapped P-value from r27 (sputum eosinophil); Table 3 r24 reports p<0.001",
          "affects_conclusion": "yes_sputum_neutrophil_significance_inverted",
      },
      {
          **meta,
          "table_ref": "Table 4 r2 c4 & r8 c4",
          "row_label": "0 controller & No steroids",
          "col_label": "ProAR",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "448/996 (50.00%)",
          "recomputed_value": "448/996=44.98% (498/996=50.00%)",
          "metric_delta": "+5.02 pp",
          "classification": "additional_fraction_percent_mismatch",
          "mechanism_summary": "Printed 50.00% corresponds to 498/996 (50-patient difference), while 448+23+525=996",
          "affects_conclusion": "no_display_error",
      },
      {
          **meta,
          "table_ref": "Table 4 r6 c3",
          "row_label": "> 3 controllers",
          "col_label": "U-BIOPRED",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "55/508 (9.48%)",
          "recomputed_value": "55/508=10.83%",
          "metric_delta": "-1.35 pp",
          "classification": "additional_fraction_percent_mismatch",
          "mechanism_summary": "2+86+193+172+55=508; exact 55/508=10.83% (48/508=9.45%)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 3 r2 c3 & footnotes",
          "row_label": "ProAR Age (severe) & Table 2/3 footnotes",
          "col_label": "Spread label / value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "ProAR Age 51.90±0.60; footnote 'mean ± standard error'",
          "recomputed_value": "0.60*sqrt(544)=13.99 (SD); Methods states mean ± SD",
          "metric_delta": "SE vs SD label/value mismatch",
          "classification": "additional_se_sd_mismatch",
          "mechanism_summary": "ProAR Age reports SE (0.60) alongside other cohorts' SDs (12.48-14.71); Table 2/3 footnotes state SE instead of SD",
          "affects_conclusion": "no_spread_labeling_issue",
      },
  ])

  alts = [
      {
          **meta,
          "hypothesis_id": "H3_T2_COREA_N2762",
          "scope": "Table 2 COREA Family history",
          "tested_explanation": "Denominator 1,228 is a typo for COREA subgroup n=2,762 (present in onset/duration rows)",
          "quantitative_test": "1608/2762=58.219% vs printed 58.22% (1608/1228=130.94%)",
          "expected_or_recomputed": "58.22%",
          "printed_value": "1,608/1,228 (58.22)",
          "fit_assessment": "exact_match_denominator_2762",
      },
      {
          **meta,
          "hypothesis_id": "H3_T2_UBIOPRED_N507",
          "scope": "Table 2 U-BIOPRED Allergic rhinitis & Atopy",
          "tested_explanation": "Two missing observations yield denominator 507 instead of header 509",
          "quantitative_test": "248/507=48.915% (pr 48.91); 349/507=68.836% (pr 68.84)",
          "expected_or_recomputed": "48.92% and 68.84%",
          "printed_value": "248/509 (48.91); 349/509 (68.84)",
          "fit_assessment": "exact_match_denominator_507",
      },
      {
          **meta,
          "hypothesis_id": "H3_T2_SPUTUM_P_SWAP",
          "scope": "Table 2 r27-r28 Sputum eos & neu P-values",
          "tested_explanation": "Two-row P-value transposition in Table 2 (compared against Welch test and Table 3)",
          "quantitative_test": f"T2 eos z={t_eos:.2f} p={p_eos:.3f} (pr <0.001); T2 neu z={t_neu:.2f} p<0.0001 (pr 0.396); T3 eos p={p_eos3:.3f} (pr 0.292); T3 neu p={p_neu3:.1e} (pr <0.001)",
          "expected_or_recomputed": "eos non-significant, neu p<0.001",
          "printed_value": "eos <0.001; neu 0.396",
          "fit_assessment": "confirmed_row_transposition",
      },
      {
          **meta,
          "hypothesis_id": "H3_T3_PROAR_AGE_SE",
          "scope": "Table 3 ProAR Age",
          "tested_explanation": "Printed 0.60 is SE (=SD/sqrt(544)) while sibling cohorts report SD",
          "quantitative_test": "0.60 * sqrt(544) = 13.99 (cf. SARP 12.48, U-BIOPRED 13.44, COREA 14.71)",
          "expected_or_recomputed": "SD~14.0",
          "printed_value": "51.90 ± 0.60",
          "fit_assessment": "strong_match_se_vs_sd",
      },
  ]
  return checks, alts


def build_pmc11950406() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Iqbal et al. (2025), Scientific Reports, PMC11950406.1, PMID:40148570."""
  meta = {
      "study_id": "S4",
      "pmcid": "PMC11950406.1",
      "pmid": "40148570",
      "doi": "10.1038/s41598-025-95373-4",
  }
  alts: List[Dict[str, object]] = []
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 3 r13 c7",
          "row_label": "Passive smoking",
          "col_label": "Adjusted OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV5000-84",
          "printed_value": "214 (0.045-1.021), p=0.053",
          "recomputed_value": "geom=0.214 (missing '0.')",
          "metric_delta": "x1000 decimal drop",
          "classification": "confirmed_missing_decimal_point",
          "mechanism_summary": "geom(0.045, 1.021)=0.214 matches '214' with dropped '0.'; p=0.053 agrees with CI spanning 1.0",
          "affects_conclusion": "yes_missing_decimal_1000x_error",
      },
      {
          **meta,
          "table_ref": "Table 3 r20 c5",
          "row_label": "RTI=No",
          "col_label": "Crude OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV5000-85",
          "printed_value": "459 (0.262-0.805), p=0.001",
          "recomputed_value": "geom=0.459; raw PC/C (RTI=No, U=29)=0.459",
          "metric_delta": "x1000 decimal drop",
          "classification": "confirmed_missing_decimal_point",
          "mechanism_summary": "Exact unadjusted PC-vs-C 2x2 OR=(57*31)/(70*55)=0.459; decimal '0.' dropped. (Note: row prints U=26, but 29/156=18.6% matches printed 18.6% and Table 1 n=156.)",
          "affects_conclusion": "yes_missing_decimal_1000x_error",
      },
      {
          **meta,
          "table_ref": "Table 3 r23 c7",
          "row_label": "GERD=No",
          "col_label": "Adjusted OR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV5000-86",
          "printed_value": "0.356 (1.190-0.669), p=0.076",
          "recomputed_value": "raw U/C=0.356; 0.356^2/0.669=0.189 (likely typo 1.190 for 0.190)",
          "metric_delta": "reversed CI + extra leading '1'",
          "classification": "confirmed_ci_reversed_and_outside",
          "mechanism_summary": "LCL 1.190 > UCL 0.669; raw unadjusted U-vs-C 2x2 OR=(25*40)/(61*46)=0.356 [0.190-0.669]",
          "affects_conclusion": "no_lcl_typo_1.190_for_0.190",
      },
  ]

  # Additional major catches in Table 2 & Table 3
  extra_t2 = [
      ("Table 2 r4 c4", "Gender: Female", "COR", "0.314 (0.798-2.349), p=0.284",
       "exp(0.314)=1.369 == raw PC/C 2x2 OR", "B=ln(OR) pasted in OR col",
       "additional_log_or_pasted_as_or", "Unadjusted PC-vs-C 2x2 OR=(62*53)/(48*50)=1.369; ln(1.369)=0.314", "yes_wrong_scale"),
      ("Table 2 r4 c6", "Gender: Female", "AOR", "0.469 (0.886-2.954), p=0.334",
       "exp(0.469)=1.598 == raw U/C 2x2 OR (1.599)", "B=ln(OR) pasted in OR col",
       "additional_log_or_pasted_as_or", "Unadjusted U-vs-C 2x2 OR=(42*53)/(48*29)=1.599; ln(1.599)=0.469", "yes_wrong_scale"),
      ("Table 2 r11 c6", "Clerical support workers", "AOR", "0.061 (0.650-0.780), p=0.844",
       "geom=0.712; raw U/C=4.000", "outside CI + p vs CI conflict",
       "additional_ci_outside_and_p_mismatch", "OR 0.061 lies below [0.650-0.780], and CI excludes 1.0 despite p=0.844", "yes"),
      ("Table 2 r18 c6", "University level", "AOR", "0.067 (0.396-0.208), p=0.878",
       "reversed CI (0.396>0.208); geom=0.287", "reversed + outside CI",
       "additional_ci_reversed_and_outside", "Both CI bounds reversed and above OR 0.067 despite p=0.878", "yes"),
      ("Table 2 r21 c6", "More than 2 children", "AOR", "0.206 (0.219-1.062), p=0.878",
       "geom=0.482; raw U/C=1.512", "outside CI",
       "additional_ci_outside", "OR 0.206 lies below LCL 0.219", "yes"),
      ("Table 2 r28 c4", "Divorced", "COR", "1.039 (0.510-0.216), p=0.916",
       "reversed CI (0.510>0.216); geom=0.332", "reversed + outside CI",
       "additional_ci_reversed_and_outside", "Both CI bounds reversed and below OR 1.039", "yes"),
      ("Table 2 r28 c6", "Divorced", "AOR", "0.163 (0.764-0.931), p=0.712",
       "geom=0.843; raw U/C=1.024", "outside CI + p vs CI conflict",
       "additional_ci_outside_and_p_mismatch", "OR 0.163 lies below [0.764-0.931], and CI excludes 1.0 despite p=0.712", "yes"),
      ("Table 2 r8 c6", "Age >65 years", "AOR", "0.446 (0.201-0.987), p=0.167",
       "Identical OR/CI to COR (p=0.046)", "CI excludes 1 yet p=0.167",
       "additional_duplicated_or_ci_and_p_mismatch", "AOR duplicates COR 0.446 (0.201-0.987) with incompatible p=0.167", "no"),
      ("Table 2 r12 c1", "Plant & machine operators", "Control (%)", "15 (20.4)",
       "15/51=29.41%", "-9.01 pp",
       "additional_fraction_percent_mismatch", "15+23+13=51; 15/51=29.4%, not 20.4%", "no"),
      ("Table 2 r8 & Table 3 r20", "Age >65 (C=35) & RTI=No (U=26)", "Counts vs %",
       "T2 sum=283; T3 RTI sum=281", "36/103=35.0%; 29/156=18.6%", "count typos (35->36, 26->29)",
       "additional_count_typo", "Printed % and Table 1 totals (103, 156) match counts 36 and 29", "no"),
      ("Table 2 & Table 3", "7 binary predictors", "COR & AOR labels",
       "Labeled 'Univariate/Crude' vs 'Multivariate/Adjusted'", "7/7 match unadjusted PC-vs-C and U-vs-C 2x2 ORs exactly", "0 covariate adjustment",
       "additional_model_label_mismatch", "COR=unadjusted PC-vs-C and AOR=unadjusted U-vs-C for Rural, Obesity, Family Hx, AR, GERD, Adherence, Exercise (plus RTI COR/AOR with U=29)", "yes_unadjusted_labeled_adjusted"),
  ]
  for tref, rlbl, clbl, pr, rec, delta, cls, mech, aff in extra_t2:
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

  # Verify the 7 binary pairs + RTI=29 explicitly in alternative_explanations.csv
  bin_pairs = [
      ("Rural (T2)", 67, 47, 25, 34, 65, 46, 0.367, 0.276),
      ("Obesity=No (T2)", 76, 54, 34, 25, 58, 37, 0.306, 0.302),
      ("Family Hx=No (T3)", 28, 62, 36, 73, 50, 35, 3.233, 2.682),
      ("Allergic rhinitis=No (T3)", 41, 67, 36, 60, 45, 35, 2.179, 1.505),
      ("RTI=No with U=29 (T3)", 70, 57, 29, 31, 55, 42, 0.459, 0.306),
      ("GERD=No (T3)", 61, 54, 25, 40, 58, 46, 0.611, 0.356),
      ("Adherence=No (T3)", 21, 57, 29, 80, 55, 42, 3.948, 2.630),
      ("Exercise=No (T3)", 27, 57, 31, 74, 55, 40, 2.840, 2.124),
  ]
  max_pc = max(abs(odds_ratio_ci(pc, c, rpc, rc)[0] - cor) for _, c, pc, u, rc, rpc, ru, cor, aor in bin_pairs)
  max_u = max(abs(odds_ratio_ci(u, c, ru, rc)[0] - aor) for _, c, pc, u, rc, rpc, ru, cor, aor in bin_pairs)
  alts.extend([
      {
          **meta,
          "hypothesis_id": "H4_UNADJ_MULTINOMIAL",
          "scope": "Table 2 & Table 3 (8 binary predictors, incl. RTI U=29)",
          "tested_explanation": "COR/AOR columns are unadjusted multinomial PC-vs-C and U-vs-C 2x2 ORs (not adjusted multivariate)",
          "quantitative_test": f"max |PC_2x2 - COR|={max_pc:.4f}; max |U_2x2 - AOR|={max_u:.4f} across 8/8 binary predictors",
          "expected_or_recomputed": "16/16 exact match to unadjusted 2x2 ORs",
          "printed_value": "Columns labeled Crude OR (Univariate) and Adjusted OR (Multivariate)",
          "fit_assessment": "exact_match_unadjusted_multinomial_mislabeled",
      },
      {
          **meta,
          "hypothesis_id": "H4_DECIMAL_DROP",
          "scope": "Table 3 Passive smoking AOR (214) & RTI=No COR (459)",
          "tested_explanation": "Leading '0.' omitted from 3-decimal OR values",
          "quantitative_test": "sqrt(0.045*1.021)=0.214; sqrt(0.262*0.805)=0.459 (and raw PC/C RTI=0.459)",
          "expected_or_recomputed": "0.214 and 0.459",
          "printed_value": "214 and 459",
          "fit_assessment": "exact_match_dropped_leading_zero_decimal",
      },
      {
          **meta,
          "hypothesis_id": "H4_FEMALE_LN_OR",
          "scope": "Table 2 Gender: Female COR & AOR",
          "tested_explanation": "Natural log B=ln(OR) printed in OR column",
          "quantitative_test": "ln(PC_2x2=1.369)=0.314; ln(U_2x2=1.599)=0.469",
          "expected_or_recomputed": "0.314 and 0.469 (exact to 3 dp)",
          "printed_value": "0.314 (0.798-2.349); 0.469 (0.886-2.954)",
          "fit_assessment": "exact_match_log_or_pasted_as_or",
      },
      {
          **meta,
          "hypothesis_id": "H4_GERD_LCL_TYPO",
          "scope": "Table 3 GERD=No AOR",
          "tested_explanation": "Extra leading '1' typed on LCL 0.190 -> 1.190",
          "quantitative_test": "raw U/C 2x2: (25*40)/(61*46)=0.356 [0.190-0.669]",
          "expected_or_recomputed": "0.356 (0.190-0.669)",
          "printed_value": "0.356 (1.190-0.669)",
          "fit_assessment": "exact_match_extra_leading_1_in_lcl",
      },
  ])

  return checks, alts


def build_pmc12151839() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Chen et al. (2025), Frontiers in Immunology, PMC12151839.1, PMID:40503233."""
  meta = {
      "study_id": "S5",
      "pmcid": "PMC12151839.1",
      "pmid": "40503233",
      "doi": "10.3389/fimmu.2025.1492644",
  }
  t4_rows = [
      ("baseline_flag", "REV5000-65", "Table 4 r2 c2", "FEV1% pred", 0.963, 0.959, 0.966, 0.411),
      ("baseline_flag", "REV5000-66", "Table 4 r3 c2", "FEV1/FVC ratio", 1.085, 1.096, 1.074, 0.189),
      ("baseline_flag", "REV5000-67", "Table 4 r4 c2", "FEF25-75% pred", 0.974, 0.972, 0.976, 0.568),
      ("additional_check", "", "Table 4 r5 c2", "Total IgE (IU/mL)", 1.014, 1.014, 1.013, 0.668),
      ("additional_check", "", "Table 4 r6 c2", "TSLP (pg/mL)", 1.009, 1.008, 1.008, 0.023),
  ]
  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []
  for src, rid, tref, label, o, lo, hi, p in t4_rows:
    z = inv_norm_two_sided(p)
    b = math.log(o)
    se = abs(b) / z
    true_lo, true_hi = math.exp(b - 1.96 * se), math.exp(b + 1.96 * se)
    bug_1 = math.exp(b * (1.0 + 1.96 * se))
    bug_2 = math.exp(b * (1.0 - 1.96 * se))
    cls = (
        "confirmed_ci_excludes_null_formula_bug"
        if label in ("FEV1% pred", "FEF25-75% pred")
        else ("confirmed_ci_reversed_formula_bug" if label == "FEV1/FVC ratio" else "additional_ci_formula_bug")
    )
    mech = (
        f"Matches formula [exp(b*(1+1.96*SE)), exp(b*(1-1.96*SE))]=({bug_1:.3f}, {bug_2:.3f}); "
        f"b>0 rows reverse order because '+' precedes '-'. True Wald CI=[{true_lo:.3f}-{true_hi:.3f}]."
    )
    if label == "TSLP (pg/mL)":
      mech += " Results prose repeats '1.009, 95% CI:1.008-1.008, P=0.023' (0.0005-level pre-rounding yields 1.008-1.008)."
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": label,
        "col_label": "OR (95% CI), P",
        "source": src,
        "review_id": rid,
        "printed_value": f"{o:.3f} ({lo:.3f}-{hi:.3f}), p={p:.3f}",
        "recomputed_value": f"true=[{true_lo:.3f}-{true_hi:.3f}]; bug=({bug_1:.3f}-{bug_2:.3f})",
        "metric_delta": f"width_printed={abs(hi-lo):.3f} vs true={true_hi-true_lo:.3f}",
        "classification": cls,
        "mechanism_summary": mech,
        "affects_conclusion": "minor_ci_bounds_invalid_or_p_consistent" if label != "TSLP (pg/mL)" else "yes_key_predictor_ci_repeated_in_prose",
    })
    alts.append({
        **meta,
        "hypothesis_id": f"H5_BUG_{label.split()[0].upper().replace('/','_')}",
        "scope": f"{tref} {label}",
        "tested_explanation": "Multiplicative formula [exp(b*(1+1.96*SE)), exp(b*(1-1.96*SE))] reproduces printed bounds and sign-dependent reversal",
        "quantitative_test": f"b={b:+.4f}; SE_from_P={se:.4f}; bug=({bug_1:.4f}, {bug_2:.4f})",
        "expected_or_recomputed": f"({bug_1:.3f}, {bug_2:.3f}); order={'reversed' if b>0 else 'ascending'}",
        "printed_value": f"({lo:.3f}-{hi:.3f}); order={'reversed' if lo>hi else ('equal' if lo==hi else 'ascending')}",
        "fit_assessment": "exact_match_within_0.001_rounding",
    })

  # Additional catches in Table 2 & Table 1
  checks.extend([
      {
          **meta,
          "table_ref": "Table 2 r0-r1",
          "row_label": "Subgroup headers vs Sex (M/F)",
          "col_label": "n vs M+F",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Acute n=48 (33/21=54); Persist n=26 (13/14=27); Remiss n=36 (24/14=38)",
          "recomputed_value": "Headers sum=110 (Th2-high); Sex sums=119 (all asthma, M=70, F=49)",
          "metric_delta": "+9 patients vs Th2-high",
          "classification": "additional_subgroup_denominator_mismatch",
          "mechanism_summary": "Sex counts sum to total asthma cohort n=119 from Table 1 rather than the Th2-high subgroup headers summing to n=110",
          "affects_conclusion": "no_cohort_mismatch_in_table2",
      },
      {
          **meta,
          "table_ref": "Table 1 r7 c2",
          "row_label": "IL-13 (pg/mL)",
          "col_label": "Control n=53",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "172.9±(39.75-263.9)",
          "recomputed_value": "172.9 (39.75-263.9)",
          "metric_delta": "stray '±'",
          "classification": "additional_formatting_typo",
          "mechanism_summary": "Stray '±' inserted between median and (min-max)",
          "affects_conclusion": "no",
      },
  ])
  return checks, alts


def build_notices_and_citations() -> List[Dict[str, object]]:
  """5 target status rows + 29 unique PubMed citedin rows (27 PMC OA XMLs + 2 PubMed-only)."""
  rows: List[Dict[str, object]] = [
      # 5 target summary rows
      {"target_pmcid": "PMC7408982.1", "record_role": "target_status", "record_pmcid": "PMC7408982.1",
       "record_pmid": "32674292", "record_doi": "10.3390/jcm9072226", "journal": "J Clin Med", "year": "2020",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=8; CrossRef=11; OpenAlex=19; is_retracted=False",
       "evidence_limit": "7/8 PMC OA XMLs fetched (PMC10395049 S3 HTTP 404); 3 CrossRef and 11 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC7654393.1", "record_role": "target_status", "record_pmcid": "PMC7654393.1",
       "record_pmid": "33128350", "record_doi": "10.1002/iid3.368", "journal": "Immun Inflamm Dis", "year": "2020",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=8; CrossRef=18; OpenAlex=22; is_retracted=False",
       "evidence_limit": "8/8 PMC OA XMLs fetched; 10 CrossRef and 14 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC11331196.1", "record_role": "target_status", "record_pmcid": "PMC11331196.1",
       "record_pmid": "39155735", "record_doi": "10.4168/aair.2024.16.4.338", "journal": "Allergy Asthma Immunol Res", "year": "2024",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=7; CrossRef=10; OpenAlex=11; is_retracted=False",
       "evidence_limit": "7/7 PMC OA XMLs fetched; 3 CrossRef and 4 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC11950406.1", "record_role": "target_status", "record_pmcid": "PMC11950406.1",
       "record_pmid": "40148570", "record_doi": "10.1038/s41598-025-95373-4", "journal": "Sci Rep", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=3; CrossRef=4; OpenAlex=7; is_retracted=False",
       "evidence_limit": "2/3 PMC OA XMLs fetched (PMID:41968215 has no PMCID); 1 CrossRef and 4 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC12151839.1", "record_role": "target_status", "record_pmcid": "PMC12151839.1",
       "record_pmid": "40503233", "record_doi": "10.3389/fimmu.2025.1492644", "journal": "Front Immunol", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=3; CrossRef=3; OpenAlex=4; is_retracted=False",
       "evidence_limit": "3/3 PMC OA XMLs fetched; 1 OpenAlex citation absent from PubMed citedin"},

      # S1 PMC7408982 (8 citing)
      {"target_pmcid": "PMC7408982.1", "record_role": "citing_article", "record_pmcid": "PMC13360822.1",
       "record_pmid": "42445813", "record_doi": "10.2147/JAA.S603856", "journal": "J Asthma Allergy", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7408982.1", "record_role": "citing_article", "record_pmcid": "PMC12786327.1",
       "record_pmid": "41516135", "record_doi": "10.3390/ijms27010258", "journal": "Int J Mol Sci", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7408982.1", "record_role": "citing_article", "record_pmcid": "PMC11871842.1",
       "record_pmid": "40022191", "record_doi": "10.1186/s12931-025-03133-9", "journal": "Respir Res", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7408982.1", "record_role": "citing_article", "record_pmcid": "PMC10395049",
       "record_pmid": "36918038", "record_doi": "10.1016/j.jaci.2023.02.031", "journal": "J Allergy Clin Immunol", "year": "2023",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none_in_abstract",
       "mentions_or_uses_target": "PubMed abstract scanned only", "evidence_limit": "PMC OA S3 .1.xml returned HTTP 404 (no access inference)"},
      {"target_pmcid": "PMC7408982.1", "record_role": "citing_article", "record_pmcid": "PMC9525285.1",
       "record_pmid": "36180514", "record_doi": "10.1038/s41598-022-20924-y", "journal": "Sci Rep", "year": "2022",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7408982.1", "record_role": "citing_article", "record_pmcid": "PMC9424672.1",
       "record_pmid": "36051395", "record_doi": "10.3389/fendo.2022.916328", "journal": "Front Endocrinol (Lausanne)", "year": "2022",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7408982.1", "record_role": "citing_article", "record_pmcid": "PMC8615363.1",
       "record_pmid": "34829913", "record_doi": "10.3390/biomedicines9111684", "journal": "Biomedicines", "year": "2021",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7408982.1", "record_role": "citing_article", "record_pmcid": "PMC8170556.1",
       "record_pmid": "34003134", "record_doi": "10.2196/27065", "journal": "JMIR Res Protoc", "year": "2021",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},

      # S2 PMC7654393 (8 citing)
      {"target_pmcid": "PMC7654393.1", "record_role": "citing_article", "record_pmcid": "PMC13349896.1",
       "record_pmid": "42433673", "record_doi": "10.3389/fped.2026.1852387", "journal": "Front Pediatr", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none_from_target (0.81 in own abstract)",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7654393.1", "record_role": "citing_article", "record_pmcid": "PMC12333309.1",
       "record_pmid": "40775314", "record_doi": "10.1186/s12887-025-05906-z", "journal": "BMC Pediatr", "year": "2025",
       "notice_or_citation_type": "Systematic Review / Meta-Analysis", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative mechanism citation (no Table 2 ORs extracted)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7654393.1", "record_role": "citing_article", "record_pmcid": "PMC11142758.1",
       "record_pmid": "38827257", "record_doi": "10.5415/apallergy.0000000000000144", "journal": "Asia Pac Allergy", "year": "2024",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7654393.1", "record_role": "citing_article", "record_pmcid": "PMC11150999.1",
       "record_pmid": "38584131", "record_doi": "10.21053/ceo.2024.00024", "journal": "Clin Exp Otorhinolaryngol", "year": "2024",
       "notice_or_citation_type": "Journal Article / Review", "flagged_numbers_present": "none_flagged (n=189 exact)",
       "mentions_or_uses_target": "Table 1 extracts n=189, 8.2±2.7, 101:88; lists country as 'Austria' instead of 'Ecuador'",
       "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7654393.1", "record_role": "citing_article", "record_pmcid": "PMC10730161.1",
       "record_pmid": "37889696", "record_doi": "10.1080/19490976.2023.2271151", "journal": "Gut Microbes", "year": "2023",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Reference entry cit0036 present; no inline xref match in body XML",
       "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7654393.1", "record_role": "citing_article", "record_pmcid": "PMC10603136.1",
       "record_pmid": "37884557", "record_doi": "10.1038/s41598-023-44932-8", "journal": "Sci Rep", "year": "2023",
       "notice_or_citation_type": "Systematic Review / Meta-Analysis", "flagged_numbers_present": "none_flagged (n=400 invited vs 189 analyzed)",
       "mentions_or_uses_target": "Table 1 extracts Gorris2020 Ecuador, n=400 (invited sample, vs 189 returned), Crude OR",
       "evidence_limit": "Full PMC OA XML inspected; forest plot image not parsed"},
      {"target_pmcid": "PMC7654393.1", "record_role": "citing_article", "record_pmcid": "PMC10435734.1",
       "record_pmid": "37601128", "record_doi": "10.3389/fped.2023.1228737", "journal": "Front Pediatr", "year": "2023",
       "notice_or_citation_type": "Review / Meta-Analysis", "flagged_numbers_present": "none_flagged (n=400 vs 189; 0.99 [0.37-2.65] vs 2.62)",
       "mentions_or_uses_target": "Table 2 extracts n=400 (invited) and Rhinitis aOR 0.99 (0.37-2.65) vs printed (0.37-2.62); 1.67 in text is own South America pooled OR",
       "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7654393.1", "record_role": "citing_article", "record_pmcid": "PMC10107099.1",
       "record_pmid": "36705040", "record_doi": "10.1111/pai.13904", "journal": "Pediatr Allergy Immunol", "year": "2023",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none_from_target (1.14 belongs to Yu et al.)",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},

      # S3 PMC11331196 (7 citing)
      {"target_pmcid": "PMC11331196.1", "record_role": "citing_article", "record_pmcid": "PMC13533329.1",
       "record_pmid": "42740720", "record_doi": "10.36416/1806-3756/e20240354", "journal": "Respir Res Clin Pract", "year": "2026",
       "notice_or_citation_type": "Comparative Study", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11331196.1", "record_role": "citing_article", "record_pmcid": "PMC12979456.1",
       "record_pmid": "41834840", "record_doi": "10.3389/falgy.2026.1738118", "journal": "Front Allergy", "year": "2026",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11331196.1", "record_role": "citing_article", "record_pmcid": "PMC12969677.1",
       "record_pmid": "41809870", "record_doi": "10.1183/23120541.00609-2025", "journal": "ERJ Open Res", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11331196.1", "record_role": "citing_article", "record_pmcid": "PMC12955625.1",
       "record_pmid": "41783626", "record_doi": "10.1016/j.waojou.2026.101345", "journal": "World Allergy Organ J", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11331196.1", "record_role": "citing_article", "record_pmcid": "PMC12351390.1",
       "record_pmid": "40822235", "record_doi": "10.1183/23120541.01016-2024", "journal": "ERJ Open Res", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11331196.1", "record_role": "citing_article", "record_pmcid": "PMC12139413.1",
       "record_pmid": "40476091", "record_doi": "10.1016/j.jacig.2025.100473", "journal": "J Allergy Clin Immunol Glob", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11331196.1", "record_role": "citing_article", "record_pmcid": "PMC11331190.1",
       "record_pmid": "39155732", "record_doi": "10.4168/aair.2024.16.4.317", "journal": "Allergy Asthma Immunol Res", "year": "2024",
       "notice_or_citation_type": "Editorial", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Accompanying editorial discussing four-continent clustering comparison",
       "evidence_limit": "Full PMC OA XML inspected"},

      # S4 PMC11950406 (3 citing)
      {"target_pmcid": "PMC11950406.1", "record_role": "citing_article", "record_pmcid": "PMC13332768.1",
       "record_pmid": "42403889", "record_doi": "10.2147/JAA.S607631", "journal": "J Asthma Allergy", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11950406.1", "record_role": "citing_article", "record_pmcid": "",
       "record_pmid": "41968215", "record_doi": "10.1007/s00210-026-05164-5", "journal": "Naunyn Schmiedebergs Arch Pharmacol", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none_in_abstract",
       "mentions_or_uses_target": "PubMed abstract scanned only", "evidence_limit": "No PMCID assigned in PubMed"},
      {"target_pmcid": "PMC11950406.1", "record_role": "citing_article", "record_pmcid": "PMC12673287.1",
       "record_pmid": "41346876", "record_doi": "10.7759/cureus.95970", "journal": "Cureus", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},

      # S5 PMC12151839 (3 citing)
      {"target_pmcid": "PMC12151839.1", "record_role": "citing_article", "record_pmcid": "PMC13631653.1",
       "record_pmid": "42828135", "record_doi": "10.1016/j.waojou.2026.101462", "journal": "World Allergy Organ J", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC12151839.1", "record_role": "citing_article", "record_pmcid": "PMC13288117.1",
       "record_pmid": "42344145", "record_doi": "10.1183/20734735.0202-2025", "journal": "Breathe (Sheff)", "year": "2026",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC12151839.1", "record_role": "citing_article", "record_pmcid": "PMC12655059.1",
       "record_pmid": "41304949", "record_doi": "10.3390/ph18111704", "journal": "Pharmaceuticals (Basel)", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
  ]
  return rows


def main() -> None:
  parser = argparse.ArgumentParser(description="Regenerate direct-asthma-multiflag-3 audit CSVs.")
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
      build_pmc7408982,
      build_pmc7654393,
      build_pmc11331196,
      build_pmc11950406,
      build_pmc12151839,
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
