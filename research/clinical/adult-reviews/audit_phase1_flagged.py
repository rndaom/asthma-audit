#!/usr/bin/env python3
"""Phase 1 reproducible recalculation and audit script (self-contained, zero scratch deps).

1. PMC11999425 (2025, doi:10.1097/MD.0000000000041918) Table 1 OSA prevalence in asthma:
   - Includes retracted Guven 2014 (PMID 25003729, retracted 2015 PMID 26708400).
     Verbatim retraction note (PMID 26708400): "an error in the analysis included a patient
     who has not given informed consent... the Editor-in-Chief and the Associate Editors have
     decided to retract this article although this error does not affect the validity of the
     study." Accordingly, excluding Guven 2014 is an ethics/retraction-status sensitivity,
     not a data-invalidity exclusion.
   - Extracts Dixit 2020 (doi:10.4103/jacp.jacp_8_19) uncontrolled-asthma subgroup rate
     (84.21%) instead of overall prevalence among N=53 (unique integer partition:
     16/19 + 7/20 + 1/14 = 24/53 = 45.28%; caveat: primary full-text table not directly inspected).
   - Pools pediatric cohort Tsou 2021 (N=564,467, mean age 6.89 +/- 0.02, 0.75%) with adult clinics.
2. Exports phase1_flagged_audit.csv summarizing all 19 retracted/EOC/corrected adult and mixed-age
   clinical asthma records traced downstream via OpenAlex, PubMed, and Europe PMC full text.
"""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import meta_calc as mc

# Exact Table 1 entries from PMC11999425 (https://pmc.ncbi.nlm.nih.gov/articles/PMC11999425/#T1)
TABLE1_AS_LISTED = [
    ("Shaarawy 2013",   60,     25.00, "adult"),
    ("Guven 2014",      47,     74.50, "retracted_PMID_25003729_2015_missing_consent_validity_unaffected"),
    ("Teodorescu 2015", 81,     27.00, "adult"),
    ("Zidan 2015",      30,     60.00, "adult"),
    ("Wang 2016",       146,    19.20, "adult"),
    ("Tailie 2016",     55,     49.00, "adult"),
    ("Dixit 2018",      50,     46.00, "adult"),
    ("Hirayama 2019",   65731,  10.00, "adult_retro_admin"),
    ("Dixit 2020",      53,     84.21, "subgroup_84.21pct_uncontrolled_entered_as_overall"),
    ("Oka 2020",        73408,  10.30, "adult_retro_admin"),
    ("Tsou 2021",       564467, 0.75,  "pediatric_mean_age_6.89"),
    ("Bahammam 2021",   2169,   17.00, "adult"),
]

dixit_solutions = []
for n1 in range(1, 52):
    for n2 in range(1, 52 - n1):
        n3 = 53 - n1 - n2
        if n3 < 1:
            continue
        for e1 in range(n1 + 1):
            if abs(100.0 * e1 / n1 - 84.21) < 0.01:
                for e2 in range(n2 + 1):
                    if abs(100.0 * e2 / n2 - 35.0) < 0.01:
                        for e3 in range(n3 + 1):
                            if abs(100.0 * e3 / n3 - 7.14) < 0.01:
                                dixit_solutions.append((e1, n1, e2, n2, e3, n3, e1 + e2 + e3))
assert dixit_solutions == [(16, 19, 7, 20, 1, 14, 24)], f"Unexpected Dixit partition: {dixit_solutions}"
DIXIT_CORRECTED_PCT = 100.0 * 24 / 53


def fix_dixit(rows):
    return [
        (lbl, n, DIXIT_CORRECTED_PCT, "corrected_24_of_53_45.28pct") if lbl == "Dixit 2020" else (lbl, n, pct, note)
        for lbl, n, pct, note in rows
    ]


def to_prop_pairs(rows):
    return [(round(n * pct / 100.0), n) for _, n, pct, _ in rows]


scenarios = [
    ("As listed in Table 1 (k=12)", TABLE1_AS_LISTED),
    ("Ethics/retraction-status sensitivity: excl. Guven 2014 (k=11)", [r for r in TABLE1_AS_LISTED if r[0] != "Guven 2014"]),
    ("Corrected Dixit 2020 (24/53=45.28%) only (k=12)", fix_dixit(TABLE1_AS_LISTED)),
    ("Excl. Guven 2014 (ethics sensitivity) + corr. Dixit 2020 (k=11)", fix_dixit([r for r in TABLE1_AS_LISTED if r[0] != "Guven 2014"])),
    ("Excl. Guven 2014 + Tsou 2021 + corr. Dixit 2020 (k=10)", fix_dixit([r for r in TABLE1_AS_LISTED if r[0] not in ("Guven 2014", "Tsou 2021")])),
    ("Adult clinic subset (excl. Guven, Tsou, Hirayama, Oka) + corr. Dixit (k=8)", fix_dixit([r for r in TABLE1_AS_LISTED if r[0] not in ("Guven 2014", "Tsou 2021", "Hirayama 2019", "Oka 2020")])),
]

out_rows = []
print(f"Verified unique integer partition for Dixit 2020 (N=53): 16/19 + 7/20 + 1/14 = 24/53 ({DIXIT_CORRECTED_PCT:.2f}%)")
print("\n=== PMC11999425 (2025) Table 1 Reported pooled prevalence: 35.25% [19.92%, 50.57%] ===")
for label, subset in scenarios:
    pairs = to_prop_pairs(subset)
    yi_r, vi_r = mc.prop_raw_inputs(pairs)
    yi_l, vi_l = mc.prop_logit_inputs(pairs)
    for model_name, est_fn, yi, vi, m in [
        ("Raw-Prop-REML", lambda x: x, yi_r, vi_r, "REML"),
        ("Raw-Prop-DL",   lambda x: x, yi_r, vi_r, "DL"),
        ("Raw-Prop-FE",   lambda x: x, yi_r, vi_r, "FE"),
        ("Logit-REML",    mc.inv_logit_res, yi_l, vi_l, "REML"),
        ("Logit-DL",      mc.inv_logit_res, yi_l, vi_l, "DL"),
    ]:
        res = est_fn(mc.pool_iv(yi, vi, m))
        if model_name in ("Raw-Prop-REML", "Logit-REML"):
            print(f"  {label[:64]:64s} | {model_name:13s} | {100*res['est']:5.2f}% [{100*res['ci_lo']:5.2f}%, {100*res['ci_hi']:5.2f}%] | I2={res['i2']:.2f}%")
        out_rows.append({
            "review_id": "PMC11999425",
            "doi": "10.1097/MD.0000000000041918",
            "outcome": "OSA prevalence in asthma (Table 1)",
            "scenario": label,
            "k": res["k"],
            "metric": "Prevalence (%)",
            "reported_est": "35.25",
            "reported_ci_lo": "19.92",
            "reported_ci_hi": "50.57",
            "model": model_name,
            "recalc_est": f"{100*res['est']:.2f}",
            "recalc_ci_lo": f"{100*res['ci_lo']:.2f}",
            "recalc_ci_hi": f"{100*res['ci_hi']:.2f}",
            "i2_pct": f"{res['i2']:.2f}",
            "tau2": f"{res['tau2']:.5f}",
            "p_value": f"{res['p']:.4g}",
            "notes": "Guven 2014 (PMID 25003729, N=47, 74.5%; NOT the largest row — Dixit 2020 at 84.21% is largest) retracted 2015 (PMID 26708400) for missing consent in one patient; editors explicitly stated 'this error does not affect the validity of the study' (ethics/retraction-status sensitivity). Dixit 2020 (doi:10.4103/jacp.jacp_8_19) 84.21% is uncontrolled-asthma subgroup; unique N=53 integer partition yields 24/53=45.28% (full-text table not inspected). Tsou 2021 mean age 6.89 (N=564,467).",
        })
    # Equal-weight arithmetic mean of Table 1 percentages (k=12 gives 35.2467%, matching printed 35.25%)
    eq_mean = sum(pct for _, _, pct, _ in subset) / len(subset)
    print(f"  {label[:64]:64s} | Equal-Wt-Mean | {eq_mean:7.4f}% (rounded {eq_mean:.2f}%)")
    out_rows.append({
        "review_id": "PMC11999425",
        "doi": "10.1097/MD.0000000000041918",
        "outcome": "OSA prevalence in asthma (Table 1)",
        "scenario": label,
        "k": len(subset),
        "metric": "Prevalence (%)",
        "reported_est": "35.25",
        "reported_ci_lo": "19.92",
        "reported_ci_hi": "50.57",
        "model": "Equal-Weight-Mean",
        "recalc_est": f"{eq_mean:.4f}",
        "recalc_ci_lo": "NA",
        "recalc_ci_hi": "NA",
        "i2_pct": "NA",
        "tau2": "NA",
        "p_value": "NA",
        "notes": "Unweighted arithmetic mean of Table 1 percentages; k=12 gives 35.2467% (matching printed 35.25% to 0.003 pp); k=11 excl. Guven 2014 gives 31.6782%. Largest extraction in Table 1 is Dixit 2020 (84.21%), not Guven 2014 (74.5%).",
    })

with open(HERE / "phase1_recalc_pmc11999425.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
    w.writeheader()
    w.writerows(out_rows)

PHASE1_AUDIT = [
    ("25003729", "10.12932/AP0360.32.2.2013", "2014", "Retracted publication", "26708400 (2015)", "Missing informed consent in one patient; editors explicitly state 'this error does not affect the validity of the study' (verbatim PubMed abstract)", "26", "12", "2", "PMC11999425 (2025, Medicine, pooled in Table 1: N=47, 74.5%); PMC5481327 (2017, Sci Rep, ref CR28 only, not pooled)", "CONFIRMED_POOLED_POST_RETRACTION_ETHICS_SENSITIVITY"),
    ("16840747", "10.1164/rccm.200601-072OC", "2006", "Retracted publication", "21288870 (2011)", "Collective retraction of 4 articles/abstracts after Imperial College London investigation (data veracity concerns; requested by senior co-authors Barnes/Bush/Hansel/Kon)", "280", "62", "3", "PMID 36795972 (2023, J Interferon Cytokine Res, Barnes co-author, pooled 4 etanercept/golimumab RCTs, did NOT pool infliximab/Erin 2006); PMID 21336739 (2011, paywalled); PMC7173749 (2011 Cochrane overview, truncated EPMC XML lacking refs)", "UNRESOLVED_ACCESS_LIMITED_PRE_2012_MAS"),
    ("26414124", "10.1513/AnnalsATS.201507-407OC", "2015", "Retracted publication", "27925779 (2016)", "Retracted in AnnalsATS 2016;13(12):2281 (publisher notice text access-limited; exact wording unverified from primary notice)", "16", "5", "1", "PMC8066118 (2021, Diagnostics, included as ref 44 in Table of data-driven asthma phenotype studies; qualitative synthesis, no meta-analysis)", "CONFIRMED_INCLUDED_QUALITATIVE_SR"),
    ("21459857", "10.1136/thoraxjnl-2011-200067", "2011", "Retracted publication", "21228425 (2011)", "Authors retracted: incomplete year-1 beta-blocker prescription data mixed new and repeat users (Thorax 2011;66:269)", "21", "10", "2", "PMC12331582 (2025, Front Pharmacol, cited as ref B30 background only, not pooled); PMID 24202435 (2013 Chest, RCT-only acute beta-blocker MA, paywalled)", "BACKGROUND_CITED_NOT_POOLED"),
    ("37268246", "10.1016/j.anai.2023.05.029", "2023", "Withdrawn pre-publication stub", "Self-withdrawal (2023-06)", "Early proof withdrawn and later published revised as 10.1016/j.anai.2023.11.005 (Ann Allergy Asthma Immunol 2024;132:457-462.e2)", "4", "3", "1", "PMC12781320 (2025, BMC Pulm Med, cites revised DOI .11.005, though XML metadata tag retained PMID 37268246)", "WITHDRAWN_STUB_REVISED_VERSION_CITED"),
    ("23853752", "10.1186/2193-1801-2-278", "2013", "Retracted publication (BRONAS)", "25392122 / PMC4212055 (2014)", "Absent ethics approval and missing evidence of consent (PMC4212055)", "6", "1", "0", "All 4 OpenAlex citing works inspected: 1 rat study, 1 seahorse study, own retraction note, 1 2025 rat preprint. 0 SRs/MAs.", "NOT_POOLED_IN_SR_MA"),
    ("25416197", "10.1136/bjsports-2014-094053", "2014", "Retracted publication", "27754852 (2019)", "Lack of formal Regional Ethics Committee approval despite statement in paper (author-requested retraction)", "15", "8", "0", "0 SR/MA title hits in OpenAlex citing works", "NOT_POOLED_IN_SR_MA"),
    ("18500509", "10.1007/s00210-008-0302-y", "2008", "Retracted publication (review)", "19424682 / PMC4835748 (2009)", "Review article (not RCT); retraction notice indexed", "26", "9", "0", "0 SR/MA title hits in OpenAlex citing works", "NOT_POOLED_REVIEW"),
    ("9032197", "10.1164/ajrccm.155.2.9032197", "1997", "Retracted publication (UCSF/Smith)", "10988083 (2000)", "Sherman Smith interview falsification (UCSF Asthma Disability Study; ORI vol10_no1 p.10)", "63", "14", "0", "0 SR/MA title hits in OpenAlex citing works", "NOT_POOLED_QUESTIONNAIRE"),
    ("9655725", "10.1164/ajrccm.158.1.9801028", "1998", "Retracted publication (UCSF/Smith)", "10988082 (2000)", "Sherman Smith interview falsification (UCSF Asthma Disability Study; ORI vol10_no1 p.10)", "102", "16", "0", "0 SR/MA title hits in OpenAlex citing works", "NOT_POOLED_OBSERVATIONAL"),
    ("35990851", "10.1155/2022/8555417", "2022", "Retracted publication (Hindawi)", "37387809 / PMC10307135 (2023)", "Hindawi retraction notice", "3", "1", "0", "All 3 citing works checked: 2 reviews, 1 retraction note; 0 SR/MAs", "NOT_POOLED_IN_SR_MA"),
    ("35899144", "10.1155/2022/2593740", "2022", "Retracted publication (Hindawi)", "38298997 (2024)", "Hindawi retraction notice", "6", "3", "0", "All 6 citing works checked: 0 SR/MAs", "NOT_POOLED_IN_SR_MA"),
    ("36132547", "10.1155/2022/9803552", "2022", "Retracted publication (Hindawi)", "37564757 (2023)", "Hindawi retraction notice", "1", "0", "0", "0 citing SR/MA hits", "NOT_POOLED_IN_SR_MA"),
    ("35720028", "10.1155/2022/2657994", "2022", "Retracted publication (Hindawi)", "37811290 (2023)", "Hindawi retraction notice", "3", "0", "0", "0 citing SR/MA hits", "NOT_POOLED_IN_SR_MA"),
    ("35941975", "10.1155/2022/4168308", "2022", "Retracted meta-analysis (Hindawi)", "38550161 (2024)", "Hindawi retraction notice (acupoint CVA MA)", "7", "7", "2", "1 protocol + own retraction notice; 0 clinical pooling MAs", "RETRACTED_MA_NOT_REUSED"),
    ("33663801", "10.1016/j.injury.2021.02.065", "2021", "Withdrawn letter", "Self-withdrawal (2021)", "Withdrawn letter (nasal high flow oxygen)", "0", "0", "0", "0 citations", "NO_CITATIONS"),
    ("39423182", "10.1371/journal.pone.0312566", "2024", "Expression of concern", "Notice itself (2024)", "PLoS One EOC notice for 10.1371/journal.pone.0048816 (CD4+ T cell budesonide)", "0", "0", "0", "0 citations to notice", "EOC_NOTICE"),
    ("25830526", "10.1164/rccm.1917eoc", "2015", "Expression of concern", "Notice itself (2015)", "AJRCCM EOC notice (alveolar macrophages)", "1", "0", "0", "0 citing SR/MAs", "EOC_NOTICE"),
    ("25890659", "10.1016/S2213-2600(15)00119-8", "2015", "Published erratum (Reslizumab)", "Correction notice", "Lancet Respir Med reslizumab trial erratum", "4", "1", "0", "Cited by Cochrane CD010834.pub4 (anti-IL-5 review, proper correction awareness)", "ERRATUM_TRACKED_BY_COCHRANE"),
]

fields = ["pmid", "doi", "year", "index_status", "notice_pmid_year", "retraction_reason_summary", "oa_cited_by_total", "oa_citing_sr_search", "oa_citing_sr_title_hits", "downstream_check", "disposition"]
with open(HERE / "phase1_flagged_audit.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for row in PHASE1_AUDIT:
        w.writerow(dict(zip(fields, row)))

print(f"\nWrote phase1_recalc_pmc11999425.csv ({len(out_rows)} rows) and phase1_flagged_audit.csv ({len(PHASE1_AUDIT)} rows)")
