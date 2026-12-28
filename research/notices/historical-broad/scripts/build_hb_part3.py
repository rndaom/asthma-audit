#!/usr/bin/env python3
"""Build historical_broad_part3.csv (HB-033..HB-037, exact 28 columns)."""

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "research/notices/historical-broad"
SCRATCH = BASE / "scratch/p3"
OUT_CSV = BASE / "historical_broad_part3.csv"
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

RESULTS = {
    "HB-033": (
        "unrecovered_paywall_or_challenge", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC1953267/", "BMJ 1961 (target PMC1952806)",
        "pmc_html_check",
        "BMJ 1961 notice linked to PMC1952806; PMC HTML returned browser verification challenge.",
        "Challenge-gated PMC HTML; not bypassed.",
        "pmc_html:PMC1953267",
        "Official PMC HTML returned reCAPTCHA check; stopped without bypass.",
    ),
    "HB-034": (
        "unrecovered_paywall_or_challenge", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC2027779/", "BMJ 1958 (target PMC2027727)",
        "pmc_html_check",
        "BMJ 1958 notice linked to PMC2027727; PMC HTML returned browser verification challenge.",
        "Challenge-gated PMC HTML; not bypassed.",
        "pmc_html:PMC2027779",
        "Official PMC HTML returned reCAPTCHA check; stopped without bypass.",
    ),
    "HB-035": (
        "unrecovered_paywall_or_challenge", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC2062248/", "BMJ 1955 (target PMC2061959)",
        "pmc_html_check",
        "BMJ 1955 notice linked to PMC2061959; PMC HTML returned browser verification challenge.",
        "Challenge-gated PMC HTML; not bypassed.",
        "pmc_html:PMC2062248",
        "Official PMC HTML returned reCAPTCHA check; stopped without bypass.",
    ),
    "HB-036": (
        "unrecovered_paywall_or_challenge", "unknown_or_access_limited", "unknown_erratum_or_notice", "no",
        "direct_asthma", "not_applicable_retraction_eoc_or_non_notice", "unknown_unrecovered",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC2079071/", "BMJ 1954 (target PMC2078930)",
        "pmc_html_check",
        "BMJ 1954 notice linked to PMC2078930; PMC HTML returned browser verification challenge.",
        "Challenge-gated PMC HTML; not bypassed.",
        "pmc_html:PMC2079071",
        "Official PMC HTML returned reCAPTCHA check; stopped without bypass.",
    ),
    "HB-037": (
        "recovered_full_notice_visual_verified", "genuine_previously_missed_action", "substantive_erratum", "yes",
        "direct_asthma", "narrative_or_methods_or_discussion_error", "yes_asthma_secondary_or_covariate_or_text",
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC2523010/", "BMJ 1926 Jul 17; p. 144, col. 2 (target June 5 p. 940, col. 1, PMC2524244)",
        "pmc_blob_png_visual_inspection",
        "1926 BMJ radiation-asthma correction: under Technique (p.940 col.1), '25 mm.' should read '25 cm.' (10x distance unit).",
        "Historical 1926 typographical unit error (mm vs cm) in technique description; archival record only.",
        "pmc_html:PMC2523010;cdn_blob_png_download;visual_inspection",
        "",
    ),
}


def main():
    origins = json.loads((SCRATCH / "part3_origins.json").read_text(encoding="utf-8"))
    assert len(origins) == 5
    out_rows = []
    rec_c, disp_c, sub_c = Counter(), Counter(), Counter()
    for o in origins:
        hid = o["hb_id"]
        (rec_st, vdisp, vsub, chg, rel, cat, epa, url, loc, method, summ, ord_exp, tried, lim) = RESULTS[hid]
        assert len(summ) <= 160, f"{hid} summary > 160 ({len(summ)})"
        rec_c[rec_st] += 1
        disp_c[vdisp] += 1
        sub_c[vsub] += 1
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


if __name__ == "__main__":
    main()
