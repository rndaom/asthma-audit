#!/usr/bin/env python3
"""Independent arithmetic replication for PMC8569023 and PMC9523419.

Standalone Python 3 standard-library script. Writes three CSV files into the
same directory as this script (zero dependency on scratch/ or network):
  - pmc8569023_checks.csv
  - pmc9523419_checks.csv
  - citations_audit.csv

All inputs are transcribed verbatim from primary PMC OA S3 XML, cached
supplementary .xls workbooks (read statically via static_cells.py), and NCBI
PubMed E-utilities records retrieved on 2026-12-28.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
Z975 = 1.959963984540054
ACCESS_DATE = "2026-12-28"


def wald_hr_p(hr: float, lo: float, hi: float) -> tuple[float, float, float, float]:
    """Return (geom_mean_ci, se_log, z, two_sided_wald_p)."""
    geom = math.sqrt(lo * hi)
    se = (math.log(hi) - math.log(lo)) / (2.0 * Z975)
    z = math.log(hr) / se
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return geom, se, z, p


def woolf_or(a: int, b: int, c: int, d: int) -> tuple[float, float, float, float]:
    """Return (or_val, ci_lo, ci_hi, two_sided_wald_p) for 2x2 table [[a,b],[c,d]]."""
    or_v = (a * d) / (b * c)
    se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
    lo = math.exp(math.log(or_v) - Z975 * se)
    hi = math.exp(math.log(or_v) + Z975 * se)
    z = math.log(or_v) / se
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return or_v, lo, hi, p


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Exact two-sided Fisher test probability for 2x2 table [[a,b],[c,d]]."""
    n1, n2, k, n = a + b, c + d, a + c, a + b + c + d

    def pmf(x: int) -> float:
        return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(n, k)

    p0 = pmf(a)
    lo_x, hi_x = max(0, k - n2), min(n1, k)
    return sum(pmf(x) for x in range(lo_x, hi_x + 1) if pmf(x) <= p0 + 1e-12)


def write_csv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def build_pmc8569023() -> list[list[object]]:
    # All rows from s005.xls (Model 1 + Model 2) + key Table 4 comparisons + s004/Table1/s003 reconciliations
    rows: list[list[object]] = []

    cox_items = [
        # (check_id, source_file, cell_or_row, outcome, variable, hr, lo, hi, rep_p, status, note)
        ("K856-01", "s005.xls", "R11C5-C6", "All-cause mortality", "Previous cerebrovascular disease (Model 1; printed 'Previous CVD', fn: CVD=cerebrovascular disease)",
         0.35, 1.03, 1.76, "0.027", "major_direction_and_ci_error",
         "Point estimate 0.35 lies outside 95% CI [1.03-1.76] and reverses direction; repeated verbatim in main Results prose ('previous cerebrovascular disease ... lower risk for all-cause mortality'). Substituting 1.35 gives Wald P=0.0281 (geom mean 1.346) vs P=1.58e-14 for 0.35; same-test Wald duality cannot reconcile 0.35 with [1.03-1.76]."),
        ("K856-02", "s005.xls", "R11C3-C4", "Respiratory mortality", "Previous cerebrovascular disease (Model 1; printed 'Previous CVD')",
         0.94, 0.38, 2.29, "0.895", "consistent",
         "Adjacent cause-specific model shows null respiratory mortality HR for previous cerebrovascular disease; no dedicated cardiovascular-mortality Cox model is reported in the article."),
        ("K856-03", "s005.xls", "R12C5-C6", "All-cause mortality", "CHF (Model 1)",
         1.66, 1.23, 2.24, "<0.001", "consistent",
         "Consistent direction and magnitude (Wald P=0.000919 < 0.001)."),
        ("K856-04", "s005.xls", "R13C5-C6", "All-cause mortality", "Bronchiectasis (Model 1)",
         1.17, 0.93, 1.47, "0.157", "consistent",
         "Matches main Table 4 all-cause bronchiectasis HR 1.17 (0.67-2.04) directionally; tighter CI in separate-comorbidity model."),
        ("K856-05", "s005.xls", "R13C3-C4", "Respiratory mortality", "Bronchiectasis (Model 1)",
         0.71, 0.31, 1.61, "0.417", "consistent",
         "Null respiratory mortality association in bronchiectasis overlap."),
        ("K856-06", "s005.xls", "R19C3-C4", "Respiratory mortality", "Underweight (Model 2*)",
         1.89, 0.57, 6.21, "<0.001", "wald_p_value_discordance",
         "Same-test Wald P=0.2961 vs printed '< 0.001'. Conditional cross-model comparison: main Table 4 Model 2* (CCI-adjusted) prints pairwise Underweight respiratory aHR 1.81 (0.55-5.88), P=0.322 (Wald P=0.3263). Cause of printed '< 0.001' is unconfirmed from published summary tables alone."),
        ("K856-07", "s005.xls", "R19C5-C6", "All-cause mortality", "Underweight (Model 2*)",
         1.78, 1.16, 2.72, "<0.001", "wald_p_value_discordance",
         "Same-test Wald P=0.00800 vs printed '< 0.001'. Conditional cross-model comparison: main Table 4 Model 2* (CCI-adjusted) prints pairwise Underweight all-cause aHR 1.77 (1.16-2.70), P=0.007 (Wald P=0.00807). Cause of printed '< 0.001' is unconfirmed from published summary tables alone."),
        ("K856-08", "Table 4 (XML)", "Model 2* Resp", "Respiratory mortality", "Underweight (Model 2*, CCI-adj)",
         1.81, 0.55, 5.88, "0.322", "consistent_comparator",
         "Direct pairwise comparator to s005.xls R19C3-C4; Wald P=0.3263 agrees with printed P=0.322."),
        ("K856-09", "Table 4 (XML)", "Model 2* AllC", "All-cause mortality", "Underweight (Model 2*, CCI-adj)",
         1.77, 1.16, 2.70, "0.007", "consistent_comparator",
         "Direct pairwise comparator to s005.xls R19C5-C6; Wald P=0.00807 agrees with printed P=0.007."),
        ("K856-10", "s005.xls", "R14C5-C6", "All-cause mortality", "Moderate-severe liver disease (Model 1)",
         2.35, 1.30, 4.25, "<0.001", "minor_p_threshold_gap",
         "Wald P=0.00469 vs printed '< 0.001'; sparse exposure (n=30 total, 0 in BRC), where LRT/score/profile-CI can diverge modestly from Wald P."),
        ("K856-11", "s005.xls", "R17C5-C6", "All-cause mortality", "Acute exacerbation within 1 yr (Model 1)",
         1.56, 1.17, 2.07, "<0.001", "minor_p_threshold_gap",
         "Wald P=0.00225 vs printed '< 0.001' (Table 4 prints aHR 1.60 [1.20-2.12], P=0.001)."),
        ("K856-12", "s005.xls", "R6C3-C4", "Respiratory mortality", "Men (Model 1)",
         3.01, 1.52, 5.94, "<0.001", "minor_p_threshold_gap",
         "Wald P=0.00153 vs printed '< 0.001' (Table 4 prints aHR 3.02 [1.54-5.90], P=0.001)."),
        ("K856-13", "s005.xls", "R8C5-C6", "All-cause mortality", "Obesity (Model 1)",
         0.80, 0.66, 0.97, "0.027", "consistent",
         "Consistent with Table 4 obesity aHR 0.80 (0.66-0.98), P=0.032."),
        ("K856-14", "s005.xls", "R9C5-C6", "All-cause mortality", "Previous MI (Model 1)",
         0.78, 0.38, 1.60, "0.505", "consistent",
         "Null previous MI association (Table 1: 73 total [0.9%]; sparse events)."),
    ]
    for cid, src, cell, outc, var, hr, lo, hi, rep_p, status, note in cox_items:
        gm, _se, z, pw = wald_hr_p(hr, lo, hi)
        rows.append([
            cid, "PMC8569023", src, cell, outc, var,
            f"{hr:.2f} ({lo:.2f}-{hi:.2f})", rep_p,
            f"{gm:.3f}", f"{z:.4f}", f"{pw:.5g}",
            status, note,
        ])

    # Count / cohort reconciliation rows (1-patient shift across Table 1, Table 2, s003, s004)
    count_items = [
        ("K856-15", "s004.xls", "R3C5 vs R4-R6/R7-R9", "Period 1 BRC count", "Header vs severity & MPR sums",
         "header=141; strata=142 (112+29+1 & 85+28+29)", "NA", "NA", "NA", "NA",
         "minor_count_mismatch",
         "Aggregate marginal difference only: 141 + 7,892 = 8,033 vs 142 + 7,892 = 8,034 (total header R3C4 prints 8,034). No individual-level profile is inferred from marginal sums."),
        ("K856-16", "Table 1 vs s003.xls", "Baseline total", "Asthma cohort N", "Table 1 vs s003.xls / Table 2 / s004",
         "Table 1=8,033 (BRC 141); s003=8,034", "NA", "NA", "NA", "NA",
         "minor_count_mismatch",
         "Aggregate marginal differences only (+1 in s003.xls vs Table 1: Normal BMI 2,597 vs 2,596; Men 3,446 vs 3,445; CCI 1 2,352 vs 2,351). No individual-level attributes are inferred from marginal table differences."),
        ("K856-17", "Table 2 / Results (XML)", "ICU care & Death", "Clinical outcomes", "Truncation & death denominators",
         "471/8,034 (5.8%); 13/141 (9.1%); ICU 12/8,034 (0.0%); Death 55 (0.6%)", "NA", "NA", "NA", "NA",
         "note_formatting_and_definition",
         "Downward 1-decimal truncation pattern: 471/8,034=5.863%->5.8%, 55/8,034=0.685%->0.6%, 54/7,892=0.684%->0.6%, 481/8,034=5.987%->5.9%, 13/142=9.155%->9.1% (vs 13/141=9.220%), 12/8,034=0.149% would give 0.1% by rounding or truncation, yet Table 2 prints 0.0%. Table 2 'Death 55' differs from follow-up '471', reflecting distinct definitions."),
    ]
    for cid, src, cell, outc, var, rep_est, rep_p, gm, z, pw, status, note in count_items:
        rows.append([cid, "PMC8569023", src, cell, outc, var, rep_est, rep_p, gm, z, pw, status, note])
    return rows


def build_pmc9523419() -> list[list[object]]:
    rows: list[list[object]] = []

    # 1. s002.xls Current AR (338/906 vs 328/906) + header sum 508 vs 498
    rows.append([
        "K952-01", "PMC9523419", "s002.xls", "R14C3", "Current AR", "No AD (reference)",
        "338/906 (36.2)", f"{338 / 906 * 100:.2f}%", "328/906 (36.20%)", "NA",
        "NA", "NA", "major_numerator_mismatch",
        "s002.xls prints 338/906 (37.31% actual), while main Table 4 prints 328/906 (36.20% exact). Both s002.xls R13 and Table 4 header print 508/1,229 (41.3%), which equals 338+53+70+47=508 (with 328 the sum is 498/1,229=40.5%, diff=+10).",
    ])

    # s002.xls 3 crude ORs tested against 328/906 vs 338/906
    for idx, (lbl, ev, tot, rep_str) in enumerate([
        ("Early-onset persistent", 53, 90, "2.52 (1.62-3.92)"),
        ("Early-onset remitting", 70, 142, "1.71 (1.20-2.45)"),
        ("Late-onset", 47, 91, "1.88 (1.22-2.90)"),
    ], 2):
        o328, l328, h328, p328 = woolf_or(ev, tot - ev, 328, 906 - 328)
        o338, l338, h338, _ = woolf_or(ev, tot - ev, 338, 906 - 338)
        pf = fisher_two_sided(ev, tot - ev, 328, 906 - 328)
        rows.append([
            f"K952-{idx:02d}", "PMC9523419", "s002.xls", f"R{13+idx}C4", "Current AR", f"{lbl} vs No AD",
            rep_str, f"{ev/tot*100:.1f}%",
            f"ref=328: {o328:.2f} ({l328:.2f}-{h328:.2f})",
            f"ref=338: {o338:.2f} ({l338:.2f}-{h338:.2f})",
            f"{p328:.4g}", f"{pf:.4g}",
            "proves_328_reference",
            "Woolf 2x2 OR matches printed estimate exactly under ref=328/906, NOT 338/906 (supports 328 as underlying analyzed count and 508 header as +10 sum carry-over).",
        ])

    # Main Table 4 6 crude ORs tested against 328/906 vs 338/906
    t4_specs = [
        ("EOP w/ FA", 12, 15, "7.05 (1.98-25.16)"),
        ("EOP w/o FA", 41, 75, "2.13 (1.32-3.42)"),
        ("EOR w/ FA", 4, 8, "1.76 (0.44-7.09)"),
        ("EOR w/o FA", 66, 134, "1.71 (1.19-2.46)"),
        ("Late w/ FA", 4, 6, "3.52 (0.64-19.35)"),
        ("Late w/o FA", 43, 85, "1.80 (1.16-2.82)"),
    ]
    for idx, (lbl, ev, tot, rep_str) in enumerate(t4_specs, 5):
        o328, l328, h328, p328 = woolf_or(ev, tot - ev, 328, 906 - 328)
        o338, l338, h338, _ = woolf_or(ev, tot - ev, 338, 906 - 338)
        pf = fisher_two_sided(ev, tot - ev, 328, 906 - 328)
        rows.append([
            f"K952-{idx:02d}", "PMC9523419", "Table 4 (XML)", f"Current AR {lbl}", "Current AR", f"{lbl} vs No AD",
            rep_str, f"{ev/tot*100:.1f}%",
            f"ref=328: {o328:.2f} ({l328:.2f}-{h328:.2f})",
            f"ref=338: {o338:.2f} ({l338:.2f}-{h338:.2f})",
            f"{p328:.4g}", f"{pf:.4g}",
            "proves_328_reference",
            "Main Table 4 crude OR agrees with ref=328/906 (all 6 rows match to +/-0.01), contradicting s002.xls 338/906 and Table 4 header 508/1,229 (sum with 328 is 498/1,229=40.5%).",
        ])

    # s002.xls R7C4 double-hyphen typo (26/106 vs 220/1,085)
    ov, ol, oh, op = woolf_or(26, 80, 220, 865)
    pf = fisher_two_sided(26, 80, 220, 865)
    rows.append([
        "K952-11", "PMC9523419", "s002.xls", "R7C4", "Bronchiolitis <3 yr", "Late-onset vs No AD",
        "1.29 (0.81--2.06)", "24.5%",
        f"Woolf: {ov:.2f} ({ol:.2f}-{oh:.2f})", "double-hyphen typography",
        f"{op:.4g}", f"{pf:.4g}",
        "minor_typography_and_rounding",
        "Double hyphen '0.81--2.06' typo; Woolf 2x2 OR 1.28 (0.80-2.04) differs by 0.01-0.02 from printed 1.29 (0.81-2.06), consistent with logistic/rounding tolerance; null conclusion unchanged (Fisher P=0.315).",
    ])

    # s006.xls item 520 Molds 9/419 (2.3%) -> 2.15%; ORs match 9/419 (header 13/594 = 9+1+1+2 exact!)
    rows.append([
        "K952-12", "PMC9523419", "s006.xls", "R14C3", "SPT Molds", "No AD (reference)",
        "9/419 (2.3)", "2.15%",
        "header 13/594 = 9+1+1+2 exact", "10/419 = 2.39% (fails ORs)",
        "NA", "NA",
        "minor_pct_typo",
        "9/419 = 2.148% (prints 2.3%, +0.15 pp). Numerator 9 is confirmed exact by both header sum 9+1+1+2=13/594 (2.2%) and crude ORs (EOP 0.91, EOR 0.60, Late 2.02 vs 0.82, 0.54, 1.82 at 10/419).",
    ])
    for idx, (lbl, ev, tot, rep_str) in enumerate([
        ("EOP", 1, 51, "0.91 (0.11-7.34)"),
        ("EOR", 1, 77, "0.60 (0.08-4.80)"),
        ("Late", 2, 47, "2.03 (0.42-9.66)"),
    ], 13):
        o9, l9, h9, p9 = woolf_or(ev, tot - ev, 9, 410)
        o10, l10, h10, _ = woolf_or(ev, tot - ev, 10, 409)
        pf = fisher_two_sided(ev, tot - ev, 9, 410)
        rows.append([
            f"K952-{idx:02d}", "PMC9523419", "s006.xls", f"R{idx+2}C4", "SPT Molds", f"{lbl} vs No AD",
            rep_str, f"{ev/tot*100:.1f}%",
            f"ref=9: {o9:.2f} ({l9:.2f}-{h9:.2f})",
            f"ref=10: {o10:.2f} ({l10:.2f}-{h10:.2f})",
            f"{p9:.4g}", f"{pf:.4g}",
            "proves_9_reference",
            "Woolf 2x2 OR matches ref=9/419 (not 10/419), confirming numerator 9 is exact and 2.3% is a minor percentage slip.",
        ])

    # Clinical-relevance note for header +10 carryover & primary conclusions
    rows.append([
        "K952-16", "PMC9523419", "Table 4 / s002.xls", "R13C3", "Current AR total", "Sum check (all groups)",
        "508/1,229 (41.3%)", "40.52% (with 328)",
        "328+53+70+47 = 498", "338+53+70+47 = 508",
        "NA", "NA",
        "header_plus10_carryover",
        "Header denominator 1,229 matches exact sum 906+15+75+8+134+6+85=1,229, while numerator 508 matches 338 rather than OR-confirmed 328 (498/1,229=40.5%). Does not alter Table 4 significance conclusions (EOP vs No AD Fisher P=3.58e-5).",
    ])
    return rows


def build_citations() -> list[list[object]]:
    # All 14 PubMed-indexed citing papers (7 for PMC8569023, 7 for PMC9523419) retrieved via NCBI elink on 2026-12-28
    # OpenAlex counts: PMC8569023=13 total (6 non-PubMed/PMC not individually inspected); PMC9523419=14 total (7 non-PubMed/PMC not individually inspected)
    return [
        # PMC8569023 (7/7 full-text PMC OA S3 XML checked)
        ["CIT-01", "PMC8569023", "42591262", "PMC13461461", "10.3389/fcvm.2026.1875022", "2026", "Front Cardiovasc Med",
         "S3 XML HTTP 200 (134.9 KB)", "B27 (2x)", "NO",
         "Cites for higher exacerbation risk and disease severity in asthma-bronchiectasis overlap; does NOT repeat aHR 0.35 [1.03-1.76] or R19 Underweight P<0.001."],
        ["CIT-02", "PMC8569023", "40204505", "PMC11982639", "10.4168/aair.2025.17.2.196", "2025", "Allergy Asthma Immunol Res",
         "S3 XML HTTP 200 (142.1 KB)", "B25 (1x)", "NO",
         "Cites only for CCI comorbidity index definition; does NOT repeat mortality aHR 0.35 [1.03-1.76]."],
        ["CIT-03", "PMC8569023", "39654221", "PMC11630948", "10.1097/MD.0000000000040824", "2024", "Medicine (Baltimore)",
         "S3 XML HTTP 200 (72.5 KB)", "R2 (1x)", "NO",
         "Introductory bronchiectasis background citation only; does NOT repeat mortality aHR 0.35."],
        ["CIT-04", "PMC8569023", "38910286", "PMC11199153", "10.4168/aair.2024.16.3.291", "2024", "Allergy Asthma Immunol Res",
         "S3 XML HTTP 200 (86.4 KB)", "B9 (4x)", "NO",
         "Cites for Korean bronchiectasis prevalence in asthma (1.7%-37.6%); does NOT repeat mortality aHR 0.35."],
        ["CIT-05", "PMC8569023", "38432980", "PMC11781935", "10.2169/internalmedicine.3353-23", "2025", "Intern Med",
         "S3 XML HTTP 200 (68.9 KB)", "B28 (1x)", "NO",
         "Cites for prevalence of bronchiectasis in asthma/COPD; does NOT repeat mortality aHR 0.35."],
        ["CIT-06", "PMC8569023", "36693360", "PMC9880300", "10.4168/aair.2023.15.1.83", "2023", "Allergy Asthma Immunol Res",
         "S3 XML HTTP 200 (118.9 KB)", "B11 (2x)", "NO",
         "Cites for asthma-bronchiectasis prevalence (14%-37% COPD) and exacerbation risk; does NOT repeat mortality aHR 0.35."],
        ["CIT-07", "PMC8569023", "34913278", "PMC8688373", "10.3349/ymj.2022.63.1.1", "2022", "Yonsei Med J",
         "S3 XML HTTP 200 (116.8 KB)", "B4 (1x)", "NO",
         "Cites bronchiectasis as a respiratory comorbidity in asthma; does NOT repeat mortality aHR 0.35."],

        # PMC9523419 (5/7 full-text PMC OA S3 XML checked; 2 non-PMC PubMed metadata only)
        ["CIT-08", "PMC9523419", "42630413", "PMC13493610", "10.3389/fimmu.2026.1864351", "2026", "Front Immunol",
         "S3 XML HTTP 200 (223.5 KB)", "B21 (2x)", "NO",
         "Summarizes qualitative finding that AD with coexisting early-life FA is associated with AR in schoolchildren; does NOT repeat 338/906, 508/1,229, 0.81--2.06, or 9/419 (2.3%)."],
        ["CIT-09", "PMC9523419", "41430750", "PMC12722775", "10.3346/jkms.2025.40.e325", "2025", "J Korean Med Sci",
         "S3 XML HTTP 200 (94.5 KB)", "B34 (1x)", "NO",
         "Background citation on FA influencing AD persistence/atopic march; does NOT repeat flagged counts."],
        ["CIT-10", "PMC9523419", "40736778", "PMC12318800", "10.4168/aair.2025.17.4.505", "2025", "Allergy Asthma Immunol Res",
         "S3 XML HTTP 200 (133.8 KB)", "B25 (1x)", "NO",
         "General citation on AD/asthma/AR trajectories; does NOT repeat flagged counts."],
        ["CIT-11", "PMC9523419", "39728083", "PMC11677713", "10.3390/jpm14121171", "2024", "J Pers Med",
         "S3 XML HTTP 200 (168.0 KB)", "B32 (1x)", "NO",
         "General cohort literature citation; does NOT repeat flagged counts."],
        ["CIT-12", "PMC9523419", "38435726", "PMC10906528", "10.1016/j.waojou.2024.100883", "2024", "World Allergy Organ J",
         "S3 XML HTTP 200 (102.2 KB)", "bib26 (1x)", "NO",
         "Cites family history as a risk factor for FA/allergic diseases; does NOT repeat flagged counts."],
        ["CIT-13", "PMC9523419", "42864400", "", "10.1038/s41390-026-05553-9", "2026", "Pediatr Res",
         "PubMed abstract only (no PMCID)", "unverified_in_body", "UNVERIFIED",
         "Paywalled/non-PMC record; abstract does not mention 338/906, 508/1,229, or 9/419."],
        ["CIT-14", "PMC9523419", "41770295", "", "10.1007/s12016-025-09128-0", "2026", "Clin Rev Allergy Immunol",
         "PubMed abstract only (no PMCID)", "unverified_in_body", "UNVERIFIED",
         "Paywalled/non-PMC record; abstract does not mention 338/906, 508/1,229, or 9/419."],
    ]


def main() -> None:
    write_csv(
        OUT_DIR / "pmc8569023_checks.csv",
        ["check_id", "pmcid", "source_file", "cell_or_row", "outcome", "variable",
         "reported_estimate", "reported_p", "ci_geom_mean", "wald_z", "wald_p",
         "status", "notes"],
        build_pmc8569023(),
    )
    write_csv(
        OUT_DIR / "pmc9523419_checks.csv",
        ["check_id", "pmcid", "source_file", "cell_or_row", "outcome", "variable",
         "reported_estimate", "actual_pct_or_sum", "check_ref_primary", "check_ref_alt",
         "wald_p", "fisher_p", "status", "notes"],
        build_pmc9523419(),
    )
    write_csv(
        OUT_DIR / "citations_audit.csv",
        ["cite_id", "target_pmcid", "citing_pmid", "citing_pmcid", "citing_doi",
         "pub_year", "journal", "access_status", "ref_tag_and_hits",
         "repeats_flagged_claim", "citation_context_note"],
        build_citations(),
    )
    print(f"Wrote 3 CSVs cleanly to {OUT_DIR}")


if __name__ == "__main__":
    main()
