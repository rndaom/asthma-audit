#!/usr/bin/env python3
"""INITIAL-RETRIEVAL audit builder for broad-0600 Part 3 (queue_index 100..149).

Reads cached local metadata from the Part 3 retrieval bundle and writes
research/notices/broad-0600/broad_0600_part3_audit.csv (50 rows, 31 columns).
"""

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = ROOT / "research" / "notices" / "broad-0600"
CACHE = OUT_DIR / "scratch" / "p3"
OUT_CSV = OUT_DIR / "broad_0600_part3_audit.csv"
CHECKED_DATE = "2026-12-28"

COLUMNS = [
    "b600_id",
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

DIRECT_ASTHMA = {
    "PMC1745425": "Salbutamol/salmeterol correction; front-only PMC XML lacks erratum body.",
    "PMC1746261": "Correction to Thorax CT lung densitometry in asthma (PMC1745946); front-only XML.",
    "PMC1943490": "BMJ 1966 multi-item corrections incl. steroids for asthmatic children (PMC1943585).",
    "PMC1982353": "BMJ 1969 multi-item corrections incl. salbutamol in bronchial asthma (PMC1981823).",
    "PMC1985327": "BMJ 1968 multi-item corrections incl. deaths from asthma (PMC1985239).",
    "PMC1985502": "Correction to BMJ 1968 corticosteroid treatment of asthma (PMC1985415); front-only XML.",
    "PMC2328380": "Correction to Can Fam Physician pneumothorax and asthma case (PMC2328459); front-only XML.",
    "PMC2380047": "Corrections incl. Care of asthma article (PMC2379945); front-only XML.",
    "PMC2551101": "Correction to BMJ 1995 asthma information feedback trial (PMC2551370); front-only XML.",
    "PMC296468": "Correction to JCI 1990 airway rewarming/EIA study (PMC329525); front-only XML.",
    "PMC474146": "Correction to Thorax 1994 BTS asthma management guidelines (PMC467832); front-only XML.",
}

ADJACENT_RESP_ALLERGY = {
    "PMC1745459": "Multi-item Thorax corrections incl. passive smoking/allergy (PMC1758719); front-only XML.",
    "PMC1745474": "Correction to Thorax childhood respiratory symptoms survey (PMC1745333); front-only XML.",
    "PMC2352381": "Correction to BMJ 1996 peanut allergy/atopy study (PMC2351952); front-only XML.",
    "PMC2548991": "Correction to BMJ 1995 washing powders as allergens letter (PMC2548567); front-only XML.",
    "PMC390058": "Correction to PNAS 1983 cromolyn binding protein study (PMC534350); front-only XML.",
    "PMC459396": "Correction to Thorax 1982 chest wall pneumoma report (PMC459324); front-only XML.",
    "PMC459573": "Correction to Thorax 1983 pleural effusion study (PMC459478); front-only XML.",
    "PMC459665": "Correction to Thorax 1983 flow-volume/sleep apnea study (PMC459621); front-only XML.",
    "PMC459666": "Correction to Thorax 1983 respiratory muscle study (PMC459622); front-only XML.",
    "PMC459689": "Correction to Thorax 1983 bronchial gland study (PMC459422); front-only XML.",
    "PMC459690": "Correction to Thorax 1983 farmer's lung report (PMC459643); front-only XML.",
    "PMC460304": "Correction to Thorax 1986 spirometry study (PMC460106); front-only XML.",
    "PMC460379": "Correction to Thorax 1986 industrial respiratory diseases (PMC460306); front-only XML.",
    "PMC475040": "Correction to Thorax 1995 post-thoracotomy lung injury (PMC1021315); front-only XML.",
    "PMC56751": "Correction to BMJ 1998 ABC of allergies; front-only PMC XML lacks erratum body.",
    "PMC6730696": "Corrigendum to PCRJ 2005 COPD hyperinflation review (PMC6743602); front-only XML.",
    "PMC6812290": "Erratum to PCRJ 2000 childhood respiratory workload study (10.1038/pcrj.2000.3).",
}

WITHDRAWN_STUBS = {
    "PMC3467506",
    "PMC3642586",
    "PMC3642608",
    "PMC3642818",
    "PMC3642916",
    "PMC3643164",
    "PMC3643165",
}


def main():
    summary = json.loads((CACHE / "p3_summary.json").read_text(encoding="utf-8"))
    targets = json.loads((CACHE / "p3_targets.json").read_text(encoding="utf-8"))
    epmc = json.loads((CACHE / "p3_epmc.json").read_text(encoding="utf-8"))
    assert len(summary) == 50, f"Expected 50 rows, got {len(summary)}"

    out_rows = []
    rel_counts = Counter()
    disp_counts = Counter()

    for idx, e in enumerate(summary, start=1):
        pmcid = e["pmcid"]
        ep = epmc.get(pmcid, {})
        doi = e.get("resolved_doi") or ep.get("doi") or e.get("doi") or ""
        title = (e.get("title") or ep.get("title") or "").strip()
        journal = (e.get("journal") or "").strip()
        pub_types = "; ".join(ep.get("pubType") or [])

        # Collect linked target IDs and DOIs
        rel_ids = []
        rel_dois = []
        for ra in e.get("related_articles", []):
            rt = ra.get("related-article-type", "")
            if rt in ("corrected-article", "correction-forward"):
                href = ra.get("{http://www.w3.org/1999/xlink}href", "").strip()
                if href:
                    rel_ids.append(href)
                    if href.startswith("PMC"):
                        tdoi = (targets.get(href, {}).get("doi") or "").strip()
                        if tdoi:
                            rel_dois.append(tdoi)
                    elif href.startswith("10."):
                        rel_dois.append(href)

        if pmcid in WITHDRAWN_STUBS:
            relevance = "non_asthma_broad_hit"
            outcome_def = "unknown_fulltext_unavailable"
            primary_status = "published_abstract_withdrawn_stub"
            summary_txt = "Withdrawn meeting abstract stub; XML lacks text, authors, target, and withdrawal reason."
            ordinary = "Conference abstract withdrawn before archival; asthma topic unverified without PDF/source."
            limit_detail = "PMC XML contains only 'Abstract withdrawn' stub; PDF unchecked."
        elif pmcid in DIRECT_ASTHMA:
            relevance = "direct_asthma"
            outcome_def = "unknown_fulltext_unavailable"
            primary_status = "published_erratum_front_only_xml"
            summary_txt = DIRECT_ASTHMA[pmcid]
            ordinary = "Legacy scanned journal correction; erratum text unavailable in front-only PMC XML."
            limit_detail = "Front-only PMC XML (body absent); PDF unchecked (hasPDF=Y in Europe PMC)."
        elif pmcid in ADJACENT_RESP_ALLERGY:
            relevance = "adjacent_respiratory_or_allergy"
            outcome_def = "no_non_asthma_outcome"
            primary_status = "published_erratum_front_only_xml"
            summary_txt = ADJACENT_RESP_ALLERGY[pmcid]
            ordinary = "Respiratory/allergy correction; erratum body absent from front-only PMC XML."
            limit_detail = "Front-only PMC XML (body absent); PDF unchecked (hasPDF=Y in Europe PMC)."
        else:
            relevance = "non_asthma_broad_hit"
            outcome_def = "no_non_asthma_outcome"
            primary_status = "published_erratum_front_only_xml"
            first_t = targets.get(rel_ids[0], {}).get("title", "")[:65] if rel_ids else ""
            if first_t:
                summary_txt = f"Correction linked to non-asthma item '{first_t}'; front-only XML."
            else:
                summary_txt = "Correction record with front-only PMC XML; erratum body absent."
            ordinary = "Broad-index match on legacy correction; target title appears non-asthma."
            limit_detail = "Front-only PMC XML (body absent); PDF unchecked (hasPDF=Y in Europe PMC)."

        assert len(summary_txt) <= 160, f"{pmcid} summary len={len(summary_txt)}: {summary_txt}"
        rel_counts[relevance] += 1
        disp_counts["unknown_or_access_limited"] += 1

        out_rows.append(
            {
                "b600_id": f"B600-P3-{idx:03d}",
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

    assert len(out_rows) == 50
    with OUT_CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows x {len(COLUMNS)} cols to {OUT_CSV.name}")
    print("disposition_group:", dict(disp_counts))
    print("asthma_relevance:", dict(rel_counts))


if __name__ == "__main__":
    main()
