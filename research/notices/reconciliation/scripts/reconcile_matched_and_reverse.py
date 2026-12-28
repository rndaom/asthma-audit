#!/usr/bin/env python3
"""Reconcile matched notice==1 records from frozen Europe PMC snapshots
against research/notices/master_notices_audit.csv and compute reverse
coverage across all 747 master rows.
"""

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "reconciliation"
SCRATCH = OUT_DIR / "scratch" / "reverse"
MATCHED_CSV = OUT_DIR / "matched_notice_reconciliation.csv"
REVERSE_CSV = OUT_DIR / "master_reverse_coverage.csv"
MANIFEST_JSON = SCRATCH / "snapshot_manifest.json"
CHECKED_DATE = "2026-12-28"

FROZEN_FILES = {
    "direct": [
        "data/direct/index-0000.csv",
        "data/direct/index-0025.csv",
        "data/direct/index-0050.csv",
        "data/direct/index-0075.csv",
    ],
    "broad": [
        "data/broad/index-0000.csv",
        "data/broad/index-0025.csv",
        "data/broad/index-0050.csv",
        "data/broad/index-0075.csv",
        "data/broad/index-0100.csv",
    ],
}


def norm_doi(s):
    if not s:
        return ""
    s = s.strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.strip()


def norm_pmid(s):
    if not s:
        return ""
    s = s.strip()
    m = re.search(r"(\d{4,})", s)
    return m.group(1) if m else ""


def norm_pmcid(s):
    if not s:
        return ""
    s = s.strip().upper()
    m = re.search(r"PMC(\d+)", s)
    return f"PMC{m.group(1)}" if m else ""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_linked_ids(val):
    """Extract normalized (pmids, pmcids) from linked_notice_or_target_id."""
    pmids, pmcids = set(), set()
    if not val:
        return pmids, pmcids
    for part in re.split(r"[;,|\s]+", val):
        p = part.strip()
        if not p:
            continue
        if p.upper().startswith("PMC"):
            pm = norm_pmcid(p)
            if pm:
                pmcids.add(pm)
        elif p.upper().startswith("MED:") or p.upper().startswith("PMID:"):
            pm = norm_pmid(p)
            if pm:
                pmids.add(pm)
        elif re.fullmatch(r"\d{5,}", p):
            pmids.add(p)
    return pmids, pmcids


def load_master():
    with open(MASTER_CSV, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 747, f"Expected 747 master rows, got {len(rows)}"
    return rows


def build_master_indexes(master_rows):
    direct_doi = defaultdict(list)
    direct_pmid = defaultdict(list)
    direct_pmcid = defaultdict(list)
    linked_doi = defaultdict(list)
    linked_pmid = defaultdict(list)
    linked_pmcid = defaultdict(list)

    for r in master_rows:
        mid = r["source_row_id"]
        d = norm_doi(r.get("doi", ""))
        pm = norm_pmid(r.get("pmid", ""))
        pmc = norm_pmcid(r.get("pmcid", ""))
        if d:
            direct_doi[d].append(mid)
        if pm:
            direct_pmid[pm].append(mid)
        if pmc:
            direct_pmcid[pmc].append(mid)

        ld = norm_doi(r.get("linked_notice_or_target_doi", ""))
        if ld:
            linked_doi[ld].append(mid)
        l_pmids, l_pmcids = parse_linked_ids(r.get("linked_notice_or_target_id", ""))
        for x in l_pmids:
            linked_pmid[x].append(mid)
        for x in l_pmcids:
            linked_pmcid[x].append(mid)

    return {
        "direct_doi": direct_doi,
        "direct_pmid": direct_pmid,
        "direct_pmcid": direct_pmcid,
        "linked_doi": linked_doi,
        "linked_pmid": linked_pmid,
        "linked_pmcid": linked_pmcid,
    }


def match_record_to_master(source, rec_id, doi, pmcid, idx):
    d = norm_doi(doi)
    pmc = norm_pmcid(pmcid)
    pm = norm_pmid(rec_id) if source == "MED" else ""
    if source == "PMC" and not pmc:
        pmc = norm_pmcid(rec_id)

    d_hits = []
    d_fields = []
    if d and d in idx["direct_doi"]:
        d_hits.extend(idx["direct_doi"][d])
        d_fields.append("doi")
    if pm and pm in idx["direct_pmid"]:
        d_hits.extend(idx["direct_pmid"][pm])
        d_fields.append("pmid")
    if pmc and pmc in idx["direct_pmcid"]:
        d_hits.extend(idx["direct_pmcid"][pmc])
        d_fields.append("pmcid")

    l_hits = []
    l_fields = []
    if d and d in idx["linked_doi"]:
        l_hits.extend(idx["linked_doi"][d])
        l_fields.append("linked_doi")
    if pm and pm in idx["linked_pmid"]:
        l_hits.extend(idx["linked_pmid"][pm])
        l_fields.append("linked_pmid")
    if pmc and pmc in idx["linked_pmcid"]:
        l_hits.extend(idx["linked_pmcid"][pmc])
        l_fields.append("linked_pmcid")

    return (
        sorted(set(d_hits)),
        sorted(set(d_fields)),
        sorted(set(l_hits)),
        sorted(set(l_fields)),
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)

    master_rows = load_master()
    master_by_id = {r["source_row_id"]: r for r in master_rows}
    idx = build_master_indexes(master_rows)

    # Load frozen snapshot manifest + all rows
    manifest = {"checked_date": CHECKED_DATE, "feeds": {}}
    feed_records = {"direct": {}, "broad": {}}

    for feed, rel_paths in FROZEN_FILES.items():
        summary_path = REPO_ROOT / "data" / feed / "summary.json"
        summary_meta = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
        files_info = []
        raw_count = 0
        for rel in rel_paths:
            p = REPO_ROOT / rel
            sha = sha256_file(p)
            cnt = 0
            with open(p, newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    cnt += 1
                    key = (row["source"].strip(), row["id"].strip())
                    if key not in feed_records[feed]:
                        row["_snapshot_file"] = rel
                        feed_records[feed][key] = row
            raw_count += cnt
            files_info.append({"path": rel, "rows": cnt, "sha256": sha})
        n_notice = sum(1 for r in feed_records[feed].values() if r.get("notice", "").strip() == "1")
        manifest["feeds"][feed] = {
            "summary_json": {
                "query": summary_meta.get("query"),
                "first_total": summary_meta.get("first_total"),
                "last_total": summary_meta.get("last_total"),
                "unique_records": summary_meta.get("unique_records"),
                "cursor_exhausted": summary_meta.get("cursor_exhausted"),
                "latest_page_utc": summary_meta.get("latest_page_utc"),
                "counts": summary_meta.get("counts"),
            },
            "frozen_raw_rows": raw_count,
            "frozen_unique_records": len(feed_records[feed]),
            "frozen_notice_flag_1": n_notice,
            "files": files_info,
        }

    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # 1. Matched notice==1 reconciliation
    all_notice_keys = sorted(
        {k for k, r in feed_records["direct"].items() if r.get("notice", "").strip() == "1"}
        | {k for k, r in feed_records["broad"].items() if r.get("notice", "").strip() == "1"}
    )

    matched_rows = []
    unmatched_count = 0
    for source, rec_id in all_notice_keys:
        d_rec = feed_records["direct"].get((source, rec_id))
        b_rec = feed_records["broad"].get((source, rec_id))
        rep = d_rec or b_rec
        in_d = d_rec is not None
        in_b = b_rec is not None
        d_flag = d_rec.get("notice", "") if in_d else ""
        b_flag = b_rec.get("notice", "") if in_b else ""
        d_hits, d_fields, l_hits, l_fields = match_record_to_master(
            source, rec_id, rep.get("doi", ""), rep.get("pmcid", ""), idx
        )
        if not d_hits and not l_hits:
            unmatched_count += 1
            continue

        if d_hits:
            match_type = "direct_master_match"
            m_ids = d_hits
            m_fields = d_fields + ([f"also:{x}" for x in l_fields] if l_fields else [])
        else:
            match_type = "linked_only_match"
            m_ids = l_hits
            m_fields = l_fields

        if in_d and in_b and d_flag == "1" and b_flag == "1":
            feed_presence = "direct_and_broad_notice1"
        elif in_d and d_flag == "1":
            feed_presence = "direct_notice1_broad_notice0" if (in_b and b_flag == "0") else "direct_only_notice1"
        elif in_b and b_flag == "1":
            feed_presence = "broad_notice1_direct_notice0" if (in_d and d_flag == "0") else "broad_only_notice1"
        else:
            feed_presence = "other"

        primary_m = master_by_id[m_ids[0]]
        matched_rows.append({
            "source": source,
            "record_id": rec_id,
            "doi": rep.get("doi", ""),
            "pmcid": rep.get("pmcid", ""),
            "year": rep.get("year", ""),
            "match_field_feed": rep.get("match", ""),
            "open_access": rep.get("open_access", ""),
            "in_epmc": rep.get("in_epmc", ""),
            "direct_snapshot_file": d_rec["_snapshot_file"] if in_d else "",
            "broad_snapshot_file": b_rec["_snapshot_file"] if in_b else "",
            "feed_presence": feed_presence,
            "direct_notice_flag": d_flag,
            "broad_notice_flag": b_flag,
            "match_type": match_type,
            "match_keys": ";".join(m_fields),
            "matched_master_ids": ";".join(m_ids),
            "matched_linked_master_ids": ";".join(l_hits),
            "primary_master_origin": primary_m.get("record_origin", ""),
            "primary_master_index_status": primary_m.get("index_status", ""),
            "primary_master_disposition": primary_m.get("disposition", ""),
            "primary_master_reason": primary_m.get("reason_category", ""),
            "primary_master_asthma_relevance": primary_m.get("asthma_relevance", ""),
            "primary_master_title": primary_m.get("title", ""),
            "primary_master_linked_id": primary_m.get("linked_notice_or_target_id", ""),
            "primary_master_linked_doi": primary_m.get("linked_notice_or_target_doi", ""),
            "verification_note": (
                f"Linked-only match to {';'.join(l_hits)} via {';'.join(l_fields)}; "
                f"feed record is the linked notice/target of a master row rather than a primary row itself."
                if match_type == "linked_only_match"
                else f"Direct match to master row(s) {';'.join(d_hits)} via {';'.join(d_fields)}."
            ),
            "checked_date": CHECKED_DATE,
        })

    matched_cols = [
        "source",
        "record_id",
        "doi",
        "pmcid",
        "year",
        "match_field_feed",
        "open_access",
        "in_epmc",
        "direct_snapshot_file",
        "broad_snapshot_file",
        "feed_presence",
        "direct_notice_flag",
        "broad_notice_flag",
        "match_type",
        "match_keys",
        "matched_master_ids",
        "matched_linked_master_ids",
        "primary_master_origin",
        "primary_master_index_status",
        "primary_master_disposition",
        "primary_master_reason",
        "primary_master_asthma_relevance",
        "primary_master_title",
        "primary_master_linked_id",
        "primary_master_linked_doi",
        "verification_note",
        "checked_date",
    ]
    with open(MATCHED_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=matched_cols)
        w.writeheader()
        w.writerows(matched_rows)

    # 2. Reverse master coverage (all 747 rows)
    # Build lookup from normalized keys -> feed record(s)
    def build_feed_lookup(fdict):
        by_doi, by_pmid, by_pmc = {}, {}, {}
        for (src, rid), rec in fdict.items():
            d = norm_doi(rec.get("doi", ""))
            if d:
                by_doi[d] = rec
            if src == "MED":
                by_pmid[norm_pmid(rid)] = rec
            elif src == "PMC":
                pmc = norm_pmcid(rid)
                if pmc:
                    by_pmc[pmc] = rec
            pmc2 = norm_pmcid(rec.get("pmcid", ""))
            if pmc2:
                by_pmc[pmc2] = rec
        return by_doi, by_pmid, by_pmc

    d_doi, d_pmid, d_pmc = build_feed_lookup(feed_records["direct"])
    b_doi, b_pmid, b_pmc = build_feed_lookup(feed_records["broad"])

    def find_in_feed(m, f_doi, f_pmid, f_pmc):
        pm = norm_pmid(m.get("pmid", ""))
        pmc = norm_pmcid(m.get("pmcid", ""))
        d = norm_doi(m.get("doi", ""))
        if pm and pm in f_pmid:
            return f_pmid[pm], "pmid"
        if pmc and pmc in f_pmc:
            return f_pmc[pmc], "pmcid"
        if d and d in f_doi:
            return f_doi[d], "doi"
        return None, ""

    rev_rows = []
    for m in master_rows:
        d_hit, d_how = find_in_feed(m, d_doi, d_pmid, d_pmc)
        b_hit, b_how = find_in_feed(m, b_doi, b_pmid, b_pmc)
        in_d = d_hit is not None
        in_b = b_hit is not None
        d_flag = d_hit.get("notice", "") if in_d else ""
        b_flag = b_hit.get("notice", "") if in_b else ""
        src_file = m.get("source_file", "")
        origin = m.get("record_origin", "")
        disp = m.get("disposition", "")
        yr = (m.get("year") or "").strip()

        if in_d and in_b:
            if d_flag == "1" and b_flag == "1":
                cov = "in_both_notice1"
                why = ""
            elif d_flag == "1" or b_flag == "1":
                cov = "in_both_mixed_notice_flag"
                why = f"notice flag differs between feeds (direct={d_flag}, broad={b_flag})"
            else:
                cov = "in_both_notice0"
                why = "present in both frozen feeds with notice=0 (potential flag false negative)"
        elif in_d:
            cov = "in_direct_only_notice1" if d_flag == "1" else "in_direct_only_notice0"
            why = "absent from frozen broad snapshot (cursor_exhausted=false)" if d_flag == "1" else "absent from broad and notice=0 in direct"
        elif in_b:
            cov = "in_broad_only_notice1" if b_flag == "1" else "in_broad_only_notice0"
            why = "absent from frozen direct snapshot (cursor_exhausted=false)" if b_flag == "1" else "absent from direct and notice=0 in broad"
        else:
            cov = "absent_from_both_frozen_snapshots"
            if disp.startswith("false_positive_"):
                why = "external false-positive / non-asthma / superseded record; not expected in asthma notice snapshots"
            elif "ori" in disp.lower() or "federalregister" in (m.get("record_url") or "").lower() or "govinfo" in (m.get("record_url") or "").lower():
                why = "non-EuropePMC regulatory notice (U.S. ORI Federal Register)"
            elif origin == "external_addition":
                why = "external non-index record not reached in frozen pages (cursor_exhausted=false) or non-EuropePMC/older index date"
            else:
                why = (
                    f"baseline index record not yet reached in frozen pages (cursor_exhausted=false; "
                    f"direct=100,000/{manifest['feeds']['direct']['summary_json']['first_total']}, "
                    f"broad=121,997/{manifest['feeds']['broad']['summary_json']['first_total']}; year={yr or 'n/a'})"
                )

        rev_rows.append({
            "master_source_row_id": m["source_row_id"],
            "record_origin": origin,
            "source_file": src_file,
            "index_status": m.get("index_status", ""),
            "year": yr,
            "doi": m.get("doi", ""),
            "pmid": m.get("pmid", ""),
            "pmcid": m.get("pmcid", ""),
            "disposition": disp,
            "asthma_relevance": m.get("asthma_relevance", ""),
            "in_frozen_direct": "1" if in_d else "0",
            "direct_match_key": d_how,
            "direct_notice_flag": d_flag,
            "direct_snapshot_file": d_hit["_snapshot_file"] if in_d else "",
            "in_frozen_broad": "1" if in_b else "0",
            "broad_match_key": b_how,
            "broad_notice_flag": b_flag,
            "broad_snapshot_file": b_hit["_snapshot_file"] if in_b else "",
            "coverage_status": cov,
            "absence_or_flag_reason": why,
            "checked_date": CHECKED_DATE,
        })

    rev_cols = [
        "master_source_row_id",
        "record_origin",
        "source_file",
        "index_status",
        "year",
        "doi",
        "pmid",
        "pmcid",
        "disposition",
        "asthma_relevance",
        "in_frozen_direct",
        "direct_match_key",
        "direct_notice_flag",
        "direct_snapshot_file",
        "in_frozen_broad",
        "broad_match_key",
        "broad_notice_flag",
        "broad_snapshot_file",
        "coverage_status",
        "absence_or_flag_reason",
        "checked_date",
    ]
    with open(REVERSE_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rev_cols)
        w.writeheader()
        w.writerows(rev_rows)

    print(f"[manifest] Saved {MANIFEST_JSON}")
    print(f"[matched] Unique notice==1 across frozen direct|broad: {len(all_notice_keys)}")
    print(f"[matched] Matched to master: {len(matched_rows)} (unmatched={unmatched_count})")
    print("[matched] match_type:", dict(Counter(r["match_type"] for r in matched_rows)))
    print("[matched] feed_presence:", dict(Counter(r["feed_presence"] for r in matched_rows)))
    print("[reverse] Total master rows:", len(rev_rows))
    print("[reverse] coverage_status:", dict(Counter(r["coverage_status"] for r in rev_rows)))
    print("\n--- LINKED-ONLY MATCHES ---")
    for r in matched_rows:
        if r["match_type"] == "linked_only_match":
            print(
                f"  {r['source']}:{r['record_id']} | {r['doi']} | year={r['year']} | {r['feed_presence']} | "
                f"linked->{r['matched_master_ids']} ({r['primary_master_index_status']}) | keys={r['match_keys']}"
            )


if __name__ == "__main__":
    main()
