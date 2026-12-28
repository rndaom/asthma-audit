#!/usr/bin/env python3
"""Audit primary-trial overlap, endpoint vs. review-level rosters, and
effect-row vs. reference-level CCA (scenario-only) across all 27 rows of
PMC12162592 (DOI: 10.3389/fmed.2025.1573596, PMID: 40520782) Figure 2.

Self-contained Python 3 standard-library script. Writes three CSV files in the
same directory as this script:
  - fig2_reviews_inventory.csv
  - all_biologics_trial_matrix.csv
  - overlap_metrics.csv

Methodological boundaries:
- Review-level trial rosters are explicitly distinguished from
  endpoint-verified contributors.
- Every Pieper et al. (2014) CCA is labeled scenario-only and reported at both
  the effect-row level and the unique-reference level where they differ.
- Whole-trial randomized counts are labeled as proxies when subgroups or
  selected dose arms are used (e.g., ZONDA 220/148, DREAM 621/308, QUEST
  1,902/1,083/954, Wenzel 2016 776/623/314).
- Missing or unverified numeric totals are represented as "NA" (never 0).
- Confirmed primary-source facts are separated from overlap scenarios.
- Does NOT recompute pooled umbrella effects or leave-one-out sensitivities.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# 1. Exact 27 rows of PMC12162592 Figure 2 (fmed-12-1573596-g002.jpg)
# Tuple: (row_id, fig2_label, ref_num, assigned_ref, pmid, pmcid, doi,
#         biologic_class, sub_group_role, log_rr, se, rr, ci_lo, ci_hi, wt_pct,
#         table1_k, table1_n, endpoint_k_verified, endpoint_n_verified,
#         age_group, access_status, evidence_scope, distinct_or_redundant, note)
# ---------------------------------------------------------------------------
FIG2_ROWS = [
    # Omalizumab (7 rows)
    ("F2-01", "Zhuo Fu (2020)", 21, "Ref21", "32602383", "", "10.1080/02770903.2020.1789875",
     "Omalizumab", "pediatric_moderate_severe", -0.5108, 0.0844, 0.60, 0.51, 0.71, 4.3,
     "3", "1380", "NA", "NA",
     "Pediatric/adolescent (6-20y)", "paywalled_http_403_abstract_only",
     "abstract_arithmetic_inferred", "abstract_overlap_with_F2-04",
     "PubMed abstract prints OR 0.51 [0.44-0.58] (3 studies/4 pubs, N=1,380) vs Fig 2 RR 0.60 [0.51; 0.71]; PubMed year 2021 vs Fig 2 2020; arithmetic matches Milgrom 2001+Lanier 2009 (627)+Busse 2011 (full text HTTP 403)"),
    ("F2-02", "Tianwen Lai (2015)", 22, "Ref22", "25645133", "PMC4314644", "10.1038/srep08191",
     "Omalizumab", "long_term_ge52w", -0.4620, 0.0651, 0.63, 0.55, 0.71, 4.9,
     "6", "2749", "5", "2154",
     "Mixed (pediatric + adult, mean 33.0y)", "full_text_pmc_html_plus_fig2_jpg",
     "endpoint_verified_fulltext", "partially_distinct_long_term_5_fig2_rows",
     "Fig 2 (srep08191-f2.jpg) pools 5 weighted rows (1,243/911=2,154, RR 0.63 [0.55, 0.71]): Buhl 2002 (254/229=483), Busse 2011 (208/211=419), Lanier 2003 (245/215=460), Lanier 2009 (421/207=628), Niven 2008 (115/49=164). Finn 2003 (Ref 44) is ABSENT from Fig 2 but cited in Tables 1-3 (incl. Table 3 'All trials'). Table 1 prints Buhl 2002 control n=299 vs Fig 2 n=229"),
    ("F2-03", "Dandan Lang (2023)", 23, "Ref23", "37272090", "", "10.24976/Discov.Med.202335176.24",
     "Omalizumab", "pediatric_allergic_52w", -0.6539, 0.1528, 0.52, 0.39, 0.71, 2.6,
     "7", "2682", "NA", "NA",
     "Pediatric/adolescent (6-17y)", "abstract_only_landing_http200",
     "paywalled_unverified", "partially_distinct_expanded_pediatric_unverified",
     "Includes CNKI/Wanfang search through Jan 2022 (7 studies, N=2,682); full PDF not extracted; Fig 2 prints last author Lang (2023) while Table 1 lists Li et al. (23)"),
    ("F2-04", "Gustavo J. Rodrigo (2015)", 24, "Ref24", "25963882", "", "10.1111/pai.12405",
     "Omalizumab", "pediatric_adolescent", -0.3711, 0.0777, 0.69, 0.59, 0.80, 4.5,
     "3", "1381", "NA", "NA",
     "Pediatric/adolescent (6-20y)", "paywalled_http_403_abstract_only",
     "abstract_arithmetic_inferred", "abstract_overlap_with_F2-01",
     "Abstract sum Milgrom 2001 (334)+Lanier 2009 (628)+Busse 2011 (419)=1,381; abstract reports MD -0.44 [-0.72,-0.17] & steroid-reduction RR 0.48 [0.38,0.61] vs Fig 2 RR 0.69 [0.59; 0.80] (full text HTTP 403)"),
    ("F2-05", "Ioana Agache (2020O)a", 26, "Ref26", "32034960", "", "10.1111/all.14221",
     "Omalizumab", "eaaci_eosinophilic", -0.5798, 0.1671, 0.56, 0.40, 0.77, 2.3,
     "28_total_pubs", "11619_total", "4", "779",
     "Mixed (6-75y; Table 6 eos subgroup)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "distinct_eosinophilic_subgroup_incl_study008_009",
     "Verified from all.14221 Table 6 (p. 1035): 3 publications (refs 48, 50, 51) -> 4 underlying RCTs (printed n=779 ONLY, IRR 0.56 [0.40-0.77]); ref 51 Casale 2018 (PMC5813202, refs 22-23) maps to Busse 2001 (Study 008, 525) and Soler 2001 (Study 009, 546), but Fig 2 (ALL-73-490-g002.jpg) gives 664 (>=200), 442 (>=300), and 260 (>=400); footnote j attaches to %FEV1, NOT exacerbations; 414 (Hanania) and 51 (Busse 2013 vs parent 328 mITTe) are subgroup proxies only; per-study n/weight unresolved (do not back-calculate 314)"),
    ("F2-06", "Ioana Agache (2020O)b", 27, "Ref27", "32064642", "", "10.1111/all.14235",
     "Omalizumab", "eaaci_allergic", -0.5798, 0.1090, 0.56, 0.45, 0.69, 3.6,
     "37_total_pubs", "11138_total", "6", "2772",
     "Mixed (6-75y; Table 3 allergic)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "distinct_allergic_subset_with_etopa_overlap",
     "CORRECT in PMC12162592 Fig 2: all.14235 Results 3.3.1 (p. 1047) & Table 3 (p. 1050) print IRR 0.56 (0.45-0.69), n=2,772, 6 cited RCT sources (refs 42,44,51,54,55,68) that may overlap (Ayres 2004 & Niven 2008 from ETOPA); footnote f describes a pooled risk-ratio analysis at 24-28w and 48-52w (also citing ref 63 Vignola and listing ref 68 Lanier twice) rather than direct IRR proof; exact study weights unverified. Abstract (p. 1044) prints 0.42-0.73 — internal abstract-vs-body inconsistency inside all.14235, not a PMC12162592 transcription error"),
    ("F2-07", "Christos Kyriakopoulos (2024O)", 30, "Ref30", "38657997", "PMC11040390", "10.1183/16000617.0238-2023",
     "Omalizumab", "broad_licensed_adult_adol", -0.4780, 0.0817, 0.62, 0.53, 0.73, 4.4,
     "24_in_T1", "7850_in_T1", "9", "4019",
     "Adult/adolescent (>=11y)", "full_text_pmc_html_plus_fig2_jpg",
     "endpoint_verified_fulltext", "broad_class_review_with_study008_ext_in_fig2a",
     "Fig 2a (ERR-0238-2023.02.jpg): 9 weighted rows (2,166/1,853=4,019; 100.00% wt) + 1 zero-weight row (Soler 2001 274/272=546, 'Insufficient data') = displayed subtotal 2,440/2,125=4,565. Both Busse 2001 (16+12w, 11.21% wt) and Lanier 2003 (24w ext, 14.03% wt) are weighted (repeated participants across follow-up periods, not proof of duplicated events). Finn 2003, Buhl 2002, NCT00870584 are Table 1 only"),

    # Dupilumab (7 rows — aligned with dupilumab_trial_matrix.csv)
    ("F2-08", "Xiaofeng Xiong (2019)", 18, "Ref18", "31151443", "PMC6544936", "10.1186/s12931-019-1065-3",
     "Dupilumab", "broad_uncontrolled", -0.3147, 0.0420, 0.73, 0.67, 0.79, 5.6,
     "5", "3369", "3", "NA",
     "Adult/adolescent (>=12y)", "full_text_oa_plus_fig9_jpg",
     "endpoint_verified_fulltext", "overlapping_3_rcts_with_posthoc_weinstein",
     "Largest Fig 2 weight (5.6%). Fig 9 (body text mislabels as Fig. 8) pools 9 rows from 3 RCTs (excl. Wenzel 2013, incl. post-hoc Weinstein 2018 n=389). Table 1 component sum: 104+769+1,897+210+389=3,369 (vs 3,374 with primary QUEST 1,902); excl. Wenzel 2013: 3,265 (printed) / 3,270 (primary)"),
    ("F2-09", "Yazan Zayed (2018)", 19, "Ref19", "30273510", "", "10.1080/02770903.2018.1520865",
     "Dupilumab", "broad_uncontrolled", -0.8210, 0.1153, 0.44, 0.35, 0.55, 3.5,
     "4", "2992", "NA", "NA",
     "Adult/adolescent (>=12y)", "paywalled_http_403_abstract_only",
     "abstract_arithmetic_inferred", "abstract_overlap_same_4_rcts",
     "Abstract prints 4 RCTs N=2,992 (==104+776+1,902+210) and typo 'CI 0.35-0.055' (Fig 2 prints [0.35; 0.55]); PubMed year 2019 vs Fig 2 2018; excluded from endpoint-verified dupilumab subset (HTTP 403)"),
    ("F2-10", "Jonghoo Lee (2022D)", 25, "Ref25", "35619574", "PMC9171665", "10.3349/ymj.2022.63.6.511",
     "Dupilumab", "t2_interleukin_subgroup", -0.7765, 0.1057, 0.46, 0.37, 0.56, 3.7,
     "3", "2735", "3", "2735",
     "Adult/adolescent (>=12y)", "full_text_oa_plus_fig2_jpg",
     "endpoint_verified_fulltext", "overlapping_3_rcts_shared_plc_sum",
     "Fig 2 (1.1.2) sums 1,674+1,061=2,735 across 5 rows from 3 RCTs (Wenzel 2016 shared placebo n=158 counted in both arm totals; 2,577 unique)"),
    ("F2-11", "Ioana Agache (2020D)a", 26, "Ref26", "32034960", "", "10.1111/all.14221",
     "Dupilumab", "eaaci_eosinophilic", -0.8210, 0.1561, 0.44, 0.32, 0.59, 2.5,
     "28_total_pubs", "11619_total", "3", "1712",
     "Adult/adolescent (>=12y; eos subgroup)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "overlapping_3_rcts_eos_subgroup",
     "CORRECT in PMC12162592 Fig 2: all.14221 Results 3.3.1 (p. 1027) & Table 4 (p. 1032) print IRR 0.44 (0.32 to 0.59), n=1,712 subgroup, 3 RCTs (refs 42-44). Abstract (p. 1024) prints 0.43 — internal abstract-vs-body inconsistency inside all.14221, not a PMC12162592 transcription error"),
    ("F2-12", "Ioana Agache (2020D)b", 27, "Ref27", "32064642", "", "10.1111/all.14235",
     "Dupilumab", "eaaci_allergic", -0.5447, 0.1123, 0.58, 0.47, 0.73, 3.5,
     "37_total_pubs", "11138_total", "1", "1083",
     "Adult/adolescent (>=12y; QUEST allergic)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "subset_1_rct_quest_allergic",
     "Verified from all.14235 Table 2 (p. 1049) & Results 3.3.1 (p. 1047): QUEST ONLY (ref 38, Corren 2019/2020 PMID 31521831 allergic subgroup, total IgE>=30 IU/mL & >=1 perennial aeroallergen IgE>=0.35 kU/L), n=1,083 (721/362), IRR 0.58 (0.47-0.73)"),
    ("F2-13", "Ioana Agache (2020D)c", 28, "Ref28", "32154939", "", "10.1111/all.14268",
     "Dupilumab", "eaaci_dupilumab_sr", -0.6733, 0.0691, 0.51, 0.45, 0.59, 4.8,
     "3", "2735", "3", "2735",
     "Adult/adolescent (>=12y)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "overlapping_3_rcts_shared_plc_sum",
     "Verified from all.14268 Table 2 (refs 26-28: Wenzel 2016, QUEST, VENTURE) & Table 3 (p. 1064): AER n=2,735 (IRR 0.51 [0.45-0.59]) vs FEV1 n=2,577 (158 diff = Wenzel 2016 shared placebo); Methods 2.6 states SE adjusted for multi-arm shared placebo"),
    ("F2-14", "Christos Kyriakopoulos (2024D)", 30, "Ref30", "38657997", "PMC11040390", "10.1183/16000617.0238-2023",
     "Dupilumab", "licensed_300mg_arms", -0.8210, 0.1646, 0.44, 0.32, 0.61, 2.4,
     "4_in_T1", "1583_in_T1", "3", "1478",
     "Adult/adolescent (>=12y)", "full_text_pmc_html_plus_fig2_jpg",
     "endpoint_verified_fulltext", "overlapping_3_rcts_300mg_arms",
     "Fig 2a (ERR-0238-2023.02.jpg) includes ONLY 3 RCTs: QUEST (633/321=954), VENTURE (103/107=210), Wenzel 2016 (156/158=314) = 1,478 (892/586). Wenzel 2013 (52/52) appears ONLY in Fig 2b hospitalizations ('Insufficient data')"),

    # Benralizumab / Mepolizumab / Reslizumab / Combined Anti-IL-5/5R (11 rows)
    ("F2-15", "Baoping Tian (2017)", 15, "Ref15", "29211545", "", "10.1080/02770903.2017.1379534",
     "Benralizumab", "eosinophilic_all_rcts", -0.4620, 0.0968, 0.63, 0.52, 0.76, 4.0,
     "7", "2321", "NA", "NA",
     "Adult/adolescent (mean 48.35y)", "paywalled_http_403_abstract_only",
     "paywalled_unverified", "paywalled_trial_list_unverified",
     "Abstract prints 7 articles (N=2,321), RR 0.63 [0.52-0.76] matching Fig 2; period 2013-2017; exact trial list behind T&F HTTP 403; PubMed year 2018 vs Fig 2 2017"),
    ("F2-16", "Ting Liu (2017)", 16, "Ref16", "29086236", "", "10.1007/s11684-017-0565-0",
     "Benralizumab", "eosinophilic_dose_rcts", -0.5276, 0.0684, 0.59, 0.52, 0.68, 4.8,
     "5", "1951", "NA", "NA",
     "Adult/adolescent (12-75y)", "unavailable_http_503_abstract_only",
     "paywalled_unverified", "paywalled_trial_list_unverified",
     "Abstract prints 5 studies (N=1,951), search to Jan 2017 (period 2013-2016); exact trial list unavailable (Springer HTTP 503); PubMed year 2018 vs Fig 2 2017"),
    ("F2-17", "Jinfeng Li (2019)", 0, "UNASSIGNED", "", "", "",
     "Unassigned_in_Fig2_likely_Res", "ambiguous_attribution_supplement_linked", -0.4620, 0.0851, 0.63, 0.53, 0.74, 4.3,
     "NA", "NA", "NA", "NA",
     "Unresolved (likely 12-75y if Ref 8)", "supplement_docx_table_s4_row13",
     "unresolved_supplement_linked", "likely_ref8_reslizumab_neutral",
     "Not assigned a ref number in Fig 2 or name in Table 1, but Data_Sheet_1.docx Table S4 (AMSTAR 2) row 13 'Jinfeng Li (2019)' (Low) aligns with Table 1 row 13 'Li et al. (8)' (Reslizumab, PMID 27435534); S3A repeats RR 0.63 [0.53; 0.74] in anti-IL-5/5R; S4A/B FEV1 0.16 [0.10, 0.23] and ACQ -0.26 [-0.36, -0.16] match PMID 27435534 SMDs; OR 0.46 -> RR 0.63 plausible at baseline risk ~0.50; year label ambiguous (2019 vs 2016/2017); no definitive error claim"),
    ("F2-18", "Jonghoo Lee (2022B)", 25, "Ref25", "35619574", "PMC9171665", "10.3349/ymj.2022.63.6.511",
     "Benralizumab", "t2_interleukin_subgroup", -0.5447, 0.1428, 0.58, 0.44, 0.77, 2.8,
     "3", "1687", "3", "1687",
     "Adult/adolescent (>=12y)", "full_text_oa_plus_fig2_jpg",
     "endpoint_verified_fulltext", "overlapping_subset_of_F2-22_F2-25",
     "Fig 2 (1.1.1) includes 30mg Q8W + plc arms of SIROCCO (805), CALIMA (734), ZONDA (148 vs whole-trial 220) = 1,687 (no Q4W arms)"),
    ("F2-19", "Jonghoo Lee (2022M)", 25, "Ref25", "35619574", "PMC9171665", "10.3349/ymj.2022.63.6.511",
     "Mepolizumab", "t2_interleukin_subgroup", -0.6733, 0.0647, 0.51, 0.45, 0.58, 4.9,
     "5", "1822", "5", "1822",
     "Adult/adolescent (>=12y)", "full_text_oa_plus_fig2_jpg",
     "endpoint_verified_fulltext", "overlapping_subset_with_mensa_shared_plc",
     "Fig 2 (1.1.4) sums 1,822 (910/912) across 5 RCTs: SIRIUS (135), MUSCA (551), Haldar 2009 (61), MENSA IV+SC (767; shared plc n=191 counted in both arm totals, 576 unique), DREAM 75mg IV (308 vs whole-trial 621)"),
    ("F2-20", "Jonghoo Lee (2022R)", 25, "Ref25", "35619574", "PMC9171665", "10.3349/ymj.2022.63.6.511",
     "Reslizumab", "t2_interleukin_subgroup", -0.7765, 0.1147, 0.46, 0.37, 0.58, 3.5,
     "1_pooled_pub", "953", "2", "953",
     "Adult/adolescent (12-75y)", "full_text_oa_plus_fig2_jpg",
     "endpoint_verified_fulltext", "same_rounded_summary_as_F2-23",
     "Fig 2 (1.1.5) uses single pooled pub Castro 2015 (NCT01287039+NCT01285323, 477/476=953; unrounded log[Rate Ratio]=-0.7695, SE=0.1147 -> rounds to 0.46 [0.37, 0.58]). Identical 2-dec row to F2-23, though identical rounded estimates alone cannot prove identical inputs"),
    ("F2-21", "Ioana Agache (2020M)a", 26, "Ref26", "32034960", "", "10.1111/all.14221",
     "Mepolizumab", "eaaci_eosinophilic", -0.6931, 0.1408, 0.50, 0.38, 0.66, 2.8,
     "28_total_pubs", "11619_total", "3", "1071",
     "Adult/adolescent (12-75y)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "overlapping_3_rcts_point_est_diff",
     "all.14221 abstract (p. 1024), Results 3.3.1 (p. 1027), and Table 5 GRADE (p. 1033) ALL print IRR 0.49 (0.38 to 0.66), n=1,071 (MUSCA 551+SIRIUS 135+MENSA SC/plc 385), 3 RCTs (refs 45-47). PMC12162592 Fig 2 prints 0.50 [0.38; 0.66] (geometric midpoint 0.5008)"),
    ("F2-22", "Ioana Agache (2020B)a", 26, "Ref26", "32034960", "", "10.1111/all.14221",
     "Benralizumab", "eaaci_eosinophilic", -0.6349, 0.1564, 0.53, 0.39, 0.72, 2.5,
     "28_total_pubs", "11619_total", "3", "1373",
     "Adult/adolescent (12-75y; eos subgroup)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "overlapping_3_rcts_eos_subgroup",
     "Verified from all.14221 Table 3 (p. 1031) & Results 3.3.1: 3 RCTs (refs 39-41: SIROCCO, CALIMA, ZONDA), subgroup n=1,373 (vs whole-trial proxy 1,205+1,306+220=2,731), IRR 0.53 (0.39-0.72)"),
    ("F2-23", "Ioana Agache (2020R)a", 26, "Ref26", "32034960", "", "10.1111/all.14221",
     "Reslizumab", "eaaci_eosinophilic", -0.7765, 0.1147, 0.46, 0.37, 0.58, 3.5,
     "28_total_pubs", "11619_total", "3", "1059",
     "Adult/adolescent (12-75y)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "same_rounded_summary_as_F2-20",
     "Verified from all.14221 Table 7 (pp. 1036-1037): n=1,059 across 3 RCTs (refs 52-53: Castro 2011 n=106 + Castro 2015 n=953); footnote c notes 15w risk ratio (ref 52) vs 52w rate ratio (ref 53). 953 (two trials) is plausible for 52w; identical rounded estimate (0.46 [0.37, 0.58]) alone cannot prove identical inputs"),
    ("F2-24", "Ioana Agache (2020B)b", 27, "Ref27", "32064642", "", "10.1111/all.14235",
     "Benralizumab", "eaaci_allergic", -0.4620, 0.1231, 0.63, 0.50, 0.81, 3.3,
     "37_total_pubs", "11138_total", "2", "297",
     "Adult/adolescent (12-75y; atopy subgroup)", "full_text_oa_sfera_pdf",
     "endpoint_verified_fulltext", "overlapping_2_rcts_atopy_subgroup",
     "Verified from all.14235 Table 1 (p. 1048) & Results 3.3.1: 2 RCTs via ref 34 (Chipps 2018 atopy/IgE post-hoc of SIROCCO+CALIMA), subgroup n=297 (vs whole-trial proxy 2,511), IRR 0.63 (0.50-0.81)"),
    ("F2-25", "Christos Kyriakopoulos (2024MRB)", 30, "Ref30", "38657997", "PMC11040390", "10.1183/16000617.0238-2023",
     "Anti-IL-5/5R", "combined_m_r_b_licensed", -0.5447, 0.0658, 0.58, 0.51, 0.66, 4.9,
     "17_in_T1", "5415_in_T1", "10", "3868",
     "Adult/adolescent (>=12y)", "full_text_pmc_html_plus_fig2_jpg",
     "endpoint_verified_fulltext", "broad_class_overlap_with_lee_agache",
     "Fig 2a (ERR-0238-2023.02.jpg) pools 10 rows (n=3,868; 2,031/1,837): B=5 (Harrison, ZONDA 148, SIROCCO 534, CALIMA 734, Castro 2014 443), M=4 (SIRIUS 135, MENSA 385, DREAM 308, Haldar 61), R=1 (Bernstein 2020 464). Nowak 2015 (72) listed 'Insufficient data'. 6 Table 1 rows (Panettieri, Park, Zeitlin, Flood-Page, Bjermer, Castro 2011) are NOT in Fig 2a; Castro 2015 omitted"),

    # Tezepelumab (2 rows)
    ("F2-26", "Gabriel Cavalcante Lima Chagas (2023)", 29, "Ref29", "37191902", "", "10.1007/s11882-023-01085-y",
     "Tezepelumab", "tslp_qol_and_aaer", -0.7550, 0.0923, 0.47, 0.39, 0.56, 4.1,
     "3", "1484", "NA", "NA",
     "Adult/adolescent (>=12y)", "unavailable_http_503_abstract_only",
     "abstract_arithmetic_inferred", "abstract_overlap_with_F2-27",
     "Abstract sum NAVIGATOR (1,059)+SOURCE (150)+PATHWAY 210mg/plc (275)=1,484; abstract mislabels AAER as MD 0.47 [0.39-0.56] and prints inverted AQLQ CI [0.33, -0.35] (Springer HTTP 503)"),
    ("F2-27", "Christos Kyriakopoulos (2024T)", 30, "Ref30", "38657997", "PMC11040390", "10.1183/16000617.0238-2023",
     "Tezepelumab", "tslp_licensed_210mg", -0.7985, 0.2011, 0.45, 0.30, 0.66, 1.8,
     "3", "1502", "3", "1502",
     "Adult/adolescent (>=12y)", "full_text_pmc_html_plus_fig2_jpg",
     "endpoint_verified_fulltext", "overlapping_3_rcts_with_chagas_abstract",
     "Fig 2a (ERR-0238-2023.02.jpg) exact 3 RCTs: NAVIGATOR (528/531=1,059)+SOURCE (74/76=150)+PATHWAY 210mg/plc (145/148=293) = 1,502 (747/755); RR 0.45 (0.30-0.66)"),
]

# Verify exact reference/row counts
assigned_refs = sorted({r[3] for r in FIG2_ROWS if r[3] != "UNASSIGNED"})
assigned_rows = [r for r in FIG2_ROWS if r[3] != "UNASSIGNED"]
rows_25_30 = [r for r in FIG2_ROWS if r[3] in ("Ref25", "Ref26", "Ref27", "Ref28", "Ref30")]
assert len(FIG2_ROWS) == 27
assert len(assigned_refs) == 14 and len(assigned_rows) == 26
assert len(rows_25_30) == 17

# ---------------------------------------------------------------------------
# 2. Master Primary Trial Registry (whole-trial randomized counts are PROXIES
#    whenever a review uses selected dose arms or biomarker/phenotype subgroups!)
# Fields: trial_key -> (drug, nct_id, short_name, primary_pmid, randomized_n_proxy,
#                     age_group, design_role, cohort_key)
# ---------------------------------------------------------------------------
TRIALS = {
    # Omalizumab
    "Milgrom2001": ("Omalizumab", "", "Milgrom 2001 (Pediatrics)", "11483846", 334,
                    "Pediatric (6-12y)", "exacerbation_pivotal", "Oma_Milgrom2001"),
    "Lanier2009": ("Omalizumab", "NCT00079937", "Lanier 2009 (JACI)", "19910033", 627,
                   "Pediatric (6-11y)", "exacerbation_pivotal", "Oma_Lanier2009"),
    "Busse2011": ("Omalizumab", "NCT00377572", "Busse 2011 / ICATA (NEJM)", "21410369", 419,
                  "Pediatric/youth (6-20y)", "exacerbation_pivotal", "Oma_Busse2011"),
    "Busse2001": ("Omalizumab", "", "Busse 2001 / Study 008 core (JACI)", "11496232", 525,
                  "Adult/adolescent (12-74y)", "exacerbation_pivotal", "Oma_Study008"),
    "Finn2003": ("Omalizumab", "", "Finn 2003 / Study 008 52w QOL (JACI)", "12589345", 525,
                 "Adult/adolescent (12-74y)", "qol_report_of_core", "Oma_Study008"),
    "Lanier2003": ("Omalizumab", "", "Lanier 2003 / Study 008 24w ext (AAAI)", "12952109", 460,
                   "Adult/adolescent (12-74y)", "extension_report", "Oma_Study008"),
    "Soler2001": ("Omalizumab", "", "Soler 2001 / Study 009 core (ERJ)", "11529281", 546,
                  "Adult/adolescent (12-76y)", "exacerbation_pivotal", "Oma_Study009"),
    "Buhl2002": ("Omalizumab", "", "Buhl 2002 / Study 009 52w QOL (ERJ)", "12449159", 546,
                 "Adult/adolescent (12-76y)", "qol_report_of_core", "Oma_Study009"),
    "Ayres2004": ("Omalizumab", "", "Ayres 2004 / ETOPA (Allergy)", "15180756", 312,
                  "Adult/adolescent (12-73y)", "open_label_exacerbation", "Oma_ETOPA"),
    "Niven2008": ("Omalizumab", "", "Niven 2008 / ETOPA EU subgroup (Respir Med)", "18657960", 164,
                  "Adult/adolescent (mean 39y)", "subgroup_of_open_label", "Oma_ETOPA"),
    "Bousquet2011": ("Omalizumab", "", "Bousquet 2011 (Allergy)", "", 400,
                     "Adult/adolescent", "exacerbation_pivotal", "Oma_Bousquet2011"),
    "Garcia2013": ("Omalizumab", "", "Garcia 2013", "", 41,
                   "Adult", "phase2_small", "Oma_Garcia2013"),
    "Hanania2011": ("Omalizumab", "", "Hanania 2011 / EXTRA (Ann Intern Med)", "", 848,
                    "Adult/adolescent (12-75y)", "exacerbation_pivotal", "Oma_Hanania2011"),
    "Hanania2013_eos": ("Omalizumab", "", "Hanania 2013 / EXTRA biomarker subgroup (AJRCCM)", "", 850,
                        "Adult/adolescent (12-75y)", "biomarker_subgroup_of_EXTRA", "Oma_Hanania2011"),
    "Busse2013_eos": ("Omalizumab", "", "Busse 2013 / atopic eos subgroup (JACI, PMID 23591271)", "23591271", 328,
                      "Adult/adolescent (12-75y)", "biomarker_subgroup_of_mITTe_328", "Oma_Busse2013"),
    "Humbert2005": ("Omalizumab", "", "Humbert 2005 / INNOVATE (Allergy)", "", 419,
                    "Adult/adolescent (12-75y)", "exacerbation_pivotal", "Oma_Humbert2005"),
    "Li2016_oma": ("Omalizumab", "", "Li 2016 (Chinese phase 3)", "", 609,
                   "Adult/adolescent", "exacerbation_pivotal", "Oma_Li2016"),
    "Vignola2004": ("Omalizumab", "", "Vignola 2004 / SOLAR (Allergy)", "", 405,
                    "Adult/adolescent", "exacerbation_pivotal", "Oma_Vignola2004"),

    # Dupilumab (aligned with dupilumab_trial_matrix.csv)
    "Wenzel2013": ("Dupilumab", "NCT01312961", "Wenzel 2013 (NEJM)", "23688323", 104,
                   "Adults (>=18y)", "phase2_dose_ranging", "Dup_Wenzel2013"),
    "Wenzel2016": ("Dupilumab", "NCT01854047", "Wenzel 2016 (Lancet)", "27130691", 776,
                   "Adults (>=18y)", "phase2_dose_ranging", "Dup_Wenzel2016"),
    "QUEST2018": ("Dupilumab", "NCT02414854", "Castro 2018 / QUEST (NEJM)", "29782217", 1902,
                  "Adults+adolescents (>=12y)", "exacerbation_pivotal", "Dup_QUEST2018"),
    "VENTURE2018": ("Dupilumab", "NCT02528214", "Rabe 2018 / VENTURE (NEJM)", "29782224", 210,
                    "Adults+adolescents (>=12y)", "ocs_sparing", "Dup_VENTURE2018"),

    # Benralizumab (note ZONDA whole-trial 220 vs Q8W+plc 148!)
    "SIROCCO2016": ("Benralizumab", "NCT01928771", "Bleecker 2016 / SIROCCO (Lancet)", "27609408", 1205,
                    "Adults+adolescents (12-75y)", "exacerbation_pivotal", "Ben_SIROCCO"),
    "CALIMA2016": ("Benralizumab", "NCT01914757", "FitzGerald 2016 / CALIMA (Lancet)", "27609406", 1306,
                   "Adults+adolescents (12-75y)", "exacerbation_pivotal", "Ben_CALIMA"),
    "ZONDA2017": ("Benralizumab", "NCT02075255", "Nair 2017 / ZONDA (NEJM)", "28530840", 220,
                  "Adults (18-75y)", "ocs_sparing", "Ben_ZONDA"),
    "Castro2014_ben": ("Benralizumab", "NCT01238861", "Castro 2014 (Lancet Respir Med)", "25306557", 444,
                       "Adults (18-75y)", "phase2_dose_ranging", "Ben_Castro2014"),
    "Harrison2021": ("Benralizumab", "NCT03170271", "Harrison 2021 / ANDHI (Lancet Respir Med)", "33357499", 656,
                     "Adults (18-75y)", "exacerbation_pivotal", "Ben_ANDHI"),
    "Nowak2015": ("Benralizumab", "NCT00768079", "Nowak 2015 (JACI)", "25445859", 74,
                  "Adults (20-60y)", "phase2_ed_single_dose", "Ben_Nowak2015"),

    # Mepolizumab (note DREAM whole-trial 621 vs 75mg IV+plc 308!)
    "SIRIUS2014": ("Mepolizumab", "NCT01691508", "Bel 2014 / SIRIUS (NEJM)", "25199060", 135,
                   "Adults+adolescents (>=12y)", "ocs_sparing", "Mep_SIRIUS"),
    "MUSCA2017": ("Mepolizumab", "NCT02281318", "Chupp 2017 / MUSCA (Lancet Respir Med)", "28395936", 551,
                  "Adults+adolescents (>=12y)", "exacerbation_pivotal", "Mep_MUSCA"),
    "Haldar2009": ("Mepolizumab", "", "Haldar 2009 (NEJM)", "19264686", 61,
                   "Adults", "exacerbation_pivotal", "Mep_Haldar2009"),
    "MENSA2014": ("Mepolizumab", "NCT01691521", "Ortega 2014 / MENSA (NEJM)", "25199059", 576,
                  "Adults+adolescents (>=12y)", "exacerbation_pivotal", "Mep_MENSA"),
    "DREAM2012": ("Mepolizumab", "NCT01000506", "Pavord 2012 / DREAM (Lancet)", "22901886", 621,
                  "Adults+adolescents (12-74y)", "exacerbation_pivotal", "Mep_DREAM"),

    # Reslizumab (split Castro 2015 into two separate trial IDs: NCT01287039 [489] & NCT01285323 [464])
    "Castro2015_3082": ("Reslizumab", "NCT01287039",
                        "Castro 2015 Study 1 / 3082 (Lancet Respir Med)", "25736990", 489,
                        "Adults+adolescents (12-75y)", "exacerbation_pivotal", "Res_NCT01287039"),
    "Castro2015_3083": ("Reslizumab", "NCT01285323",
                        "Castro 2015 Study 2 / 3083 (Lancet Respir Med)", "25736990", 464,
                        "Adults+adolescents (12-75y)", "exacerbation_pivotal", "Res_NCT01285323"),
    "Bernstein2020": ("Reslizumab", "NCT02452190;NCT02501629", "Bernstein 2020 (Lancet Respir Med)", "32066536", 464,
                      "Adults+adolescents (>=12y)", "exacerbation_pivotal", "Res_Bernstein2020"),
    "Castro2011_res": ("Reslizumab", "", "Castro 2011 (AJRCCM)", "21852542", 106,
                       "Adults", "phase2_dose_ranging", "Res_Castro2011"),

    # Tezepelumab
    "PATHWAY2017": ("Tezepelumab", "NCT02054130", "Corren 2017 / PATHWAY (NEJM)", "28877011", 550,
                    "Adults (18-75y)", "phase2_dose_ranging", "Tez_PATHWAY"),
    "NAVIGATOR2021": ("Tezepelumab", "NCT03347279", "Menzies-Gow 2021 / NAVIGATOR (NEJM)", "33979488", 1061,
                      "Adults+adolescents (12-80y)", "exacerbation_pivotal", "Tez_NAVIGATOR"),
    "SOURCE2022": ("Tezepelumab", "NCT03406078", "Wechsler 2022 / SOURCE (Lancet Respir Med)", "35364018", 150,
                   "Adults (18-80y)", "ocs_sparing", "Tez_SOURCE"),
}

# ---------------------------------------------------------------------------
# 3. Review x Trial Matrix (endpoint-verified vs abstract-inferred vs unverified)
# Tuple: (row_id, trial_key, inclusion_status, endpoint_or_subgroup_n,
#         endpoint_weight_pct, is_zero_weight_row, is_subgroup_proxy,
#         evidence_scope, evidence_note)
# Missing numeric totals/weights use "NA", NEVER 0.
# ---------------------------------------------------------------------------
MATRIX_ENTRIES = [
    # F2-01 Fu 2020/2021 (abstract-only; HTTP 403 T&F)
    ("F2-01", "Milgrom2001", "ABSTRACT_ARITHMETIC", "334", "NA", "NA", "NO", "abstract_arithmetic_inferred",
     "334+627+419=1,380 matches Table 1 & abstract (3 RCTs/4 pubs); full text HTTP 403"),
    ("F2-01", "Lanier2009", "ABSTRACT_ARITHMETIC", "627", "NA", "NA", "NO", "abstract_arithmetic_inferred",
     "PMID 19910033 reports 627 randomized; matches N=1,380 sum (full text HTTP 403)"),
    ("F2-01", "Busse2011", "ABSTRACT_ARITHMETIC", "419", "NA", "NA", "NO", "abstract_arithmetic_inferred",
     "NCT00377572 ICATA N=419 (full text HTTP 403)"),

    # F2-02 Lai 2015 (PMC4314644 Fig 2 srep08191-f2.jpg: 5 weighted rows = 1,243/911 = 2,154; Finn 2003 ABSENT!)
    ("F2-02", "Buhl2002", "YES_ENDPOINT", "483", "22.6", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2 (srep08191-f2.jpg): 254/229=483 (22.6% wt; Study 009). Table 1 prints control n=299 (254/299=553)"),
    ("F2-02", "Busse2011", "YES_ENDPOINT", "419", "27.3", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2: 208/211=419 (27.3% wt; 60w ICATA)"),
    ("F2-02", "Lanier2003", "YES_ENDPOINT_EXT_OVERLAP", "460", "28.5", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2: 245/215=460 (28.5% wt; Study 008 24w ext). Finn 2003 is absent from Fig 2; Age col in Table 1 repeats FEV1 68.8/68.2"),
    ("F2-02", "Lanier2009", "YES_ENDPOINT", "628", "4.1", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2: 421/207=628 (4.1% wt; matches NCT00079937 enrollment 628 vs PMID 19910033 n=627)"),
    ("F2-02", "Niven2008", "YES_ENDPOINT", "164", "17.5", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2: 115/49=164 (17.5% wt; ETOPA EU open-label subgroup of Ayres 2004 N=312)"),
    ("F2-02", "Finn2003", "ABSENT_FROM_FIG2_CITED_TABLES_1_TO_3", "NA", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "Absent from Fig 2 (srep08191-f2.jpg) exacerbation pool, but cited in Tables 1-3 (Ref 44, incl. Table 3 'All trials')"),

    # F2-03 Lang 2023 (PDF not extracted)
    ("F2-03", "UNVERIFIED_F2_03", "UNVERIFIED_PAYWALLED", "NA", "NA", "NA", "NA", "paywalled_unverified",
     "7 pediatric RCTs (6-17y, 2002-2021, incl. CNKI/Wanfang, N=2,682); full PDF not extracted"),

    # F2-04 Rodrigo 2015 (abstract-only; HTTP 403 Wiley)
    ("F2-04", "Milgrom2001", "ABSTRACT_ARITHMETIC", "334", "NA", "NA", "NO", "abstract_arithmetic_inferred",
     "334+628+419=1,381 matches Table 1 & abstract (3 RCTs); full text HTTP 403"),
    ("F2-04", "Lanier2009", "ABSTRACT_ARITHMETIC", "628", "NA", "NA", "NO", "abstract_arithmetic_inferred",
     "NCT00079937 enrollment 628 (1-patient diff vs Fu 2021 627); full text HTTP 403"),
    ("F2-04", "Busse2011", "ABSTRACT_ARITHMETIC", "419", "NA", "NA", "NO", "abstract_arithmetic_inferred",
     "NCT00377572 ICATA N=419 (full text HTTP 403)"),

    # F2-05 Agache 2020O a (all.14221 Table 6, p. 1035: refs 48, 50, 51 -> 4 RCTs via Casale 2018 PMC5813202; per-study n unresolved!)
    ("F2-05", "Hanania2013_eos", "YES_ENDPOINT_SUBGROUP", "414", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 6 ref 48: subgroup proxy n=414 (whole-trial EXTRA proxy=850); Table 6 prints 779 total ONLY, footnote j attaches to %FEV1 (not exacerbations); exact per-study n/weight in 779 unresolved"),
    ("F2-05", "Busse2013_eos", "YES_ENDPOINT_SUBGROUP", "51", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 6 ref 50: eosinophilic subgroup proxy n=51 (whole-trial mITTe proxy=328 [157/171] verified via Medicinraadet PDF pp. 192 & 195); Table 6 prints 779 total ONLY, footnote j attaches to %FEV1; do not back-calculate 314"),
    ("F2-05", "Busse2001", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "Cohort mapping only: all.14221 Table 6 ref 51 Casale 2018 (PMC5813202, ref 22) -> Study 008 (whole-trial proxy=525); Fig 2 (ALL-73-490-g002.jpg) gives 664 (>=200), 442 (>=300), 260 (>=400); per-study n/weight in Table 6 779 unresolved (do not back-calculate 314)"),
    ("F2-05", "Soler2001", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "Cohort mapping only: all.14221 Table 6 ref 51 Casale 2018 (PMC5813202, ref 23) -> Study 009 (whole-trial proxy=546); Fig 2 (ALL-73-490-g002.jpg) gives 664 (>=200), 442 (>=300), 260 (>=400); per-study n/weight in Table 6 779 unresolved (do not back-calculate 314)"),

    # F2-06 Agache 2020O b (all.14235 Table 3, p. 1050: 6 cited RCT sources refs 42,44,51,54,55,68 may overlap, n=2,772; fn f is risk-ratio!)
    ("F2-06", "Ayres2004", "YES_ENDPOINT", "312", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14235 Table 3 ref 42 (ETOPA open-label N=312; may overlap Niven 2008 ref 55); footnote f describes a risk-ratio analysis at 24-28w and 48-52w (also citing ref 63 Vignola & ref 68 Lanier twice) rather than direct IRR proof; exact study weights unverified"),
    ("F2-06", "Bousquet2011", "YES_ENDPOINT", "400", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14235 Table 3 ref 44; footnote f is a risk-ratio analysis rather than direct IRR proof; exact study weights unverified"),
    ("F2-06", "Hanania2011", "YES_ENDPOINT", "850", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14235 Table 3 ref 51 (EXTRA; 850+312+400+419+164+627=2,772); exact study weights unverified"),
    ("F2-06", "Humbert2005", "YES_ENDPOINT", "419", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14235 Table 3 ref 54 (INNOVATE); footnote f is a risk-ratio analysis rather than direct IRR proof; exact study weights unverified"),
    ("F2-06", "Niven2008", "YES_ENDPOINT_EXT_OVERLAP", "164", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14235 Table 3 ref 55 (ETOPA EU open-label subgroup; may overlap Ayres 2004 ref 42); footnote f describes a risk-ratio analysis rather than direct IRR proof; exact study weights unverified"),
    ("F2-06", "Lanier2009", "YES_ENDPOINT", "627", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14235 Table 3 ref 68 (pediatric 6-12y, PMID 19910033 N=627; cited twice in risk-ratio fn f at 24-28w and 48-52w); exact study weights unverified"),

    # F2-07 Kyriakopoulos 2024O (ERR-0238-2023.02.jpg Fig 2a: 9 weighted rows=4,019 + zero-wt Soler 546 = subtotal 4,565)
    ("F2-07", "Li2016_oma", "YES_ENDPOINT", "609", "6.31", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 310/299=609 (6.31% wt)"),
    ("F2-07", "Garcia2013", "YES_ENDPOINT", "41", "2.09", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 20/21=41 (2.09% wt)"),
    ("F2-07", "Bousquet2011", "YES_ENDPOINT", "400", "12.62", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 272/128=400 (12.62% wt)"),
    ("F2-07", "Hanania2011", "YES_ENDPOINT", "848", "17.85", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 427/421=848 (17.85% wt)"),
    ("F2-07", "Humbert2005", "YES_ENDPOINT", "419", "13.29", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 209/210=419 (13.29% wt)"),
    ("F2-07", "Ayres2004", "YES_ENDPOINT", "312", "13.02", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 206/106=312 (13.02% wt)"),
    ("F2-07", "Vignola2004", "YES_ENDPOINT", "405", "9.58", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 209/196=405 (9.58% wt)"),
    ("F2-07", "Lanier2003", "YES_ENDPOINT_EXT_OVERLAP", "460", "14.03", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2a weighted: 245/215=460 (14.03% wt; 24w ext of Busse 2001). Repeated participants across follow-up periods, not proof of duplicated events"),
    ("F2-07", "Busse2001", "YES_ENDPOINT", "525", "11.21", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2a weighted: 268/257=525 (11.21% wt; 16+12w Study 008 core)"),
    ("F2-07", "Soler2001", "LISTED_ZERO_WEIGHT", "546", "0.00", "YES", "NO", "endpoint_verified_fulltext",
     "Fig 2a zero-weight row: 274/272=546 '(Insufficient data)'; included in displayed subtotal 2,440/2,125=4,565 but NOT weighted in RR 0.62 [0.53-0.73]"),

    # F2-08..F2-14 Dupilumab (aligned with dupilumab_trial_matrix.csv)
    ("F2-08", "Wenzel2016", "YES_ENDPOINT_POSTHOC_DUP", "1158", "NA", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 9 (body mislabels Fig. 8): 4 dose arms vs shared plc n=158 (769 treated) + post-hoc Weinstein 2018 PAR (389)"),
    ("F2-08", "QUEST2018", "YES_ENDPOINT", "1897", "NA", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 9 (2 subgroups); Table 1 prints 631/313+632/321=1,897 vs primary QUEST 1,902 (-5 diff)"),
    ("F2-08", "VENTURE2018", "YES_ENDPOINT", "210", "NA", "NO", "NO", "endpoint_verified_fulltext", "Fig 9: 300mg q2w (103/107=210)"),

    ("F2-09", "Wenzel2013", "ABSTRACT_ARITHMETIC", "NA", "NA", "NA", "NA", "abstract_arithmetic_inferred",
     "Abstract reports 4 RCTs N=2,992 (==104+776+1,902+210); per-trial exacerbation inclusion unverified (HTTP 403)"),
    ("F2-09", "Wenzel2016", "ABSTRACT_ARITHMETIC", "NA", "NA", "NA", "NA", "abstract_arithmetic_inferred",
     "Abstract total N=2,992; per-trial exacerbation arm count unverified (HTTP 403)"),
    ("F2-09", "QUEST2018", "ABSTRACT_ARITHMETIC", "NA", "NA", "NA", "NA", "abstract_arithmetic_inferred",
     "Abstract total N=2,992; per-trial exacerbation arm count unverified (HTTP 403)"),
    ("F2-09", "VENTURE2018", "ABSTRACT_ARITHMETIC", "NA", "NA", "NA", "NA", "abstract_arithmetic_inferred",
     "Abstract total N=2,992; per-trial exacerbation arm count unverified (HTTP 403)"),

    ("F2-10", "Wenzel2016", "YES_ENDPOINT_SHARED_PLC", "623", "NA", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2 (1.1.2): 200mg (150/158=308)+300mg (157/158=315)=623; shared plc n=158 counted in both arm totals (465 unique)"),
    ("F2-10", "QUEST2018", "YES_ENDPOINT", "1902", "NA", "NO", "NO", "endpoint_verified_fulltext", "Fig 2 (1.1.2): 631/317+633/321=1,902"),
    ("F2-10", "VENTURE2018", "YES_ENDPOINT", "210", "NA", "NO", "NO", "endpoint_verified_fulltext", "Fig 2 (1.1.2): 103/107=210"),

    ("F2-11", "Wenzel2016", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 4 ref 42 (total subgroup n=1,712 across refs 42-44; per-trial subgroup n not printed)"),
    ("F2-11", "QUEST2018", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 4 ref 43 (total subgroup n=1,712 across refs 42-44; per-trial subgroup n not printed)"),
    ("F2-11", "VENTURE2018", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 4 ref 44 (total subgroup n=1,712 across refs 42-44; per-trial subgroup n not printed)"),

    ("F2-12", "QUEST2018", "YES_ENDPOINT_SUBGROUP", "1083", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14235 Table 2 ref 38 ONLY: Corren 2019/2020 (PMID 31521831) allergic asthma subgroup of QUEST (n=1,083 = 721/362)"),

    ("F2-13", "Wenzel2016", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14268 Table 2 ref 26 (N=776); Table 3 AER=2,735 vs FEV1 analysis count=2,577 (diff=158); per-arm plot not bundled"),
    ("F2-13", "QUEST2018", "YES_ENDPOINT", "1902", "NA", "NA", "NO", "endpoint_verified_fulltext", "all.14268 Table 2 ref 27 (N=1,902, 52w)"),
    ("F2-13", "VENTURE2018", "YES_ENDPOINT", "210", "NA", "NA", "NO", "endpoint_verified_fulltext", "all.14268 Table 2 ref 28 (N=210, 24w)"),

    ("F2-14", "Wenzel2016", "YES_ENDPOINT_SUBSET_ARMS", "314", "19.69", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a (ERR-0238-2023.02.jpg): 156/158=314 (19.69% wt; Table 1 prints 157/158=315; 300mg q2w)"),
    ("F2-14", "QUEST2018", "YES_ENDPOINT_SUBSET_ARMS", "954", "49.99", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a: 633/321=954 (49.99% wt; 300mg q2w only)"),
    ("F2-14", "VENTURE2018", "YES_ENDPOINT_SUBSET_ARMS", "210", "30.32", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2a: 103/107=210 (30.32% wt; 300mg q2w); Wenzel 2013 appears ONLY in Fig 2b hospitalizations"),

    # F2-15 Tian 2017/2018 (paywalled T&F HTTP 403)
    ("F2-15", "UNVERIFIED_F2_15", "UNVERIFIED_PAYWALLED", "NA", "NA", "NA", "NA", "paywalled_unverified",
     "7 benralizumab articles (2013-2017, N=2,321); full text behind T&F HTTP 403"),

    # F2-16 Liu 2017/2018 (Springer HTTP 503)
    ("F2-16", "UNVERIFIED_F2_16", "UNVERIFIED_PAYWALLED", "NA", "NA", "NA", "NA", "paywalled_unverified",
     "5 benralizumab studies (2013-2016, N=1,951); full text unavailable (Springer HTTP 503)"),

    # F2-17 Jinfeng Li (2019) — supplement-linked ambiguous attribution
    ("F2-17", "UNRESOLVED_F2_17", "UNRESOLVED_SUPPLEMENT_LINKED", "NA", "NA", "NA", "NA", "unresolved_supplement_linked",
     "Unassigned in Fig 2; Data_Sheet_1.docx Table S4 row 13 aligns with Table 1 row 13 (Ref 8, reslizumab, PMID 27435534); S4A/B match SMDs; no trial list extracted (HTTP 403)"),

    # F2-18 Lee 2022B (PMC9171665 Fig 2 1.1.1: 835/852=1,687)
    ("F2-18", "SIROCCO2016", "YES_ENDPOINT_SUBSET_ARMS", "805", "NA", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2 (1.1.1): Eos>=300 (267/267)+<300 (131/140)=805 (30mg Q8W+plc; whole-trial proxy=1,205)"),
    ("F2-18", "CALIMA2016", "YES_ENDPOINT_SUBSET_ARMS", "734", "NA", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2 (1.1.1): Eos>=300 (239/248)+<300 (125/122)=734 (30mg Q8W+plc; whole-trial proxy=1,306)"),
    ("F2-18", "ZONDA2017", "YES_ENDPOINT_SUBSET_ARMS", "148", "NA", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2 (1.1.1): 30mg Q8W (73/75)=148 (whole-trial proxy=220)"),

    # F2-19 Lee 2022M (PMC9171665 Fig 2 1.1.4: 910/912=1,822)
    ("F2-19", "SIRIUS2014", "YES_ENDPOINT", "135", "3.7", "NO", "NO", "endpoint_verified_fulltext", "Fig 2 (1.1.4): 69/66=135"),
    ("F2-19", "MUSCA2017", "YES_ENDPOINT", "551", "4.3", "NO", "NO", "endpoint_verified_fulltext", "Fig 2 (1.1.4): 274/277=551"),
    ("F2-19", "Haldar2009", "YES_ENDPOINT", "61", "2.8", "NO", "NO", "endpoint_verified_fulltext", "Fig 2 (1.1.4): 29/32=61"),
    ("F2-19", "MENSA2014", "YES_ENDPOINT_SHARED_PLC", "767", "8.5", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2 (1.1.4): IV 191/191 (4.3%)+SC 194/191 (4.2%)=767; shared plc n=191 counted in both arm totals (576 unique)"),
    ("F2-19", "DREAM2012", "YES_ENDPOINT_SUBSET_ARMS", "308", "4.3", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2 (1.1.4): 75mg IV (153/155)=308 (whole-trial proxy=621)"),

    # F2-20 Lee 2022R (PMC9171665 Fig 2 1.1.5: Castro 2015 split into NCT01287039 [489] & NCT01285323 [464] = 953)
    ("F2-20", "Castro2015_3082", "YES_ENDPOINT_POOLED_PUB", "489", "NA", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2 (1.1.5) pooled pub Castro 2015 Study 1 (NCT01287039, 245/244=489); combined log[Rate Ratio]=-0.7695, SE=0.1147 -> 0.46 [0.37, 0.58]"),
    ("F2-20", "Castro2015_3083", "YES_ENDPOINT_POOLED_PUB", "464", "NA", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2 (1.1.5) pooled pub Castro 2015 Study 2 (NCT01285323, 232/232=464); combined total=953 (477/476)"),

    # F2-21 Agache 2020M a (all.14221 Table 5, p. 1033: 3 RCTs refs 45-47, n=1,071)
    ("F2-21", "MUSCA2017", "YES_ENDPOINT", "551", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14221 Table 5 ref 45 (N=551, 24w)"),
    ("F2-21", "SIRIUS2014", "YES_ENDPOINT", "135", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14221 Table 5 ref 46 (N=135, 24w)"),
    ("F2-21", "MENSA2014", "YES_ENDPOINT_SUBSET_ARMS", "385", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 5 ref 47 (551+135+385=1,071 exact; SC 194+plc 191=385 vs whole-trial proxy 576)"),

    # F2-22 Agache 2020B a (all.14221 Table 3, p. 1031: 3 RCTs refs 39-41, n=1,373 subgroup)
    ("F2-22", "SIROCCO2016", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 3 ref 39 (total subgroup n=1,373 across refs 39-41; whole-trial proxy=1,205)"),
    ("F2-22", "CALIMA2016", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 3 ref 40 (total subgroup n=1,373 across refs 39-41; whole-trial proxy=1,306)"),
    ("F2-22", "ZONDA2017", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14221 Table 3 ref 41 (total subgroup n=1,373 across refs 39-41; whole-trial proxy=220)"),

    # F2-23 Agache 2020R a (all.14221 Table 7, pp. 1036-1037: 3 RCTs refs 52-53, n=1,059; Castro 2015 split)
    ("F2-23", "Castro2011_res", "YES_ENDPOINT_15W_RISK", "106", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14221 Table 7 ref 52 (N=106, footnote c: 15w risk ratio)"),
    ("F2-23", "Castro2015_3082", "YES_ENDPOINT_52W_RATE", "489", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14221 Table 7 ref 53 Study 1 (NCT01287039, N=489, footnote c: 52w rate ratio)"),
    ("F2-23", "Castro2015_3083", "YES_ENDPOINT_52W_RATE", "464", "NA", "NA", "NO", "endpoint_verified_fulltext",
     "all.14221 Table 7 ref 53 Study 2 (NCT01285323, N=464, footnote c: 52w rate ratio); 106+489+464=1,059 exact"),

    # F2-24 Agache 2020B b (all.14235 Table 1, p. 1048: 2 RCTs ref 34 Chipps 2018, n=297)
    ("F2-24", "SIROCCO2016", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14235 Table 1 ref 34 (Chipps 2018 atopy/IgE post-hoc of SIROCCO+CALIMA; total subgroup n=297; whole-trial proxy=1,205)"),
    ("F2-24", "CALIMA2016", "YES_ENDPOINT_SUBGROUP", "NA", "NA", "NA", "YES", "endpoint_verified_fulltext",
     "all.14235 Table 1 ref 34 (Chipps 2018 atopy/IgE post-hoc of SIROCCO+CALIMA; total subgroup n=297; whole-trial proxy=1,306)"),

    # F2-25 Kyriakopoulos 2024MRB (ERR-0238-2023.02.jpg Fig 2a: 10 weighted rows=3,868 + zero-wt Nowak 72 = subtotal 3,940)
    ("F2-25", "Harrison2021", "YES_ENDPOINT", "656", "12.83", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 427/229=656 (12.83% wt)"),
    ("F2-25", "ZONDA2017", "YES_ENDPOINT_SUBSET_ARMS", "148", "4.32", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a weighted: 73/75=148 (4.32% wt; whole-trial proxy=220)"),
    ("F2-25", "SIROCCO2016", "YES_ENDPOINT_SUBSET_ARMS", "534", "15.14", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a weighted: 267/267=534 (15.14% wt; whole-trial proxy=1,205)"),
    ("F2-25", "CALIMA2016", "YES_ENDPOINT_SUBSET_ARMS", "734", "14.62", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a weighted: 364/370=734 (14.62% wt; whole-trial proxy=1,306)"),
    ("F2-25", "Castro2014_ben", "YES_ENDPOINT_SUBSET_ARMS", "443", "8.49", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a weighted: 221/222=443 (8.49% wt; Table 1 prints 444)"),
    ("F2-25", "SIRIUS2014", "YES_ENDPOINT", "135", "8.22", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 69/66=135 (8.22% wt)"),
    ("F2-25", "MENSA2014", "YES_ENDPOINT_SUBSET_ARMS", "385", "11.05", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a weighted: 194/191=385 (11.05% wt; whole-trial proxy=576)"),
    ("F2-25", "DREAM2012", "YES_ENDPOINT_SUBSET_ARMS", "308", "11.42", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a weighted: 153/155=308 (11.42% wt; whole-trial proxy=621)"),
    ("F2-25", "Haldar2009", "YES_ENDPOINT", "61", "4.87", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 29/32=61 (4.87% wt)"),
    ("F2-25", "Bernstein2020", "YES_ENDPOINT", "464", "9.04", "NO", "NO", "endpoint_verified_fulltext", "Fig 2a weighted: 234/230=464 (9.04% wt); Castro 2015 omitted"),
    ("F2-25", "Nowak2015", "LISTED_ZERO_WEIGHT", "72", "0.00", "YES", "NO", "endpoint_verified_fulltext",
     "Fig 2a zero-weight row: 36/36=72 '(Insufficient data)'; included in displayed subtotal 2,067/1,873=3,940 but NOT weighted in RR 0.58 [0.51-0.66]"),

    # F2-26 Chagas 2023 (abstract-only; Springer HTTP 503)
    ("F2-26", "PATHWAY2017", "ABSTRACT_ARITHMETIC", "275", "NA", "NA", "YES", "abstract_arithmetic_inferred",
     "275+1,059+150=1,484 matches Table 1 (whole-trial proxy=550); full text Springer HTTP 503"),
    ("F2-26", "NAVIGATOR2021", "ABSTRACT_ARITHMETIC", "1059", "NA", "NA", "NO", "abstract_arithmetic_inferred",
     "528+531=1,059 treated (1,061 randomized); full text Springer HTTP 503"),
    ("F2-26", "SOURCE2022", "ABSTRACT_ARITHMETIC", "150", "NA", "NA", "NO", "abstract_arithmetic_inferred",
     "74+76=150 (48w OCS-sparing); full text Springer HTTP 503"),

    # F2-27 Kyriakopoulos 2024T (ERR-0238-2023.02.jpg Fig 2a: exact 3 weighted RCTs, n=1,502)
    ("F2-27", "PATHWAY2017", "YES_ENDPOINT_SUBSET_ARMS", "293", "27.52", "NO", "YES", "endpoint_verified_fulltext",
     "Fig 2a weighted: 145/148=293 (27.52% wt; whole-trial proxy=550)"),
    ("F2-27", "NAVIGATOR2021", "YES_ENDPOINT", "1059", "43.63", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2a weighted: 528/531=1,059 (43.63% wt)"),
    ("F2-27", "SOURCE2022", "YES_ENDPOINT", "150", "28.85", "NO", "NO", "endpoint_verified_fulltext",
     "Fig 2a weighted: 74/76=150 (28.85% wt)"),
]


def calc_cca(n_entries: int, r_unique: int, c_units: int) -> float | None:
    denom = r_unique * c_units - r_unique
    if denom <= 0:
        return None
    return (n_entries - r_unique) / denom


def cca_band(val: float | None) -> str:
    if val is None:
        return "NA"
    if val > 0.15:
        return "very_high (>15%)"
    if val > 0.10:
        return "high (>10-15%)"
    if val > 0.05:
        return "moderate (>5-10%)"
    return "slight (0-5%)"


def write_csv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    # Verify Fig 2 mathematical reconstruction across all 27 rows
    z975 = 1.959963984540054
    for r in FIG2_ROWS:
        row_id, _, _, _, _, _, _, _, _, log_rr, se, rr, ci_lo, ci_hi, _wt, *_ = r
        if abs(log_rr - math.log(rr)) > 0.0002:
            raise ValueError(f"{row_id}: logRR {log_rr} != ln({rr})={math.log(rr):.4f}")
        se_check = (math.log(ci_hi) - math.log(ci_lo)) / (2.0 * z975)
        if abs(se - se_check) > 0.0015:
            raise ValueError(f"{row_id}: SE {se} != {se_check:.4f}")

    # ------------------------------------------------------------------
    # Output 1: fig2_reviews_inventory.csv (27 rows)
    # ------------------------------------------------------------------
    inv_header = [
        "row_id", "fig2_label", "ref_num", "assigned_ref", "pmid", "pmcid", "doi",
        "biologic_class", "sub_group_role", "log_rr", "se_log_rr",
        "rr", "ci_low", "ci_high", "weight_pct",
        "table1_k", "table1_n", "endpoint_verified_k", "endpoint_verified_n",
        "age_group", "access_status", "evidence_scope",
        "distinct_or_redundant", "key_discrepancy_or_note",
    ]
    inv_rows = []
    fig2_map = {}
    for r in FIG2_ROWS:
        (row_id, label, ref_num, aref, pmid, pmcid, doi, bclass, role,
         log_rr, se, rr, ci_lo, ci_hi, wt, k1, n1, epk, epn, age, acc, escope,
         dist, note) = r
        fig2_map[row_id] = r
        inv_rows.append([
            row_id, label, ref_num if ref_num else "NA", aref, pmid, pmcid, doi,
            bclass, role, f"{log_rr:.4f}", f"{se:.4f}",
            f"{rr:.2f}", f"{ci_lo:.2f}", f"{ci_hi:.2f}", f"{wt:.1f}",
            k1, n1, epk, epn, age, acc, escope, dist, note,
        ])
    write_csv(OUT_DIR / "fig2_reviews_inventory.csv", inv_header, inv_rows)

    # ------------------------------------------------------------------
    # Output 2: all_biologics_trial_matrix.csv
    # ------------------------------------------------------------------
    mat_header = [
        "row_id", "assigned_ref", "fig2_label", "biologic_class", "trial_key", "cohort_key",
        "nct_id", "trial_short_name", "primary_pmid", "trial_randomized_n_proxy",
        "is_subgroup_or_arm_proxy", "trial_age_group", "trial_design_role",
        "inclusion_status", "endpoint_or_subgroup_n", "endpoint_weight_pct",
        "is_zero_weight_row", "evidence_scope", "evidence_note",
    ]
    mat_rows = []
    # Weighted endpoint-verified cohorts per effect row (strictly YES_ENDPOINT*)
    row_cohorts_wt: dict[str, set[str]] = defaultdict(set)
    # All-plotted endpoint-verified cohorts (adds zero-weight plotted rows: Soler 2001 in F2-07, Nowak 2015 in F2-25)
    row_cohorts_plotted: dict[str, set[str]] = defaultdict(set)
    # Sensitivity adding abstract-arithmetic rows (ABSTRACT_ARITHMETIC) on top of weighted endpoint cohorts
    row_cohorts_plus_abs: dict[str, set[str]] = defaultdict(set)

    for row_id, tkey, status, ep_n, ep_wt, is_zw, is_proxy, escope, note in MATRIX_ENTRIES:
        f = fig2_map[row_id]
        aref, label, bclass = f[3], f[1], f[7]
        if tkey in TRIALS:
            _drug, nct, sname, ppmid, rand_n, tage, drole, ckey = TRIALS[tkey]
            mat_rows.append([
                row_id, aref, label, bclass, tkey, ckey, nct, sname, ppmid,
                rand_n, is_proxy, tage, drole, status, ep_n, ep_wt, is_zw, escope, note,
            ])
            if status.startswith("YES_ENDPOINT"):
                row_cohorts_wt[row_id].add(ckey)
                row_cohorts_plotted[row_id].add(ckey)
                row_cohorts_plus_abs[row_id].add(ckey)
            elif status == "LISTED_ZERO_WEIGHT":
                row_cohorts_plotted[row_id].add(ckey)
            elif status == "ABSTRACT_ARITHMETIC":
                row_cohorts_plus_abs[row_id].add(ckey)
        else:
            mat_rows.append([
                row_id, aref, label, bclass, tkey, "NA", "", "Unverified/unresolved trial list",
                "", "NA", "NA", "", "unverified", status, ep_n, ep_wt, is_zw, escope, note,
            ])
    write_csv(OUT_DIR / "all_biologics_trial_matrix.csv", mat_header, mat_rows)

    # Verify pooled endpoint totals for key Fig 2a / table rows
    def sum_ep(rid: str, status_prefix: str = "YES_ENDPOINT") -> int:
        return sum(int(ep_n) for r, _t, st, ep_n, _wt, _zw, _p, _e, _n in MATRIX_ENTRIES
                   if r == rid and st.startswith(status_prefix) and ep_n.isdigit())

    assert sum_ep("F2-02") == 2154
    assert sum_ep("F2-06") == 2772
    assert sum_ep("F2-07") == 4019
    assert sum_ep("F2-07", "LISTED_ZERO_WEIGHT") == 546
    assert sum_ep("F2-07") + sum_ep("F2-07", "LISTED_ZERO_WEIGHT") == 4565
    assert sum_ep("F2-10") == 2735
    assert sum_ep("F2-12") == 1083
    assert sum_ep("F2-14") == 1478
    assert sum_ep("F2-18") == 1687
    assert sum_ep("F2-19") == 1822
    assert sum_ep("F2-20") == 953
    assert sum_ep("F2-21") == 1071
    assert sum_ep("F2-23") == 1059
    assert sum_ep("F2-25") == 3868
    assert sum_ep("F2-25", "LISTED_ZERO_WEIGHT") == 72
    assert sum_ep("F2-25") + sum_ep("F2-25", "LISTED_ZERO_WEIGHT") == 3940
    assert sum_ep("F2-27") == 1502

    # ------------------------------------------------------------------
    # Output 3: overlap_metrics.csv
    # Separates confirmed_primary_fact from scenario_effect_row_cca and
    # scenario_reference_level_cca explicitly. Never coerces missing N to 0.
    # ------------------------------------------------------------------
    met_header = [
        "metric_id", "fact_or_scenario", "metric_type", "scope", "rows_or_refs",
        "c_units", "r_unique_cohorts", "n_entries", "value", "value_label",
        "whole_trial_n_proxy_union", "sum_endpoint_n_verified_only",
        "rows_with_missing_n", "interpretation_note",
    ]
    met_rows: list[list[object]] = []

    def cohort_proxy_sum(union_ckeys: set[str]) -> int:
        mx: dict[str, int] = {}
        for _tk, (_d, _nct, _sn, _pp, rn, _ag, _dr, ck) in TRIALS.items():
            if ck in union_ckeys:
                if ck not in mx or rn > mx[ck]:
                    mx[ck] = rn
        return sum(mx.values())

    def add_cca_pair(base_id: str, scope: str, rids: list[str], mode: str,
                     note: str, filter_prefix: str | None = None) -> None:
        if mode == "weighted":
            src = row_cohorts_wt
            allowed_st = ("YES_ENDPOINT",)
        elif mode == "plotted":
            src = row_cohorts_plotted
            allowed_st = ("YES_ENDPOINT", "LISTED_ZERO_WEIGHT")
        else:
            src = row_cohorts_plus_abs
            allowed_st = ("YES_ENDPOINT", "ABSTRACT_ARITHMETIC")

        # 1) Effect-row CCA (scenario-only)
        entries_row = 0
        union_cohorts: set[str] = set()
        for rid in rids:
            ks = {k for k in src.get(rid, set()) if filter_prefix is None or k.startswith(filter_prefix)}
            entries_row += len(ks)
            union_cohorts |= ks
        r_u = len(union_cohorts)
        c_row = len(rids)
        cca_row = calc_cca(entries_row, r_u, c_row)
        proxy_n = cohort_proxy_sum(union_cohorts)

        # Sum endpoint-reported N only for rows where an exact numeric total exists (never coerce missing to 0)
        missing_n_rows = 0
        verified_n_sum = 0
        has_any_n = False
        if filter_prefix is None:
            for rid in rids:
                epn = fig2_map[rid][18]
                if epn.isdigit():
                    val = int(epn)
                    if mode == "plotted" and rid == "F2-07":
                        val += 546
                    elif mode == "plotted" and rid == "F2-25":
                        val += 72
                    verified_n_sum += val
                    has_any_n = True
                else:
                    missing_n_rows += 1
        else:
            missing_n_rows = sum(
                1 for rid in rids
                if any(r == rid and st.startswith(allowed_st) and tk in TRIALS and TRIALS[tk][7].startswith(filter_prefix) and not ep_n.isdigit()
                       for r, tk, st, ep_n, _wt, _zw, _p, _e, _n in MATRIX_ENTRIES)
            )
            drug_n_vals = [
                int(ep_n) for r, tk, st, ep_n, _wt, _zw, _p, _e, _n in MATRIX_ENTRIES
                if r in rids and st.startswith(allowed_st) and tk in TRIALS and TRIALS[tk][7].startswith(filter_prefix) and ep_n.isdigit()
            ]
            if drug_n_vals:
                verified_n_sum = sum(drug_n_vals)
                has_any_n = True

        sum_n_field = verified_n_sum if has_any_n else "NA"

        met_rows.append([
            f"{base_id}-ROW", "scenario_effect_row_cca", "effect_row_CCA_scenario_only",
            scope, ";".join(rids), c_row, r_u, entries_row,
            f"{cca_row:.4f}" if cca_row is not None else "NA",
            f"{cca_row*100:.2f}% ({cca_band(cca_row)}) [effect-row, scenario-only]" if cca_row is not None else "NA",
            proxy_n, sum_n_field, missing_n_rows,
            f"Effect-row CCA (scenario-only; rows are NOT independent reviews). Whole-trial randomized N={proxy_n:,} is a PROXY when subgroups/arms are used. {note}",
        ])

        # 2) Reference-level CCA (scenario-only) — collapse rows sharing the same assigned reference
        ref_map: dict[str, set[str]] = defaultdict(set)
        for rid in rids:
            ref_id = fig2_map[rid][3]
            ks = {k for k in src.get(rid, set()) if filter_prefix is None or k.startswith(filter_prefix)}
            ref_map[ref_id] |= ks
        c_ref = len(ref_map)
        if c_ref != c_row:
            entries_ref = sum(len(v) for v in ref_map.values())
            cca_ref = calc_cca(entries_ref, r_u, c_ref)
            met_rows.append([
                f"{base_id}-REF", "scenario_reference_level_cca", "reference_level_CCA_scenario_only",
                f"{scope} [collapsed to unique refs]", ";".join(sorted(ref_map.keys())),
                c_ref, r_u, entries_ref,
                f"{cca_ref:.4f}" if cca_ref is not None else "NA",
                f"{cca_ref*100:.2f}% ({cca_band(cca_ref)}) [ref-level, scenario-only]" if cca_ref is not None else "NA",
                proxy_n, sum_n_field, missing_n_rows,
                f"Reference-level CCA (scenario-only; {c_row} effect rows collapsed to {c_ref} unique assigned references). Whole-trial N={proxy_n:,} is a PROXY. {note}",
            ])

    # Endpoint-verified primary full-text scopes
    ep_all_19 = [
        "F2-02", "F2-05", "F2-06", "F2-07",
        "F2-08", "F2-10", "F2-11", "F2-12", "F2-13", "F2-14",
        "F2-18", "F2-19", "F2-20", "F2-21", "F2-22", "F2-23", "F2-24", "F2-25",
        "F2-27",
    ]
    assert len(ep_all_19) == 19

    # Sensitivity adding 4 abstract-arithmetic rows (F2-01, F2-04, F2-09, F2-26)
    ep_plus_abs_23 = sorted(ep_all_19 + ["F2-01", "F2-04", "F2-09", "F2-26"])

    add_cca_pair("CCA-ALL-EP19-WT", "All_classes_19_endpoint_verified_weighted_only", ep_all_19, "weighted",
                 "Weighted endpoint rows only (excludes zero-weight Soler 2001 in F2-07 & Nowak 2015 in F2-25); Casale 2018 mapped to Study 008/009; Castro 2015 split into NCT01287039/NCT01285323.")
    add_cca_pair("CCA-ALL-EP19-PLOT", "All_classes_19_endpoint_verified_incl_zero_weight", ep_all_19, "plotted",
                 "All plotted rows including zero-weight Soler 2001 (F2-07, n=546) & Nowak 2015 (F2-25, n=72).")
    add_cca_pair("CCA-ALL-SENS23", "All_classes_23_rows_weighted_incl_4_abstract_inferred", ep_plus_abs_23, "plus_abs",
                 "Adds 4 HTTP-403/503 abstract-arithmetic rows (F2-01, F2-04, F2-09, F2-26); 4 rows remain unverified/ambiguous (F2-03, F2-15, F2-16, F2-17).")

    # Per-class CCA scenarios (both effect-row and ref-level where they differ; weighted vs incl zero-weight!)
    add_cca_pair("CCA-OMA-EP4-WT", "Omalizumab_4_endpoint_verified_weighted_only", ["F2-02", "F2-05", "F2-06", "F2-07"], "weighted",
                 "F2-02 Lai 5 weighted Fig 2 rows (Finn absent); F2-05 Casale mapped to Study 008/009; F2-07 9 weighted rows (Soler 0% excluded).")
    add_cca_pair("CCA-OMA-EP4-PLOT", "Omalizumab_4_endpoint_verified_incl_zero_weight", ["F2-02", "F2-05", "F2-06", "F2-07"], "plotted",
                 "Same as weighted-only plus zero-weight plotted Soler 2001 (Oma_Study009) in F2-07 Fig 2a (subtotal 4,565).")
    add_cca_pair("CCA-OMA-PED-SENS", "Omalizumab_pediatric_abstract_pair", ["F2-01", "F2-04"], "plus_abs",
                 "Abstract-level arithmetic only (T&F/Wiley HTTP 403): Milgrom 2001, Lanier 2009 (627 vs 628), Busse 2011.")
    add_cca_pair("CCA-DUP-EP6", "Dupilumab_6_endpoint_verified_rows", ["F2-08", "F2-10", "F2-11", "F2-12", "F2-13", "F2-14"], "weighted",
                 "6 distinct refs (Refs 18,25,26,27,28,30) x 3 trials (Wenzel 2016, QUEST, VENTURE; F2-12 is QUEST only), 16 occurrences -> 13/15 = 86.67%. Excludes HTTP-403 Zayed (F2-09).")
    add_cca_pair("CCA-DUP-SENS7", "Dupilumab_7_rows_incl_abstract_Zayed", ["F2-08", "F2-09", "F2-10", "F2-11", "F2-12", "F2-13", "F2-14"], "plus_abs",
                 "Sensitivity adding abstract-only Zayed 2018 (Ref 19, 4 RCTs incl. Wenzel 2013); 7 distinct refs x 4 trials, 20 occurrences -> 16/24 = 66.67%.")
    add_cca_pair("CCA-BEN-EP4-WT", "Benralizumab_4_endpoint_verified_weighted_only", ["F2-18", "F2-22", "F2-24", "F2-25"], "weighted",
                 "Weighted only (excl. zero-weight Nowak 2015 in F2-25 & unverified F2-15/F2-16); missing per-trial N in F2-22/F2-24.", filter_prefix="Ben_")
    add_cca_pair("CCA-BEN-EP4-PLOT", "Benralizumab_4_endpoint_verified_incl_zero_weight", ["F2-18", "F2-22", "F2-24", "F2-25"], "plotted",
                 "Includes zero-weight plotted Nowak 2015 (n=72) in F2-25 Fig 2a.", filter_prefix="Ben_")
    add_cca_pair("CCA-MEP-EP3", "Mepolizumab_3_endpoint_verified_rows", ["F2-19", "F2-21", "F2-25"], "weighted",
                 "F2-19, F2-21 + mepolizumab subset of F2-25 Fig 2a.", filter_prefix="Mep_")
    # Reslizumab conditional roster scenarios (Castro 2015 split into NCT01287039 [489] & NCT01285323 [464]!)
    add_cca_pair("CCA-RES-EP2-3RCT", "Reslizumab_2_rows_split_Castro2015_2vs3_RCTs", ["F2-20", "F2-23"], "weighted",
                 "Conditional roster 2 vs 3 RCTs (F2-20: NCT01287039+NCT01285323; F2-23 Table 7: Castro 2011 15w risk [106] + NCT01287039 [489] + NCT01285323 [464] = 1,059).", filter_prefix="Res_")
    met_rows.append([
        "CCA-RES-EP2-52W-ROW", "scenario_effect_row_cca", "effect_row_CCA_scenario_only",
        "Reslizumab_2_rows_52w_rate_only_2vs2_RCTs", "F2-20;F2-23",
        2, 2, 4, "1.0000", "100.00% (very_high (>15%)) [effect-row, scenario-only]",
        953, 1906, 0,
        "Conditional 52-week rate scenario (2 vs 2 RCTs: NCT01287039 [489] + NCT01285323 [464] = 953 each); rounded estimate 0.46 [0.37, 0.58] alone cannot prove identical inputs.",
    ])
    add_cca_pair("CCA-IL5-EP8-WT", "Anti_IL5_5R_8_endpoint_verified_weighted_only", ["F2-18", "F2-19", "F2-20", "F2-21", "F2-22", "F2-23", "F2-24", "F2-25"], "weighted",
                 "Weighted only (excl. zero-weight Nowak 2015); Castro 2015 split into NCT01287039/NCT01285323; 8 rows collapsed to 4 unique refs.")
    add_cca_pair("CCA-IL5-EP8-PLOT", "Anti_IL5_5R_8_endpoint_verified_incl_zero_weight", ["F2-18", "F2-19", "F2-20", "F2-21", "F2-22", "F2-23", "F2-24", "F2-25"], "plotted",
                 "Includes zero-weight plotted Nowak 2015 (n=72) in F2-25 Fig 2a.")
    add_cca_pair("CCA-TEZ-SENS2", "Tezepelumab_2_rows_1_fulltext_1_abstract", ["F2-26", "F2-27"], "plus_abs",
                 "Chagas 2023 (abstract-only HTTP 503) and Kyriakopoulos 2024T (Fig 2a verified) both cite PATHWAY, NAVIGATOR, SOURCE.")

    # Confirmed primary-source facts: trial vs subgroup/arm participant counts
    proxy_facts = [
        ("FACT-PROXY-ZONDA", "ZONDA (NCT02075255, Nair 2017)", "F2-18;F2-25", 220, 148,
         "Whole-trial randomized N=220 vs Q8W+plc arm N=148 in Lee 2022B Fig 2 (1.1.1) and Kyriakopoulos 2024MRB Fig 2a."),
        ("FACT-PROXY-DREAM", "DREAM (NCT01000506, Pavord 2012)", "F2-19;F2-25", 621, 308,
         "Whole-trial randomized N=621 vs 75mg IV+plc arm N=308 in Lee 2022M Fig 2 (1.1.4) and Kyriakopoulos 2024MRB Fig 2a."),
        ("FACT-PROXY-SIROCCO", "SIROCCO (NCT01928771, Bleecker 2016)", "F2-18;F2-25", 1205, 534,
         "Whole-trial randomized N=1,205 vs 805 (all Eos Q8W+plc, Lee 2022B) vs 534 (Eos>=300 Q8W+plc, Kyriakopoulos 2024MRB Fig 2a)."),
        ("FACT-PROXY-CALIMA", "CALIMA (NCT01914757, FitzGerald 2016)", "F2-18;F2-25", 1306, 734,
         "Whole-trial randomized N=1,306 vs 734 (Q8W+plc in Lee 2022B & Kyriakopoulos 2024MRB Fig 2a; Table 1 prints 868)."),
        ("FACT-PROXY-QUEST-ALLERGIC", "QUEST (NCT02414854) allergic subgroup (PMID 31521831)", "F2-12", 1902, 1083,
         "Whole-trial QUEST randomized N=1,902 vs allergic subgroup N=1,083 (721/362) in Agache 2020D b (all.14235 Table 2, ref 38); non-allergic n=819."),
        ("FACT-PROXY-AGACHE-2020Da", "Agache 2020D a (all.14221 Table 4, refs 42-44)", "F2-11", 2888, 1712,
         "Whole-trial randomized proxy sum 776+1,902+210=2,888 vs Table 4 eosinophilic subgroup n=1,712."),
        ("FACT-PROXY-AGACHE-2020Ba", "Agache 2020B a (all.14221 Table 3, refs 39-41)", "F2-22", 2731, 1373,
         "Whole-trial randomized proxy sum 1,205+1,306+220=2,731 vs Table 3 eosinophilic subgroup n=1,373."),
        ("FACT-PROXY-AGACHE-2020Bb", "Agache 2020B b (all.14235 Table 1, ref 34 Chipps 2018)", "F2-24", 2511, 297,
         "Whole-trial randomized proxy sum SIROCCO+CALIMA=2,511 vs Table 1 atopy/IgE subgroup n=297."),
        ("FACT-PROXY-BUSSE2013", "Busse 2013 (PMID 23591271, mITTe parent vs eos subgroup proxy)", "F2-05", 328, 51,
         "Whole-trial mITTe proxy N=328 (157/171, Medicinraadet PDF pp. 192 & 195) vs eosinophil subgroup proxy n=51; all.14221 Table 6 prints 779 total ONLY (footnote j attaches to %FEV1, not exacerbations); Casale 2018 Fig 2 (ALL-73-490-g002.jpg) gives 664 (>=200), 442 (>=300), 260 (>=400); do not back-calculate 314."),
        ("FACT-PROXY-AGACHE-2020Ma", "Agache 2020M a (all.14221 Table 5, refs 45-47)", "F2-21", 1262, 1071,
         "Whole-trial randomized proxy sum MUSCA+SIRIUS+MENSA=1,262 vs Table 5 n=1,071 (551+135+385 SC+plc)."),
    ]
    for mid, scope, rids, whole_n, sub_n, note in proxy_facts:
        met_rows.append([
            mid, "confirmed_primary_fact", "whole_trial_vs_subgroup_or_arm_count",
            scope, rids, 1, "NA", "NA", f"{whole_n}/{sub_n}",
            f"whole={whole_n:,} vs endpoint/subgroup={sub_n:,}",
            whole_n, sub_n, 0, note,
        ])

    # Confirmed primary-source facts: within-review repeated cohorts / shared-placebo sums
    # (4 directly identified rows from 3 papers: Ref 30 Kyriakopoulos O, Ref 18 Xiong, Ref 25 Lee D & Lee M;
    #  PLUS F2-13 Agache 2020D c as conditional given Methods 2.6 shared-placebo SE adjustment;
    #  Lai 2015 F2-02 removed after srep08191-f2.jpg confirmed Finn 2003 is ABSENT from Fig 2;
    #  F2-06 Agache O b Table 3 noted separately with footnote f risk-ratio caveats)
    internal_facts = [
        ("FACT-INT-02", "F2-07", "Kyriakopoulos 2024O Fig 2a (ERR-0238-2023.02.jpg, Ref 30)", 4019, 3559,
         "Both Busse 2001 (16+12w, 525, 11.21% wt) and Lanier 2003 (24w ext, 460, 14.03% wt) are weighted in Fig 2a (9 weighted rows=4,019 + zero-wt Soler 546 = subtotal 4,565). Repeated participants across different follow-up periods, NOT proof of duplicated events. Finn 2003, Buhl 2002, NCT00870584 are Table 1 only."),
        ("FACT-INT-03", "F2-08", "Xiong 2019 Fig 9 (PMC6544936, Ref 18)", 3270, 2881,
         "Reconstructed total 3,270 (primary QUEST 1,902 + Wenzel 2016 769 + VENTURE 210 + Weinstein 2018 389; NOT a printed verified patient N — Table 1 printed counts sum to 3,369, minus Wenzel 2013 104 = 3,265). Fig 9 includes post-hoc Weinstein 2018 (389) alongside parent Wenzel 2016 (769 treated) across 4 rows sharing placebo."),
        ("FACT-INT-04", "F2-10", "Lee 2022D Fig 2 1.1.2 (PMC9171665, Ref 25)", 2735, 2577,
         "Wenzel 2016 shared placebo (n=158) counted in both 200mg (150/158) and 300mg (157/158) arm totals (2,735 summed vs 2,577 unique)."),
        ("FACT-INT-05", "F2-13", "Agache 2020D c Table 3 (all.14268, Ref 28) [conditional]", 2735, 2577,
         "CONDITIONAL (given Methods 2.6 shared-placebo SE adjustment): Table 3 prints AER n=2,735 vs FEV1 analysis count n=2,577 (NOT an established deduplicated AER N; diff=158 equals Wenzel 2016 shared placebo)."),
        ("FACT-INT-06", "F2-19", "Lee 2022M Fig 2 1.1.4 (PMC9171665, Ref 25)", 1822, 1631,
         "MENSA shared placebo (n=191) counted in both IV 75mg (191/191) and SC 100mg (194/191) arm totals (1,822 summed vs 1,631 unique)."),
        ("FACT-INT-07", "F2-06", "Agache 2020O b Table 3 (all.14235, Ref 27) [conditional]", 2772, 2608,
         "CONDITIONAL: Six cited sources (refs 42,44,51,54,55,68) may overlap (Ayres 2004 ref 42 & Niven 2008 ref 55); footnote f describes a risk-ratio analysis at 24-28w and 48-52w (also citing ref 63 Vignola & listing ref 68 Lanier twice) rather than direct IRR proof; exact study weights unverified; 2,608 is only a conditional proxy."),
    ]
    for mid, rid, scope, rep_n, ded_n, note in internal_facts:
        met_rows.append([
            mid, "confirmed_primary_fact", "within_review_repeated_cohort_or_shared_plc",
            scope, rid, 1, "NA", "NA", rep_n - ded_n,
            f"summed={rep_n:,} vs ref_or_dedup={ded_n:,} (diff={rep_n - ded_n:,})",
            "NA", rep_n, 0, note,
        ])

    # Umbrella-level reporting & reference accounting facts
    met_rows.append([
        "FACT-REF-ACCT", "confirmed_primary_fact", "umbrella_reference_accounting",
        "PMC12162592_Fig2_ref_and_row_counts", "27_rows_14_assigned_refs_plus_F2-17",
        14, "NA", 26, 17,
        "14 assigned refs across 26 rows + F2-17; 17 rows from Refs 25-28 & 30",
        "NA", "NA", 1,
        "Ref25 (Lee)=4, Ref26 (all.14221)=5, Ref27 (all.14235)=3, Ref28 (all.14268)=1, Ref30 (Kyriakopoulos)=4 -> 17 rows; remaining 9 assigned refs have 1 row each (9+17=26) + F2-17 (Data_Sheet_1.docx Table S4 row 13).",
    ])
    met_rows.append([
        "FACT-T1-SUM", "confirmed_primary_fact", "umbrella_reporting_check",
        "PMC12162592_Table1_vs_Results3.1_sum", "Table1_all_23_SRs",
        23, "NA", 276, 112513, "exact arithmetic sum (112,513; no overlap adjustment reported)",
        "NA", 112513, 0,
        "PMC12162592 Results 3.1 reports '23 studies with 112,513 patients', matching the arithmetic sum of Table 1 N values (sum k=276, sum N=112,513) with 0 mentions of overlap/CCA/double-counting.",
    ])
    met_rows.append([
        "FACT-OMIT-NORM", "confirmed_primary_fact", "umbrella_reporting_check",
        "Normansell_2014_Ref33_omitted_from_Fig2", "Ref33_PMC10981784",
        1, 25, "NA", "NA", "absent from Fig 2",
        "NA", 6382, 0,
        "PMC12162592 Table 1 lists outcome (1) exacerbations for Normansell 2014 (25 RCTs, N=6,382, Cochrane High AMSTAR 2), yet Normansell 2014 is absent from Fig 2.",
    ])

    write_csv(OUT_DIR / "overlap_metrics.csv", met_header, met_rows)


if __name__ == "__main__":
    main()
