#!/usr/bin/env python3
"""Standalone verification script for five multi-flag asthma PMC articles (Set 5).

Regenerates:
  - table_checks.csv
  - alternative_explanations.csv
  - notices_and_citations.csv

Uses Python 3 standard library only and reads no external or cached files at runtime.
All printed values are transcribed directly from the cached PMC OA XML v1 records
(plus verified PDF supplements for PMC4341338.1 and PMC7574932.1) checked on 2026-12-28.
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


def build_pmc4341338() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Lee et al. (2015), Allergy Asthma Immunol Res, PMC4341338.1, PMID:25729624."""
  meta = {
      "study_id": "S1",
      "pmcid": "PMC4341338.1",
      "pmid": "25729624",
      "doi": "10.4168/aair.2015.7.2.167",
  }
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "E-Table 2 r1 c1 (XML & s002.pdf)",
          "row_label": "No antibiotic exposure",
          "col_label": "N (%)",
          "source": "baseline_flag",
          "review_id": "REV32500-024",
          "printed_value": "223/33488 (6.66)",
          "recomputed_value": "223/33488=0.67%; 223/3348=6.66%",
          "metric_delta": "10x denominator typo (extra '8')",
          "classification": "confirmed_denominator_typo",
          "mechanism_summary": "Extra trailing '8' in denominator in both XML and aair-7-167-s002.pdf; 3348+948+680=4976 (near 5020 included)",
          "affects_conclusion": "no_percentage_matches_3348",
      },
      {
          **meta,
          "table_ref": "E-Table 2 r3 c1 (XML & s002.pdf)",
          "row_label": ">=3 courses antibiotics",
          "col_label": "N (%)",
          "source": "baseline_flag",
          "review_id": "REV32500-025",
          "printed_value": "89/680 (13.92)",
          "recomputed_value": "89/680=13.09%",
          "metric_delta": "+0.83 pp",
          "classification": "confirmed_fraction_percent_mismatch",
          "mechanism_summary": "Appears in both XML and aair-7-167-s002.pdf; 95/680=13.97% or 89/639=13.93%",
          "affects_conclusion": "no_minor_prevalence_display",
      },
      {
          **meta,
          "table_ref": "Table 3 r24 c3-c4",
          "row_label": "CT+TT genotype of TLR4 (rs1927911)",
          "col_label": "aOR (95% CI)",
          "source": "baseline_flag",
          "review_id": "REV32500-026",
          "printed_value": "0.20 (0.27-0.94)",
          "recomputed_value": "geom(0.27, 0.94)=0.504",
          "metric_delta": "outside CI (-0.07 below LCL)",
          "classification": "confirmed_ci_outside",
          "mechanism_summary": "aOR 0.20 falls below LCL 0.27; symmetric log-CI midpoint is 0.504 (cf. crude OR=0.45 [0.25-0.84])",
          "affects_conclusion": "minor_point_estimate_typo_protective_direction_unchanged",
      },
      {
          **meta,
          "table_ref": "Table 4 middle panel r1-r4 c7",
          "row_label": "Antibiotic x TLR4 (4 cells)",
          "col_label": "Asthma diagnosis, N (%)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "28/585 (32.6), 22/318 (25.6), 15/230 (17.4), 21/140 (24.4)",
          "recomputed_value": "row %: 4.79%, 6.92%, 6.52%, 15.00%; col % (/86): 32.56%, 25.58%, 17.44%, 24.42%",
          "metric_delta": "col % printed instead of row %",
          "classification": "additional_column_vs_row_percent",
          "mechanism_summary": "28+22+15+21=86; middle panel prints column shares (/86) while left and right panels print row prevalence",
          "affects_conclusion": "yes_misleads_cell_prevalence_comparison",
      },
      {
          **meta,
          "table_ref": "Table 2 r4 c3",
          "row_label": "Asthma treatment, last 12 months",
          "col_label": "95% CI",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "115/6,609 (1.74%, 95% CI 1.25-2.09)",
          "recomputed_value": "Wald binomial 95% CI: 1.42-2.06",
          "metric_delta": "LCL -0.17 pp asymmetric",
          "classification": "additional_asymmetric_ci",
          "mechanism_summary": "Symmetric normal approximation around 1.74% (n=6609) gives 1.42-2.06, narrower on left than 1.25-2.09",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 3 r5-r6 c0",
          "row_label": "Household income (USD)",
          "col_label": "Category labels",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "<=2,990; 30,000-4,990; >=5,000",
          "recomputed_value": "<=2,999; 3,000-4,999; >=5,000 (Table 1)",
          "metric_delta": "extra '0' ('30,000') & '90'/'99'",
          "classification": "additional_formatting_typo",
          "mechanism_summary": "Income band typo '30,000-4,990' vs Table 1 '3,000-4,999'",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H1_ET2_EXTRA8",
          "scope": "E-Table 2 r1 No exposure",
          "tested_explanation": "Single extra digit '8' in denominator 33488 for 3348",
          "quantitative_test": "223/3348=6.661% vs 223/33488=0.666%; 3348+948+680=4976 (near 5020)",
          "expected_or_recomputed": "6.66%",
          "printed_value": "223/33488 (6.66)",
          "fit_assessment": "exact_match_extra_digit_typo",
      },
      {
          **meta,
          "hypothesis_id": "H1_T3_AOR_050",
          "scope": "Table 3 r24 TLR4 CT+TT aOR",
          "tested_explanation": "Typographical aOR 0.20 for ~0.50 (symmetric log-CI center)",
          "quantitative_test": "sqrt(0.27*0.94)=0.504 vs printed 0.20; crude OR=0.45 (0.25-0.84)",
          "expected_or_recomputed": "0.50 (0.27-0.94)",
          "printed_value": "0.20 (0.27-0.94)",
          "fit_assessment": "strong_match_point_typo_0.50_to_0.20",
      },
      {
          **meta,
          "hypothesis_id": "H1_T4_COL_PCT",
          "scope": "Table 4 middle panel (4 cells)",
          "tested_explanation": "Printed percentages divide by total asthma cases (n=86) instead of row denominators",
          "quantitative_test": "28/86=32.56%; 22/86=25.58%; 15/86=17.44%; 21/86=24.42% (sum=100.0%)",
          "expected_or_recomputed": "32.6%, 25.6%, 17.4%, 24.4%",
          "printed_value": "32.6, 25.6, 17.4, 24.4",
          "fit_assessment": "exact_match_column_percent",
      },
  ]
  return checks, alts


def build_pmc7574932() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Carlsen et al. (2020), BMJ Open, PMC7574932.1, PMID:33077557."""
  meta = {
      "study_id": "S2",
      "pmcid": "PMC7574932.1",
      "pmid": "33077557",
      "doi": "10.1136/bmjopen-2019-034136",
  }
  rows = [
      ("REV22500-053", "Table 1 r28 c1", "Current asthma", 462, 4698, 9.0, 5216),
      ("REV22500-054", "Table 1 r29 c1", "Medical doctor-diagnosed asthma", 348, 4828, 6.9, 5216),
      ("REV22500-055", "Table 1 r30 c1", "Allergy (Phadiatop+)", 1220, 3887, 23.9, 5216),
  ]
  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []
  for rid, tref, rlbl, num, den, pr, n_tot in rows:
    ex_d = 100.0 * num / den
    ex_n = 100.0 * num / n_tot
    imp_d = round(num / (pr / 100.0))
    checks.append({
        **meta,
        "table_ref": tref,
        "row_label": rlbl,
        "col_label": "n (%)",
        "source": "baseline_flag",
        "review_id": rid,
        "printed_value": f"{num}/{den} ({pr:.1f})",
        "recomputed_value": f"/{den}={ex_d:.2f}%; /{n_tot}={ex_n:.2f}%; implied den={imp_d}",
        "metric_delta": f"{pr - ex_d:+.2f} pp vs /{den}",
        "classification": "confirmed_fraction_percent_mismatch",
        "mechanism_summary": (
            f"Neither non-missing /{den} ({ex_d:.2f}%) nor total /{n_tot} ({ex_n:.2f}%) reproduces {pr:.1f}%; "
            f"no survey weighting reported in text or reviewer_comments.pdf. Implied denominator={imp_d} (pre-exclusion cohort ~5,043-5,133)."
        ),
        "affects_conclusion": "no_descriptive_table1_only",
    })
    alts.append({
        **meta,
        "hypothesis_id": f"H2_{rid.split('-')[1]}",
        "scope": f"{tref} {rlbl}",
        "tested_explanation": "Unweighted non-missing vs N=5216 vs implied pre-exclusion denominator (no survey weights described)",
        "quantitative_test": f"{num}/{den}={ex_d:.2f}%; {num}/{n_tot}={ex_n:.2f}%; {num}/{imp_d}={100*num/imp_d:.2f}%",
        "expected_or_recomputed": f"implied den={imp_d} (gap vs {n_tot}: {n_tot-imp_d})",
        "printed_value": f"{num}/{den} ({pr:.1f})",
        "fit_assessment": "unexplained_by_unweighted_denominators_no_weights_cited",
    })

  # Additional verified catches in Table 1, Table 3, and Results/Discussion prose
  se_fvc = (0.75 - (-0.85)) / (2.0 * 1.96)
  p_fvc = p_two_sided(-0.05 / se_fvc)
  checks.extend([
      {
          **meta,
          "table_ref": "Table 3 r11 c5-c8",
          "row_label": "PM2.5 Marine traffic: FVC",
          "col_label": "Beta (95% CI), P",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "-0.05 (-0.85 to 0.75), p=0.66",
          "recomputed_value": f"SE_CI={se_fvc:.3f}; z={-0.05/se_fvc:.3f}; p={p_fvc:.3f}",
          "metric_delta": "p-value mismatch (+0.24 vs Wald)",
          "classification": "additional_ci_p_mismatch",
          "mechanism_summary": "p=0.66 duplicates PM10 Marine traffic FVC row (-0.05 [-0.27 to 0.17], p=0.66); PM2.5 CI is 3.7x wider",
          "affects_conclusion": "no_both_null",
      },
      {
          **meta,
          "table_ref": "Results prose vs supp001 Table S1",
          "row_label": "PM2.5 total vs traffic correlation",
          "col_label": "Pearson r",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "Results: r=0.040; Discussion: 0.42; Table S1: 0.40",
          "recomputed_value": "supp001.pdf Table S1 prints r=0.40",
          "metric_delta": "10x decimal typo in Results",
          "classification": "additional_prose_supp_mismatch",
          "mechanism_summary": "Results prints 0.040 (typo for 0.40); Discussion prints 0.42; Table S1 confirms PM2.5=PM10 (r=1*) for residential heating and marine traffic",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 r16-r21",
          "row_label": "Education categories sum",
          "col_label": "n",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "639+175+389+1205+1954+853",
          "recomputed_value": "5,215 (vs N=5,216)",
          "metric_delta": "-1 participant",
          "classification": "additional_sum_mismatch",
          "mechanism_summary": "Sum is 1 less than header N=5,216",
          "affects_conclusion": "no",
      },
  ])
  alts.append({
      **meta,
      "hypothesis_id": "H2_RES_HEATING_IDENTICAL",
      "scope": "Table 2 & Table 3 Residential heating (PM10 vs PM2.5)",
      "tested_explanation": "Identical PM10 and PM2.5 residential heating rows reflect r=1* modeled woodsmoke fine fraction",
      "quantitative_test": "supp001.pdf Table S1 reports Pearson r=1* for PM10 vs PM2.5 residential heating and marine traffic",
      "expected_or_recomputed": "r=1* explains identical Table 2/3 rows",
      "printed_value": "PM10 & PM2.5 both 1.22 (0.48), IQR 0.62",
      "fit_assessment": "benign_explained_by_supplement_S1",
  })
  return checks, alts


def build_pmc9410399() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Debinska et al. (2022), J Clin Med, PMC9410399.1, PMID:36013110."""
  meta = {
      "study_id": "S3",
      "pmcid": "PMC9410399.1",
      "pmid": "36013110",
      "doi": "10.3390/jcm11164865",
  }
  or_poly_8 = odds_ratio_ci(8, 54, 11, 115)[0]
  or_poly_6 = odds_ratio_ci(6, 56, 11, 115)[0]
  or_t3_poly = odds_ratio_ci(10, 32, 9, 137)[0]
  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 2 r8 c4",
          "row_label": "HRNR GC+CC: Polysensitization",
          "col_label": "GC+CC (%)",
          "source": "baseline_flag",
          "review_id": "REV15000-52",
          "printed_value": "6/62 (12.9%)",
          "recomputed_value": f"6/62=9.68%; 8/62=12.90%; 11+8=19 (Total=19); 2x2 OR(8)={or_poly_8:.2f}",
          "metric_delta": "+3.22 pp (count 6 vs 8)",
          "classification": "confirmed_count_typo",
          "mechanism_summary": "11+6=17 != Total 19; 8/62=12.90% and 11+8=19 match printed percentage and total (printed OR=2.09 [1.11-7.69])",
          "affects_conclusion": "no_minor_cell_typo",
      },
      {
          **meta,
          "table_ref": "Table 3 r4 c3",
          "row_label": "FLG2 GG: Eczema",
          "col_label": "GG (%)",
          "source": "baseline_flag",
          "review_id": "REV15000-53",
          "printed_value": "74/146 (50.9%)",
          "recomputed_value": "74/146=50.68%",
          "metric_delta": "+0.22 pp",
          "classification": "confirmed_fraction_percent_mismatch",
          "mechanism_summary": "No integer denominator close to 146 gives 50.9% exactly (74/145=51.03%)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 5 r12 c4",
          "row_label": "HRNR GG / FLG2 GT+TT",
          "col_label": "p-Value",
          "source": "baseline_flag",
          "review_id": "REV15000-54",
          "printed_value": "p = 1.191",
          "recomputed_value": "probability must be in [0, 1]",
          "metric_delta": "+0.191 above 1.0",
          "classification": "confirmed_impossible_p_value",
          "mechanism_summary": "Impossible probability >1.0 in genotype interaction Table 5",
          "affects_conclusion": "no_non_significant_row",
      },
      {
          **meta,
          "table_ref": "Table 1 r7 c1",
          "row_label": "Serum Total IgE (IU/mL)",
          "col_label": "Atopic Eczema geometric mean (95% CI)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "24.6 (27.8-53.4)",
          "recomputed_value": "geom(27.8, 53.4)=38.53",
          "metric_delta": "outside CI (-3.2 below LCL)",
          "classification": "additional_ci_outside",
          "mechanism_summary": "Geometric mean 24.6 lies below its own printed 95% CI [27.8-53.4]",
          "affects_conclusion": "no_descriptive",
      },
      {
          **meta,
          "table_ref": "Table 3 r4 c2-c3",
          "row_label": "FLG2 Eczema Mild / Moderate",
          "col_label": "GG (%) & GT+TT (%)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "GG: 50/60 (83.3%), 24/60 (40.0%); GT+TT: 10/43 (23.3%), 19/43 (47.5%)",
          "recomputed_value": "GG denom=74 (67.6%, 32.4%); GT+TT denom=29 (34.5%, 65.5%)",
          "metric_delta": "Table 2 HRNR denominators copied",
          "classification": "additional_copied_table_denominator",
          "mechanism_summary": "50+24=74 and 10+19=29; printed denominators 60 and 43 are copied from Table 2 HRNR",
          "affects_conclusion": "yes_row_percentages_distorted",
      },
      {
          **meta,
          "table_ref": "Table 3 r7 c5",
          "row_label": "FLG2 Polysensitization OR",
          "col_label": "OR (95% CI)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "9/146 vs 10/42: OR=2.88 (1.33-6.26)",
          "recomputed_value": f"crude 2x2 OR={or_t3_poly:.2f} [1.79-12.67]",
          "metric_delta": f"diff={2.88-or_t3_poly:+.2f}",
          "classification": "additional_or_count_mismatch",
          "mechanism_summary": "Printed OR=2.88 differs from exact crude 2x2 OR=4.76 from the row counts (adjusted/covariate model not stated)",
          "affects_conclusion": "no_same_direction",
      },
      {
          **meta,
          "table_ref": "Table 4 r5-r6 c2",
          "row_label": "FLG2 FLG Null: Dominant & Allele",
          "col_label": "OR (95% CI)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "1.66 (0.96-1.66); 1.44 (0.99-1.40)",
          "recomputed_value": "Allele OR 1.44 > UCL 1.40; Dominant OR == UCL",
          "metric_delta": "outside CI (+0.04 above UCL)",
          "classification": "additional_ci_outside",
          "mechanism_summary": "FLG Null Allele OR 1.44 lies above its printed UCL 1.40; Dominant OR 1.66 equals its UCL",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H3_T2_COUNT_8",
          "scope": "Table 2 r8 HRNR GC+CC Polysensitization",
          "tested_explanation": "Numerator typo '6' for '8' reconciles both Total=19 and printed 12.9%",
          "quantitative_test": f"8/62=12.90%; 11+8=19; OR(8)={or_poly_8:.2f} vs OR(6)={or_poly_6:.2f} (pr 2.09)",
          "expected_or_recomputed": "8/62 (12.9%)",
          "printed_value": "6/62 (12.9%)",
          "fit_assessment": "exact_match_count_typo_6_for_8",
      },
      {
          **meta,
          "hypothesis_id": "H3_T3_HRNR_DEN_COPY",
          "scope": "Table 3 r4 FLG2 Mild/Moderate",
          "tested_explanation": "Denominators 60 and 43 copied from Table 2 HRNR instead of FLG2 counts 74 and 29",
          "quantitative_test": "GG: 50+24=74 (50/74=67.6%, 24/74=32.4%); GT+TT: 10+19=29 (10/29=34.5%, 19/29=65.5%)",
          "expected_or_recomputed": "67.6%/32.4% and 34.5%/65.5%",
          "printed_value": "83.3%/40.0% and 23.3%/47.5%",
          "fit_assessment": "exact_match_copied_table2_denominators",
      },
  ]
  return checks, alts


def build_pmc13297123() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Brick-production children study (2026), Children, PMC13297123.1, PMID:42353904."""
  meta = {
      "study_id": "S4",
      "pmcid": "PMC13297123.1",
      "pmid": "42353904",
      "doi": "10.3390/children13060734",
  }
  or_rhin = odds_ratio_ci(4, 189, 2, 191)
  or_whz = odds_ratio_ci(25, 168, 12, 181)
  or_ast = odds_ratio_ci(7, 186, 10, 183)
  p1, p2 = 135.0 / 193.0, 17.0 / 193.0
  pp = (135.0 + 17.0) / 386.0
  z_at = (p1 - p2) / math.sqrt(pp * (1.0 - pp) * (2.0 / 193.0))

  checks: List[Dict[str, object]] = [
      {
          **meta,
          "table_ref": "Table 2 r10 c4",
          "row_label": "Rhinitis",
          "col_label": "OR (95% CI), p",
          "source": "baseline_flag",
          "review_id": "BREV0000-213",
          "printed_value": "4 (2.1) vs 2 (1.0): OR=1.5 (0.4-1.3), p=0.41",
          "recomputed_value": f"crude 2x2 OR={or_rhin[0]:.2f} [{or_rhin[1]:.2f}-{or_rhin[2]:.2f}]; geom=0.721",
          "metric_delta": "outside CI (+0.20 above UCL)",
          "classification": "confirmed_ci_outside",
          "mechanism_summary": "Printed OR 1.5 exceeds UCL 1.3; raw 2x2 OR=2.02 [0.37-11.17], RR=2.00 (unadjusted/adjusted distinction unclear in Table 2)",
          "affects_conclusion": "no_non_significant_row",
      },
      {
          **meta,
          "table_ref": "Table 2 r4 c3-c4",
          "row_label": "Wheezing",
          "col_label": "OR (95% CI)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "25 (13.0) vs 12 (6.2): OR=1.5 (1.1-2.5), p=0.02",
          "recomputed_value": f"crude 2x2 OR={or_whz[0]:.2f} [{or_whz[1]:.2f}-{or_whz[2]:.2f}]; RR=2.08",
          "metric_delta": f"diff={1.5-or_whz[0]:+.2f}",
          "classification": "additional_or_count_mismatch",
          "mechanism_summary": "Printed OR 1.5 differs from crude 2x2 OR=2.24 (cf. Cough 2.1 vs 2.17, Impaired LF 3.6 vs 3.60, Obstructive 4.6 vs 4.64)",
          "affects_conclusion": "no_direction_unchanged",
      },
      {
          **meta,
          "table_ref": "Table 2 r13 c1",
          "row_label": "No Obstructive pattern",
          "col_label": "Exposed No. (%)",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "1 (0.61)",
          "recomputed_value": "1/193=0.52%",
          "metric_delta": "+0.09 pp",
          "classification": "additional_fraction_percent_mismatch",
          "mechanism_summary": "Exact 1/193=0.518% (note 25+1=26 -> 12.95+0.52=13.47%, vs printed 13.5%)",
          "affects_conclusion": "no",
      },
      {
          **meta,
          "table_ref": "Table 1 r16 c3",
          "row_label": "Atopy",
          "col_label": "p Value",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "135 (70.1) vs 17 (8.8), p=0.03",
          "recomputed_value": f"two-proportion z={z_at:.2f}, p<1e-30",
          "metric_delta": "orders-of-magnitude p mismatch",
          "classification": "additional_p_value_mismatch",
          "mechanism_summary": "70.1% vs 8.8% at n=193 per arm cannot produce p=0.03",
          "affects_conclusion": "no_direction_stronger",
      },
      {
          **meta,
          "table_ref": "Table 1 r14 c0",
          "row_label": "PEFR",
          "col_label": "Units",
          "source": "additional_check",
          "review_id": "",
          "printed_value": "PEFR (L/min): 4.1±1.0 vs 5.0±1.1",
          "recomputed_value": "Values correspond to L/s (246-300 L/min)",
          "metric_delta": "60x unit label mismatch",
          "classification": "additional_unit_typo",
          "mechanism_summary": "Pediatric PEFR of 4.1-5.0 is L/s, not L/min",
          "affects_conclusion": "no",
      },
  ]
  alts = [
      {
          **meta,
          "hypothesis_id": "H4_T2_CRUDE_VS_PRINTED",
          "scope": "Table 2 Rhinitis, Wheezing, Asthma",
          "tested_explanation": "Raw 2x2 crude ORs reproduce Table 2 printed ORs",
          "quantitative_test": (
              f"Rhinitis {or_rhin[0]:.2f} vs 1.5; Wheezing {or_whz[0]:.2f} vs 1.5; Asthma {or_ast[0]:.2f} vs 0.8 "
              "(cf. Impaired LF 3.60 vs 3.6, Obstructive 4.64 vs 4.6)"
          ),
          "expected_or_recomputed": "Mixed: some rows match crude 2x2 ORs closely, others differ",
          "printed_value": "Rhinitis 1.5 (0.4-1.3); Wheezing 1.5 (1.1-2.5); Asthma 0.8 (0.55-1.2)",
          "fit_assessment": "partial_crude_match_rhinitis_ci_still_impossible",
      },
      {
          **meta,
          "hypothesis_id": "H4_T1_ATOPY_P",
          "scope": "Table 1 r16 Atopy",
          "tested_explanation": "Two-proportion z-test on 135/193 vs 17/193 reproduces printed p=0.03",
          "quantitative_test": f"z={z_at:.2f}, two-sided p={p_two_sided(z_at):.2e}",
          "expected_or_recomputed": "p<1e-30",
          "printed_value": "p=0.03",
          "fit_assessment": "rejected_large_p_mismatch",
      },
  ]
  return checks, alts


def build_pmc11937007() -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
  """Urban air pollution & respiratory diseases (2025), Front Public Health, PMC11937007.1, PMID:40145001.

  Cross-references existing audits in research/datasets/rng-crosswalk/ and research/replications/pollution/.
  """
  meta = {
      "study_id": "S5",
      "pmcid": "PMC11937007.1",
      "pmid": "40145001",
      "doi": "10.3389/fpubh.2025.1507882",
  }
  t2_rows = [
      ("baseline_flag", "BREV10000-063", "Table 2 r3 c3", "Asthma Moderate: b (SE), p", 0.62, 0.14, 1.85, 1.30, 2.63, 0.002),
      ("baseline_flag", "BREV10000-064", "Table 2 r3 c6", "COPD Moderate: b (SE), p", 0.74, 0.17, 2.10, 1.45, 3.04, 0.001),
      ("baseline_flag", "BREV10000-065", "Table 2 r3 c8", "Chronic bronchitis Moderate: b vs OR", 0.65, 0.15, 1.75, 1.20, 2.55, 0.004),
      ("baseline_flag", "BREV10000-066", "Table 2 r3 c9", "Chronic bronchitis Moderate: b (SE), p", 0.65, 0.15, 1.75, 1.20, 2.55, 0.004),
      ("additional_check", "", "Table 2 r4 c1-c9", "High exposure (all 3 outcomes)", 0.88, 0.16, 2.40, 1.70, 3.45, 0.0005),
  ]
  checks: List[Dict[str, object]] = []
  alts: List[Dict[str, object]] = []
  for src, rid, tref, label, b, se, o, lo, hi, p_pr in t2_rows:
    z = b / se
    p_w = p_two_sided(z)
    exp_b = math.exp(b)
    se_ci = (math.log(hi) - math.log(lo)) / (2.0 * 1.96)
    if rid == "BREV10000-065":
      checks.append({
          **meta,
          "table_ref": tref,
          "row_label": label,
          "col_label": "b vs OR",
          "source": src,
          "review_id": rid,
          "printed_value": f"b={b:.2f} (SE={se:.2f}); OR={o:.2f} ({lo:.2f}-{hi:.2f})",
          "recomputed_value": f"exp(0.65)={exp_b:.3f}; ln(1.75)={math.log(o):.3f}",
          "metric_delta": f"exp(b)-OR={exp_b-o:+.3f}",
          "classification": "confirmed_beta_exp_mismatch",
          "mechanism_summary": "Rounding ruled out (exp(0.645)=1.906..exp(0.655)=1.925 vs OR=1.75); see research/replications/pollution/",
          "affects_conclusion": "yes_table2_inconsistent",
      })
    elif src == "additional_check":
      checks.append({
          **meta,
          "table_ref": tref,
          "row_label": label,
          "col_label": "SE vs SE_CI (Asthma/COPD/CB)",
          "source": src,
          "review_id": "",
          "printed_value": "Asthma 0.16 (1.70-3.45); COPD 0.22 (2.10-4.85); CB 0.18 (1.80-3.85)",
          "recomputed_value": "SE_CI: Asthma 0.181, COPD 0.214, CB 0.194; Wald p<=1.4e-7 (pr <0.001)",
          "metric_delta": "SE_CI differs from SE (see pollution audit)",
          "classification": "additional_se_ci_mismatch",
          "mechanism_summary": "Cross-check of Table 2 High rows; full minimum-SE bounds derived in research/replications/pollution/README.md",
          "affects_conclusion": "yes_see_pollution_audit",
      })
    else:
      checks.append({
          **meta,
          "table_ref": tref,
          "row_label": label,
          "col_label": "b (SE) vs printed p",
          "source": src,
          "review_id": rid,
          "printed_value": f"b={b:.2f} (SE={se:.2f}), p={p_pr:.3f}",
          "recomputed_value": f"z={z:.2f}, Wald p={p_w:.2e}; SE_CI={se_ci:.3f}",
          "metric_delta": f"ratio p_pr/p_w={p_pr/p_w:.0f}x",
          "classification": "confirmed_beta_wald_p_mismatch",
          "mechanism_summary": "Printed p exceeds two-sided Wald p by >100x; rounding cannot close the gap (see research/datasets/rng-crosswalk/)",
          "affects_conclusion": "yes_table2_inconsistent",
      })

  # Check Table 1 vs Table 4 FEV1 ceiling (summary cross-check referencing pollution/README.md)
  max_age_fev1 = (338 * 2.805 + 611 * 2.605 + 351 * 2.305) / 1300.0
  max_smk_fev1 = (338 * 2.655 + 611 * 2.505 + 351 * 2.185) / 1300.0
  checks.append({
      **meta,
      "table_ref": "Table 1 r34 vs Table 4",
      "row_label": "Mean FEV1 (L)",
      "col_label": "Overall vs subgroup max",
      "source": "additional_check",
      "review_id": "",
      "printed_value": "Table 1: 2.90±0.68 (N=1,300); Table 4 max=2.80 (age), 2.65 (smoking)",
      "recomputed_value": f"Upper bounds w/ rounding: {max_age_fev1:.4f} L (age), {max_smk_fev1:.4f} L (smoking)",
      "metric_delta": f">= {2.895 - max_age_fev1:.3f} L below Table 1",
      "classification": "additional_mean_bound_conflict",
      "mechanism_summary": "Confirms existing audits in research/datasets/rng-crosswalk/ and research/replications/pollution/",
      "affects_conclusion": "yes_requires_clarification",
  })

  alts.extend([
      {
          **meta,
          "hypothesis_id": "H5_T2_ROUNDING_WALD",
          "scope": "Table 2 Moderate rows (Asthma/COPD/CB)",
          "tested_explanation": "Worst-case ±0.005 rounding of b and SE explains printed p=0.001-0.004",
          "quantitative_test": (
              f"Asthma z_min=0.615/0.145=4.24 p={p_two_sided(0.615/0.145):.2e}; "
              f"COPD z_min=0.735/0.175=4.20 p={p_two_sided(0.735/0.175):.2e}; "
              f"CB z_min=0.645/0.155=4.16 p={p_two_sided(0.645/0.155):.2e}"
          ),
          "expected_or_recomputed": "all p <= 3.2e-5",
          "printed_value": "p=0.002, 0.001, 0.004",
          "fit_assessment": "rejected_normal_wald_gap_persists_after_rounding",
      },
      {
          **meta,
          "hypothesis_id": "H5_T4_FEV1_CEILING",
          "scope": "Table 1 vs Table 4 FEV1",
          "tested_explanation": "Assigning every participant to the highest-mean stratum reconciles Table 1 (2.90 L) with Table 4",
          "quantitative_test": f"Age bound={max_age_fev1:.4f} L; Smoking bound={max_smk_fev1:.4f} L (vs min rounded 2.895 L)",
          "expected_or_recomputed": "gap >= 0.319 L (age) and >= 0.437 L (smoking)",
          "printed_value": "Table 1 FEV1=2.90 L (SD 0.68)",
          "fit_assessment": "rejected_under_comparable_unadjusted_means",
      },
  ])
  return checks, alts


def build_notices_and_citations() -> List[Dict[str, object]]:
  """5 target status rows + 31 unique PubMed citedin rows (27 PMC OA XMLs + 4 abstract-only)."""
  rows: List[Dict[str, object]] = [
      {"target_pmcid": "PMC4341338.1", "record_role": "target_status", "record_pmcid": "PMC4341338.1",
       "record_pmid": "25729624", "record_doi": "10.4168/aair.2015.7.2.167", "journal": "Allergy Asthma Immunol Res", "year": "2015",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=14; CrossRef=22; OpenAlex=25; is_retracted=False",
       "evidence_limit": "11/14 PMC OA XMLs fetched (PMC8661061 HTTP 404; 2 PMIDs lack PMCID); 8 CrossRef and 11 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC7574932.1", "record_role": "target_status", "record_pmcid": "PMC7574932.1",
       "record_pmid": "33077557", "record_doi": "10.1136/bmjopen-2019-034136", "journal": "BMJ Open", "year": "2020",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=4; CrossRef=11; OpenAlex=13; is_retracted=False",
       "evidence_limit": "4/4 PMC OA XMLs fetched; 7 CrossRef and 9 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC9410399.1", "record_role": "target_status", "record_pmcid": "PMC9410399.1",
       "record_pmid": "36013110", "record_doi": "10.3390/jcm11164865", "journal": "J Clin Med", "year": "2022",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=6; CrossRef=9; OpenAlex=9; is_retracted=False",
       "evidence_limit": "5/6 PMC OA XMLs fetched (PMID:42047719 lacks PMCID); 3 CrossRef/OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC13297123.1", "record_role": "target_status", "record_pmcid": "PMC13297123.1",
       "record_pmid": "42353904", "record_doi": "10.3390/children13060734", "journal": "Children", "year": "2026",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=0; CrossRef=0; OpenAlex=2; is_retracted=False",
       "evidence_limit": "2 OpenAlex citations absent from PubMed citedin"},
      {"target_pmcid": "PMC11937007.1", "record_role": "target_status", "record_pmcid": "PMC11937007.1",
       "record_pmid": "40145001", "record_doi": "10.3389/fpubh.2025.1507882", "journal": "Front Public Health", "year": "2025",
       "notice_or_citation_type": "sole_v1; no_pubmed_crossref_openalex_notices",
       "flagged_numbers_present": "n/a", "mentions_or_uses_target": "PubMed citedin=7; CrossRef=25; OpenAlex=38; is_retracted=False",
       "evidence_limit": "7/7 PMC OA XMLs fetched; 18 CrossRef and 31 OpenAlex citations absent from PubMed citedin"},

      # S1 PMC4341338 (14 citing)
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC13326466.1",
       "record_pmid": "42106720", "record_doi": "10.1186/s12889-026-27640-6", "journal": "BMC Public Health", "year": "2026",
       "notice_or_citation_type": "Systematic Review", "flagged_numbers_present": "none_flagged (0.20/0.94 from unrelated rows)",
       "mentions_or_uses_target": "Table 2 extracts father smoking aORs (1.02, 0.99); lists TLR4 subsample n=1,395 instead of 7,389/6,434",
       "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC12911682.1",
       "record_pmid": "41710083", "record_doi": "10.1136/bmjph-2025-003442", "journal": "BMJ Public Health", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC12263361.1",
       "record_pmid": "40672946", "record_doi": "10.3389/fimmu.2025.1605185", "journal": "Front Immunol", "year": "2025",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Table 2 qualitative rs1927911 entry only", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC9987135.1",
       "record_pmid": "36879341", "record_doi": "10.1186/s13223-023-00773-8", "journal": "Allergy Asthma Clin Immunol", "year": "2023",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC8661061",
       "record_pmid": "34934469", "record_doi": "10.1016/j.waojou.2021.100607", "journal": "World Allergy Organ J", "year": "2021",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none_in_abstract",
       "mentions_or_uses_target": "PubMed abstract scanned only", "evidence_limit": "PMC OA S3 .1.xml returned HTTP 404 (no access inference)"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC8166632.1",
       "record_pmid": "34049905", "record_doi": "10.1136/bmjopen-2020-043956", "journal": "BMJ Open", "year": "2021",
       "notice_or_citation_type": "Meta-Analysis", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Table 1 extracts bronchiolitis aOR 3.27 (2.32-4.60), n=7,389 (unflagged row); lists year 2014 vs 2015",
       "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC7320596.1",
       "record_pmid": "32593308", "record_doi": "10.1186/s12887-020-02042-8", "journal": "BMC Pediatr", "year": "2020",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Reference entry CR52 present; no inline xref match", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC6790574.1",
       "record_pmid": "30891811", "record_doi": "10.1111/all.13788", "journal": "Allergy", "year": "2019",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC5904155.1",
       "record_pmid": "29666383", "record_doi": "10.1038/s41598-018-24348-5", "journal": "Sci Rep", "year": "2018",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC7127094.1",
       "record_pmid": "29253610", "record_doi": "10.1016/j.gene.2017.12.022", "journal": "Gene", "year": "2018",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC5585642.1",
       "record_pmid": "28912808", "record_doi": "10.1155/2017/2304218", "journal": "Int J Endocrinol", "year": "2017",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "PMC6511884.1",
       "record_pmid": "28601683", "record_doi": "10.1016/j.jaci.2017.05.018", "journal": "J Allergy Clin Immunol", "year": "2018",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "",
       "record_pmid": "28456910", "record_doi": "10.1007/s11882-017-0701-6", "journal": "Curr Allergy Asthma Rep", "year": "2017",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none_in_abstract",
       "mentions_or_uses_target": "PubMed abstract scanned only", "evidence_limit": "No PMCID assigned in PubMed"},
      {"target_pmcid": "PMC4341338.1", "record_role": "citing_article", "record_pmcid": "",
       "record_pmid": "26801504", "record_doi": "10.1007/s11938-016-0083-1", "journal": "Curr Treat Options Gastroenterol", "year": "2016",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none_in_abstract",
       "mentions_or_uses_target": "PubMed abstract scanned only", "evidence_limit": "No PMCID assigned in PubMed"},

      # S2 PMC7574932 (4 citing)
      {"target_pmcid": "PMC7574932.1", "record_role": "citing_article", "record_pmcid": "PMC13343214.1",
       "record_pmid": "42419777", "record_doi": "10.1183/16000617.0326-2025", "journal": "Eur Respir Rev", "year": "2026",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7574932.1", "record_role": "citing_article", "record_pmcid": "PMC12152583.1",
       "record_pmid": "40500128", "record_doi": "10.1183/16000617.0264-2024", "journal": "Eur Respir Rev", "year": "2025",
       "notice_or_citation_type": "Meta-Analysis", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Table 1 extracts N=5,216, age, sex, traffic PM10/PM2.5/BC (no flagged Table 1/3 rows)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7574932.1", "record_role": "citing_article", "record_pmcid": "PMC10308777.1",
       "record_pmid": "37386634", "record_doi": "10.1186/s12940-023-00996-7", "journal": "Environ Health", "year": "2023",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC7574932.1", "record_role": "citing_article", "record_pmcid": "PMC8476356.1",
       "record_pmid": "34570284", "record_doi": "10.1007/s10661-021-09447-7", "journal": "Environ Monit Assess", "year": "2021",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},

      # S3 PMC9410399 (6 citing)
      {"target_pmcid": "PMC9410399.1", "record_role": "citing_article", "record_pmcid": "",
       "record_pmid": "42047719", "record_doi": "10.1007/s11882-026-01275-4", "journal": "Curr Allergy Asthma Rep", "year": "2026",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none_in_abstract",
       "mentions_or_uses_target": "PubMed abstract scanned only", "evidence_limit": "No PMCID assigned in PubMed"},
      {"target_pmcid": "PMC9410399.1", "record_role": "citing_article", "record_pmcid": "PMC13105850.1",
       "record_pmid": "42025449", "record_doi": "10.1111/pai.70326", "journal": "Pediatr Allergy Immunol", "year": "2026",
       "notice_or_citation_type": "Systematic Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC9410399.1", "record_role": "citing_article", "record_pmcid": "PMC13072162.1",
       "record_pmid": "41972685", "record_doi": "10.3390/cells15070594", "journal": "Cells", "year": "2026",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC9410399.1", "record_role": "citing_article", "record_pmcid": "PMC12704933.1",
       "record_pmid": "41417529", "record_doi": "10.1590/1984-0462/2025/43/2025111", "journal": "Rev Paul Pediatr", "year": "2025",
       "notice_or_citation_type": "Systematic Review / Meta-Analysis", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Table 2 lists 103/85, HRNR/FLG2/FLG variants (no flagged cells reused)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC9410399.1", "record_role": "citing_article", "record_pmcid": "PMC10379179.1",
       "record_pmid": "37510360", "record_doi": "10.3390/genes14071456", "journal": "Genes (Basel)", "year": "2023",
       "notice_or_citation_type": "Systematic Review / Meta-Analysis", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Table 1 lists rs877776, n=188 (no flagged cells reused)", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC9410399.1", "record_role": "citing_article", "record_pmcid": "PMC10299550.1",
       "record_pmid": "37373692", "record_doi": "10.3390/jcm12124000", "journal": "J Clin Med", "year": "2023",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},

      # S5 PMC11937007 (7 citing)
      {"target_pmcid": "PMC11937007.1", "record_role": "citing_article", "record_pmcid": "PMC13637267.1",
       "record_pmid": "42316070", "record_doi": "10.1186/s12889-026-27236-0", "journal": "BMC Public Health", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11937007.1", "record_role": "citing_article", "record_pmcid": "PMC13128426.1",
       "record_pmid": "42079829", "record_doi": "10.3389/fneur.2026.1775957", "journal": "Front Neurol", "year": "2026",
       "notice_or_citation_type": "Validation Study", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11937007.1", "record_role": "citing_article", "record_pmcid": "PMC13094770.1",
       "record_pmid": "42016796", "record_doi": "10.2147/IJGM.S594165", "journal": "Int J Gen Med", "year": "2026",
       "notice_or_citation_type": "Review", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11937007.1", "record_role": "citing_article", "record_pmcid": "PMC12908270.1",
       "record_pmid": "41566341", "record_doi": "10.1186/s12889-026-26318-3", "journal": "BMC Public Health", "year": "2026",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11937007.1", "record_role": "citing_article", "record_pmcid": "PMC12860128.1",
       "record_pmid": "41457211", "record_doi": "10.1186/s12889-025-26062-0", "journal": "BMC Public Health", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11937007.1", "record_role": "citing_article", "record_pmcid": "PMC12310005.1",
       "record_pmid": "40737244", "record_doi": "10.1371/journal.pgph.0004982", "journal": "PLOS Glob Public Health", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
      {"target_pmcid": "PMC11937007.1", "record_role": "citing_article", "record_pmcid": "PMC12294415.1",
       "record_pmid": "40724696", "record_doi": "10.3390/healthcare13141671", "journal": "Healthcare (Basel)", "year": "2025",
       "notice_or_citation_type": "Journal Article", "flagged_numbers_present": "none",
       "mentions_or_uses_target": "Narrative citation", "evidence_limit": "Full PMC OA XML inspected"},
  ]
  return rows


def main() -> None:
  parser = argparse.ArgumentParser(description="Regenerate direct-asthma-multiflag-5 audit CSVs.")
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
      build_pmc4341338,
      build_pmc7574932,
      build_pmc9410399,
      build_pmc13297123,
      build_pmc11937007,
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
