#!/usr/bin/env python3
"""Standalone offline verification of PMC10109516 (Daley et al., Academic Pediatrics 2023).

Uses Python 3 standard library only with zero external file dependencies.
Reproduces x122_checks.csv and x122_summary.json in the script's directory.
"""

import csv
import json
import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

META = {
    "pmcid": "PMC10109516",
    "pmid": "36180331",
    "doi": "10.1016/j.acap.2022.08.006",
    "year": 2023,
    "journal": "Academic Pediatrics",
    "title": (
        "Association Between Aluminum Exposure From Vaccines Before Age 24 Months "
        "and Persistent Asthma at Age 24 to 59 Months"
    ),
    "xml_sha256": "a7e814e1493be318b400e26c52a855d23d9b3ebeb1aaedcadcfcf6071e7a01fc",
    "xml_bytes": 108783,
    "checked_date": "2026-12-28",
    "pubmed_notices": [],
    "crossref_update_to": None,
    "crossref_updated_by": None,
    "funding": "Intramural CDC HHS (GrantID CC999999); Vaccine Safety Datalink contract #200-2012-53582",
    "registration_databank_list": [],
    "irb_statement": "Human subjects review board at each participating site approved the study; informed consent not required.",
    "coi_disclosure": "Authors have no conflicts of interest relevant to this article to disclose.",
    "data_access_statement": (
        "Matthew F. Daley and Liza M. Reifler had full access to all study data; "
        "no public dataset accession or repository link listed in PubMed DataBankList or article XML."
    ),
    "external_context_pmids": [
        {
            "pmid": "36180330",
            "doi": "10.1016/j.acap.2022.08.007",
            "journal": "Academic Pediatrics (2023)",
            "title": "Aluminum Adjuvants in Childhood Vaccines and Asthma Risk: What do We See?",
            "pmc": None,
            "notices": [],
        },
        {
            "pmid": "40658954",
            "doi": "10.7326/ANNALS-25-00997",
            "journal": "Annals of Internal Medicine (2025)",
            "title": "Aluminum-Adsorbed Vaccines and Chronic Diseases in Childhood: A Nationwide Cohort Study",
            "pmc": None,
            "notices": ["ErratumIn PMID:40674587 (Ann Intern Med. 2025 Oct;178(10):1527, doi:10.7326/ANNALS-25-03233)"],
        },
        {
            "pmid": "42091164",
            "doi": "10.1136/bmj-2025-088921",
            "journal": "BMJ (2026)",
            "title": "Aluminium adjuvants in vaccines and potential health effects: systematic review",
            "pmc": "PMC13147496",
            "notices": [],
        },
        {
            "pmid": "41334965",
            "doi": "10.1542/peds.2025-074874",
            "journal": "Pediatrics (2026)",
            "title": "The Role and Safety of Aluminum Adjuvants in Childhood Vaccines",
            "pmc": "PMC13366423",
            "notices": [],
        },
    ],
    "x_oembed": {
        "oembed_url": "https://publish.twitter.com/oembed?url=https%3A%2F%2Fx.com%2Fjsm2334%2Fstatus%2F2127541512124657968",
        "post_url": "https://x.com/jsm2334/status/2127541512124657968",
        "author_name": "Prof Jeffrey S Morris",
        "author_url": "https://x.com/jsm2334",
        "date": "November 30, 2026",
        "truncated_excerpt_ending": "And the asthma results from the USA paper...",
        "access_limit": "Full post body and thread replies are inaccessible without X authentication.",
    },
    "minor_notation_notes": [
        "Table 3 row 5 prints '>3.00 mg vs <3.00 mg' whereas Methods prose states '<=3.00 mg to >3.00 mg'.",
        "Table 3 row 6 prints '<1 mg or >5 mg' whereas Methods prose states '<1 mg or >=5 mg'.",
    ],
}

# Table 1 exact totals & categorical counts: (group_name, total_n, [(label, n, pct_printed), ...])
TABLE1_ECZ_N = 14337
TABLE1_NOECZ_N = 312654

TABLE1_CATS = [
    ("Sex", [("Female", 5726, 39.9, 157233, 50.3), ("Male", 8611, 60.1, 155421, 49.7)]),
    ("Birth year", [
        ("2008", 1989, 13.9, 43656, 14.0),
        ("2009", 2036, 14.2, 44476, 14.2),
        ("2010", 2075, 14.5, 44742, 14.3),
        ("2011", 2174, 15.2, 44714, 14.3),
        ("2012", 2077, 14.5, 45205, 14.5),
        ("2013", 1999, 13.9, 44888, 14.4),
        ("2014", 1987, 13.9, 44973, 14.4),
    ]),
    ("Race/ethnicity", [
        ("Non-Hispanic White", 3326, 23.2, 135081, 43.2),
        ("Non-Hispanic Black", 1492, 10.4, 15855, 5.1),
        ("Non-Hispanic Asian", 5017, 35.0, 43100, 13.8),
        ("Hispanic", 2884, 20.1, 85010, 27.2),
        ("Other", 879, 6.1, 13577, 4.3),
        ("Missing", 739, 5.2, 20031, 6.4),
    ]),
    ("Prematurity", [
        ("Term (>=37 wks)", 13518, 94.3, 289935, 92.7),
        ("Moderately preterm (32-36 wks)", 773, 5.4, 20692, 6.6),
        ("Very preterm (<32 wks)", 46, 0.3, 2027, 0.6),
    ]),
    ("PMCA complexity", [
        ("None", 12000, 83.7, 272106, 87.0),
        ("Non-complex chronic", 1711, 11.9, 29367, 9.4),
        ("Complex chronic", 626, 4.4, 11181, 3.6),
    ]),
]

TABLE1_BINARY = [
    ("Food allergy", 816, 5.7, 1457, 0.5),
    ("Early-life severe bronchiolitis", 104, 0.7, 2267, 0.7),
]

# Table 2 aHR (95% CI): (variable, cohort, n, ahr, ci_lo, ci_hi)
TABLE2_AHRS = [
    ("Vaccine-associated aluminum (per mg)", "eczema", 14337, 1.26, 1.07, 1.49),
    ("Vaccine-associated aluminum (per mg)", "no_eczema", 312654, 1.19, 1.14, 1.25),
    ("Male sex (ref Female)", "eczema", 14337, 1.30, 1.13, 1.50),
    ("Male sex (ref Female)", "no_eczema", 312654, 1.40, 1.33, 1.47),
    ("Non-Hispanic Black (ref White)", "eczema", 14337, 1.37, 1.07, 1.76),
    ("Non-Hispanic Black (ref White)", "no_eczema", 312654, 1.81, 1.65, 1.99),
    ("Non-Hispanic Asian (ref White)", "eczema", 14337, 0.93, 0.77, 1.13),
    ("Non-Hispanic Asian (ref White)", "no_eczema", 312654, 1.09, 1.01, 1.18),
    ("Hispanic (ref White)", "eczema", 14337, 1.00, 0.81, 1.24),
    ("Hispanic (ref White)", "no_eczema", 312654, 1.18, 1.11, 1.26),
    ("Other race/eth (ref White)", "eczema", 14337, 1.33, 1.00, 1.78),
    ("Other race/eth (ref White)", "no_eczema", 312654, 1.15, 1.02, 1.29),
    ("Missing race/eth (ref White)", "eczema", 14337, 0.82, 0.55, 1.21),
    ("Missing race/eth (ref White)", "no_eczema", 312654, 1.04, 0.92, 1.17),
    ("Moderately preterm (ref Term)", "eczema", 14337, 1.32, 1.02, 1.72),
    ("Moderately preterm (ref Term)", "no_eczema", 312654, 1.34, 1.24, 1.46),
    ("Very preterm (ref Term)", "eczema", 14337, 1.88, 0.82, 4.30),
    ("Very preterm (ref Term)", "no_eczema", 312654, 1.68, 1.39, 2.03),
    ("PMCA non-complex (ref None)", "eczema", 14337, 0.96, 0.78, 1.18),
    ("PMCA non-complex (ref None)", "no_eczema", 312654, 1.05, 0.97, 1.13),
    ("PMCA complex (ref None)", "eczema", 14337, 0.62, 0.44, 0.88),
    ("PMCA complex (ref None)", "no_eczema", 312654, 0.67, 0.59, 0.77),
    ("Food allergy", "eczema", 14337, 2.40, 1.97, 2.93),
    ("Food allergy", "no_eczema", 312654, 4.32, 3.66, 5.10),
    ("Early-life severe bronchiolitis", "eczema", 14337, 1.70, 0.95, 3.04),
    ("Early-life severe bronchiolitis", "no_eczema", 312654, 1.40, 1.16, 1.71),
    ("Outpatient visits (non-well, non-ED)", "eczema", 14337, 1.02, 1.02, 1.03),
    ("Outpatient visits (non-well, non-ED)", "no_eczema", 312654, 1.03, 1.03, 1.03),
    ("ED visits", "eczema", 14337, 1.17, 1.12, 1.21),
    ("ED visits", "no_eczema", 312654, 1.16, 1.14, 1.18),
]

# Table 3 primary, secondary, and negative control outcomes.
TABLE3_AHRS = [
    ("Primary: continuous Al (per mg)", "eczema", 14337, 1.26, 1.07, 1.49),
    ("Primary: continuous Al (per mg)", "no_eczema", 312654, 1.19, 1.14, 1.25),
    ("Secondary: dichotomous (>3.00 vs <3.00 mg)", "eczema", 14337, 1.61, 1.04, 2.48),
    ("Secondary: dichotomous (>3.00 vs <3.00 mg)", "no_eczema", 312654, 1.36, 1.21, 1.53),
    ("Secondary: excl extremes (<1 or >5 mg)", "eczema", 14225, 1.27, 1.05, 1.53),
    ("Secondary: excl extremes (<1 or >5 mg)", "no_eczema", 307891, 1.18, 1.11, 1.26),
    ("Secondary: fully vaccinated, no delays", "eczema", 9477, 1.08, 0.82, 1.43),
    ("Secondary: fully vaccinated, no delays", "no_eczema", 188593, 1.12, 1.01, 1.24),
    ("Secondary: breast-feeding data available", "eczema", 1913, 1.38, 0.53, 3.60),
    ("Secondary: breast-feeding data available", "no_eczema", 42909, 1.26, 0.99, 1.61),
    ("Secondary: persistent asthma 36-59 mos.", "eczema", 12967, 1.22, 1.01, 1.47),
    ("Secondary: persistent asthma 36-59 mos.", "no_eczema", 280205, 1.15, 1.09, 1.22),
    ("Negative control: all-cause injury 24-59 mos.", "eczema", 13804, 1.03, 0.94, 1.14),
    ("Negative control: all-cause injury 24-59 mos.", "no_eczema", 298276, 1.01, 0.99, 1.03),
]


def log_sym_check(ahr, lo, hi, half=0.005):
    """Check whether (ahr, lo, hi) is consistent with a log-symmetric Wald CI under 2-dp rounding."""
    if not (lo <= ahr <= hi and lo > 0):
        return False, float("nan"), float("nan")
    geom_lo = math.sqrt(max(1e-9, lo - half) * max(1e-9, hi - half))
    geom_hi = math.sqrt((lo + half) * (hi + half))
    geom_mid = math.sqrt(lo * hi)
    ok = (geom_lo - half) <= ahr <= (geom_hi + half)
    return ok, geom_mid, abs(ahr - geom_mid)


def main():
    checks = []
    t1_sum_ok = t1_sum_total = 0
    t1_pct_ok = t1_pct_total = 0

    for cat, items in TABLE1_CATS:
        ecz_sum = sum(x[1] for x in items)
        noecz_sum = sum(x[3] for x in items)
        for cohort, s, expected in [("eczema", ecz_sum, TABLE1_ECZ_N), ("no_eczema", noecz_sum, TABLE1_NOECZ_N)]:
            t1_sum_total += 1
            ok = (s == expected)
            t1_sum_ok += int(ok)
            checks.append({
                "table": "Table 1",
                "check_type": "sum_check",
                "item": f"{cat} ({cohort})",
                "cohort": cohort,
                "printed": f"expected={expected}",
                "computed": f"sum={s}",
                "diff": str(s - expected),
                "pass": "true" if ok else "false",
            })
        for lbl, ne, pe, nn, pn in items:
            for cohort, n_val, denom, p_val in [("eczema", ne, TABLE1_ECZ_N, pe), ("no_eczema", nn, TABLE1_NOECZ_N, pn)]:
                t1_pct_total += 1
                calc = n_val / denom * 100.0
                diff = abs(calc - p_val)
                ok = diff <= 0.055
                t1_pct_ok += int(ok)
                checks.append({
                    "table": "Table 1",
                    "check_type": "percent_check",
                    "item": f"{cat}: {lbl}",
                    "cohort": cohort,
                    "printed": f"{n_val}/{denom} ({p_val:.1f}%)",
                    "computed": f"{calc:.2f}%",
                    "diff": f"{calc - p_val:+.2f} pp",
                    "pass": "true" if ok else "false",
                })

    for lbl, ne, pe, nn, pn in TABLE1_BINARY:
        for cohort, n_val, denom, p_val in [("eczema", ne, TABLE1_ECZ_N, pe), ("no_eczema", nn, TABLE1_NOECZ_N, pn)]:
            t1_pct_total += 1
            calc = n_val / denom * 100.0
            diff = abs(calc - p_val)
            ok = diff <= 0.055
            t1_pct_ok += int(ok)
            checks.append({
                "table": "Table 1",
                "check_type": "percent_check",
                "item": f"Binary: {lbl}",
                "cohort": cohort,
                "printed": f"{n_val}/{denom} ({p_val:.1f}%)",
                "computed": f"{calc:.2f}%",
                "diff": f"{calc - p_val:+.2f} pp",
                "pass": "true" if ok else "false",
            })

    t2_ok = t2_total = 0
    for var, cohort, n_val, ahr, lo, hi in TABLE2_AHRS:
        t2_total += 1
        ok, gmid, gdiff = log_sym_check(ahr, lo, hi)
        t2_ok += int(ok)
        checks.append({
            "table": "Table 2",
            "check_type": "ahr_ci_symmetry",
            "item": f"{var} (n={n_val})",
            "cohort": cohort,
            "printed": f"{ahr:.2f} ({lo:.2f}, {hi:.2f})",
            "computed": f"geom_mid={gmid:.3f}",
            "diff": f"{ahr - gmid:+.3f}",
            "pass": "true" if ok else "false",
        })

    t3_ok = t3_total = 0
    for var, cohort, n_val, ahr, lo, hi in TABLE3_AHRS:
        t3_total += 1
        ok, gmid, gdiff = log_sym_check(ahr, lo, hi)
        t3_ok += int(ok)
        checks.append({
            "table": "Table 3",
            "check_type": "ahr_ci_symmetry",
            "item": f"{var} (n={n_val})",
            "cohort": cohort,
            "printed": f"{ahr:.2f} ({lo:.2f}, {hi:.2f})",
            "computed": f"geom_mid={gmid:.3f}",
            "diff": f"{ahr - gmid:+.3f}",
            "pass": "true" if ok else "false",
        })

    csv_path = OUT_DIR / "x122_checks.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(checks[0].keys()))
        w.writeheader()
        w.writerows(checks)

    summary = {
        **META,
        "cohort_totals": {
            "total": TABLE1_ECZ_N + TABLE1_NOECZ_N,
            "eczema": TABLE1_ECZ_N,
            "no_eczema": TABLE1_NOECZ_N,
        },
        "verification_counts": {
            "total_checks": len(checks),
            "table1_sum_checks": f"{t1_sum_ok}/{t1_sum_total}",
            "table1_percent_checks": f"{t1_pct_ok}/{t1_pct_total}",
            "table2_ahr_ci_checks": f"{t2_ok}/{t2_total}",
            "table3_ahr_ci_checks": f"{t3_ok}/{t3_total}",
            "all_checks_pass": all(c["pass"] == "true" for c in checks),
        },
        "conclusion": (
            "No independently supportable internal numerical or table-integrity error found in "
            "PMC10109516 Tables 1-3 beyond minor notation slips (< vs <=, > vs >= in Table 3) and "
            "ordinary observational-study limitations acknowledged by the authors."
        ),
    }
    json_path = OUT_DIR / "x122_summary.json"
    json_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {csv_path.name} ({len(checks)} checks) and {json_path.name}")
    print("Verification:", json.dumps(summary["verification_counts"]))


if __name__ == "__main__":
    main()
