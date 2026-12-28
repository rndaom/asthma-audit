#!/usr/bin/env python3
"""Self-contained dupilumab overlap and identical-row provenance audit for
PMC12162592 Fig 2 (doi:10.3389/fmed.2025.1573596, PMID 40520782).

Pure Python 3 stdlib; zero external or cache dependencies.
Focuses strictly on primary-trial overlap, patient-instance proxies vs.
endpoint/subgroup counts, effect-row and reference-level CCA (Pieper et al.
2014, scenario-only), pairwise Jaccard / Szymkiewicz-Simpson similarity, and
provenance of identical (logRR, SE) and identical logRR rows.
Does NOT recompute pooled umbrella effects.

Outputs:
- dupilumab_trial_matrix.csv
- identical_rows_audit.csv
"""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Complete 27-row Fig 2 inventory read from PMC12162592 fmed-12-1573596-g002.jpg
# (row_id, study_label, drug_class, log_rr, se_log_rr, rr, ci_lo, ci_high, weight_pct, assigned_ref)
FIG2_ROWS = [
    ("F2-01", "Zhuo Fu (2020)",                       "Omalizumab",                    -0.5108, 0.0844, 0.60, 0.51, 0.71, 4.3, "Ref21"),
    ("F2-02", "Tianwen Lai (2015)",                   "Omalizumab",                    -0.4620, 0.0651, 0.63, 0.55, 0.71, 4.9, "Ref22"),
    ("F2-03", "Dandan Lang (2023)",                   "Omalizumab",                    -0.6539, 0.1528, 0.52, 0.39, 0.71, 2.6, "Ref23"),
    ("F2-04", "Gustavo J. Rodrigo (2015)",            "Omalizumab",                    -0.3711, 0.0777, 0.69, 0.59, 0.80, 4.5, "Ref24"),
    ("F2-05", "Ioana Agache (2020O)a",                "Omalizumab",                    -0.5798, 0.1671, 0.56, 0.40, 0.77, 2.3, "Ref26"),
    ("F2-06", "Ioana Agache (2020O)b",                "Omalizumab",                    -0.5798, 0.1090, 0.56, 0.45, 0.69, 3.6, "Ref27"),
    ("F2-07", "Christos Kyriakopoulos (2024O)",       "Omalizumab",                    -0.4780, 0.0817, 0.62, 0.53, 0.73, 4.4, "Ref30"),
    ("F2-08", "Xiaofeng Xiong (2019)",                "Dupilumab",                     -0.3147, 0.0420, 0.73, 0.67, 0.79, 5.6, "Ref18"),
    ("F2-09", "Yazan Zayed (2018)",                   "Dupilumab",                     -0.8210, 0.1153, 0.44, 0.35, 0.55, 3.5, "Ref19"),
    ("F2-10", "Jonghoo Lee (2022D)",                  "Dupilumab",                     -0.7765, 0.1057, 0.46, 0.37, 0.56, 3.7, "Ref25"),
    ("F2-11", "Ioana Agache (2020D)a",                "Dupilumab",                     -0.8210, 0.1561, 0.44, 0.32, 0.59, 2.5, "Ref26"),
    ("F2-12", "Ioana Agache (2020D)b",                "Dupilumab",                     -0.5447, 0.1123, 0.58, 0.47, 0.73, 3.5, "Ref27"),
    ("F2-13", "Ioana Agache (2020D)c",                "Dupilumab",                     -0.6733, 0.0691, 0.51, 0.45, 0.59, 4.8, "Ref28"),
    ("F2-14", "Christos Kyriakopoulos (2024D)",       "Dupilumab",                     -0.8210, 0.1646, 0.44, 0.32, 0.61, 2.4, "Ref30"),
    ("F2-15", "Baoping Tian (2017)",                  "Benralizumab",                  -0.4620, 0.0968, 0.63, 0.52, 0.76, 4.0, "Ref15"),
    ("F2-16", "Ting Liu (2017)",                      "Benralizumab",                  -0.5276, 0.0684, 0.59, 0.52, 0.68, 4.8, "Ref16"),
    ("F2-17", "Jinfeng Li (2019)",                    "Unassigned_in_Fig2_likely_Res", -0.4620, 0.0851, 0.63, 0.53, 0.74, 4.3, "UNASSIGNED"),
    ("F2-18", "Jonghoo Lee (2022B)",                  "Benralizumab",                  -0.5447, 0.1428, 0.58, 0.44, 0.77, 2.8, "Ref25"),
    ("F2-19", "Jonghoo Lee (2022M)",                  "Mepolizumab",                   -0.6733, 0.0647, 0.51, 0.45, 0.58, 4.9, "Ref25"),
    ("F2-20", "Jonghoo Lee (2022R)",                  "Reslizumab",                    -0.7765, 0.1147, 0.46, 0.37, 0.58, 3.5, "Ref25"),
    ("F2-21", "Ioana Agache (2020M)a",                "Mepolizumab",                   -0.6931, 0.1408, 0.50, 0.38, 0.66, 2.8, "Ref26"),
    ("F2-22", "Ioana Agache (2020B)a",                "Benralizumab",                  -0.6349, 0.1564, 0.53, 0.39, 0.72, 2.5, "Ref26"),
    ("F2-23", "Ioana Agache (2020R)a",                "Reslizumab",                    -0.7765, 0.1147, 0.46, 0.37, 0.58, 3.5, "Ref26"),
    ("F2-24", "Ioana Agache (2020B)b",                "Benralizumab",                  -0.4620, 0.1231, 0.63, 0.50, 0.81, 3.3, "Ref27"),
    ("F2-25", "Christos Kyriakopoulos (2024MRB)",     "Anti-IL-5/5R",                  -0.5447, 0.0658, 0.58, 0.51, 0.66, 4.9, "Ref30"),
    ("F2-26", "Gabriel Cavalcante Lima Chagas (2023)","Tezepelumab",                   -0.7550, 0.0923, 0.47, 0.39, 0.56, 4.1, "Ref29"),
    ("F2-27", "Christos Kyriakopoulos (2024T)",       "Tezepelumab",                   -0.7985, 0.2011, 0.45, 0.30, 0.66, 1.8, "Ref30"),
]

assigned_refs = sorted({r[9] for r in FIG2_ROWS if r[9] != "UNASSIGNED"})
assigned_rows = [r for r in FIG2_ROWS if r[9] != "UNASSIGNED"]
rows_25_30 = [r for r in FIG2_ROWS if r[9] in ("Ref25", "Ref26", "Ref27", "Ref28", "Ref30")]
assert len(FIG2_ROWS) == 27 and len(assigned_refs) == 14 and len(assigned_rows) == 26
assert len(rows_25_30) == 17

# Verify 27/27 reconstruction of logRR == ln(2-dec RR) and SE == (ln(CI_hi)-ln(CI_lo))/(2*z)
Z = 1.959963984540054
exact_ln = sum(1 for r in FIG2_ROWS if abs(r[3] - math.log(r[5])) < 0.0001)
exact_se = sum(1 for r in FIG2_ROWS if abs(r[4] - (math.log(r[7]) - math.log(r[6])) / (2.0 * Z)) < 0.0005)
assert exact_ln == 27 and exact_se == 27, f"Unexpected reconstruction counts: ln={exact_ln}, se={exact_se}"

# Verify Lee 2022R Castro 2015 unrounded log[Rate Ratio] = -0.7695 rounds to 0.46
assert round(math.exp(-0.7695), 2) == 0.46

# Unique primary dupilumab RCTs from ClinicalTrials.gov v2 API / primary publications
PRIMARY_DUPILUMAB_RCTS = [
    ("Wenzel2013",  "NCT01312961", "Wenzel 2013 (NEJM)",         "23688323", "2a", "Adults (>=18y)",             104,  104, "12w", "300mg q1w (52 vs 52)"),
    ("Wenzel2016",  "NCT01854047", "Wenzel 2016 (Lancet)",       "27130691", "2b", "Adults (>=18y)",             776,  769, "24w", "4 dose arms (611 treated) vs 1 shared plc (158); Weinstein 2018 PAR is post-hoc subgroup of this NCT"),
    ("QUEST2018",   "NCT02414854", "Castro 2018 / QUEST (NEJM)", "29782217", "3",  "Adults+adolescents (>=12y)", 1902, 1902, "52w", "200mg q2w (631/317) + 300mg q2w (633/321) separate matched placebos; Corren 2019/2020 allergic subgroup PMID 31521831 n=1083"),
    ("VENTURE2018", "NCT02528214", "Rabe 2018 / VENTURE (NEJM)", "29782224", "3",  "Adults+adolescents (>=12y)", 210,  210, "24w", "300mg q2w (103 vs 107)"),
]

# Dupilumab review-to-primary-trial matrix (7 rows: F2-08..F2-14)
# Note: missing/unreported per-trial participant counts use "NA", never 0.
# "0" is used only when a trial is confirmed excluded from the exacerbation endpoint.
# evidence_scope values:
#   endpoint_verified_fulltext  = exacerbation endpoint table/figure directly verified in full text
#   abstract_arithmetic_inferred = full text behind HTTP 403; review-level total N verified via abstract arithmetic only
DUP_REVIEWS = [
    {
        "row_id": "F2-08", "ref_id": "Ref18", "study_label": "Xiaofeng Xiong (2019)",
        "pmcid": "PMC6544936", "pmid": "31151443", "doi": "10.1186/s12931-019-1065-3",
        "access": "full_text_oa_plus_fig9_jpg", "evidence_scope": "endpoint_verified_fulltext",
        "endpoint_locator": "PMC6544936 Fig 9 (12931_2019_1065_Fig9_HTML.jpg; body text mislabels as Fig. 8)",
        "reported_n_endpoint": "3265_printed_diff_or_3270_primary", "reported_n_numeric": "NA",
        "reported_n_table1": 3369, "fig2_rr": "0.73 [0.67; 0.79]", "fig2_wt_pct": 5.6,
        "trials": {
            "Wenzel2013":  ("NO_ENDPOINT_EXCLUDED", "0",    "NO",  "Excluded from Fig 9 exacerbations (listed in Table 1: 52/52=104)"),
            "Wenzel2016":  ("YES_WITH_POSTHOC_DUP", "1158", "YES", "4 dose arms vs shared plc n=158 (769 treated) + post-hoc Weinstein 2018 PAR (148+241=389)"),
            "QUEST2018":   ("YES",                  "1897", "YES", "Table 1 prints Group 1 631/313 (944) + Group 2 632/321 (953) = 1,897 vs primary QUEST 1,902 (-5 diff)"),
            "VENTURE2018": ("YES",                  "210",  "NO",  "300mg q2w (103/107=210)"),
        },
        "notes": "Table 1 component sum with printed counts: 104+769+1,897+210+389=3,369 (matches printed 3,369). With primary QUEST 1,902: 104+769+1,902+210+389=3,374 (+5 diff). Excluding Wenzel 2013 (104): 3,265 (printed counts) or 3,270 (primary QUEST); unique treated excl. Weinstein 2018: 2,881 (primary) / 2,876 (printed). Search cutoff June 2018.",
    },
    {
        "row_id": "F2-09", "ref_id": "Ref19", "study_label": "Yazan Zayed (2018)",
        "pmcid": "", "pmid": "30273510", "doi": "10.1080/02770903.2018.1520865",
        "access": "paywalled_http_403_abstract_only", "evidence_scope": "abstract_arithmetic_inferred",
        "endpoint_locator": "PubMed XML PMID 30273510 abstract (full text HTTP 403 T&F)",
        "reported_n_endpoint": "NA", "reported_n_numeric": "NA",
        "reported_n_table1": 2992, "fig2_rr": "0.44 [0.35; 0.55]", "fig2_wt_pct": 3.5,
        "trials": {
            "Wenzel2013":  ("INFERRED_ABSTRACT_ONLY", "NA", "NA", "Review-level abstract states 4 RCTs, N=2,992 (==104+776+1,902+210); per-trial exacerbation inclusion unverified (HTTP 403)"),
            "Wenzel2016":  ("INFERRED_ABSTRACT_ONLY", "NA", "NA", "Review-level abstract total N=2,992; per-trial exacerbation arm count unverified (HTTP 403)"),
            "QUEST2018":   ("INFERRED_ABSTRACT_ONLY", "NA", "NA", "Review-level abstract total N=2,992; per-trial exacerbation arm count unverified (HTTP 403)"),
            "VENTURE2018": ("INFERRED_ABSTRACT_ONLY", "NA", "NA", "Review-level abstract total N=2,992; per-trial exacerbation arm count unverified (HTTP 403)"),
        },
        "notes": "Abstract prints typo 'RR 0.44; 95% CI 0.35-0.055' (Fig 2 prints [0.35; 0.55]). PubMed year 2019 vs Fig 2 label 2018. Excluded from the 6 endpoint-verified dupilumab rows because full text is behind T&F HTTP 403.",
    },
    {
        "row_id": "F2-10", "ref_id": "Ref25", "study_label": "Jonghoo Lee (2022D)",
        "pmcid": "PMC9171665", "pmid": "35619574", "doi": "10.3349/ymj.2022.63.6.511",
        "access": "full_text_oa_plus_fig2_jpg", "evidence_scope": "endpoint_verified_fulltext",
        "endpoint_locator": "PMC9171665 Fig 2 (ymj-63-511-g002.jpg) subgroup 1.1.2",
        "reported_n_endpoint": "2735", "reported_n_numeric": 2735,
        "reported_n_table1": 2735, "fig2_rr": "0.46 [0.37; 0.56]", "fig2_wt_pct": 3.7,
        "trials": {
            "Wenzel2013":  ("NO_ENDPOINT_EXCLUDED",   "0",    "NO",  "Absent from Lee 2022 Fig 2 subgroup 1.1.2"),
            "Wenzel2016":  ("YES_DUP_SHARED_PLACEBO", "623",  "YES", "200mg q2w (150/158=308) + 300mg q2w (157/158=315); shared plc n=158 counted in both arm totals (465 unique)"),
            "QUEST2018":   ("YES",                    "1902", "NO",  "200mg (631/317=948) + 300mg (633/321=954) = 1,902"),
            "VENTURE2018": ("YES",                    "210",  "NO",  "300mg q2w (103/107=210)"),
        },
        "notes": "Fig 2 (1.1.2) sums 1,674+1,061=2,735 across 5 rows from 3 RCTs (2,577 unique when Wenzel 2016 shared placebo n=158 is counted once).",
    },
    {
        "row_id": "F2-11", "ref_id": "Ref26", "study_label": "Ioana Agache (2020D)a",
        "pmcid": "", "pmid": "32034960", "doi": "10.1111/all.14221",
        "access": "full_text_oa_sfera_pdf", "evidence_scope": "endpoint_verified_fulltext",
        "endpoint_locator": "all.14221 (Sfera PDF) Results 3.3.1 (p. 1027) and Table 4 (p. 1032)",
        "reported_n_endpoint": "1712", "reported_n_numeric": 1712,
        "reported_n_table1": "NA", "fig2_rr": "0.44 [0.32; 0.59]", "fig2_wt_pct": 2.5,
        "trials": {
            "Wenzel2013":  ("NO_ENDPOINT_EXCLUDED", "0",  "NO",  "Not listed in Table 4 refs 42-44 or Table 1"),
            "Wenzel2016":  ("YES_SUBGROUP_PROXY",   "NA", "YES", "Ref 42 included in Table 4 (total subgroup n=1,712 across refs 42-44; per-trial subgroup n not printed)"),
            "QUEST2018":   ("YES_SUBGROUP_PROXY",   "NA", "YES", "Ref 43 included in Table 4 (total subgroup n=1,712 across refs 42-44; per-trial subgroup n not printed)"),
            "VENTURE2018": ("YES_SUBGROUP_PROXY",   "NA", "YES", "Ref 44 included in Table 4 (total subgroup n=1,712 across refs 42-44; per-trial subgroup n not printed)"),
        },
        "notes": "CORRECT in PMC12162592 Fig 2: both main Results 3.3.1 (p. 1027) and Table 4 (p. 1032) print IRR 0.44 (0.32 to 0.59), n=1,712, 3 RCTs (refs 42-44). Earlier abstract (p. 1024) prints 0.43 (0.32 to 0.59) — an internal abstract-vs-body inconsistency inside all.14221, NOT a PMC12162592 transcription error. Whole-trial proxy sum (776+1,902+210=2,888) exceeds subgroup n=1,712.",
    },
    {
        "row_id": "F2-12", "ref_id": "Ref27", "study_label": "Ioana Agache (2020D)b",
        "pmcid": "", "pmid": "32064642", "doi": "10.1111/all.14235",
        "access": "full_text_oa_sfera_pdf", "evidence_scope": "endpoint_verified_fulltext",
        "endpoint_locator": "all.14235 (Sfera PDF) Results 3.1-3.3.1 (pp. 1046-1047) and Table 2 (p. 1049); ref 38 = PMID 31521831",
        "reported_n_endpoint": "1083", "reported_n_numeric": 1083,
        "reported_n_table1": "NA", "fig2_rr": "0.58 [0.47; 0.73]", "fig2_wt_pct": 3.5,
        "trials": {
            "Wenzel2013":  ("NO_ENDPOINT_EXCLUDED", "0",    "NO",  "Absent from all.14235"),
            "Wenzel2016":  ("NO_ENDPOINT_EXCLUDED", "0",    "NO",  "Absent from all.14235 (dupilumab is 1 RCT / 2 pubs: refs 37-38, QUEST only)"),
            "QUEST2018":   ("YES_SUBGROUP_ONLY",    "1083", "YES", "QUEST allergic asthma subgroup ONLY (ref 38, Corren 2019/2020 PMID 31521831: total IgE >=30 IU/mL & >=1 perennial aeroallergen-specific IgE >=0.35 kU/L; n=1,083 = 721 trt + 362 plc; non-allergic n=819)"),
            "VENTURE2018": ("NO_ENDPOINT_EXCLUDED", "0",    "NO",  "Absent from all.14235"),
        },
        "notes": "Verified from all.14235 full text: Table 2 prints 1,083 (1 RCT, ref 38), 52 wk, IRR 0.58 (0.47-0.73), matching Fig 2 exactly. Earlier inference placing Wenzel 2016 and VENTURE in F2-12 was incorrect and is removed.",
    },
    {
        "row_id": "F2-13", "ref_id": "Ref28", "study_label": "Ioana Agache (2020D)c",
        "pmcid": "", "pmid": "32154939", "doi": "10.1111/all.14268",
        "access": "full_text_oa_sfera_pdf", "evidence_scope": "endpoint_verified_fulltext",
        "endpoint_locator": "all.14268 (Sfera PDF) Table 2 (p. 1063), Results 3.3.1 (p. 1063), and Table 3 (p. 1064)",
        "reported_n_endpoint": "2735", "reported_n_numeric": 2735,
        "reported_n_table1": 2735, "fig2_rr": "0.51 [0.45; 0.59]", "fig2_wt_pct": 4.8,
        "trials": {
            "Wenzel2013":  ("NO_ENDPOINT_EXCLUDED",   "0",   "NO",  "Absent from Table 2 and Table 3 (24-52w RCTs only)"),
            "Wenzel2016":  ("YES_SUBSET_OR_SHARED_PLC", "NA", "YES", "Ref 26 (Table 2 lists N=776; Table 3 AER sum 2,735 vs FEV1 2,577 differs by 158 = Wenzel 2016 shared plc; per-arm breakdown in supplementary plot not bundled)"),
            "QUEST2018":   ("YES",                    "1902", "NO", "Ref 27 (Table 2 N=1,902, 52w, 200mg+300mg q2w)"),
            "VENTURE2018": ("YES",                    "210",  "NO", "Ref 28 (Table 2 N=210, 24w, 300mg q2w)"),
        },
        "notes": "Verified from all.14268 full text: Table 3 prints AER n=2,735 (IRR 0.51 [0.45-0.59], matching Fig 2) vs FEV1 n=2,577 (difference 158 = Wenzel 2016 shared placebo). Methods 2.6 states SEs were adjusted when multiple arms shared a common placebo.",
    },
    {
        "row_id": "F2-14", "ref_id": "Ref30", "study_label": "Christos Kyriakopoulos (2024D)",
        "pmcid": "PMC11040390", "pmid": "38657997", "doi": "10.1183/16000617.0238-2023",
        "access": "full_text_oa_plus_fig2_jpg", "evidence_scope": "endpoint_verified_fulltext",
        "endpoint_locator": "PMC11040390 Fig 2a (ERR-0238-2023.02.jpg)",
        "reported_n_endpoint": "1478", "reported_n_numeric": 1478,
        "reported_n_table1": 1583, "fig2_rr": "0.44 [0.32; 0.61]", "fig2_wt_pct": 2.4,
        "trials": {
            "Wenzel2013":  ("NO_HOSP_ONLY_FIG2B", "0",   "NO",  "NOT in Fig 2a exacerbations; appears ONLY in Fig 2b hospitalizations (52/52=104, 'Insufficient data')"),
            "Wenzel2016":  ("YES_SUBSET_ARMS",    "314", "YES", "Fig 2a prints 156/158=314 (Table 1 prints 157/158=315; 300mg q2w only)"),
            "QUEST2018":   ("YES_SUBSET_ARMS",    "954", "YES", "Fig 2a prints 633/321=954 (300mg q2w only)"),
            "VENTURE2018": ("YES_SUBSET_ARMS",    "210", "NO",  "Fig 2a prints 103/107=210 (300mg q2w)"),
        },
        "notes": "Key endpoint-vs-roster finding: review-level Table 1 lists 4 dupilumab trials (N=1,583), but Fig 2a exacerbation endpoint includes ONLY 3 trials (892/586 = 1,478; RR 0.44 [0.32-0.61]). Wenzel 2013 (NCT01312961) appears only in Fig 2b hospitalizations.",
    },
]

# Write dupilumab_trial_matrix.csv (7 rows x 4 primary trials = 28 rows)
tm_fields = [
    "row_id", "assigned_ref", "study_label", "review_pmcid", "review_pmid", "review_doi",
    "review_access_status", "evidence_scope", "endpoint_locator", "fig2_rr_ci", "fig2_weight_pct",
    "trial_key", "nct_id", "trial_short_name", "primary_pmid", "trial_randomized_n_proxy",
    "is_subgroup_or_arm_proxy", "trial_age_group", "inclusion_status", "endpoint_or_subgroup_n",
    "evidence_note",
]
tm_rows = []
for rv in DUP_REVIEWS:
    for tk, nct, sname, ppmid, phase, age, enr, trt, dur, tnote in PRIMARY_DUPILUMAB_RCTS:
        inc_stat, ep_n, is_proxy, note = rv["trials"][tk]
        tm_rows.append({
            "row_id": rv["row_id"],
            "assigned_ref": rv["ref_id"],
            "study_label": rv["study_label"],
            "review_pmcid": rv["pmcid"],
            "review_pmid": rv["pmid"],
            "review_doi": rv["doi"],
            "review_access_status": rv["access"],
            "evidence_scope": rv["evidence_scope"],
            "endpoint_locator": rv["endpoint_locator"],
            "fig2_rr_ci": rv["fig2_rr"],
            "fig2_weight_pct": f"{rv['fig2_wt_pct']:.1f}",
            "trial_key": tk,
            "nct_id": nct,
            "trial_short_name": sname,
            "primary_pmid": ppmid,
            "trial_randomized_n_proxy": enr,
            "is_subgroup_or_arm_proxy": is_proxy,
            "trial_age_group": age,
            "inclusion_status": inc_stat,
            "endpoint_or_subgroup_n": ep_n,
            "evidence_note": note,
        })

with open(HERE / "dupilumab_trial_matrix.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=tm_fields)
    w.writeheader()
    w.writerows(tm_rows)


def compute_cca(sets_by_unit):
    c = len(sets_by_unit)
    union = set()
    total_n = 0
    for ts in sets_by_unit:
        union |= ts
        total_n += len(ts)
    r = len(union)
    cca = (total_n - r) / (r * c - r) if (r * c - r) > 0 else 0.0
    return total_n, r, c, cca


# Scenario 1: 6 endpoint-verified dupilumab rows (excl. paywalled Zayed 2018 Ref 19)
# Each row corresponds to a distinct reference (Refs 18, 25, 26, 27, 28, 30), so effect-row == reference-level here.
ep_verified_6 = [
    {"Wenzel2016", "QUEST2018", "VENTURE2018"},  # F2-08 Xiong 2019 (Fig 9)
    {"Wenzel2016", "QUEST2018", "VENTURE2018"},  # F2-10 Lee 2022D (Fig 2 1.1.2)
    {"Wenzel2016", "QUEST2018", "VENTURE2018"},  # F2-11 Agache 2020D a (Table 4, n=1,712)
    {"QUEST2018"},                               # F2-12 Agache 2020D b (Table 2, n=1,083 QUEST only)
    {"Wenzel2016", "QUEST2018", "VENTURE2018"},  # F2-13 Agache 2020D c (Table 3, n=2,735)
    {"Wenzel2016", "QUEST2018", "VENTURE2018"},  # F2-14 Kyriakopoulos 2024D (Fig 2a, n=1,478)
]
# Scenario 2: 7-row sensitivity adding paywalled Zayed 2018 (Ref 19, abstract-only 4 RCTs N=2,992)
scenario_7 = ep_verified_6 + [
    {"Wenzel2013", "Wenzel2016", "QUEST2018", "VENTURE2018"},  # F2-09 Zayed 2018 (abstract only)
]

n6, r6, c6, cca6 = compute_cca(ep_verified_6)
n7, r7, c7, cca7 = compute_cca(scenario_7)
assert (n6, r6, c6) == (16, 3, 6) and abs(cca6 - 13 / 15) < 1e-12
assert (n7, r7, c7) == (20, 4, 7) and abs(cca7 - 16 / 24) < 1e-12

sum_dup_wt = sum(r["fig2_wt_pct"] for r in DUP_REVIEWS)

# Verify endpoint-reported sums for rows where an exact endpoint total is printed (missing=NA, never 0!)
ep_n_with_value = [
    ("F2-08_printed_minus_W2013", 3369 - 104),   # 3,265 (Xiong Table 1 printed counts minus Wenzel 2013)
    ("F2-10", 2735),
    ("F2-11", 1712),
    ("F2-12", 1083),
    ("F2-13", 2735),
    ("F2-14", 1478),
]
sum_ep6_printed = sum(v for _, v in ep_n_with_value)
ep_n_with_primary_quest = sum_ep6_printed + 5  # 3,270 for Xiong instead of 3,265

print(f"PMC12162592 Fig 2 verification: exact_ln={exact_ln}/27, exact_se={exact_se}/27")
print(f"Assigned ref accounting: {len(assigned_refs)} assigned refs across {len(assigned_rows)} rows + F2-17; {len(rows_25_30)} rows for Refs 25-28 & 30")
print(f"Dupilumab Fig 2 rows: 7/27 rows, combined weight = {sum_dup_wt:.1f}%")
print(f"Effect-row / ref-level CCA (6 endpoint-verified rows, scenario-only): N={n6}, r={r6}, c={c6}, CCA={cca6*100:.2f}% (13/15)")
print(f"Effect-row / ref-level CCA (7-row scenario incl. abstract-only Zayed): N={n7}, r={r7}, c={c7}, CCA={cca7*100:.2f}% (16/24)")
print(f"Summed endpoint-reported participant instances (6 endpoint-verified rows): {sum_ep6_printed} (Xiong=3,265) / {ep_n_with_primary_quest} (Xiong=3,270 primary QUEST) vs whole-trial proxy 2,888 (excl. Wenzel 2013) or 2,992 (incl. Wenzel 2013)")
print("Xiong 2019 component check: printed 104+769+1897+210+389=3369; primary QUEST 104+769+1902+210+389=3374")

# Build identical_rows_audit.csv covering ALL identical (logRR, SE), identical logRR groups, and key Agache/F2-17 checks
id_fields = [
    "group_id", "match_type", "log_rr", "reconstructed_rr", "row_ids", "study_labels",
    "se_values", "ci_values", "biologic_classes", "underlying_primary_trial_overlap",
    "root_cause_explanation", "evidence_status",
]
IDENTICAL_AUDIT = [
    (
        "ID-EXACT-01", "identical_logRR_and_SE", "-0.7765", "0.46",
        "F2-20;F2-23", "Jonghoo Lee (2022R);Ioana Agache (2020R)a",
        "0.1147;0.1147", "0.46 [0.37; 0.58];0.46 [0.37; 0.58]",
        "Reslizumab;Reslizumab",
        "Lee 2022R (PMC9171665 Fig 2 1.1.5) uses Castro 2015 pooled Phase 3 (NCT01287039 N=489 [245/244] + NCT01285323 N=464 [232/232] = 953; unrounded log[Rate Ratio]=-0.7695, SE=0.1147 -> rounds to RR=0.46 [0.37, 0.58]). Agache 2020R a (all.14221 Table 7, pp. 1036-1037) prints n=1,059 across 3 RCTs (refs 52-53: Castro 2011 N=106 + NCT01287039 N=489 + NCT01285323 N=464); footnote c states risk ratio at 15 wk (ref 52) and rate ratio at 52 wk (ref 53). Conditional roster: 2 vs 3 RCTs overall, or 2 vs 2 RCTs for 52w rate.",
        "PMC12162592 reconstructs logRR=ln(0.46)=-0.7765 and SE=(ln(0.58)-ln(0.37))/(2*1.96)=0.1147 for both rows (3.5% each = 7.0% total weight). IMPORTANT CAVEAT: an identical rounded estimate (0.46 [0.37, 0.58]) alone CANNOT prove identical inputs.",
        "verified_primary_fulltext_with_caveat",
    ),
    (
        "ID-LR-01", "identical_logRR_diff_SE", "-0.8210", "0.44",
        "F2-09;F2-11;F2-14", "Yazan Zayed (2018);Ioana Agache (2020D)a;Christos Kyriakopoulos (2024D)",
        "0.1153;0.1561;0.1646", "0.44 [0.35; 0.55];0.44 [0.32; 0.59];0.44 [0.32; 0.61]",
        "Dupilumab;Dupilumab;Dupilumab",
        "F2-11 (Agache 2020D a, all.14221 Table 4, n=1,712 subgroup) and F2-14 (Kyriakopoulos 2024D, Fig 2a, n=1,478) both pool Wenzel 2016, QUEST, and VENTURE. F2-09 (Zayed 2018, Ref 19) abstract reports 4 RCTs N=2,992 (full text HTTP 403).",
        "2-decimal rounding of RR=0.44 (ln(0.44)=-0.8210) with distinct CIs/SEs. PRIMARY-TEXT CORRECTION: F2-11 is CORRECT in PMC12162592 Fig 2 — both main Results 3.3.1 (p. 1027) and Table 4 (p. 1032) of all.14221 print IRR 0.44 (0.32 to 0.59), n=1,712, refs 42-44. The abstract (p. 1024) prints 0.43 (0.32 to 0.59) — an internal abstract-vs-body inconsistency inside all.14221, not a PMC12162592 transcription error.",
        "verified_primary_fulltext_F2-11_correct",
    ),
    (
        "ID-LR-02", "identical_logRR_diff_SE", "-0.7765", "0.46",
        "F2-10;F2-20;F2-23", "Jonghoo Lee (2022D);Jonghoo Lee (2022R);Ioana Agache (2020R)a",
        "0.1057;0.1147;0.1147", "0.46 [0.37; 0.56];0.46 [0.37; 0.58];0.46 [0.37; 0.58]",
        "Dupilumab;Reslizumab;Reslizumab",
        "None between Lee 2022D (dupilumab: Wenzel 2016, QUEST, VENTURE) and Lee 2022R/Agache 2020R a (reslizumab).",
        "Ordinary 2-decimal rounding coincidence across distinct biologics (dupilumab vs reslizumab); SEs differ (0.1057 vs 0.1147).",
        "verified_coincidental_rounding",
    ),
    (
        "ID-LR-03", "identical_logRR_diff_SE", "-0.6733", "0.51",
        "F2-13;F2-19", "Ioana Agache (2020D)c;Jonghoo Lee (2022M)",
        "0.0691;0.0647", "0.51 [0.45; 0.59];0.51 [0.45; 0.58]",
        "Dupilumab;Mepolizumab",
        "None across drugs (dupilumab vs mepolizumab).",
        "Ordinary 2-decimal rounding coincidence across distinct biologics (ln(0.51)=-0.6733); SEs differ.",
        "verified_coincidental_rounding",
    ),
    (
        "ID-LR-04", "identical_logRR_diff_SE", "-0.5798", "0.56",
        "F2-05;F2-06", "Ioana Agache (2020O)a;Ioana Agache (2020O)b",
        "0.1671;0.1090", "0.56 [0.40; 0.77];0.56 [0.45; 0.69]",
        "Omalizumab;Omalizumab",
        "Same EAACI 2020 team: all.14221 Table 6 (eosinophilic, refs 48,50,51 -> 4 RCTs incl. Casale 2018 PMC5813202 = Busse 2001 + Soler 2001, printed n=779 ONLY; Fig 2 gives 664/442/260; fn j attaches to %FEV1; 414 & 51 [parent 328 mITTe] are subgroup proxies only, per-study n/weight unresolved) vs all.14235 Table 3 (allergic, 6 cited RCT sources refs 42,44,51,54,55,68 may overlap, n=2,772; fn f is a risk-ratio analysis at 24-28w and 48-52w also citing ref 63 Vignola & ref 68 Lanier twice, rather than direct IRR proof; exact study weights unverified).",
        "PRIMARY-TEXT CORRECTION: F2-06 is CORRECT in PMC12162592 Fig 2 — both Results 3.3.1 (p. 1047) and Table 3 (p. 1050) of all.14235 print IRR 0.56 (0.45-0.69), n=2,772, 6 RCTs. The abstract (p. 1044) prints 0.56 (0.42-0.73) — an internal abstract-vs-body inconsistency inside all.14235, not a PMC12162592 transcription error.",
        "verified_primary_fulltext_F2-06_correct",
    ),
    (
        "ID-LR-05", "identical_logRR_diff_SE", "-0.5447", "0.58",
        "F2-12;F2-18;F2-25", "Ioana Agache (2020D)b;Jonghoo Lee (2022B);Christos Kyriakopoulos (2024MRB)",
        "0.1123;0.1428;0.0658", "0.58 [0.47; 0.73];0.58 [0.44; 0.77];0.58 [0.51; 0.66]",
        "Dupilumab;Benralizumab;Anti-IL-5/5R",
        "None across dupilumab (F2-12 = QUEST allergic subgroup n=1,083 only) vs benralizumab/anti-IL-5/5R.",
        "Ordinary 2-decimal rounding coincidence across distinct biologics (ln(0.58)=-0.5447); SEs differ.",
        "verified_coincidental_rounding",
    ),
    (
        "ID-LR-06", "identical_logRR_diff_SE", "-0.4620", "0.63",
        "F2-02;F2-15;F2-17;F2-24", "Tianwen Lai (2015);Baoping Tian (2017);Jinfeng Li (2019);Ioana Agache (2020B)b",
        "0.0651;0.0968;0.0851;0.1231", "0.63 [0.55; 0.71];0.63 [0.52; 0.76];0.63 [0.53; 0.74];0.63 [0.50; 0.81]",
        "Omalizumab;Benralizumab;Unassigned_in_Fig2_likely_Res;Benralizumab",
        "F2-02 is omalizumab; F2-15 (Tian 2017/2018, paywalled) and F2-24 (Agache 2020B b, Chipps 2018 n=297 SIROCCO+CALIMA subgroup) are benralizumab; F2-17 (Jinfeng Li 2019) aligns with Table S4 row 13 / Table 1 row 13 (Ref 8, reslizumab, PMID 27435534).",
        "Ordinary 2-decimal rounding (ln(0.63)=-0.4620); SEs differ across all 4 rows. On F2-17, S3A repeats RR 0.63 [0.53; 0.74] in anti-IL-5/5R and S4A/B match PMID 27435534 SMDs (FEV1 0.16 [0.10, 0.23], ACQ -0.26 [-0.36, -0.16]); OR 0.46 -> RR 0.63 is plausible at baseline risk ~0.50 (no definitive error claim).",
        "verified_coincidental_rounding_F2-17_neutral",
    ),
    (
        "ID-CHECK-01", "primary_text_comparison_non_identical", "-0.6931", "0.50",
        "F2-21", "Ioana Agache (2020M)a",
        "0.1408", "0.50 [0.38; 0.66]",
        "Mepolizumab",
        "all.14221 (Sfera PDF): abstract (p. 1024), main Results 3.3.1 (p. 1027), AND Table 5 GRADE (p. 1033) all print IRR 0.49 (0.38 to 0.66), n=1,071, 3 RCTs (refs 45-47: MUSCA, SIRIUS, MENSA).",
        "PMC12162592 Fig 2 prints 0.50 [0.38; 0.66] (geometric midpoint sqrt(0.38*0.66)=0.5008), differing by 0.01 in the point estimate from all three printed locations (0.49) in all.14221.",
        "verified_049_in_all_14221_vs_050_in_fig2",
    ),
]

with open(HERE / "identical_rows_audit.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=id_fields)
    w.writeheader()
    for row in IDENTICAL_AUDIT:
        w.writerow(dict(zip(id_fields, row)))

print(f"\nWrote dupilumab_trial_matrix.csv ({len(tm_rows)} rows) and identical_rows_audit.csv ({len(IDENTICAL_AUDIT)} rows)")
