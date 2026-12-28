#!/usr/bin/env python3
"""Join cached PaperFlags pages against direct, broad, master_notices_audit,
and withdrawn inventory tables by normalized DOI and PMID.
"""

import csv
import json
import re
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
PF_PAGES_DIR = REPO_ROOT / ".local" / "paperflags" / "pages"
OUT_DIR = REPO_ROOT / "research" / "discovery" / "paper-flags"
OUT_CSV = OUT_DIR / "matches.csv"
OUT_JSON = OUT_DIR / "summary.json"

CSV_COLUMNS = [
    "pf_id", "doi", "pmid", "year", "journal", "title", "status",
    "publication_action", "notice_date", "finding", "in_asthma_query",
    "in_direct", "in_broad", "in_master", "in_withdrawn", "remediation_note",
]


def norm_doi(s):
    if not s:
        return ""
    s = str(s).strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.strip().rstrip(".,;)")


def norm_pmid(s):
    if not s:
        return ""
    m = re.search(r"(\d{4,})", str(s).strip())
    return m.group(1) if m else ""


def clean_str(s, limit=240):
    t = " ".join(str(s or "").split())
    if len(t) <= limit:
        return t
    return t[: limit - 3].rsplit(" ", 1)[0].rstrip(".,;:") + "..."


def load_index_keys(glob_pat):
    dois, pmids = set(), set()
    rows = 0
    for p in sorted(REPO_ROOT.glob(glob_pat)):
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                rows += 1
                d = norm_doi(r.get("doi", ""))
                if d:
                    dois.add(d)
                if r.get("source", "").strip() == "MED":
                    pm = norm_pmid(r.get("id", ""))
                    if pm:
                        pmids.add(pm)
    return dois, pmids, rows


def load_master_keys():
    dois, pmids = set(), set()
    p = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
    with open(p, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for col in ("doi", "linked_notice_or_target_doi"):
                d = norm_doi(r.get(col, ""))
                if d:
                    dois.add(d)
            pm = norm_pmid(r.get("pmid", ""))
            if pm:
                pmids.add(pm)
            lid = r.get("linked_notice_or_target_id", "")
            if lid and "MED:" in lid.upper():
                pm2 = norm_pmid(lid)
                if pm2:
                    pmids.add(pm2)
    return dois, pmids


def load_withdrawn_keys():
    dois, pmids = set(), set()
    p = REPO_ROOT / "research" / "discovery" / "withdrawn" / "complete" / "matches.csv"
    with open(p, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for col in ("original_doi", "notice_doi", "recovered_doi"):
                d = norm_doi(r.get(col, ""))
                if d:
                    dois.add(d)
            for col in ("original_pmid", "notice_pmid"):
                pm = norm_pmid(r.get(col, ""))
                if pm:
                    pmids.add(pm)
    return dois, pmids


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    d_dois, d_pmids, d_rows = load_index_keys("data/direct/index-*.csv")
    b_dois, b_pmids, b_rows = load_index_keys("data/broad/index-*.csv")
    m_dois, m_pmids = load_master_keys()
    w_dois, w_pmids = load_withdrawn_keys()

    # Load asthma-00000.json
    asthma_data = json.loads((PF_PAGES_DIR / "asthma-00000.json").read_text(encoding="utf-8"))
    asthma_ids = {str(it.get("id", "")).strip() for it in asthma_data["items"]}

    # Load all-*.json deduplicated by id
    all_records = {}
    all_pages = sorted(PF_PAGES_DIR.glob("all-*.json"))
    for p in all_pages:
        data = json.loads(p.read_text(encoding="utf-8"))
        for it in data["items"]:
            pid = str(it.get("id", "")).strip()
            if pid and pid not in all_records:
                all_records[pid] = it
    # Ensure any asthma-query item missing from all-* is included
    for it in asthma_data["items"]:
        pid = str(it.get("id", "")).strip()
        if pid and pid not in all_records:
            all_records[pid] = it

    out_rows = []
    uncovered_direct = []
    uncovered_broad_only = []
    non_master_asthma = []

    for pid in sorted(all_records.keys()):
        it = all_records[pid]
        doi = norm_doi(it.get("doi", ""))
        pmid = norm_pmid(it.get("pmid", ""))
        in_aq = pid in asthma_ids
        in_d = bool((doi and doi in d_dois) or (pmid and pmid in d_pmids))
        in_b = bool((doi and doi in b_dois) or (pmid and pmid in b_pmids))
        in_m = bool((doi and doi in m_dois) or (pmid and pmid in m_pmids))
        in_w = bool((doi and doi in w_dois) or (pmid and pmid in w_pmids))

        if not (in_aq or in_d or in_b):
            continue

        if in_m:
            rem = "already_in_master_notices_audit"
        elif in_w:
            rem = "in_withdrawn_matches_only"
        elif in_d:
            rem = "uncovered_direct_hit"
            uncovered_direct.append(pid)
        elif in_b:
            rem = "uncovered_broad_only_hit"
            uncovered_broad_only.append(pid)
        else:
            rem = "asthma_query_outside_direct_broad_master_withdrawn"

        if in_aq and not in_m:
            non_master_asthma.append({"pf_id": pid, "doi": doi, "pmid": pmid, "status": str(it.get("status", "")), "title": clean_str(it.get("title", ""), 120)})

        out_rows.append({
            "pf_id": pid,
            "doi": doi,
            "pmid": pmid,
            "year": str(it.get("year") or ""),
            "journal": clean_str(it.get("journal", ""), 120),
            "title": clean_str(it.get("title", ""), 200),
            "status": str(it.get("status") or ""),
            "publication_action": str(it.get("publicationAction") or ""),
            "notice_date": str(it.get("noticeDate") or ""),
            "finding": clean_str(it.get("finding", ""), 200),
            "in_asthma_query": "1" if in_aq else "0",
            "in_direct": "1" if in_d else "0",
            "in_broad": "1" if in_b else "0",
            "in_master": "1" if in_m else "0",
            "in_withdrawn": "1" if in_w else "0",
            "remediation_note": rem,
        })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    summary = {
        "paperflags_pages_all": len(all_pages),
        "paperflags_unique_records": len(all_records),
        "paperflags_asthma_query_records": len(asthma_ids),
        "direct_index_rows": d_rows,
        "broad_index_rows": b_rows,
        "matches_csv_rows": len(out_rows),
        "overlap_counts": {
            "in_asthma_query": sum(1 for r in out_rows if r["in_asthma_query"] == "1"),
            "in_direct": sum(1 for r in out_rows if r["in_direct"] == "1"),
            "in_broad": sum(1 for r in out_rows if r["in_broad"] == "1"),
            "in_master": sum(1 for r in out_rows if r["in_master"] == "1"),
            "in_withdrawn": sum(1 for r in out_rows if r["in_withdrawn"] == "1"),
            "asthma_query_in_master": sum(1 for r in out_rows if r["in_asthma_query"] == "1" and r["in_master"] == "1"),
            "asthma_query_not_in_master": len(non_master_asthma),
            "uncovered_direct_hits": len(uncovered_direct),
            "uncovered_broad_only_hits": len(uncovered_broad_only),
        },
        "by_remediation_note": dict(Counter(r["remediation_note"] for r in out_rows)),
        "by_status": dict(Counter(r["status"] for r in out_rows)),
        "non_master_asthma_query_items": non_master_asthma,
        "uncovered_direct_ids": uncovered_direct,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"[pf-join] Unique PF records: {len(all_records)} | asthma query: {len(asthma_ids)}")
    print(f"[pf-join] Wrote {len(out_rows)} rows to {OUT_CSV}")
    print("[pf-join] overlap_counts:", summary["overlap_counts"])
    print("[pf-join] by_remediation_note:", summary["by_remediation_note"])
    print("[pf-join] non_master_asthma_query_items:")
    for x in non_master_asthma:
        print(" ", x)


if __name__ == "__main__":
    main()
