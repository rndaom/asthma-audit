#!/usr/bin/env python3
"""Quantitative verification checks for key guideline evidence chains.

Pure Python 3 stdlib; completely self-contained with zero dependency on any
untracked scratch/ directory. Prints results to stdout (pass --json-out PATH
to optionally save JSON).

Covers:
  1. VESTRI (SAS115358 / NCT01462344) reconciliation between:
     - 6,250 randomized vs 6,208 analyzed (42 randomized-but-untreated, excluded
       from both analysis sets per GSK CSR Sec 5.2-5.3), AND
     - 6,208 full analysis (3,107 / 3,101) vs 6,099 reduced analysis (3,052 / 3,047)
       excluding the 109-participant US center (55 / 54; FDA clinical review
       NDA 021077/S-056 p.14 Sec 3.2 identifies site 205463; public records do not
       conclusively match redacted site code 205463 to Unlimited Medical Research).
     IMPORTANT: VESTRI's primary non-inferiority margin was a time-to-event
     hazard ratio (HR) margin of 2.675 (rounded to 2.7 in FDA labels; both full
     and reduced CSR analyses report HR=1.285 [0.726-2.272], p=0.006 for NI),
     NOT a crude 2x2 risk ratio. Crude 2x2 RR/OR/Fisher checks below are
     unadjusted descriptive cross-checks only.
  2. Unit conversion and baseline check for ACVID 2021 (PMID 33154023,
     NCT02805907) eligibility (<30 ng/mL -> nmol/L) and baseline mean (41.8 / 43.7
     nmol/L per Williamson 2023 CD011511.pub3 Characteristics table) vs GINA 2026
     PDF p.117 (printed p.116) phrasing ('<25-30 nmol/L').
  3. Martineau 2016 (original vs Sept 2017 amendment) vs Williamson 2023 summary.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def two_by_two_descriptive(e1: int, n1: int, e2: int, n2: int) -> dict:
    """Unadjusted descriptive 2x2 RR, OR, Wald 95% CIs, and Fisher exact p."""
    p1 = e1 / n1
    p2 = e2 / n2
    rr = p1 / p2
    se_ln_rr = math.sqrt((1 / e1) - (1 / n1) + (1 / e2) - (1 / n2))
    z = 1.959963984540054
    rr_lo = math.exp(math.log(rr) - z * se_ln_rr)
    rr_hi = math.exp(math.log(rr) + z * se_ln_rr)

    odds1 = e1 / (n1 - e1)
    odds2 = e2 / (n2 - e2)
    orr = odds1 / odds2
    se_ln_or = math.sqrt(1 / e1 + 1 / (n1 - e1) + 1 / e2 + 1 / (n2 - e2))
    or_lo = math.exp(math.log(orr) - z * se_ln_or)
    or_hi = math.exp(math.log(orr) + z * se_ln_or)

    N = n1 + n2
    K = e1 + e2

    def hprob(k: int) -> float:
        return math.exp(
            math.lgamma(K + 1) - math.lgamma(k + 1) - math.lgamma(K - k + 1)
            + math.lgamma(N - K + 1) - math.lgamma(n1 - k + 1) - math.lgamma(N - K - (n1 - k) + 1)
            - (math.lgamma(N + 1) - math.lgamma(n1 + 1) - math.lgamma(n2 + 1))
        )

    p_obs = hprob(e1)
    p_fisher = sum(hprob(k) for k in range(max(0, K - n2), min(n1, K) + 1) if hprob(k) <= p_obs + 1e-12)
    return {
        "e1": e1, "n1": n1, "e2": e2, "n2": n2,
        "risk1_pct": round(100 * p1, 4),
        "risk2_pct": round(100 * p2, 4),
        "abs_risk_diff": round(p1 - p2, 4),
        "rr_descriptive": round(rr, 4),
        "rr_ci95_descriptive": [round(rr_lo, 4), round(rr_hi, 4)],
        "or_descriptive": round(orr, 4),
        "or_ci95_descriptive": [round(or_lo, 4), round(or_hi, 4)],
        "fisher_p_two_sided": round(min(1.0, p_fisher), 4),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json-out", type=Path, default=None, help="Optional path to write JSON output")
    args = ap.parse_args()

    # GSK SAS115358 CSR paired tables (FSC / FP):
    #   Full analysis:    n = 3,107 / 3,101 (total 6,208)
    #   Reduced analysis: n = 3,052 / 3,047 (total 6,099) -- excludes 109-participant US center (55 / 54)
    #   Randomized total: 6,250 -> 42 randomized-but-untreated participants outside BOTH analyses (CSR Sec 5.2-5.3)
    full_sae = two_by_two_descriptive(27, 3107, 21, 3101)
    red_sae = two_by_two_descriptive(27, 3052, 21, 3047)
    assert (3107 - 3052) == 55 and (3101 - 3047) == 54
    assert (6208 - 6099) == 109
    assert (6250 - 6208) == 42

    # Check zero-exacerbation category accounting:
    zero_exac_full = (2842, 2792)
    zero_exac_red = (2787, 2738)
    exac_ge1_full = (265, 309)
    exac_ge1_red = (265, 309)
    assert zero_exac_full[0] + exac_ge1_full[0] == 3107
    assert zero_exac_full[1] + exac_ge1_full[1] == 3101
    assert zero_exac_red[0] + exac_ge1_red[0] == 3052
    assert zero_exac_red[1] + exac_ge1_red[1] == 3047
    assert (zero_exac_full[0] - zero_exac_red[0]) == 55
    assert (zero_exac_full[1] - zero_exac_red[1]) == 54

    # ACVID 2021 unit conversion: 1 ng/mL 25(OH)D = 2.496 nmol/L
    acvid_elig_ng_ml = 30.0
    acvid_elig_nmol_l = round(acvid_elig_ng_ml * 2.496, 2)

    out = {
        "access_date": "2026-12-28",
        "vestri_csr_reconciliation": {
            "primary_sources": [
                "GSK SAS115358 CSR (redacted PDF): Attachment 6 p.743, Sec 5.2-5.3, paired safety/efficacy tables",
                "FDA Clinical Review NDA 021077/S-056 printed p.14 Sec 3.2 (site 205463, 109 randomized)",
                "ClinicalTrials.gov NCT01462344 (6,250 randomized; 6,208 treated)",
                "openFDA Advair Diskus label (effective 2025-08-08) Sections 5.1 & 14",
            ],
            "randomized_total": 6250,
            "untreated_excluded_both_sets": 42,
            "full_analysis_total": 6208,
            "reduced_analysis_total": 6099,
            "removed_us_center_total": 109,
            "removed_us_center_by_arm_fsc_fp": [55, 54],
            "site_code_identity_note": "Public records strongly connect site 205463 (109 randomized, US) to Unlimited Medical Research LLC ('more than 100 children' in 2021 court order) but do not conclusively match the redacted CSR code to the clinic name.",
            "primary_ni_margin_type": "time-to-event hazard ratio (HR), NOT crude 2x2 risk ratio",
            "csr_ni_margin_hr": 2.675,
            "fda_label_ni_margin_hr_rounded": 2.7,
            "csr_full_and_reduced_hr": 1.285,
            "csr_full_and_reduced_hr_ci95": [0.726, 2.272],
            "csr_ni_p_value": 0.006,
            "fda_label_hr_rounded": [1.29, 0.73, 2.27],
            "serious_asthma_outcomes_fsc_fp_both": [27, 21],
            "serious_asthma_events_fsc_fp_both": [28, 22],
            "exac_ge1_fsc_fp_both": [265, 309],
            "exac_total_fsc_fp_both": [304, 362],
            "zero_exac_removed_diff_fsc_fp": [55, 54],
            "descriptive_2x2_full_sae": full_sae,
            "descriptive_2x2_reduced_sae": red_sae,
        },
        "vitd_chain_numbers": {
            "acvid_2021_pmid": "33154023",
            "acvid_2021_nct": "NCT02805907",
            "acvid_2021_eligibility_ng_ml": acvid_elig_ng_ml,
            "acvid_2021_eligibility_nmol_l": acvid_elig_nmol_l,
            "acvid_2021_baseline_mean_nmol_l_williamson2023": {"intervention": 41.8, "control": 43.7},
            "acvid_2021_calcidiol_exac_rr_williamson2023": [0.43, 0.22, 0.82],
            "acvid_2021_subgroup_caveat": "Public abstract (PMID 33154023) and NCT02805907 report no <25 or <30 nmol/L subgroup; Thorax full text is paywalled.",
            "gina_2026_pdf_p117_printed_p116_threshold_nmol_l": "25-30",
            "martineau_2016_original_irr": [0.63, 0.45, 0.88],
            "martineau_2016_sept2017_amended_irr": [0.64, 0.46, 0.90],
            "williamson_2023_overall_or": [1.04, 0.81, 1.34],
            "williamson_2023_overall_rr": [0.86, 0.62, 1.19],
            "williamson_2023_lt25nmol_or": [0.78, 0.15, 3.96],
        },
    }

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")

    print("=== VESTRI CSR Reconciliation (SAS115358 / NCT01462344) ===")
    print("Randomized=6,250 | Untreated gap (both sets)=42 | Full analysis=6,208 (3,107/3,101) | Reduced=6,099 (3,052/3,047) | Removed US center=109 (55/54)")
    print("All 109 removed records fall in the zero-exacerbation category (2,842/2,792 -> 2,787/2,738; diff 55/54).")
    print("Primary NI margin: time-to-event HR = 2.675 (label rounded 2.7); CSR full & reduced HR = 1.285 [0.726-2.272], p=0.006 (NI).")
    print("Descriptive 2x2 FULL SAE (27/3107 vs 21/3101):", full_sae)
    print("Descriptive 2x2 REDUCED SAE (27/3052 vs 21/3047):", red_sae)
    print(f"\n=== ACVID 2021 (PMID 33154023 / NCT02805907) ===")
    print(f"Eligibility: < {acvid_elig_ng_ml} ng/mL = < {acvid_elig_nmol_l} nmol/L | Williamson 2023 baseline mean: 41.8 / 43.7 nmol/L")
    print("GINA 2026 PDF p.117 (printed p.116) phrasing: 'less than approximately 25-30 nmol/L' (cites Jolliffe 2017 [502] & ACVID 2021 [503]).")
    print("Williamson 2023 overall OR=1.04 [0.81-1.34], RR=0.86 [0.62-1.19]; <25 nmol/L OR=0.78 [0.15-3.96].")


if __name__ == "__main__":
    main()
