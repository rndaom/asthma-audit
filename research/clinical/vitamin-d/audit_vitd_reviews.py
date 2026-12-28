#!/usr/bin/env python3
"""Phase 2 Vitamin D + asthma systematic review & meta-analysis audit.

Pure Python 3 standard library. Regenerates:
- reviews_inventory.csv  (complete screened inventory of Vitamin D + asthma SRs/MAs/overviews)
- trial_audit.csv        (arm-by-arm primary-trial vs review extraction audit matrix)
- recalculations.csv     (unified Phase 1 + Phase 2 exact recalculations across estimators)

Depends only on sibling module replicate_liu2022.py and the tracked minimal
bibliographic file screened_bibliography.csv in the same directory (no scratch
cache or publisher full-text files required). Access date: 2026-12-28.
"""

import csv
import os
from math import exp, log, sqrt

import replicate_liu2022 as liu

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def md_and_var(n1, m1, s1, n2, m2, s2):
    md = m1 - m2
    v = (s1 * s1) / n1 + (s2 * s2) / n2
    return md, v


def sd_change(sd_pre, sd_post, r):
    val = sd_pre * sd_pre + sd_post * sd_post - 2.0 * r * sd_pre * sd_post
    return sqrt(max(val, 1e-12))


def pool_binary_rows(review, outcome, scenario, trials, include_peto=False):
    rows = []
    k = len(trials)
    y, v = liu.rr_log_effects(trials)
    e1 = sum(a for a, _, _, _ in trials.values())
    n1 = sum(b for _, b, _, _ in trials.values())
    e2 = sum(c for _, _, c, _ in trials.values())
    n2 = sum(d for _, _, _, d in trials.values())

    for est_name, r in [
        ("IV-FE", liu.pool_iv_fe(y, v)),
        ("DL", liu.pool_dl(y, v)),
        ("REML", liu.pool_reml(y, v)),
        ("PM", liu.pool_pm(y, v)),
        ("REML-HKSJ-trunc", liu.pool_hksj(y, v, "reml", True)),
        ("REML-HKSJ-raw", liu.pool_hksj(y, v, "reml", False)),
    ]:
        rows.append({
            "review": review, "outcome": outcome, "scenario": scenario, "k": k,
            "events_vitd": e1, "total_vitd": n1, "events_ctrl": e2, "total_ctrl": n2,
            "estimator": est_name, "measure": "RR",
            "estimate": f"{exp(r['est']):.6f}", "ci_low": f"{exp(r['lo']):.6f}", "ci_high": f"{exp(r['hi']):.6f}",
            "p_value": f"{r['p']:.6g}", "tau2": f"{r['tau2']:.6f}", "I2_pct": f"{r['I2']:.2f}",
            "Q": f"{r['Q']:.4f}", "Q_p": f"{r['Q_p']:.6g}",
        })

    mh = liu.pool_mh_rr(trials)
    fe = liu.pool_iv_fe(y, v)
    rows.append({
        "review": review, "outcome": outcome, "scenario": scenario, "k": k,
        "events_vitd": e1, "total_vitd": n1, "events_ctrl": e2, "total_ctrl": n2,
        "estimator": "MH-FE", "measure": "RR",
        "estimate": f"{mh['est']:.6f}", "ci_low": f"{mh['lo']:.6f}", "ci_high": f"{mh['hi']:.6f}",
        "p_value": f"{mh['p']:.6g}", "tau2": "0.000000", "I2_pct": f"{fe['I2']:.2f}",
        "Q": f"{fe['Q']:.4f}", "Q_p": f"{fe['Q_p']:.6g}",
    })

    if include_peto:
        peto = liu.pool_peto_or(trials)
        rows.append({
            "review": review, "outcome": outcome, "scenario": scenario, "k": k,
            "events_vitd": e1, "total_vitd": n1, "events_ctrl": e2, "total_ctrl": n2,
            "estimator": "Peto-FE", "measure": "OR",
            "estimate": f"{peto['est']:.6f}", "ci_low": f"{peto['lo']:.6f}", "ci_high": f"{peto['hi']:.6f}",
            "p_value": f"{peto['p']:.6g}", "tau2": "0.000000", "I2_pct": "", "Q": "", "Q_p": "",
        })
    return rows


def pool_cont_rows(review, outcome, scenario, data, measure="MD"):
    rows = []
    y, v = [], []
    n1_tot = n2_tot = 0
    for n1, m1, s1, n2, m2, s2 in data.values():
        if measure == "MD":
            yi, vi = md_and_var(n1, m1, s1, n2, m2, s2)
        else:
            yi, vi = liu.hedges_g(n1, m1, s1, n2, m2, s2)
        y.append(yi)
        v.append(vi)
        n1_tot += n1
        n2_tot += n2

    for est_name, fn in [
        ("IV-FE", liu.pool_iv_fe),
        ("DL", liu.pool_dl),
        ("REML", liu.pool_reml),
        ("PM", liu.pool_pm),
        ("REML-HKSJ-trunc", lambda a, b: liu.pool_hksj(a, b, "reml", True)),
    ]:
        r = fn(y, v)
        rows.append({
            "review": review, "outcome": outcome, "scenario": scenario, "k": len(data),
            "events_vitd": "", "total_vitd": n1_tot, "events_ctrl": "", "total_ctrl": n2_tot,
            "estimator": est_name, "measure": measure,
            "estimate": f"{r['est']:.6f}", "ci_low": f"{r['lo']:.6f}", "ci_high": f"{r['hi']:.6f}",
            "p_value": f"{r['p']:.6g}", "tau2": f"{r['tau2']:.6f}", "I2_pct": f"{r['I2']:.2f}",
            "Q": f"{r['Q']:.4f}", "Q_p": f"{r['Q_p']:.6g}",
        })
    return rows


def build_reviews_inventory():
    bib_path = os.path.join(OUT_DIR, "screened_bibliography.csv")
    with open(bib_path, newline="") as f:
        bib_rows = list(csv.DictReader(f))
    by_pmid = {r["pmid"]: r for r in bib_rows}

    # Per-record verified audit dispositions for checked RCT SRs/MAs/overviews
    audit_meta = {
        "36520525": ("full_text_and_figures_audited", "confirmed_major_discrepancies", "Wang 2022 PMC9754066 (COPD + asthma, 19 asthma RCTs, search Jun 2 2022); Fig 2 asthma exacerbations well-extracted overall (OR 0.98 [0.76, 1.27], k=11, I2=2%; confirms Castro 28/201 vs 37/207 & Jat 44/125 vs 38/125 matching Cochrane 2023 '30.4% placebo vs 35.5% vit D'), though Castro duration written 32 wk (actual 28 wk). Fig 3 FEV1% change shows I2=100% (Chi2=6745.44) driven by implausible SDs (Arshi 2014 0.15/0.17, Shabana 2019 0.99/0.64, Majak 2009 0.76/0.92, Martineau 2015 1.21/2.77) and double-counts Sanjari 2016 COPD placebo arm (n=42 twice)."),
        "41757663": ("abstract_audited", "excluded_mixed_observational", "Ladeira 2026 Pediatr Pulmonol (PMC12947299); mixes observational 25(OH)D associations and RCTs (41 studies, n=7780); primary focus serum 25(OH)D vs severity/control."),
        "40792481": ("abstract_audited", "excluded_prenatal_prevention", "Patchen 2025 Cochrane (PMC12341026); prenatal/early-life primary prevention of asthma, not treatment of established asthma."),
        "31590675": ("full_text_audited", "excluded_observational", "Liu J 2019 Respir Res (PMC6781357); observational lung-function meta-analysis."),
        "28486474": ("abstract_audited", "excluded_genetic_mendelian_rand", "Manousaki 2017 (PMC5423551); Mendelian randomization study, not RCT supplementation SR/MA."),
        "24615096": ("abstract_audited", "excluded_observational", "Zhang 2014 Genet Mol Res; observational vitamin D deficiency prevalence in asthma/COPD."),
        "21185068": ("abstract_audited", "excluded_prenatal_prevention", "Nurmatov 2011 JACI; primary prevention of asthma/allergy (nutrients & foods)."),
        "28449868": ("abstract_audited", "excluded_narrative_review", "Hall 2017 Clin Ther (PMC5607643); narrative 5-year overview."),
        "35182989": ("abstract_audited", "excluded_narrative_review", "Anitua 2022 Clin Nutr; opinion/narrative review."),
        "31669573": ("abstract_audited", "excluded_transcriptomics_no_pooling", "Malliaraki 2020 J Steroid Biochem; transcriptomics analysis."),
        "38141862": ("abstract_audited", "excluded_dietary_biomarkers_not_vitd_only", "Visser 2024 Respir Med; broad dietary interventions on T2 markers."),
        "38423800": ("abstract_audited", "excluded_broad_nonpharm_umbrella", "Tong 2024 Clin Transl Allergy (PMC10904350); broad non-pharmacological interventions umbrella."),
        "29871982": ("abstract_audited", "excluded_broad_risk_factors", "Buelo 2018 Thorax (PMC6109248); at-risk children with asthma (ARC) systematic review."),
        "35873428": ("full_text_and_figures_audited", "confirmed_major_discrepancies", "Liu 2022 Front Nutr; Castro total-vs-first events (28/201 vs 45/207), VDKA omitted despite Ref 109, abstract splices FE RR 0.69 with RE CI [0.41-0.88], Table 3 errors ('38 more', FEV1 CI copied, ACT 261 vs 265, FeNO MD labeled SMD), Ref 81 wrong DOI 10.1002/rmv.1909, Musharraf open-label."),
        "26683927": ("full_text_and_figures_audited", "confirmed_major_discrepancies", "Luo 2015 Medicine; Fig 4 Castro 2014 typo 28/291 vs 37/207 (RR 0.54 vs 0.78; +90 denominator excess), Yadav 2/50 vs 8/50; Figs 5 & 6 triple-count Martineau 2015 (87.3%/94.5% weight) with SD=1.40-1.43 (~sqrt(2))."),
        "26322509": ("full_text_and_figures_audited", "confirmed_major_discrepancies", "Riverin 2015 PLoS One; Fig 2 Urashima 2010 uses 2/117 vs 12/113 (vs 43/56 IPD asthma subgroup); Table 1 Majak 2011 budesonide 800 mg/d (1000x unit error); Table 3 says 6 RCTs (257 vs 250) vs Fig 2 3 RCTs (191 vs 187)."),
        "35844729": ("full_text_and_figures_audited", "confirmed_major_discrepancies", "Hao 2022 Front Pediatr; Figs 3A/3B/4A/4B/4C double-count Baseline + Post-intervention rows into single Total; Table 2 Nausea (7/249 vs 8/249) copy-pastes Vomiting RR 0.82 [0.53, 1.27] p=0.38 (true 0.88 [0.32, 2.38] p=0.79); Jensen 2016 7/11 vs 8/11 (any vs 7/11 vs 5/11 SCS)."),
        "39421966": ("full_text_and_figures_audited", "confirmed_major_discrepancies", "Fedora 2024 Ann Med; Fig 9 FEV1 SMD=-0.23 [-0.46, -0.01] p=0.04 favors PLACEBO yet text/conclusion claim improvement (reversed x-axis); Fig 4 Urashima 2/167 vs 12/167 (total influenza cohort, not 43/56 asthma); Forno Table 1 says 'not receiving steroid' & Fig 7 misclassified; Jat Fig 9 n swapped (84 vs 90); Thakur Table 2 7.56 vs 75.6; mis-dated Jat/Thakur/Tachimoto; Refs 18/20-22 point to the 4 null trials."),
        "37330474": ("full_text_and_figures_audited", "confirmed_major_discrepancies", "Sobczak 2023 BMC Pulm Med; Methods cites Jat 2021 to compute correlation r, yielding implied r=0.98-1.14 (impossible >1.0 in 3 rows!) and applying r=0.99 to Emami Ardestani 2020 & Martineau 2015 (12/12 rows match r=0.99 within 0.05), driving I2=94-99% and spurious significance; Fig 5B flips sign on two Emami Ardestani means (+0.67 vs -0.67, +1.12 vs -1.12); Jat 2021 FEV1 n=84/75."),
        "35141325": ("full_text_and_figures_audited", "confirmed_minor_discrepancies", "Kumar 2022 ERJ Open Res; Fig 2 SCS exacerbations clean and accurate (RR 1.13 [0.86, 1.48], k=6, n=445, I2=0%); Table 3 hospitalization ARD arithmetic error (70*1.38=97 [36-256] vs printed 18 [22-124]); Table 1 Majak 2009 'inhaled prednisone 20 mg' (oral)."),
        "42239713": ("full_text_and_figures_audited", "confirmed_minor_discrepancies", "Li 2026 Front Nutr; Fig 2 pools L (Bashir 2023, Liu WJ 2018, Zhu H 2022) with % pred (Baris, Jat, Majak 2009/2011, Thakur), driving I2=92% (SMD 0.39 [-0.13, 0.92]); Fig 7 FVC pools L with % pred (I2=94%); cites Liu 2022 & Fedora 2024 without noting extraction errors."),
        "42197022": ("full_text_audited", "propagates_unaudited_reviews", "Liu 2026 Nutrients Umbrella Review; includes Liu 2022, Hao 2022, Fedora 2024, Riverin 2015 without detecting extraction/direction errors."),
        "42272678": ("full_text_audited", "propagates_unaudited_reviews", "Liu 2026 Front Med Overview; repeats Liu 2022 RR 0.60 [0.41, 0.88] & Fedora 2024 'improves FEV1' claim verbatim; mislabels Ref 26 (Jing 2017) as 'Pojsupap et al.' in GRADE table."),
        "36744416": ("full_text_audited_local_no_hires_forest_png", "verified_consistent_reference", "Williamson 2023 Cochrane CD011511.pub3; high-quality reference (20 DB-RCTs, n=2225); SCS OR 1.04 [0.81, 1.34], rate ratio 0.86 [0.62, 1.19], HR 0.82 [0.59, 1.15]. Notes Majak 2011 had 0 SCS events. PMC blob URLs only serve low-res thumbnails (tCD011511-*)."),
        "28986128": ("full_text_audited", "verified_with_published_erratum_note", "Jolliffe 2017 Lancet Respir Med IPD (7 DB-RCTs, n=955); aIRR 0.74 [0.56, 0.97], p=0.03; <25 nmol/L 0.33 [0.11, 0.98]; June 2018 erratum noted separately (PMID 29856328); superseded by Williamson 2023 Cochrane including VDKA/ESDAC/ViDASTA."),
        "27595415": ("abstract_and_pmc_stub_only", "access_limited_cochrane_paywall", "Martineau 2016 Cochrane CD011511.pub2; PMC6457769 XML is a 15 KB stub only; superseded by Williamson 2023 CD011511.pub3 (also Sept 2017 amendment updated IRR 0.63->0.64)."),
        "25643669": ("full_text_audited", "verified_consistent_no_exac_pooling", "Fares 2015 BMC Res Notes; 4 trials (n=149), search Feb 2013; qualitative exacerbation summary (Majak 2011 only, 17% vs 46%); no pooled exacerbation RR."),
        "38545098": ("full_text_audited", "verified_secondary_biomarkers", "El Abd 2024 Front Immunol; inflammatory biomarkers only (IgE, eosinophils, FeNO, IL-10); search Nov 2022; no exacerbation RR."),
        "37299440": ("full_text_audited", "verified_narrative_no_pooling", "Salameh 2023 Nutrients; airway remodeling narrative/qualitative SR; no quantitative pooling."),
        "40886328": ("full_text_audited", "commentary_repeats_fedora_error", "Chaudhary 2025 Ann Med letter on Fedora 2024; repeats Fedora's erroneous 'improves FEV1' claim."),
        "30961957": ("abstract_only_publisher_pdf_blocked", "unresolved_access_limit", "Wang 2019 Respir Med (doi:10.1016/j.rmed.2019.02.016); 14 RCTs (n=1421), RR 0.73 [0.58-0.92]; OpenAlex marks OA True but Elsevier resmedjournal.com PDF not retrievable via plain HTTP without browser/JS challenge."),
        "34274554": ("abstract_only_paywalled", "unresolved_access_limit_minor_label_error", "Chen 2021 Nutr Res (doi:10.1016/j.nutres.2021.05.010); 12 RCTs (n=1543), search Jan 20 2021, RR 0.70 [0.59, 0.83]; abstract mislabels continuous ACT effect (0.04 [-0.19, 0.27]) as 'RR'; paywalled, cannot verify VDKA inclusion."),
        "25365192": ("abstract_only_paywalled", "unresolved_access_limit", "Pojsupap 2015 J Asthma (doi:10.3109/02770903.2014.980509); 5 pediatric RCTs, search Jan 2014; paywalled."),
        "35347665": ("abstract_only_paywalled", "unresolved_access_limit", "Nitzan 2022 Curr Nutr Rep (doi:10.1007/s13668-022-00411-6); narrative SR through Dec 2021; paywalled."),
        "39031398": ("abstract_and_pmc_stub_only", "unresolved_access_limit", "Niu 2024 Technol Health Care (PMC11612934); PMC XML is 9 KB abstract stub only; search Oct 8 2021."),
    }

    inv_rows = []
    for pmid, r in sorted(by_pmid.items(), key=lambda kv: (kv[1]["year"], kv[0]), reverse=True):
        scope = r["scope_class"]
        if pmid in audit_meta:
            access, disp, notes = audit_meta[pmid]
        elif scope.startswith("excluded_") or scope == "protocol_only":
            access = "pubmed_abstract_screened"
            disp = scope
            notes = "Screened out of RCT supplementation efficacy extraction audit by title/abstract scope."
        else:
            access = "pmc_full_text_available_not_pooled" if r["pmcid"] else "abstract_only_no_pmcid"
            disp = "screened_secondary_or_non_target"
            notes = "Screened; secondary, mixed-intervention, or paywalled record without primary Vitamin D exacerbation pooling."
        inv_rows.append({
            "pmid": pmid,
            "pmcid": r["pmcid"],
            "doi": r["doi"],
            "year": r["year"],
            "first_author": r["first_author"],
            "journal": r["journal"],
            "query_source": r["query_source"],
            "scope_class": scope,
            "access_status": access,
            "disposition": disp,
            "title": r["title"],
            "notes": notes,
        })

    # Explicitly document named non-PubMed/unmatched references from literature search
    extra_named = [
        ("", "", "10.3969/j.issn.2095-4344.2025.xx", "2025", "Yang", "J Health Sci", "umbrella_ref_check", "excluded_non_pubmed_chinese", "not_indexed_pubmed", "unresolved_access_limit", "Efficacy of vitamin D supplementation combined with fluticasone propionate in children with asthma: a meta-analysis (cited by PMC13246613 ref 42)", "Not indexed in PubMed; Chinese journal paywall."),
        ("", "", "", "2017", "Jing", "WJIM", "umbrella_ref_check", "excluded_non_pubmed_chinese", "not_indexed_pubmed", "unresolved_access_limit", "Meta-analysis on vitamin d supplement in the treatment of children asthma (cited by PMC13246613 ref 26, mislabeled as Pojsupap)", "Mislabeled as Pojsupap et al. in PMC13246613 GRADE table."),
        ("", "", "", "2015", "Xiao", "n/a", "named_review_check", "not_found_distinct_record", "not_found", "no_matching_record", "Named lead 'Xiao 2015' (no distinct Vitamin D + asthma SR/MA found in PubMed/OpenAlex)", "Nearest match: Wang M, Liu M, ..., Xiao Y, ... 2019 (PMID 30961957)."),
        ("", "", "", "2020", "Jia", "n/a", "named_review_check", "not_found_distinct_record", "not_found", "no_matching_record", "Named lead 'Jia 2020' (no distinct Vitamin D + asthma SR/MA found in PubMed/OpenAlex)", "No matching PubMed or OpenAlex Vitamin D + asthma SR/MA for 2020."),
    ]
    for tup in extra_named:
        inv_rows.append(dict(zip(
            ["pmid", "pmcid", "doi", "year", "first_author", "journal", "query_source", "scope_class", "access_status", "disposition", "title", "notes"],
            tup,
        )))

    out = os.path.join(OUT_DIR, "reviews_inventory.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(inv_rows[0].keys()))
        w.writeheader()
        w.writerows(inv_rows)
    return inv_rows


def build_trial_audit():
    rows = [
        # --- Liu 2022 (PMC9300755) ---
        ("Liu_2022_PMC9300755", "Fig 4B (Exacerbations)", "Castro 2014 (VIDA)", "PMID 24838406; PMC4217655 Table 2", "28/201", "45/207", "28/201 (first); 28/103.9 py (total)", "37/207 (first); 45/106.4 py (total)", "total_vs_first_event_conflation", "high", "Placebo arm uses 45 total events over N=207 participants instead of 37 first-event participants; shifts single-trial RR from 0.78 [0.50, 1.22] p=0.279 to 0.64 [0.42, 0.99] p=0.043."),
        ("Liu_2022_PMC9300755", "Fig 4B / Discussion Ref 109", "Forno 2020 (VDKA)", "PMID 32840597; PMC7448830; NCT02687815", "OMITTED", "OMITTED", "36/96", "33/96", "omitted_null_rct_despite_citation", "high", "Published Aug 2020 (17 mo before Jan 2022 submission) and cited as Ref 109 in Discussion, yet excluded from pooling; search required literal 'RCTs [Title/Abstract]'."),
        ("Liu_2022_PMC9300755", "Fig 4B / Fig 6A / Table 1", "Majak 2011", "PMID 21315433; Cochrane 2023 Table 2", "4/24", "11/24", "4/24 (ARI-triggered; 0 SCS)", "11/24 (ARI-triggered; 0 SCS)", "endpoint_definition_and_unit_error", "moderate", "Not SCS exacerbations (Cochrane 2023 confirmed 0 SCS events with authors). Table 1 writes 'Budesonide 800 mg/d' (1000x unit error for 800 ug/d)."),
        ("Liu_2022_PMC9300755", "Fig 4B", "Yadav 2014", "PMID 24193954; Cochrane 2023 RoB", "14/50", "30/50", "14/50 (undefined; high RoB)", "30/50 (undefined; high RoB)", "undefined_exacerbation_high_rob", "moderate", "Exacerbation undefined in manuscript; rated high risk of bias in Cochrane 2023; excluded from Cochrane 2023 primary SCS outcome."),
        ("Liu_2022_PMC9300755", "Fig 4B vs Table 1", "Martineau 2015 (ViDiAs)", "PMID 25724847; NCT00978315", "50/108", "47/114", "50/108 (analyzed); 125 rand", "47/114 (analyzed); 125 rand", "denominator_mismatch_vs_table1", "low", "Table 1 and Figs 4A/4C/4D use N=125/125 randomized; Fig 4B uses 108/114 (consistent with Luo 2015 Fig 4). Randomized-N sensitivity tested."),
        ("Liu_2022_PMC9300755", "Fig 4B / Table 1 / Ref 81", "Musharraf 2017", "JPMI 31(3):310-3 Table 2 (no DOI)", "9/40", "21/40", "9/40 (open-label, no placebo)", "21/40 (std tx only)", "wrong_doi_and_open_label_misdescribed", "high", "Counts match Table 2, but text falsely states all controls got placebo. Ref 81 gives wrong DOI 10.1002/rmv.1909 (Zdrenghea 2017 Rev Med Virol). Primary PDF p=0.003 mismatches Pearson/Yates/LR/Fisher (0.0051-0.0111)."),
        ("Liu_2022_PMC9300755", "Fig 4B / Fig 6A", "Dodamani 2019", "PMID 30561849; NCT03133299", "0/15", "2/15", "0/15 (ABPA, open-label)", "2/15 (ABPA, prednisolone taper)", "population_indirectness_abpa", "moderate", "ABPA complicating asthma on systemic prednisolone taper; open-label; excluded by Cochrane 2023."),
        ("Liu_2022_PMC9300755", "Fig 4B vs Table 1 / Fig 4A", "Thakur 2021 (ViDASTA)", "PMID 33522698", "4/28", "7/28", "4/28 (analyzed); 30 rand", "7/28 (analyzed); 30 rand", "denominator_mismatch_and_imputed_act", "low", "Counts match Kumar 2022 Fig 2 (4/28 vs 7/28). Fig 4A converts median [IQR] 25 [24-26] to mean 25.00 SD 1.60/1.56."),
        ("Liu_2022_PMC9300755", "Fig 4D / Table 3", "Shabana 2019", "PMID 31570180", "42; 78.18 (11.35)", "37; 68.03 (9.90)", "Baseline FEV1 <70%", "Baseline FEV1 <70%", "single_trial_moderate_grade_claim", "moderate", "Drives I2=78% in Fig 4D and <70% subgroup (n=79, single trial rated Moderate certainty in Table 3)."),
        # --- Luo 2015 (PMC5058899) ---
        ("Luo_2015_PMC5058899", "Fig 4 (Exacerbations)", "Castro 2014 (VIDA)", "PMID 24838406; PMC4217655 Table 2", "28/291", "37/207", "28/201", "37/207", "wrong_denominator_excess_90", "high", "Digit typo 291 instead of 201 produces a +90 denominator excess in the Vitamin D arm, flipping Castro RR from 0.78 [0.50, 1.22] to 0.54 [0.34, 0.85] (p<0.05)."),
        ("Luo_2015_PMC5058899", "Fig 4 (Exacerbations)", "Yadav 2014", "PMID 24193954", "2/50", "8/50", "14/50 (per Riverin/Fedora/Liu)", "30/50 (per Riverin/Fedora/Liu)", "unverified_event_count_discrepancy", "moderate", "Luo extracts 2/50 vs 8/50 (RR 0.25 [0.06, 1.12]) instead of 14/50 vs 30/50; primary full text paywalled so likely a subset/timepoint/ED-visit row."),
        ("Luo_2015_PMC5058899", "Fig 5 (FEV1) & Fig 6 (FeNO)", "Martineau 2015 (ViDiAs)", "PMID 25724847", "3x 125 (375)", "3x 125 (375)", "125 (single timepoint)", "125 (single timepoint)", "triple_counting_same_cohort_and_sd_error", "high", "Same trial entered at 2, 6, and 12 months in the same pooled total (87.3% weight in FEV1, 94.5% in FeNO). All 6 FEV1 and 4 FeNO rows carry SD=1.40-1.43 (~sqrt(2))."),
        # --- Riverin 2015 (PMC4556456) ---
        ("Riverin_2015_PMC4556456", "Fig 2 (Exacerbations)", "Urashima 2010", "PMID 20219962; Jolliffe 2017 Table 1", "2/117", "12/113", "2/43 (IPD asthma subgroup)", "12/56 (IPD asthma subgroup)", "wrong_denominator_non_asthma_included", "high", "Uses N=230 (117 vs 113) instead of asthma subgroup (99/110; 43 vs 56 in Jolliffe 2017 IPD). Table 3 claims 6 RCTs (257 vs 250) while Fig 2 pools 3 RCTs (191 vs 187)."),
        ("Riverin_2015_PMC4556456", "Table 1", "Majak 2011", "PMID 21315433", "Budesonide 800 mg/d", "Budesonide 800 mg/d", "Budesonide 800 ug/d", "Budesonide 800 ug/d", "dose_unit_error_1000x", "low", "1000x unit typo (mg instead of ug); same typo later appears in Liu 2022 Table 1."),
        # --- Hao 2022 (PMC9277022) ---
        ("Hao_2022_PMC9277022", "Figs 3A, 3B, 4A, 4B, 4C", "Multiple (Jat, Kerley, Thakur, Forno, Bar)", "PMC9277022 Figs 3-4", "Baseline + Post pooled", "Baseline + Post pooled", "Post-intervention only", "Post-intervention only", "double_counting_baseline_and_post", "high", "All 5 continuous forest plots pool Baseline and After-intervention subgroups into a single combined Total diamond, double-counting patients."),
        ("Hao_2022_PMC9277022", "Table 2 (Adverse effects)", "Nausea row", "PMC9277022 Table 2", "7/249; RR 0.82 [0.53, 1.27] p=0.38", "8/249", "7/249; RR 0.875 [0.322, 2.377] p=0.794", "8/249", "copy_paste_table_error", "moderate", "Nausea literally copies Vomiting's RR 0.82 [0.53, 1.27] and p=0.38 (28/249 vs 34/249)."),
        ("Hao_2022_PMC9277022", "Fig 3C (Exacerbations)", "Jensen 2016", "Kumar 2022 Fig 2 (SCS)", "7/11", "8/11", "7/11 (SCS)", "5/11 (SCS)", "endpoint_definition_mismatch_unnoted", "low", "Hao uses 8/11 control (any exacerbation?) vs Kumar 2022 SCS 5/11; Tachimoto 2016 2/50 vs 4/33 vs Kumar 2022 SCS 1/54 vs 0/35."),
        # --- Fedora 2024 (PMC11492411) ---
        ("Fedora_2024_PMC11492411", "Fig 4 (Exacerbations)", "Jat 2021 (labeled 2019)", "Cochrane 2023 text (30.4% placebo vs 35.5% vit D); Wang 2022 Fig 2", "38/125", "44/125", "44/125 (35.2%)", "38/125 (30.4%)", "arm_swap_reversal", "high", "Swaps Vitamin D and Placebo exacerbation counts compared to Cochrane 2023 ('placebo 30.4% vs vitamin D 35.5%') and Wang 2022 Fig 2 (44/125 vs 38/125)."),
        ("Fedora_2024_PMC11492411", "Fig 4 (Exacerbations)", "Urashima 2010", "PMID 20219962; Jolliffe 2017 Table 1", "2/167", "12/167", "2/43 (IPD asthma subgroup)", "12/56 (IPD asthma subgroup)", "wrong_denominator_full_trial_not_subgroup", "high", "Uses total schoolchildren influenza cohort (167 vs 167 = 334) to match printed RR 0.17 [0.04, 0.73], not the asthma subgroup (43 vs 56; RR 0.22 [0.05, 0.92])."),
        ("Fedora_2024_PMC11492411", "Fig 4 (Exacerbations)", "Tachimoto 2016 (labeled 2018)", "PMID 26841365; Kumar 2022 Fig 2", "27/54", "23/35", "1/54 (SCS); 2/50 (Hao)", "0/35 (SCS); 4/33 (Hao)", "endpoint_mismatch_50pct_vs_2pct", "high", "50% vs 66% event rate incompatible with SCS exacerbations (1/54 vs 0/35) or Hao's 2/50 vs 4/33; likely non-exacerbation control/symptom outcome. Mis-dated 2018."),
        ("Fedora_2024_PMC11492411", "Fig 9 (FEV1)", "Pooled + Jat 2021 (labeled 2019)", "PMC11492411 Fig 9 & Conclusion", "84; 97.8 (19.1) [total SMD -0.23]", "90; 103.3 (19.5)", "90 vs 84; SMD -0.23 favors PLACEBO", "84", "direction_reversal_and_n_swap", "high", "Fig 9 computes SMD=-0.23 [-0.46, -0.01] p=0.04 (LOWER FEV1 in vitamin D!), yet x-axis label is reversed and text/conclusion (and Chaudhary 2025 letter & PMC13246613) claim vitamin D IMPROVES FEV1. Jat n=84/90 swapped vs Liu/Hao/Li (90/84)."),
        ("Fedora_2024_PMC11492411", "Table 1 & Fig 7", "Forno 2020 (VDKA)", "PMID 32840597; PMC7448830", "Not receiving steroid treatment", "Not receiving steroid treatment", "Maintained on fluticasone 176/220 ug/d", "Maintained on fluticasone 176/220 ug/d", "intervention_misclassification", "moderate", "Table 1 falsely states VDKA did not receive steroids; Fig 7 places VDKA in 'not specific related to steroid therapy' subgroup."),
        ("Fedora_2024_PMC11492411", "Table 2 / Results text", "Thakur 2021 (labeled 2020)", "PMID 33522698", "FEV1% ctrl 7.56 (15.7); 4/30 vs 7/30", "7.56 (15.7)", "FEV1% ctrl 75.6 (15.7); 4/28 vs 7/28", "75.6 (15.7)", "decimal_error_and_citation_block_shift", "moderate", "10x decimal error (7.56 vs 75.6). Results text cites Refs 18, 20-22 (the 4 NULL trials) as the 4 significant exacerbation trials."),
        # --- Sobczak 2023 (PMC10276459) ---
        ("Sobczak_2023_PMC10276459", "Fig 5A (Adult ACT change)", "Emami Ardestani 2020 + Martineau 2015", "PMC8088147 Table 2; ViDiAs", "SD 0.60-3.80 (r=0.99)", "SD 0.50-0.60 (r=0.99)", "SD 3.68-4.21 (r=0.50)", "SD 3.68-4.06 (r=0.50)", "extreme_correlation_imputation_r099", "high", "All 6 Emami Ardestani & Martineau ACT SDs match r=0.99 within 0.05 (implied r in Jat ACT E=1.043, Thakur ACT=1.143/1.135 — impossible >1.0!). Inflates I2 to 99% and creates spurious p=0.036."),
        ("Sobczak_2023_PMC10276459", "Fig 5B (Adult FEV1 change)", "Emami Ardestani 2020 (Insuf Case & Defic Ctrl)", "PMC8088147 Table 2", "+0.67 (7.90); +1.12 (1.40)", "1.97 (2.60); 5.48 (3.10)", "-0.67 (13.66); -1.12 (8.44)", "1.97 (8.67); 5.48 (8.89)", "sign_flip_plus_r099_sd_shrinkage", "high", "Two mean-change signs flipped (72.85-73.52=-0.67 entered +0.67; 72.00-73.12=-1.12 entered +1.12) AND all 6 SDs match r=0.99."),
        ("Sobczak_2023_PMC10276459", "Fig 4A/4B (Child C-ACT & FEV1)", "Jat 2021 + Thakur 2021", "PMID 33207014; 33522698", "SD 0.40-0.80 (C-ACT); n=84/75 (FEV1)", "SD 0.40-0.80", "SD 2.50-3.90 (r=0.50)", "SD 2.50-3.90", "impossible_implied_r_gt_1", "high", "Implied r=1.043 (Jat C-ACT E), 1.143 (Thakur C-ACT E), 1.135 (Thakur C-ACT C) — mathematically impossible under standard pre-post formula. Drives I2=95-99% and child FEV1 p=0.0497."),
        # --- Wang 2022 (PMC9754066) ---
        ("Wang_2022_PMC9754066", "Fig 3 (FEV1% change)", "Arshi 2014, Shabana 2019, Sanjari 2016 COPD", "PMC9754066 Fig 3", "Arshi SD 0.15/0.17; Shabana SD 0.99/0.64; Sanjari n=42x2", "I2=100% (Chi2=6745.44)", "Shabana end-study SD 11.35/9.90; single Sanjari ctrl arm", "Single control arm", "implausible_tiny_sds_and_shared_control_double_count", "high", "Severe SD collapse (Arshi SD=0.15/0.17 -> MD 8.47 [8.41, 8.53]; Shabana SD=0.99/0.64 -> MD 9.31 [8.95, 9.67]) drives I2=100%; Sanjari 2016 COPD placebo arm (n=42) entered twice."),
        ("Wang_2022_PMC9754066", "Fig 2 (Exacerbations)", "Jensen 2016 & Castro 2014 duration", "Kumar 2022 Fig 2; Hao 2022 Fig 3C; VIDA PMC4217655", "Jensen 8/11 vs 7/11; Castro '32 weeks'", "7/11 (placebo)", "Jensen 7/11 vs 8/11 (Hao) or 7/11 vs 5/11 (Kumar SCS); Castro 28 wk", "5/11 or 8/11", "cross_review_arm_swap_and_duration_typo", "moderate", "Reverses Jensen 2016 arm vs Hao 2022 Fig 3C (7/11 vs 8/11); Castro duration mislabeled 32 wk (actual 28 wk). Overall asthma exacerbation OR 0.98 [0.76, 1.27] matches null literature."),
        # --- Kumar 2022 (PMC8819253) ---
        ("Kumar_2022_PMC8819253", "Table 3 (GRADE SoF)", "Hospitalisations row + Majak 2009 Table 1", "PMC8819253 Table 3 & Table 1", "18 per 1000 (22-124); 'inhaled prednisone'", "70 per 1000; RR 1.38 [0.52-3.66]", "97 per 1000 (36-256); oral prednisone", "70 per 1000", "ard_arithmetic_error_and_route_typo", "low", "Primary Fig 2 SCS exacerbation pooling is clean (RR 1.13 [0.86, 1.48], k=6, I2=0%). Table 3 absolute risk for RR 1.38 on 70/1000 is 97 (36-256), not 18 (22-124)."),
        # --- Li 2026 (PMC13226577) ---
        ("Li_2026_PMC13226577", "Fig 2 (FEV1) & Fig 7 (FVC)", "Bashir 2023, Liu WJ 2018, Zhu H 2022 vs %pred trials", "PMC13226577 Figs 2 & 7", "Mixed L and % predicted", "Mixed L and % predicted", "Separate L vs % pred", "Separate L vs % pred", "mixed_units_extreme_heterogeneity", "moderate", "Pools absolute L (3 positive studies, SMD +0.36 to +1.55) with % predicted (4-5 trials, mostly null/negative), yielding I2=92% (FEV1) and I2=94% (FVC)."),
        # --- Liu 2026 Front Med Overview (PMC13246613) ---
        ("Liu_2026_PMC13246613", "GRADE Table & Summary", "Ref 26 (Jing 2017) & Fedora 2024 & Liu 2022", "PMC13246613 text/tables", "Labels Ref 26 'Pojsupap et al.'", "Repeats Fedora 'improves FEV1' & Liu RR 0.60", "Ref 24 = Pojsupap 2015; Ref 26 = Jing 2017", "Fedora SMD=-0.23 favors placebo", "citation_misattribution_and_error_propagation", "moderate", "Propagates unaudited Liu 2022 and Fedora 2024 claims; misattributes Chinese trial meta-analysis Jing 2017 (OR 3.37) to Pojsupap 2015."),
    ]
    out = os.path.join(OUT_DIR, "trial_audit.csv")
    fields = ["review", "locator", "trial", "primary_id_locator", "review_vitd", "review_ctrl", "primary_vitd", "primary_ctrl", "discrepancy_type", "severity", "details"]
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields)
        w.writerows(rows)
    return rows


def build_phase2_recalculations():
    rows = []

    # 1. Luo 2015 (PMC5058899) Fig 4
    luo_orig = {"Castro_2014": (28, 291, 37, 207), "Martineau_2015": (50, 108, 47, 114), "Yadav_2014": (2, 50, 8, 50)}
    luo_fix_castro = {**luo_orig, "Castro_2014": (28, 201, 37, 207)}
    luo_fix_both = {"Castro_2014": (28, 201, 37, 207), "Martineau_2015": (50, 108, 47, 114), "Yadav_2014": (14, 50, 30, 50)}
    luo_rand_m = {"Castro_2014": (28, 201, 37, 207), "Martineau_2015": (50, 125, 47, 125), "Yadav_2014": (2, 50, 8, 50)}
    rows += pool_binary_rows("Luo_2015_PMC5058899", "Asthma_exacerbations_Fig4", "Castro_2014 alone as plotted (28/291 vs 37/207)", {"Castro_2014": (28, 291, 37, 207)})
    rows += pool_binary_rows("Luo_2015_PMC5058899", "Asthma_exacerbations_Fig4", "Castro_2014 alone corrected (28/201 vs 37/207)", {"Castro_2014": (28, 201, 37, 207)})
    rows += pool_binary_rows("Luo_2015_PMC5058899", "Asthma_exacerbations_Fig4", "As plotted (Fig 4: Castro 291)", luo_orig)
    rows += pool_binary_rows("Luo_2015_PMC5058899", "Asthma_exacerbations_Fig4", "Corrected Castro N=201", luo_fix_castro)
    rows += pool_binary_rows("Luo_2015_PMC5058899", "Asthma_exacerbations_Fig4", "Corrected Castro N=201 + Martineau rand N=125", luo_rand_m)
    rows += pool_binary_rows("Luo_2015_PMC5058899", "Asthma_exacerbations_Fig4", "Corrected Castro N=201 + Yadav 14/50 vs 30/50", luo_fix_both)

    # 2. Riverin 2015 (PMC4556456) Fig 2
    riv_orig = {"Yadav_2013": (14, 50, 30, 50), "Majak_2011": (4, 24, 11, 24), "Urashima_2010": (2, 117, 12, 113)}
    riv_fix_ur = {**riv_orig, "Urashima_2010": (2, 43, 12, 56)}
    rows += pool_binary_rows("Riverin_2015_PMC4556456", "Asthma_exacerbations_Fig2", "As plotted (Urashima 2/117 vs 12/113)", riv_orig)
    rows += pool_binary_rows("Riverin_2015_PMC4556456", "Asthma_exacerbations_Fig2", "Corrected Urashima IPD asthma N (2/43 vs 12/56)", riv_fix_ur)

    # 3. Hao 2022 (PMC9277022) - post-intervention-only & Table 2 Nausea
    rows += pool_binary_rows("Hao_2022_PMC9277022", "Table2_Nausea", "Corrected Nausea 7/249 vs 8/249 (paper copied Vomiting 0.82 [0.53, 1.27])", {"Pooled": (7, 249, 8, 249)})
    rows += pool_binary_rows("Hao_2022_PMC9277022", "Exacerbations_Fig3C", "As plotted (Forno+Jensen_8+Tachimoto+Thakur)", {"Forno_2020": (36, 96, 33, 96), "Jensen_2016": (7, 11, 8, 11), "Tachimoto_2016": (2, 50, 4, 33), "Thakur_2021": (4, 28, 7, 28)})
    rows += pool_cont_rows("Hao_2022_PMC9277022", "CACT_Fig3A", "Post-intervention only (excl. double-counted Baseline)", {"Jat_2021": (112, 24.1, 2.9, 108, 23.8, 3.5), "Kerley_2016": (17, 20.3, 8.0, 22, 19.5, 7.7), "Thakur_2021": (28, 25.0, 1.6, 28, 25.0, 1.5)}, "MD")
    rows += pool_cont_rows("Hao_2022_PMC9277022", "FEV1_Fig4A", "Post-intervention only (excl. double-counted Baseline)", {"Jat_2021": (90, 97.8, 19.1, 84, 103.3, 19.5), "Kerley_2016": (17, 99.8, 21.6, 22, 98.2, 20.0), "Thakur_2021": (28, 97.3, 14.4, 28, 103.3, 20.6)}, "MD")
    rows += pool_cont_rows("Hao_2022_PMC9277022", "FVC_Fig4B", "Post-intervention only (excl. double-counted Baseline)", {"Jat_2021": (90, 97.8, 17.2, 84, 103.3, 18.3), "Kerley_2016": (17, 92.0, 24.5, 22, 93.0, 22.8)}, "MD")

    # 4. Fedora 2024 (PMC11492411) Fig 4 & Fig 9
    fed_orig = {
        "Urashima_2010": (2, 167, 12, 167),
        "Majak_2011": (4, 24, 11, 24),
        "Yadav_2014": (14, 50, 30, 50),
        "Kang_2018": (4, 48, 14, 48),
        "Tachimoto_2016": (27, 54, 23, 35),
        "Jat_2021": (38, 125, 44, 125),
        "Forno_2020": (36, 96, 33, 96),
        "Thakur_2021": (4, 30, 7, 30),
    }
    fed_fix_ur = {**fed_orig, "Urashima_2010": (2, 43, 12, 56)}
    fed_fix_ur_tach_hao = {**fed_fix_ur, "Tachimoto_2016": (2, 50, 4, 33), "Thakur_2021": (4, 28, 7, 28)}
    fed_fix_ur_tach_scs = {**fed_fix_ur, "Tachimoto_2016": (1, 54, 0, 35), "Thakur_2021": (4, 28, 7, 28)}
    fed_fix_jat_swap = {**fed_fix_ur_tach_scs, "Jat_2021": (44, 125, 38, 125)}
    fed_excl_yadav_kang = {k: v for k, v in fed_fix_jat_swap.items() if k not in ("Yadav_2014", "Kang_2018")}
    rows += pool_binary_rows("Fedora_2024_PMC11492411", "Asthma_exacerbations_Fig4", "As plotted (8 trials)", fed_orig)
    rows += pool_binary_rows("Fedora_2024_PMC11492411", "Asthma_exacerbations_Fig4", "Fix Urashima N (43/56)", fed_fix_ur)
    rows += pool_binary_rows("Fedora_2024_PMC11492411", "Asthma_exacerbations_Fig4", "Fix Urashima + Tachimoto (2/50 vs 4/33) + Thakur (28/28)", fed_fix_ur_tach_hao)
    rows += pool_binary_rows("Fedora_2024_PMC11492411", "Asthma_exacerbations_Fig4", "Fix Urashima + Tachimoto SCS (1/54 vs 0/35) + Thakur (28/28)", fed_fix_ur_tach_scs)
    rows += pool_binary_rows("Fedora_2024_PMC11492411", "Asthma_exacerbations_Fig4", "Fix above + Jat arm swap (44/125 vs 38/125)", fed_fix_jat_swap)
    rows += pool_binary_rows("Fedora_2024_PMC11492411", "Asthma_exacerbations_Fig4", "Fix above + excl Yadav (high RoB) & Kang (unverified)", fed_excl_yadav_kang)
    # Fig 9 FEV1 (as plotted vs Jat n swapped back)
    rows += pool_cont_rows("Fedora_2024_PMC11492411", "FEV1_Fig9", "As plotted (Jat 84 vs 90; negative favors PLACEBO)", {"Majak_2009": (18, 95.9, 4.1, 18, 94.8, 2.3), "Majak_2011": (24, 99.0, 11.1, 24, 103.1, 12.1), "Jat_2021": (84, 97.8, 19.1, 90, 103.3, 19.5), "Thakur_2021": (30, 97.3, 14.4, 30, 103.3, 20.6)}, "SMD_Hedges_g")
    rows += pool_cont_rows("Fedora_2024_PMC11492411", "FEV1_Fig9", "Fix Jat n swap (90 vs 84) + Thakur n=28/28", {"Majak_2009": (18, 95.9, 4.1, 18, 94.8, 2.3), "Majak_2011": (24, 99.0, 11.1, 24, 103.1, 12.1), "Jat_2021": (90, 97.8, 19.1, 84, 103.3, 19.5), "Thakur_2021": (28, 97.3, 14.4, 28, 103.3, 20.6)}, "SMD_Hedges_g")

    # 5. Sobczak 2023 (PMC10276459) Fig 5A (Adult ACT) & Fig 5B (Adult FEV1)
    sob_act_as_plot = {
        "Emami_Insuf": (33, 1.45, 1.20, 33, 0.03, 0.50),
        "Emami_Defic": (33, 2.63, 3.80, 33, -0.03, 0.60),
        "Andujar_2021": (53, 2.78, 0.70, 53, -0.79, 1.30),
        "Martineau_2015": (125, 1.20, 0.60, 125, 1.50, 0.60),
    }
    rows += pool_cont_rows("Sobczak_2023_PMC10276459", "Adult_ACT_change_Fig5A", "As plotted (implied r=0.99)", sob_act_as_plot, "MD")
    for r_val in (0.50, 0.70):
        # Replace SD_change for Emami Ardestani & Martineau with standard formula; keep Andujar 2021 as reported (paywalled primary)
        adj = {
            "Emami_Insuf": (33, 1.45, sd_change(3.56, 4.65, r_val), 33, 0.03, sd_change(3.62, 3.74, r_val)),
            "Emami_Defic": (33, 2.63, sd_change(0.65, 4.44, r_val), 33, -0.03, sd_change(3.94, 3.57, r_val)),
            "Andujar_2021": (53, 2.78, 0.70, 53, -0.79, 1.30),
            "Martineau_2015": (125, 1.20, sd_change(3.90, 4.00, r_val), 125, 1.50, sd_change(3.90, 4.20, r_val)),
        }
        rows += pool_cont_rows("Sobczak_2023_PMC10276459", "Adult_ACT_change_Fig5A", f"Imputed r={r_val:.2f} for Emami & Martineau (Andujar unchanged)", adj, "MD")

    sob_fev_as_plot = {
        "Emami_Insuf": (33, 0.67, 7.90, 33, 1.97, 2.60),
        "Emami_Defic": (33, 5.48, 3.10, 33, 1.12, 1.40),
        "Andujar_2021": (53, 1.20, 2.30, 53, -0.47, 1.60),
        "Ali_2017": (32, 7.50, 8.30, 28, -1.50, 8.50),
        "Martineau_2015": (125, -0.40, 2.60, 125, -0.90, 3.90),
        "Nageswari_2014": (32, 4.95, 2.30, 31, 7.07, 2.30),
    }
    rows += pool_cont_rows("Sobczak_2023_PMC10276459", "Adult_FEV1_change_Fig5B", "As plotted (incl 2 sign flips + r=0.99)", sob_fev_as_plot, "MD")
    sob_fev_r50_fix = {
        "Emami_Insuf": (33, -0.67, sd_change(8.01, 15.77, 0.50), 33, 1.97, sd_change(7.25, 9.60, 0.50)),
        "Emami_Defic": (33, 5.48, sd_change(7.07, 9.98, 0.50), 33, -1.12, sd_change(8.76, 8.08, 0.50)),
        "Andujar_2021": (53, 1.20, 2.30, 53, -0.47, 1.60),
        "Ali_2017": (32, 7.50, 8.30, 28, -1.50, 8.50),
        "Martineau_2015": (125, -0.40, sd_change(18.7, 18.5, 0.50), 125, -0.90, sd_change(20.4, 22.8, 0.50)),
        "Nageswari_2014": (32, 4.95, 2.30, 31, 7.07, 2.30),
    }
    rows += pool_cont_rows("Sobczak_2023_PMC10276459", "Adult_FEV1_change_Fig5B", "Fix 2 Emami sign flips + r=0.50 for Emami & Martineau", sob_fev_r50_fix, "MD")

    # 6. Wang 2022 (PMC9754066) Fig 2 Asthma exacerbations (11 trials)
    wang_exac = {
        "Andujar_2020": (1, 53, 0, 53),
        "Arshi_2014": (4, 64, 5, 66),
        "Castro_2014": (28, 201, 37, 207),
        "Dodamani_2019": (0, 15, 2, 15),
        "Forno_2020": (36, 96, 33, 96),
        "Jat_2020": (44, 125, 38, 125),
        "Jensen_2016": (8, 11, 7, 11),
        "Majak_2011": (4, 24, 11, 24),
        "Martineau_2015": (50, 108, 47, 114),
        "Tachimoto_2016": (1, 54, 0, 35),
        "Thakur_2021": (4, 28, 7, 28),
    }
    rows += pool_binary_rows("Wang_2022_PMC9754066", "Asthma_exacerbations_Fig2", "As plotted (11 trials, incl Castro first & VDKA & Jat 44/38)", wang_exac)
    rows += pool_binary_rows("Wang_2022_PMC9754066", "Asthma_exacerbations_Fig2", "Excl Dodamani (ABPA) & Majak (0 SCS)", {k: v for k, v in wang_exac.items() if k not in ("Dodamani_2019", "Majak_2011")})

    # 7. Kumar 2022 (PMC8819253) Fig 2 SCS exacerbations replication
    kumar_scs = {
        "Kerley_2016": (5, 17, 8, 22),
        "Thakur_2021": (4, 28, 7, 28),
        "Jensen_2016": (7, 11, 5, 11),
        "Tachimoto_2016": (1, 54, 0, 35),
        "Ducharme_2019": (14, 23, 10, 24),
        "Forno_2020": (36, 96, 33, 96),
    }
    rows += pool_binary_rows("Kumar_2022_PMC8819253", "SCS_exacerbations_Fig2", "As plotted (6 double-blind RCTs, n=445)", kumar_scs)

    # 8. Li 2026 (PMC13226577) Fig 2 FEV1 (mixed L vs % pred)
    li_pct = {
        "Baris_2014": (17, 98.0, 15.0, 15, 90.0, 9.0),
        "Jat_2021": (90, 97.8, 19.1, 84, 103.3, 19.5),
        "Majak_2009": (17, 95.9, 4.1, 17, 94.8, 2.3),
        "Majak_2011": (24, 99.0, 11.1, 24, 103.1, 12.1),
        "Thakur_2021": (28, 97.3, 14.4, 28, 103.3, 20.6),
    }
    li_liters = {
        "Bashir_2023": (87, 2.13, 0.21, 88, 2.05, 0.23),
        "LiuWJ_2018": (48, 2.39, 0.40, 48, 1.78, 0.38),
        "ZhuH_2022": (92, 1.84, 0.35, 92, 1.43, 0.32),
    }
    rows += pool_cont_rows("Li_2026_PMC13226577", "FEV1_Fig2", "All 8 trials as plotted (mixed L and % pred)", {**li_pct, **li_liters}, "SMD_Hedges_g")
    rows += pool_cont_rows("Li_2026_PMC13226577", "FEV1_Fig2", "% predicted trials only (5 trials)", li_pct, "SMD_Hedges_g")
    rows += pool_cont_rows("Li_2026_PMC13226577", "FEV1_Fig2", "Absolute Liters trials only (3 trials)", li_liters, "SMD_Hedges_g")

    return rows


def main():
    inv_rows = build_reviews_inventory()
    trial_rows = build_trial_audit()

    # Regenerate Liu 2022 CSV and merge with Phase 2 rows into unified recalculations.csv
    liu.main()
    liu_csv = os.path.join(OUT_DIR, "liu2022_recalculations.csv")
    with open(liu_csv, newline="") as f:
        phase1_rows = list(csv.DictReader(f))
    phase2_rows = build_phase2_recalculations()
    all_recalc = phase1_rows + phase2_rows
    out_recalc = os.path.join(OUT_DIR, "recalculations.csv")
    fieldnames = [
        "review", "outcome", "scenario", "k",
        "events_vitd", "total_vitd", "events_ctrl", "total_ctrl",
        "estimator", "measure", "estimate", "ci_low", "ci_high",
        "p_value", "tau2", "I2_pct", "Q", "Q_p",
    ]
    with open(out_recalc, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(all_recalc)

    print(f"\n=== Phase 2 Complete ===")
    print(f"reviews_inventory.csv : {len(inv_rows)} rows")
    print(f"trial_audit.csv       : {len(trial_rows)} rows")
    print(f"recalculations.csv    : {len(all_recalc)} rows ({len(phase1_rows)} Phase 1 + {len(phase2_rows)} Phase 2)")

    print("\n=== Key Phase 2 Recalculation Highlights ===")
    for target_rev, target_sc in [
        ("Luo_2015_PMC5058899", "As plotted (Fig 4: Castro 291)"),
        ("Luo_2015_PMC5058899", "Corrected Castro N=201"),
        ("Luo_2015_PMC5058899", "Corrected Castro N=201 + Yadav 14/50 vs 30/50"),
        ("Riverin_2015_PMC4556456", "As plotted (Urashima 2/117 vs 12/113)"),
        ("Riverin_2015_PMC4556456", "Corrected Urashima IPD asthma N (2/43 vs 12/56)"),
        ("Hao_2022_PMC9277022", "Corrected Nausea 7/249 vs 8/249 (paper copied Vomiting 0.82 [0.53, 1.27])"),
        ("Hao_2022_PMC9277022", "Post-intervention only (excl. double-counted Baseline)"),
        ("Fedora_2024_PMC11492411", "As plotted (8 trials)"),
        ("Fedora_2024_PMC11492411", "Fix Urashima N (43/56)"),
        ("Fedora_2024_PMC11492411", "Fix Urashima + Tachimoto SCS (1/54 vs 0/35) + Thakur (28/28)"),
        ("Fedora_2024_PMC11492411", "Fix above + Jat arm swap (44/125 vs 38/125)"),
        ("Fedora_2024_PMC11492411", "Fix above + excl Yadav (high RoB) & Kang (unverified)"),
        ("Wang_2022_PMC9754066", "As plotted (11 trials, incl Castro first & VDKA & Jat 44/38)"),
        ("Fedora_2024_PMC11492411", "As plotted (Jat 84 vs 90; negative favors PLACEBO)"),
        ("Sobczak_2023_PMC10276459", "As plotted (implied r=0.99)"),
        ("Sobczak_2023_PMC10276459", "Imputed r=0.50 for Emami & Martineau (Andujar unchanged)"),
        ("Sobczak_2023_PMC10276459", "As plotted (incl 2 sign flips + r=0.99)"),
        ("Sobczak_2023_PMC10276459", "Fix 2 Emami sign flips + r=0.50 for Emami & Martineau"),
        ("Kumar_2022_PMC8819253", "As plotted (6 double-blind RCTs, n=445)"),
        ("Li_2026_PMC13226577", "All 8 trials as plotted (mixed L and % pred)"),
        ("Li_2026_PMC13226577", "% predicted trials only (5 trials)"),
        ("Li_2026_PMC13226577", "Absolute Liters trials only (3 trials)"),
    ]:
        for r in phase2_rows:
            if r["review"] == target_rev and r["scenario"] == target_sc and r["estimator"] in ("DL", "REML-HKSJ-trunc"):
                print(f"  {r['review']:24s} | {r['outcome']:25s} | {r['scenario'][:44]:44s} | {r['estimator']:15s} {r['measure'][:3]}={r['estimate']} [{r['ci_low']}, {r['ci_high']}] p={r['p_value']} I2={r['I2_pct']}%")


if __name__ == "__main__":
    main()
