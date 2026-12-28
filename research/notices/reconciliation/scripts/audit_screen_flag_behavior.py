#!/usr/bin/env python3
"""Audit notice==0 master matches and scripts/screen.py flag behavior.

Reads the frozen snapshot pages:
  - data/direct/index-{0000,0025,0050,0075}.csv
  - data/broad/index-{0000,0025,0050,0075,0100}.csv
and compares every notice==0 row against research/notices/master_notices_audit.csv.
Writes:
  - research/notices/reconciliation/notice_zero_master_audit.csv
  - research/notices/reconciliation/scratch/flag-audit/flag_audit_stats.json
"""

import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
RECON_DIR = REPO_ROOT / "research" / "notices" / "reconciliation"
RAW_DIR = RECON_DIR / "scratch" / "flag-audit"
OUT_CSV = RECON_DIR / "notice_zero_master_audit.csv"
OUT_STATS = RAW_DIR / "flag_audit_stats.json"
CHECKED_DATE = "2026-12-28"

DIRECT_FILES = [REPO_ROOT / f"data/direct/index-{n:04d}.csv" for n in (0, 25, 50, 75)]
BROAD_FILES = [REPO_ROOT / f"data/broad/index-{n:04d}.csv" for n in (0, 25, 50, 75, 100)]

CSV_FIELDS = [
    "audit_id",
    "feed_presence",
    "snapshot_file",
    "source",
    "record_id",
    "doi",
    "pmcid",
    "year",
    "match_field",
    "direct_notice_flag",
    "broad_notice_flag",
    "master_match_type",
    "matched_master_row_id",
    "matched_master_index_status",
    "matched_master_disposition",
    "matched_master_year",
    "matched_master_title",
    "flag_audit_classification",
    "root_cause",
    "pubmed_pub_types",
    "pubmed_cc_relations",
    "evidence_url",
    "checked_date",
]


def norm_doi(val):
    if not val:
        return ""
    s = val.strip().lower()
    for pfx in ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/", "doi:"):
        if s.startswith(pfx):
            s = s[len(pfx):]
    return s.strip().rstrip(".")


def norm_pmid(val):
    if not val:
        return ""
    m = re.search(r"(\d+)$", str(val).strip())
    return m.group(1) if m else ""


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_key_pubmed_xml():
    p = RAW_DIR / "key_notice_zero_pmids.xml"
    info = {}
    if not p.exists():
        return info
    root = ET.parse(p).getroot()
    for art in root.findall(".//PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID", "")
        ptypes = [pt.text for pt in art.findall(".//PublicationTypeList/PublicationType") if pt.text]
        ccs = [
            f"{c.get('RefType','')}:{c.findtext('PMID','')}"
            for c in art.findall(".//CommentsCorrectionsList/CommentsCorrections")
        ]
        info[pmid] = {"pub_types": "; ".join(ptypes), "ccs": "; ".join(ccs)}
    return info


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    pm_key = load_key_pubmed_xml()

    # Load master_notices_audit.csv maps
    m_by_doi, m_by_pmid, m_by_pmc = {}, {}, {}
    l_by_doi, l_by_pmid = {}, {}
    with MASTER_CSV.open(encoding="utf-8-sig", newline="") as f:
        master = list(csv.DictReader(f))
    for r in master:
        d = norm_doi(r.get("doi", ""))
        p = norm_pmid(r.get("pmid", ""))
        c = (r.get("pmcid") or "").strip().upper()
        if d:
            m_by_doi.setdefault(d, []).append(r)
        if p:
            m_by_pmid.setdefault(p, []).append(r)
        if c:
            m_by_pmc.setdefault(c, []).append(r)
        ld = norm_doi(r.get("linked_notice_or_target_doi", ""))
        if ld:
            l_by_doi.setdefault(ld, []).append(r)
        for lp in re.findall(r"\b(\d{6,9})\b", r.get("linked_notice_or_target_id", "")):
            l_by_pmid.setdefault(lp, []).append(r)

    # Scan frozen snapshots and track both feeds by (source, id)
    snapshot_meta = []
    direct_rows = {}
    broad_rows = {}
    for label, files, store in (
        ("direct", DIRECT_FILES, direct_rows),
        ("broad", BROAD_FILES, broad_rows),
    ):
        for p in files:
            n_rows = 0
            n_notice0 = 0
            n_notice1 = 0
            with p.open(encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    n_rows += 1
                    if r["notice"] == "1":
                        n_notice1 += 1
                    else:
                        n_notice0 += 1
                    k = (r["source"], r["id"])
                    if k not in store:
                        store[k] = (p.relative_to(REPO_ROOT).as_posix(), r)
            snapshot_meta.append(
                {
                    "feed": label,
                    "file": p.relative_to(REPO_ROOT).as_posix(),
                    "rows": n_rows,
                    "notice_0": n_notice0,
                    "notice_1": n_notice1,
                    "sha256": sha256_file(p),
                }
            )

    # Collect every unique (source, id) with notice==0 in at least one feed that matches master
    all_keys = sorted(set(direct_rows.keys()) | set(broad_rows.keys()))
    out_rows = []
    cross_feed_mismatches = 0

    for src, rid in all_keys:
        d_info = direct_rows.get((src, rid))
        b_info = broad_rows.get((src, rid))
        d_flag = d_info[1]["notice"] if d_info else ""
        b_flag = b_info[1]["notice"] if b_info else ""
        if d_flag != "0" and b_flag != "0":
            continue

        snap_file, row = d_info if d_info else b_info
        d = norm_doi(row.get("doi", ""))
        c = (row.get("pmcid") or "").strip().upper()
        pm = rid if src == "MED" else ""

        dm = (m_by_doi.get(d, []) if d else []) + (m_by_pmid.get(pm, []) if pm else []) + (m_by_pmc.get(c, []) if c else [])
        lm = (l_by_doi.get(d, []) if d else []) + (l_by_pmid.get(pm, []) if pm else [])
        if not dm and not lm:
            continue

        # Deduplicate matched master rows preserving order
        seen_m = set()
        if dm:
            match_type = "direct_master"
            ms = [m for m in dm if not (m["source_row_id"] in seen_m or seen_m.add(m["source_row_id"]))]
        else:
            match_type = "linked_target_only"
            ms = [m for m in lm if not (m["source_row_id"] in seen_m or seen_m.add(m["source_row_id"]))]

        m0 = ms[0]
        if d_info and b_info:
            presence = "both"
        elif d_info:
            presence = "direct_only"
        else:
            presence = "broad_only"

        is_cross_mismatch = (d_flag == "0" and b_flag == "1") or (d_flag == "1" and b_flag == "0")
        if is_cross_mismatch:
            cross_feed_mismatches += 1

        # Classify strictly by verified primary evidence
        if is_cross_mismatch:
            cls = "cross_feed_flag_mismatch"
            cause = f"direct notice={d_flag} vs broad notice={b_flag}; inspect Europe PMC payload difference across feeds."
        elif match_type == "direct_master":
            if rid == "33550651":
                cls = "false_negative_indexing_lag"
                cause = "Confirmed retracted in Crossref (10.1155/ijcp/9893825, 2026-12-15) and OpenAlex; PubMed/Europe PMC metadata still lists ['Journal Article', 'Meta-Analysis'] with no title keyword."
            elif rid == "30688986":
                cls = "false_negative_uninspected_relation"
                cause = "JAMA-style Retraction and Replacement (RetractedandRepublishedIn PMID:33464281, 10.1001/jamainternmed.2020.7599); screen.py checks only pubType + title and ignores commentCorrectionList relations."
            elif rid == "29485975":
                cls = "expected_notice_zero_republication_original"
                cause = "Original Medical Letter article later republished in JAMA (RepublishedIn PMID:29634828); not a retraction, EoC, or error."
            elif rid == "28293923":
                cls = "expected_notice_zero_superseded_cochrane"
                cause = "Superseded Cochrane review (UpdateIn PMID:28542713); OpenAlex falsely marks it is_retracted=true. Expected notice==0."
            else:
                cls = "false_negative_other_direct_master"
                cause = f"Direct master row {m0['source_row_id']} ({m0['index_status']}) received notice==0 under screen.py regex."
        else:
            # Linked-only matches
            if any(m["index_status"] == "Expression of concern" for m in ms):
                cls = "false_negative_uninspected_eoc_relation"
                cause = "Target article of active Expression of Concern; screen.py checks only the record's own pubType + title and ignores ExpressionOfConcernIn relations."
            elif any(m["index_status"] in ("Retracted publication", "Retraction notice") for m in ms):
                cls = "false_negative_uninspected_retraction_relation"
                cause = "Linked to retracted/retraction-notice row in master; screen.py ignores commentCorrectionList relations."
            else:
                cls = "expected_notice_zero_erratum_target"
                cause = "Ordinary target article linked only to a separate Published erratum notice; notice==0 on target paper is expected under screen.py."

        pinfo = pm_key.get(rid, {})
        ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/" if src == "MED" else (f"https://doi.org/{d}" if d else "")
        out_rows.append(
            {
                "audit_id": "",
                "feed_presence": presence,
                "snapshot_file": snap_file,
                "source": src,
                "record_id": rid,
                "doi": d,
                "pmcid": c,
                "year": row.get("year", ""),
                "match_field": row.get("match", ""),
                "direct_notice_flag": d_flag,
                "broad_notice_flag": b_flag,
                "master_match_type": match_type,
                "matched_master_row_id": "; ".join(m["source_row_id"] for m in ms),
                "matched_master_index_status": "; ".join(m["index_status"] for m in ms),
                "matched_master_disposition": "; ".join(m["disposition"] for m in ms),
                "matched_master_year": m0.get("year", ""),
                "matched_master_title": m0.get("title", ""),
                "flag_audit_classification": cls,
                "root_cause": cause,
                "pubmed_pub_types": pinfo.get("pub_types", ""),
                "pubmed_cc_relations": pinfo.get("ccs", ""),
                "evidence_url": ev_url,
                "checked_date": CHECKED_DATE,
            }
        )

    # Sort false negatives first, then expected
    priority = {
        "cross_feed_flag_mismatch": 0,
        "false_negative_indexing_lag": 1,
        "false_negative_uninspected_relation": 2,
        "false_negative_uninspected_eoc_relation": 3,
        "false_negative_uninspected_retraction_relation": 4,
        "false_negative_other_direct_master": 5,
        "expected_notice_zero_republication_original": 6,
        "expected_notice_zero_superseded_cochrane": 7,
        "expected_notice_zero_erratum_target": 8,
    }
    out_rows.sort(key=lambda r: (priority.get(r["flag_audit_classification"], 9), r["record_id"]))
    for i, r in enumerate(out_rows, 1):
        r["audit_id"] = f"NZ-{i:03d}"

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(out_rows)

    stats = {
        "checked_date": CHECKED_DATE,
        "snapshots": snapshot_meta,
        "direct_unique_rows": len(direct_rows),
        "broad_unique_rows": len(broad_rows),
        "total_notice_zero_master_matches": len(out_rows),
        "cross_feed_mismatches": cross_feed_mismatches,
        "classification_counts": dict(Counter(r["flag_audit_classification"] for r in out_rows)),
        "feed_presence_counts": dict(Counter(r["feed_presence"] for r in out_rows)),
    }
    OUT_STATS.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
