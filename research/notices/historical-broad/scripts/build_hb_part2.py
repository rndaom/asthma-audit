#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Build research/notices/historical-broad/historical_broad_part2.csv
for the 15 direct_asthma historical-broad notices from broad-0500 (4) and broad-0600 (11).

Reads origin metadata cached in scratch/p2/origin_15.json and incorporates
visually verified PNG scan readings recorded directly from official PMC blob
scans saved under scratch/p2/scans/.
"""

import csv
import json
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "historical-broad"
SCRATCH = OUT_DIR / "scratch" / "p2"
OUT_CSV = OUT_DIR / "historical_broad_part2.csv"
CHECKED_DATE = "2026-12-28"

COLUMNS = [
    "hb_id", "origin_batch", "origin_row_id", "snapshot_file", "source",
    "record_id", "pmcid", "doi", "year", "journal", "title",
    "previous_disposition_group", "previous_notice_subtype", "recovery_status",
    "verified_disposition_group", "verified_notice_subtype",
    "classification_changed", "asthma_relevance", "erratum_error_category",
    "error_pertains_to_asthma", "source_pdf_or_page_url",
    "exact_page_and_locus", "ocr_or_extraction_method",
    "concise_correction_summary", "ordinary_explanation",
    "access_methods_tried", "access_limit_detail", "checked_date",
]

# Visually verified scan readings and access-limit records keyed by PMCID
VERIFIED = {
    "PMC1943490": {
        "recovery_status": "recovered_full_notice_visual_verified",
        "verified_disposition_group": "genuine_previously_missed_action",
        "verified_notice_subtype": "minor_erratum",
        "classification_changed": "true",
        "asthma_relevance": "non_asthma_broad_hit",
        "erratum_error_category": "minor_typo_or_author_metadata",
        "error_pertains_to_asthma": "no_non_asthma_error",
        "exact_page_and_locus": "BMJ 10 Sep 1966, p. 632, col. 3 (Corrections)",
        "ocr_or_extraction_method": "tesseract OCR + visual PNG inspection",
        "concise_correction_summary": "3 non-asthma BMJ items: cough seizures date (1951), appointment pct (83.3 not 38.3), and author address (London E.10).",
        "ordinary_explanation": "Routine 1966 BMJ print corrections; no asthma item in this notice block.",
        "access_methods_tried": "PMC HTML; official PMC CDN PNG scan; tesseract; visual inspection",
        "access_limit_detail": "None; full page scan visually verified.",
    },
    "PMC1982353": {
        "recovery_status": "recovered_full_notice_visual_verified",
        "verified_disposition_group": "genuine_previously_missed_action",
        "verified_notice_subtype": "substantive_erratum",
        "classification_changed": "true",
        "asthma_relevance": "direct_asthma",
        "erratum_error_category": "dose_reporting_error",
        "error_pertains_to_asthma": "yes_asthma_primary_or_dose",
        "exact_page_and_locus": "BMJ 18 Jan 1969, p. 198, col. 3 (Corrections, item 2)",
        "ocr_or_extraction_method": "tesseract OCR + visual PNG inspection",
        "concise_correction_summary": "Palmer & Diament 1969 (4 Jan, p. 31) bronchial asthma: salbutamol dose corrected from 200 mg to 200 ug (1000x unit error).",
        "ordinary_explanation": "Classic microgram-vs-milligram printing unit error in 1969 salbutamol asthma paper.",
        "access_methods_tried": "PMC HTML; official PMC CDN PNG scan; tesseract; visual inspection",
        "access_limit_detail": "None; full page scan visually verified.",
    },
    "PMC1985327": {
        "recovery_status": "recovered_full_notice_visual_verified",
        "verified_disposition_group": "genuine_previously_missed_action",
        "verified_notice_subtype": "minor_erratum",
        "classification_changed": "true",
        "asthma_relevance": "direct_asthma",
        "erratum_error_category": "narrative_or_methods_or_discussion_error",
        "error_pertains_to_asthma": "yes_asthma_secondary_or_covariate_or_text",
        "exact_page_and_locus": "BMJ 9 Mar 1968, p. 654, col. 3 (Corrections, item 1)",
        "ocr_or_extraction_method": "tesseract OCR + visual PNG inspection",
        "concise_correction_summary": "Deaths from Asthma letter (I.W.B. Grant, 2 Mar, p. 575): corrects wording warning against excess use of powerful drugs.",
        "ordinary_explanation": "Restores intended safety phrasing in a 1968 letter on asthma mortality.",
        "access_methods_tried": "PMC HTML; official PMC CDN PNG scan; tesseract; visual inspection",
        "access_limit_detail": "None; full page scan visually verified.",
    },
    "PMC1985502": {
        "recovery_status": "recovered_full_notice_visual_verified",
        "verified_disposition_group": "genuine_previously_missed_action",
        "verified_notice_subtype": "substantive_erratum",
        "classification_changed": "true",
        "asthma_relevance": "direct_asthma",
        "erratum_error_category": "secondary_or_other_result_error",
        "error_pertains_to_asthma": "yes_asthma_secondary_or_covariate_or_text",
        "exact_page_and_locus": "BMJ 6 Apr 1968, p. 64, col. 3 (Correction)",
        "ocr_or_extraction_method": "tesseract OCR + visual PNG inspection",
        "concise_correction_summary": "Long-term Corticosteroid Treatment of Asthma (16 Mar, p. 661): Table IX Group column figures corrected to 5,3,4,4,3; 5,4,3; 4,4.",
        "ordinary_explanation": "Tabular numeric correction in a 1968 corticosteroid asthma study.",
        "access_methods_tried": "PMC HTML; official PMC CDN PNG scan; tesseract; visual inspection",
        "access_limit_detail": "None; full page scan visually verified.",
    },
    "PMC474146": {
        "recovery_status": "recovered_full_notice_visual_verified",
        "verified_disposition_group": "genuine_previously_missed_action",
        "verified_notice_subtype": "substantive_erratum",
        "classification_changed": "true",
        "asthma_relevance": "direct_asthma",
        "erratum_error_category": "figure_or_display_error",
        "error_pertains_to_asthma": "yes_asthma_secondary_or_covariate_or_text",
        "exact_page_and_locus": "Thorax 1994, p. 96 (CORRECTION, Chart 6 detail)",
        "ocr_or_extraction_method": "tesseract OCR + visual PNG inspection",
        "concise_correction_summary": "BTS Asthma Guidelines (Mar 1993) Chart 6: moderate asthma >50-75% PEF corrected to 50-75% throughout plus dotted arrow fixes.",
        "ordinary_explanation": "Authors' errors in national asthma guideline management flowchart (Chart 6).",
        "access_methods_tried": "PMC HTML; official PMC CDN PNG scan; tesseract; visual inspection",
        "access_limit_detail": "None; full page scan visually verified.",
    },
}

RECAPTCHA_PMCS = {"PMC2328380", "PMC2380047", "PMC2551101", "PMC296468"}


def concise(text, limit=158):
    t = " ".join((text or "").split())
    if len(t) <= limit:
        return t
    return t[: limit - 3].rsplit(" ", 1)[0].rstrip(".,;:") + "..."


def main():
    origin = json.loads((SCRATCH / "origin_15.json").read_text(encoding="utf-8"))
    out_rows = []
    for i, item in enumerate(origin, 1):
        hb_id = f"HB-{i + 17:03d}"
        batch = item["batch"]
        pmc = item["pmcid"]
        r = item["origin"]
        origin_row_id = r.get("b500_id") or r.get("b600_id") or ""
        page_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/"

        if pmc in VERIFIED:
            v = VERIFIED[pmc]
            row = {
                "hb_id": hb_id,
                "origin_batch": batch,
                "origin_row_id": origin_row_id,
                "snapshot_file": r.get("snapshot_file", ""),
                "source": r.get("source", "PMC"),
                "record_id": r.get("record_id", pmc),
                "pmcid": pmc,
                "doi": r.get("doi", ""),
                "year": r.get("year", ""),
                "journal": concise(r.get("journal", ""), 120),
                "title": concise(r.get("title", ""), 155),
                "previous_disposition_group": r.get("disposition_group", ""),
                "previous_notice_subtype": r.get("notice_subtype", ""),
                "recovery_status": v["recovery_status"],
                "verified_disposition_group": v["verified_disposition_group"],
                "verified_notice_subtype": v["verified_notice_subtype"],
                "classification_changed": v["classification_changed"],
                "asthma_relevance": v["asthma_relevance"],
                "erratum_error_category": v["erratum_error_category"],
                "error_pertains_to_asthma": v["error_pertains_to_asthma"],
                "source_pdf_or_page_url": page_url,
                "exact_page_and_locus": v["exact_page_and_locus"],
                "ocr_or_extraction_method": v["ocr_or_extraction_method"],
                "concise_correction_summary": concise(v["concise_correction_summary"], 160),
                "ordinary_explanation": concise(v["ordinary_explanation"], 158),
                "access_methods_tried": v["access_methods_tried"],
                "access_limit_detail": concise(v["access_limit_detail"], 158),
                "checked_date": CHECKED_DATE,
            }
        elif pmc in RECAPTCHA_PMCS:
            row = {
                "hb_id": hb_id,
                "origin_batch": batch,
                "origin_row_id": origin_row_id,
                "snapshot_file": r.get("snapshot_file", ""),
                "source": r.get("source", "PMC"),
                "record_id": r.get("record_id", pmc),
                "pmcid": pmc,
                "doi": r.get("doi", ""),
                "year": r.get("year", ""),
                "journal": concise(r.get("journal", ""), 120),
                "title": concise(r.get("title", ""), 155),
                "previous_disposition_group": r.get("disposition_group", ""),
                "previous_notice_subtype": r.get("notice_subtype", ""),
                "recovery_status": "unrecovered_paywall_or_challenge",
                "verified_disposition_group": "unknown_or_access_limited",
                "verified_notice_subtype": "unknown_erratum_or_notice",
                "classification_changed": "false",
                "asthma_relevance": r.get("asthma_relevance", "direct_asthma"),
                "erratum_error_category": "not_applicable_retraction_eoc_or_non_notice",
                "error_pertains_to_asthma": "unknown_unrecovered",
                "source_pdf_or_page_url": page_url,
                "exact_page_and_locus": f"{pmc} (challenge page returned)",
                "ocr_or_extraction_method": "none (stopped at browser check)",
                "concise_correction_summary": f"Unrecovered {r.get('year','')} notice ({pmc}); PMC HTML returned reCAPTCHA check.",
                "ordinary_explanation": "Automated retrieval stopped cleanly at anti-bot check.",
                "access_methods_tried": "PMC XML; PMC HTML",
                "access_limit_detail": "PMC HTML returned reCAPTCHA browser check; stopped without bypass.",
                "checked_date": CHECKED_DATE,
            }
        else:
            row = {
                "hb_id": hb_id,
                "origin_batch": batch,
                "origin_row_id": origin_row_id,
                "snapshot_file": r.get("snapshot_file", ""),
                "source": r.get("source", "PMC"),
                "record_id": r.get("record_id", pmc),
                "pmcid": pmc,
                "doi": r.get("doi", ""),
                "year": r.get("year", ""),
                "journal": concise(r.get("journal", ""), 120),
                "title": concise(r.get("title", ""), 155),
                "previous_disposition_group": r.get("disposition_group", ""),
                "previous_notice_subtype": r.get("notice_subtype", ""),
                "recovery_status": "unrecovered_no_public_scan_or_pdf",
                "verified_disposition_group": "unknown_or_access_limited",
                "verified_notice_subtype": "unknown_erratum_or_notice",
                "classification_changed": "false",
                "asthma_relevance": r.get("asthma_relevance", "direct_asthma"),
                "erratum_error_category": "not_applicable_retraction_eoc_or_non_notice",
                "error_pertains_to_asthma": "unknown_unrecovered",
                "source_pdf_or_page_url": page_url,
                "exact_page_and_locus": f"{pmc} (no inline blob scan)",
                "ocr_or_extraction_method": "none (no public PDF or PNG bytes)",
                "concise_correction_summary": f"Unrecovered {r.get('year','')} notice ({pmc}); no scan blob and PDF link returned HTML wrapper.",
                "ordinary_explanation": "Historical PMC PDF endpoint returns HTML wrapper rather than PDF bytes.",
                "access_methods_tried": "PMC XML; PMC HTML; PMC citation_pdf_url",
                "access_limit_detail": "No inline scan blob; citation_pdf_url returned 1.8 KB HTML wrapper.",
                "checked_date": CHECKED_DATE,
            }
        out_rows.append(row)

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"[hb-p2] Wrote {len(out_rows)} rows to {OUT_CSV}")
    print("[hb-p2] recovery_status:", dict(Counter(x["recovery_status"] for x in out_rows)))
    print("[hb-p2] verified_notice_subtype:", dict(Counter(x["verified_notice_subtype"] for x in out_rows)))
    print("[hb-p2] asthma_relevance:", dict(Counter(x["asthma_relevance"] for x in out_rows)))
    print("[hb-p2] classification_changed:", dict(Counter(x["classification_changed"] for x in out_rows)))


if __name__ == "__main__":
    main()
