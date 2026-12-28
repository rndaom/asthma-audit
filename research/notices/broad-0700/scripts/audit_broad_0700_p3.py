#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE audit builder for broad-0700 Part 3 (queue_index 41..60).

Reads cached local metadata from the Part 3 retrieval bundle and writes
research/notices/broad-0700/broad_0700_part3.csv (20 rows, 31 columns).
"""

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = ROOT / "research" / "notices" / "broad-0700"
CACHE = OUT_DIR / "scratch" / "p3"
OUT_CSV = OUT_DIR / "broad_0700_part3.csv"
CHECKED_DATE = "2026-12-28"

COLUMNS = [
    "b700_id",
    "snapshot_file",
    "source",
    "record_id",
    "doi",
    "pmcid",
    "year",
    "match_field",
    "open_access",
    "in_epmc",
    "title",
    "journal",
    "pub_types",
    "disposition_group",
    "notice_subtype",
    "primary_publication_status",
    "algorithm_status",
    "asthma_relevance",
    "asthma_in_outcome_definition",
    "error_pertains_to_asthma",
    "erratum_error_category",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
    "ordinary_explanation",
    "access_status_detail",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
]


def main():
    summary = json.loads((CACHE / "p3_summary.json").read_text(encoding="utf-8"))
    targets = json.loads((CACHE / "p3_targets.json").read_text(encoding="utf-8"))
    raw_epmc = json.loads((CACHE / "epmc_p3.json").read_text(encoding="utf-8"))
    epmc = {
        rec["pmcid"]: {
            "pmid": rec.get("pmid", ""),
            "doi": rec.get("doi", ""),
            "title": rec.get("title", ""),
            "pubType": rec.get("pubTypeList", {}).get("pubType", []),
        }
        for rec in raw_epmc.get("resultList", {}).get("result", [])
        if rec.get("pmcid")
    }
    assert len(summary) == 20, f"Expected 20 rows, got {len(summary)}"

    out_rows = []
    rel_counts = Counter()
    status_counts = Counter()

    for idx, e in enumerate(summary, start=1):
        pmcid = e["pmcid"]
        ep = epmc.get(pmcid, {})
        doi = e.get("resolved_doi") or ep.get("doi") or e.get("doi") or ""
        title = (e.get("title") or ep.get("title") or "").strip()
        journal = (e.get("journal") or "").strip()
        pub_types = "; ".join(ep.get("pubType") or [])

        rel_ids, rel_dois = [], []
        for ra in e.get("related_articles", []):
            if ra.get("related-article-type") in ("corrected-article", "correction-forward"):
                href = ra.get("{http://www.w3.org/1999/xlink}href", "").strip()
                if href:
                    rel_ids.append(href)
                    tdoi = (targets.get(href, {}).get("doi") or "").strip()
                    if tdoi:
                        rel_dois.append(tdoi)

        if e.get("article_type") == "abstract" and title.lower() == "abstract withdrawn":
            primary_status = "published_abstract_withdrawn_stub"
            relevance = "unknown_or_unverified"
            outcome_def = "unknown_fulltext_unavailable"
            summary_txt = "Withdrawn Critical Care abstract stub; XML lacks text, authors, target, and reason."
            ordinary = "Conference abstract withdrawn prior to archival; topic unverified without PDF/source."
            limit_detail = "PMC XML contains only 'Abstract withdrawn' stub; PDF unchecked (hasPDF=Y)."
        elif pmcid == "PMC56794":
            primary_status = "published_erratum_front_only_xml"
            relevance = "non_asthma_broad_hit"
            outcome_def = "no_non_asthma_outcome"
            summary_txt = "Correction to BMJ 2000 teenage drug-use news item (PMC1118116); front-only XML."
            ordinary = "Broad-index match on legacy BMJ correction; target title is non-asthma."
            limit_detail = "Front-only PMC XML (body absent); PDF unchecked (hasPDF=Y in Europe PMC)."
        elif pmcid == "PMC56855":
            primary_status = "published_erratum_front_only_xml"
            relevance = "adjacent_respiratory_or_allergy"
            outcome_def = "no_non_asthma_outcome"
            summary_txt = "Correction to BMJ 1998 passive smoking item (PMC1113641); front-only XML."
            ordinary = "Respiratory/exposure-related BMJ correction; erratum body absent from XML."
            limit_detail = "Front-only PMC XML (body absent); PDF unchecked (hasPDF=Y in Europe PMC)."
        else:
            raise ValueError(f"Unexpected record: {pmcid} {title}")

        assert len(summary_txt) <= 160
        rel_counts[relevance] += 1
        status_counts[primary_status] += 1

        out_rows.append(
            {
                "b700_id": f"B700-P3-{idx:03d}",
                "snapshot_file": e.get("snapshot_file", ""),
                "source": e.get("source", "PMC"),
                "record_id": e.get("record_id", pmcid),
                "doi": doi,
                "pmcid": pmcid,
                "year": str(e.get("year", "")),
                "match_field": e.get("match_field", ""),
                "open_access": e.get("open_access", ""),
                "in_epmc": e.get("in_epmc", ""),
                "title": title,
                "journal": journal,
                "pub_types": pub_types,
                "disposition_group": "unknown_or_access_limited",
                "notice_subtype": "unknown_erratum_or_notice",
                "primary_publication_status": primary_status,
                "algorithm_status": "screen_v1_flagged_broad_notice",
                "asthma_relevance": relevance,
                "asthma_in_outcome_definition": outcome_def,
                "error_pertains_to_asthma": "unknown_unrecovered",
                "erratum_error_category": "not_applicable_retraction_eoc_or_non_notice",
                "target_or_related_id": "; ".join(rel_ids),
                "target_or_related_doi": "; ".join(rel_dois),
                "evidence_url": f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/",
                "evidence_locator": "PMC front metadata XML + Europe PMC core JSON",
                "concise_summary": summary_txt,
                "ordinary_explanation": ordinary,
                "access_status_detail": "xml_body_absent_pdf_unchecked_or_unavailable",
                "access_methods_tried": "ncbi_efetch_pmc_xml; europepmc_core_search",
                "access_limit_detail": limit_detail,
                "checked_date": CHECKED_DATE,
            }
        )

    assert len(out_rows) == 20
    with OUT_CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows x {len(COLUMNS)} cols to {OUT_CSV.name}")
    print("primary_publication_status:", dict(status_counts))
    print("asthma_relevance:", dict(rel_counts))


if __name__ == "__main__":
    main()
