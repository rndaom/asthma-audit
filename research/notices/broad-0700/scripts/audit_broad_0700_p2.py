#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Build research/notices/broad-0700/broad_0700_part2.csv
for queue indices 21..40 (20 PMC rows: B700-P2-001..B700-P2-020).

Reads cached metadata from scratch/p2/pmc_all.xml and scratch/p2/crossref_cc.json
plus the queue file scratch/broad_0700_truly_new_queue.csv.
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0700"
QUEUE_CSV = OUT_DIR / "scratch" / "broad_0700_truly_new_queue.csv"
SCRATCH = OUT_DIR / "scratch" / "p2"
OUT_CSV = OUT_DIR / "broad_0700_part2.csv"
CHECKED_DATE = "2026-12-28"

CSV_COLUMNS = [
    "b700_id", "snapshot_file", "source", "record_id", "doi", "pmcid", "year",
    "match_field", "open_access", "in_epmc", "title", "journal", "pub_types",
    "disposition_group", "notice_subtype", "primary_publication_status",
    "algorithm_status", "asthma_relevance", "asthma_in_outcome_definition",
    "error_pertains_to_asthma", "erratum_error_category", "target_or_related_id",
    "target_or_related_doi", "evidence_url", "evidence_locator", "concise_summary",
    "ordinary_explanation", "access_status_detail", "access_methods_tried",
    "access_limit_detail", "checked_date",
]


def strip_t(elem):
    return " ".join("".join(elem.itertext()).split()) if elem is not None else ""


def norm_pmc(s):
    m = re.search(r"PMC(\d+)", (s or "").upper())
    return f"PMC{m.group(1)}" if m else ""


def concise(text, limit=158):
    t = " ".join((text or "").split())
    if len(t) <= limit:
        return t
    return t[: limit - 3].rsplit(" ", 1)[0].rstrip(".,;:") + "..."


def load_pmc_meta():
    meta = {}
    root = ET.parse(SCRATCH / "pmc_all.xml").getroot()
    for art in root.findall(".//article"):
        pmc = ""
        doi = ""
        for aid in art.findall(".//article-meta/article-id"):
            pt = aid.attrib.get("pub-id-type", "")
            if pt in ("pmc", "pmcid") and not pmc:
                pmc = norm_pmc(aid.text)
            elif pt == "doi" and not doi:
                doi = (aid.text or "").strip().lower()
        if not pmc:
            continue
        ras = []
        for ra in art.findall(".//related-article"):
            href = ra.attrib.get("{http://www.w3.org/1999/xlink}href", "")
            rtitle = strip_t(ra.find("article-title")) or strip_t(ra)
            if href or rtitle:
                ras.append((norm_pmc(href) or href, rtitle))
        meta[pmc] = {
            "doi": doi,
            "title": strip_t(art.find(".//article-meta/title-group/article-title")),
            "journal": strip_t(art.find(".//journal-meta/journal-title-group/journal-title")),
            "vol": (art.findtext(".//article-meta/volume") or "").strip(),
            "fpage": (art.findtext(".//article-meta/fpage") or "").strip(),
            "year": (art.findtext(".//article-meta/pub-date/year") or "").strip(),
            "art_type": art.attrib.get("article-type", ""),
            "related": ras,
        }
    return meta


def main():
    with open(QUEUE_CSV, newline="", encoding="utf-8-sig") as f:
        q = [r for r in csv.DictReader(f) if 21 <= int(r["queue_index"]) <= 40]
    assert len(q) == 20, f"Expected 20 rows, got {len(q)}"

    pmc_meta = load_pmc_meta()

    out_rows = []
    for i, r in enumerate(q, 1):
        bid = f"B700-P2-{i:03d}"
        pmc = norm_pmc(r["record_id"])
        m = pmc_meta.get(pmc, {})
        doi = (r.get("doi") or m.get("doi") or "").strip().lower()
        title = m.get("title", "")
        journal = m.get("journal", "")
        vol = m.get("vol", "")
        fpage = m.get("fpage", "")
        yr = r.get("year") or m.get("year", "")
        pt = m.get("art_type", "")
        related = m.get("related", [])
        target_id = ";".join(x[0] for x in related if x[0])
        target_titles = "; ".join(x[1] for x in related if x[1])
        ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/"
        ev_loc = f"{pmc} ({journal} {yr};{vol}:{fpage})" if vol or fpage else f"{pmc} XML metadata"

        if title.lower() == "abstract withdrawn":
            disp = "unknown_or_access_limited"
            sub = "unknown_erratum_or_notice"
            pps = "published_abstract_withdrawn_stub"
            rel = "unknown_or_unverified"
            a_out = "unknown_fulltext_unavailable"
            e_asthma = "unknown_unrecovered"
            e_cat = "not_applicable_retraction_eoc_or_non_notice"
            acc_det = "xml_body_absent_pdf_unchecked_or_unavailable"
            methods = "PMC E-utilities XML; Crossref API"
            limit = "XML reads only 'Abstract withdrawn' with no authors, target, or reason; PDF unchecked."
            csum = concise(f"Withdrawn conference abstract stub in {journal} {yr};{vol}:{fpage} (DOI {doi}); no target or reason in XML.", 158)
            exp = "Conference abstract withdrawal stub lacking authors, topic, and reason in XML."
        else:
            disp = "unknown_or_access_limited"
            sub = "unknown_erratum_or_notice"
            pps = "published_erratum_front_only_xml"
            low_all = f"{title} {target_titles}".lower()
            if pmc in {"PMC1953267", "PMC2027779", "PMC2062248", "PMC2079071", "PMC2523010"}:
                rel = "direct_asthma"
                a_out = "unknown_fulltext_unavailable"
            elif pmc in {"PMC1915388", "PMC1947097"} or "bedbugs" in low_all:
                rel = "non_asthma_broad_hit"
                a_out = "no_non_asthma_outcome"
            else:
                rel = "unknown_or_unverified"
                a_out = "unknown_fulltext_unavailable"
            e_asthma = "unknown_unrecovered"
            e_cat = "not_applicable_retraction_eoc_or_non_notice"
            acc_det = "xml_body_absent_pdf_unchecked_or_unavailable"
            methods = "PMC E-utilities XML"
            limit = "Front-only historical PMC XML; scan PDF/PNG not fetched in this pass."
            tgt_note = f" -> {target_id}" if target_id else ""
            csum = concise(f"Front-only historical {journal} {yr};{vol}:{fpage} notice{tgt_note}; XML body absent.", 158)
            exp = "Historical print correction indexed with front-matter XML only."

        out_rows.append({
            "b700_id": bid,
            "snapshot_file": r["snapshot_file"],
            "source": r["source"],
            "record_id": r["record_id"],
            "doi": doi,
            "pmcid": pmc,
            "year": yr,
            "match_field": r["match_field"],
            "open_access": r["open_access"],
            "in_epmc": r["in_epmc"],
            "title": concise(title, 155),
            "journal": concise(journal, 120),
            "pub_types": concise(pt, 120),
            "disposition_group": disp,
            "notice_subtype": sub,
            "primary_publication_status": pps,
            "algorithm_status": "broad_notice_flag_1",
            "asthma_relevance": rel,
            "asthma_in_outcome_definition": a_out,
            "error_pertains_to_asthma": e_asthma,
            "erratum_error_category": e_cat,
            "target_or_related_id": target_id,
            "target_or_related_doi": "",
            "evidence_url": ev_url,
            "evidence_locator": concise(ev_loc, 150),
            "concise_summary": csum,
            "ordinary_explanation": concise(exp, 155),
            "access_status_detail": acc_det,
            "access_methods_tried": methods,
            "access_limit_detail": concise(limit, 155),
            "checked_date": CHECKED_DATE,
        })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"[b700-p2] Wrote {len(out_rows)} rows to {OUT_CSV}")
    print("[b700-p2] disposition_group:", dict(Counter(x["disposition_group"] for x in out_rows)))
    print("[b700-p2] notice_subtype:", dict(Counter(x["notice_subtype"] for x in out_rows)))
    print("[b700-p2] asthma_relevance:", dict(Counter(x["asthma_relevance"] for x in out_rows)))


if __name__ == "__main__":
    main()
