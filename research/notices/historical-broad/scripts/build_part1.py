#!/usr/bin/env python3
"""Build historical_broad_part1.csv (HB-001..HB-017, exact 28 columns)."""

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "research/notices/historical-broad"
SCRATCH = BASE / "scratch/p1"
OUT_CSV = BASE / "historical_broad_part1.csv"
CHECKED_DATE = "2026-12-28"

COLUMNS = [
    "hb_id", "origin_batch", "origin_row_id", "snapshot_file", "source",
    "record_id", "pmcid", "doi", "year", "journal", "title",
    "previous_disposition_group", "previous_notice_subtype",
    "recovery_status", "verified_disposition_group", "verified_notice_subtype",
    "classification_changed", "asthma_relevance", "erratum_error_category",
    "error_pertains_to_asthma", "source_pdf_or_page_url", "exact_page_and_locus",
    "ocr_or_extraction_method", "concise_correction_summary",
    "ordinary_explanation", "access_methods_tried", "access_limit_detail",
    "checked_date",
]

# Keyed by hb_id
RESULTS = {
    "HB-001": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pubmed.ncbi.nlm.nih.gov/27931278/", "Allergy Asthma Proc 2016;37(5):122 (target PMID:27401315)",
        "pubmed_xml_and_crossref_json",
        "Target identified (inhaler techniques, PMID:27401315); erratum text absent from PubMed/Crossref.",
        "Metadata-only notice; publisher body not retrieved.",
        "pubmed_efetch:27931278;crossref:10.2500/aap.2016.37.0802",
        "No open notice text in PubMed or Crossref; publisher PDF unchecked.",
    ),
    "HB-002": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pubmed.ncbi.nlm.nih.gov/28129032/", "J Asthma 2017;54(3) corrigendum (target PMID:27435436)",
        "pubmed_xml_and_crossref_attempt",
        "Target identified (anxiety/depression in asthma, PMID:27435436); corrigendum text absent from PubMed.",
        "Metadata-only notice; publisher body not retrieved.",
        "pubmed_efetch:28129032;crossref:10.1080/02770903.2017.1280346",
        "No open notice text in PubMed; Crossref returned HTTP 429.",
    ),
    "HB-003": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pubmed.ncbi.nlm.nih.gov/28129033/", "J Asthma 2017;54(1):112 (target PMID:27435689)",
        "pubmed_xml_and_crossref_json",
        "Target identified (obesity/asthma adolescent lung function, PMID:27435689); notice text unavailable.",
        "Metadata-only notice; publisher body not retrieved.",
        "pubmed_efetch:28129033;crossref:10.1080/02770903.2017.1280348",
        "No open notice text in PubMed or Crossref; publisher PDF unchecked.",
    ),
    "HB-004": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pubmed.ncbi.nlm.nih.gov/28234043/", "Allergy Asthma Proc 2017;38(2):20 (target PMID:28052792)",
        "pubmed_xml_and_crossref_json",
        "Target identified (uncontrolled asthma, PMID:28052792); erratum text absent from PubMed/Crossref.",
        "Metadata-only notice; publisher body not retrieved.",
        "pubmed_efetch:28234043;crossref:10.2500/aap.2017.38.0117",
        "No open notice text in PubMed or Crossref; publisher PDF unchecked.",
    ),
    "HB-005": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pubmed.ncbi.nlm.nih.gov/28562178/", "J Asthma 2017;54(5):557 (target PMID:28306357)",
        "pubmed_xml_and_crossref_json",
        "Target identified (asthma pulmonary artery inflammation, PMID:28306357); notice text unavailable.",
        "Metadata-only notice; publisher body not retrieved.",
        "pubmed_efetch:28562178;crossref:10.1080/02770903.2017.1329264",
        "No open notice text in PubMed or Crossref; publisher PDF unchecked.",
    ),
    "HB-006": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC1746412/", "Thorax 2002;57(8):752b (target PMC1746353)",
        "pmc_html_xml_and_epmc_json",
        "PMC HTML links PDF only (71 KB) for target PMC1746353; notice body not in HTML/XML/Crossref.",
        "Front-only historical scan; PDF not retrieved.",
        "pmc_html:PMC1746412;pmc_efetch:PMC1746412;epmc_rest;crossref:10.1136/thorax.57.8.752-b",
        "PMC HTML offers PDF link only (no embedded scan PNGs); open PDF unchecked.",
    ),
    "HB-007": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pubmed.ncbi.nlm.nih.gov/26377055/", "J Asthma 2016;53(3):339 (target PMID:26303207)",
        "pubmed_xml_and_crossref_json",
        "Target identified (acute childhood asthma SR, PMID:26303207); erratum text absent from PubMed/Crossref.",
        "Metadata-only notice; publisher body not retrieved.",
        "pubmed_efetch:26377055;crossref:10.3109/02770903.2015.1093738",
        "No open notice text in PubMed or Crossref; publisher PDF unchecked.",
    ),
    "HB-008": (
        "recovered_full_notice_text_or_html", "genuine_previously_missed_action", "minor_erratum", "yes",
        "direct_asthma", "minor_typo_or_author_metadata", "yes_asthma_secondary_or_covariate_or_text",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC4613736/", "Paediatr Child Health 2015;20(7):361 (target PMID:25893310)",
        "pmc_html_full_text",
        "Updates French abstract wording of CTS/CPS preschooler asthma position paper; states meaning unchanged.",
        "Translation wording refinement only; no clinical or numerical change.",
        "pmc_html:PMC4613736;pubmed_efetch:26527376;crossref:10.1093/pch/20.7.361",
        "",
    ),
    "HB-009": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC5674204/", "J Comp Eff Res 2016;5(2):228 (target PMID:26690579/PMC4900169)",
        "pmc_xml_pubmed_epmc_crossref",
        "Target identified (pediatric uncontrolled asthma trial design); PMC HTML stub has no body text.",
        "Front-only metadata stub; publisher PDF unchecked.",
        "pmc_html:PMC5674204;pmc_efetch:PMC5674204;pubmed_efetch:26852882;epmc_rest;crossref:10.2217/cer.15.52101",
        "No notice body text in PMC HTML, PubMed, Europe PMC, or Crossref.",
    ),
    "HB-010": (
        "recovered_full_notice_text_or_html", "genuine_previously_missed_action", "substantive_erratum", "yes",
        "adjacent_respiratory_or_allergy", "narrative_or_methods_or_discussion_error", "no_non_asthma_error",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC3974113/", "Allergy Asthma Proc 2013;34(1):107 (target p. 519, PMID:23394511)",
        "pmc_html_full_text",
        "Reprints full corrected Abstract for trial of FeNO in 12 nonasthmatic EoE patients (20.3 vs 17.6 ppb, p=0.009).",
        "Original Abstract misprinted; corrected study enrolls nonasthmatic EoE patients.",
        "pmc_html:PMC3974113;pubmed_efetch:29165221;crossref:10.2500/aap.2013.34.2233",
        "",
    ),
    "HB-011": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC1740053/", "Occup Environ Med 2001;58(10):682b-683 (target PMC1740178)",
        "pmc_html_xml_and_epmc_json",
        "PMC HTML links PDF only (131.5 KB) for target letter PMC1740178; body text absent from HTML/XML/Crossref.",
        "Front-only historical scan; PDF not retrieved.",
        "pmc_html:PMC1740053;pmc_efetch:PMC1740053;epmc_rest;crossref:10.1136/oem.58.10.682b",
        "PMC HTML offers PDF link only (no embedded scan PNGs); open PDF unchecked.",
    ),
    "HB-012": (
        "recovered_full_notice_text_or_html", "genuine_previously_missed_action", "substantive_erratum", "yes",
        "direct_asthma", "dose_reporting_error", "yes_asthma_primary_or_dose",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC1884626/", "Br J Clin Pharmacol 2004;58(5):563 (Tables 1-2, ref 10)",
        "pmc_html_full_text",
        "T1 ICS dose unit->micrograms (292 [100-800]); T2 2 NS diffs unbolded (DBP -2.2, QRS -0.1); ref 10 fixed.",
        "Corrects ICS dose unit, statistical significance bolding, and one reference in pediatric asthma trial.",
        "pmc_html:PMC1884626;crossref:10.1111/j.1365-2125.2004.02273.x",
        "",
    ),
    "HB-013": (
        "recovered_full_notice_text_or_html", "genuine_previously_missed_action", "substantive_erratum", "yes",
        "direct_asthma", "narrative_or_methods_or_discussion_error", "yes_asthma_secondary_or_covariate_or_text",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC2535748/", "CMAJ 2008;179(7):678 (print p. 546, refs)",
        "pmc_html_full_text",
        "Restores omitted p. 546 sentence on asthma comorbidities/confounders in athletes; fixes print ref order.",
        "Print layout omission and reference reordering; online version already correct.",
        "pmc_html:PMC2535748;crossref:10.1503/cmaj.081375",
        "",
    ),
    "HB-014": (
        "recovered_full_notice_text_or_html", "genuine_previously_missed_action", "substantive_erratum", "yes",
        "direct_asthma", "dose_reporting_error", "yes_asthma_primary_or_dose",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC2802620/", "CMAJ 2010;182(1):65 (Table 2, case bullet 4)",
        "pmc_html_full_text",
        "Fixes Table 2 ICS daily dose bands for BDP-HFA (100-250/500/1000 ug) & ciclesonide (100-200/400/1600 ug).",
        "Also adds BDP 100 ug BID to low-dose ICS bullet; online guideline corrected.",
        "pmc_html:PMC2802620;crossref:10.1503/cmaj.110-2008",
        "",
    ),
    "HB-015": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC3814269/", "Can Respir J 2013 p. 185 (target PMC3373283)",
        "pmc_xml_and_epmc_json",
        "Corrigenda stub linked to target PMC3373283; body text absent from PMC HTML/XML and Europe PMC.",
        "Front-only metadata stub; publisher PDF unchecked.",
        "pmc_html:PMC3814269;pmc_efetch:PMC3814269;epmc_rest",
        "No notice body text in PMC HTML/XML or Europe PMC; PDF unchecked.",
    ),
    "HB-016": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC3814270/", "Can Respir J 2013 p. 185 (target PMC4527232)",
        "pmc_xml_and_epmc_json",
        "Corrigenda stub linked to target PMC4527232; body text absent from PMC HTML/XML and Europe PMC.",
        "Front-only metadata stub; publisher PDF unchecked.",
        "pmc_html:PMC3814270;pmc_efetch:PMC3814270;epmc_rest",
        "No notice body text in PMC HTML/XML or Europe PMC; PDF unchecked.",
    ),
    "HB-017": (
        "metadata_only_target_linked_body_unavailable", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC4990014/", "Antioxid Redox Signal 2010;12 p. 321-322 (target PMC2824520)",
        "pmc_xml_and_epmc_json",
        "Correction stub linked to review PMC2824520; body text absent from PMC HTML/XML and Europe PMC.",
        "Front-only metadata stub; publisher PDF unchecked.",
        "pmc_html:PMC4990014;pmc_efetch:PMC4990014;epmc_rest",
        "No notice body text in PMC HTML/XML or Europe PMC; PDF unchecked.",
    ),
}


def main():
    origins = json.loads((SCRATCH / "part1_origins.json").read_text(encoding="utf-8"))
    assert len(origins) == 17
    out_rows = []
    rec_c, disp_c, sub_c, cat_c = Counter(), Counter(), Counter(), Counter()
    for o in origins:
        hid = o["hb_id"]
        (rec_st, vdisp, vsub, chg, rel, cat, epa, url, loc, method, summ, ord_exp, tried, lim) = RESULTS[hid]
        assert len(summ) <= 160, f"{hid} summary > 160 ({len(summ)}): {summ}"
        rec_c[rec_st] += 1
        disp_c[vdisp] += 1
        sub_c[vsub] += 1
        cat_c[cat] += 1
        out_rows.append({
            "hb_id": hid,
            "origin_batch": o["origin_batch"],
            "origin_row_id": o["origin_row_id"],
            "snapshot_file": o["snapshot_file"],
            "source": o["source"],
            "record_id": o["record_id"],
            "pmcid": o["pmcid"],
            "doi": o["doi"],
            "year": o["year"],
            "journal": o["journal"],
            "title": o["title"],
            "previous_disposition_group": o["previous_disposition_group"],
            "previous_notice_subtype": o["previous_notice_subtype"],
            "recovery_status": rec_st,
            "verified_disposition_group": vdisp,
            "verified_notice_subtype": vsub,
            "classification_changed": chg,
            "asthma_relevance": rel,
            "erratum_error_category": cat,
            "error_pertains_to_asthma": epa,
            "source_pdf_or_page_url": url,
            "exact_page_and_locus": loc,
            "ocr_or_extraction_method": method,
            "concise_correction_summary": summ,
            "ordinary_explanation": ord_exp,
            "access_methods_tried": tried,
            "access_limit_detail": lim,
            "checked_date": CHECKED_DATE,
        })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows -> {OUT_CSV}")
    print("RECOVERY:", dict(rec_c))
    print("DISPOSITION:", dict(disp_c))
    print("SUBTYPE:", dict(sub_c))
    print("CATEGORY:", dict(cat_c))


if __name__ == "__main__":
    main()
