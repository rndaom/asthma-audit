#!/usr/bin/env python3
"""Repeatable offline notice-flag screener for complete broad shards
data/broad/index-0250.csv and data/broad/index-0275.csv (or any requested
--broad-from / --broad-to range).

Deduplicates against ALL prior covered sets:
- master_notices_audit.csv (direct + linked normalized DOI/PMID/PMCID)
- data/direct/index-{0000..0200}.csv (notice==1)
- data/broad/index-{0000..0225}.csv (notice==1)
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
USER_AGENT = "asthma-notice-screen/1.0"
CHECKED_DATE = "2026-12-28"

PRIOR_DIRECT_SHARDS = ["0000", "0025", "0050", "0075", "0100", "0125", "0150", "0175", "0200"]
PRIOR_BROAD_SHARDS = ["0000", "0025", "0050", "0075", "0100", "0125", "0150", "0175", "0200", "0225"]


def norm_doi(s):
    if not s:
        return ""
    s = s.strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.strip()


def norm_pmid(s):
    if not s:
        return ""
    m = re.search(r"(\d{4,})", s.strip())
    return m.group(1) if m else ""


def norm_pmcid(s):
    if not s:
        return ""
    m = re.search(r"PMC(\d+)", s.strip().upper())
    return f"PMC{m.group(1)}" if m else ""


def parse_linked_ids(val):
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


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def shard_num(path):
    m = re.search(r"index-(\d+)\.csv$", path.name)
    return int(m.group(1)) if m else None


def load_master_covered():
    direct_doi, direct_pmid, direct_pmcid = defaultdict(list), defaultdict(list), defaultdict(list)
    linked_doi, linked_pmid, linked_pmcid = defaultdict(list), defaultdict(list), defaultdict(list)
    with open(MASTER_CSV, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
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


def load_prior_notice_keys(feed, nums):
    keys = {}
    for n in nums:
        rel = f"data/{feed}/index-{n}.csv"
        p = REPO_ROOT / rel
        if not p.exists():
            continue
        with open(p, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if row.get("notice", "").strip() == "1":
                    keys.setdefault((row["source"].strip(), row["id"].strip()), []).append(rel)
    return keys


def check_covered(source, rec_id, doi, pmcid, master_idx, prior_direct, prior_broad):
    d = norm_doi(doi)
    pmc = norm_pmcid(pmcid)
    pm = norm_pmid(rec_id) if source == "MED" else ""
    if source == "PMC" and not pmc:
        pmc = norm_pmcid(rec_id)

    m_direct = []
    if d and d in master_idx["direct_doi"]:
        m_direct.extend(master_idx["direct_doi"][d])
    if pm and pm in master_idx["direct_pmid"]:
        m_direct.extend(master_idx["direct_pmid"][pm])
    if pmc and pmc in master_idx["direct_pmcid"]:
        m_direct.extend(master_idx["direct_pmcid"][pmc])
    if m_direct:
        return "master_direct", ";".join(sorted(set(m_direct)))

    m_linked = []
    if d and d in master_idx["linked_doi"]:
        m_linked.extend(master_idx["linked_doi"][d])
    if pm and pm in master_idx["linked_pmid"]:
        m_linked.extend(master_idx["linked_pmid"][pm])
    if pmc and pmc in master_idx["linked_pmcid"]:
        m_linked.extend(master_idx["linked_pmcid"][pmc])
    if m_linked:
        return "master_linked", ";".join(sorted(set(m_linked)))

    if (source, rec_id) in prior_direct:
        return "prior_direct_0000_0200", ";".join(sorted(set(prior_direct[(source, rec_id)])))
    if (source, rec_id) in prior_broad:
        return "prior_broad_0000_0225", ";".join(sorted(set(prior_broad[(source, rec_id)])))

    return "", ""


def main():
    parser = argparse.ArgumentParser(description="Offline notice==1 screener for broad shards 0250..0275+.")
    parser.add_argument("--broad-from", default="0250")
    parser.add_argument("--broad-to", default="0275")
    parser.add_argument("--out-dir", default="research/notices/broad-0250")
    args = parser.parse_args()

    out_dir = REPO_ROOT / args.out_dir
    scratch_dir = out_dir / "scratch" / "screen"
    out_dir.mkdir(parents=True, exist_ok=True)
    scratch_dir.mkdir(parents=True, exist_ok=True)

    master_idx = load_master_covered()
    prior_direct = load_prior_notice_keys("direct", PRIOR_DIRECT_SHARDS)
    prior_broad = load_prior_notice_keys("broad", PRIOR_BROAD_SHARDS)

    lo = int(args.broad_from)
    hi = int(args.broad_to) if args.broad_to is not None else None
    broad_dir = REPO_ROOT / "data" / "broad"
    shards = []
    for p in sorted(broad_dir.glob("index-*.csv")):
        num = shard_num(p)
        if num is None or num < lo or (hi is not None and num > hi):
            continue
        shards.append((p, num))

    sum_path = broad_dir / "summary.json"
    sum_meta = json.loads(sum_path.read_text(encoding="utf-8")) if sum_path.exists() else {}

    shard_entries = []
    notice_records = {}
    max_num = None
    total_raw_rows = 0
    total_uniq_rows = 0
    total_repeats = 0

    for p, num in shards:
        rel = str(p.relative_to(REPO_ROOT))
        max_num = num if max_num is None else max(max_num, num)
        rows = 0
        seen = set()
        n1_rows = 0
        with open(p, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                rows += 1
                key = (row["source"].strip(), row["id"].strip())
                seen.add(key)
                if row.get("notice", "").strip() == "1":
                    n1_rows += 1
                    if key not in notice_records:
                        row["_snapshot_file"] = rel
                        notice_records[key] = row
        reps = rows - len(seen)
        total_raw_rows += rows
        total_uniq_rows += len(seen)
        total_repeats += reps
        shard_entries.append({
            "path": rel,
            "shard_num": num,
            "raw_rows": rows,
            "unique_rows": len(seen),
            "intra_shard_repeats": reps,
            "notice_flag_1_rows": n1_rows,
            "sha256": sha256_file(p),
        })

    all_keys = sorted(notice_records.keys())
    covered_rows = []
    new_rows = []
    for source, rec_id in all_keys:
        rec = notice_records[(source, rec_id)]
        cov_reason, cov_ref = check_covered(
            source, rec_id, rec.get("doi", ""), rec.get("pmcid", ""),
            master_idx, prior_direct, prior_broad,
        )
        base_row = {
            "source": source,
            "record_id": rec_id,
            "doi": rec.get("doi", ""),
            "pmcid": rec.get("pmcid", ""),
            "year": rec.get("year", ""),
            "match_field": rec.get("match", ""),
            "open_access": rec.get("open_access", ""),
            "in_epmc": rec.get("in_epmc", ""),
            "snapshot_file": rec["_snapshot_file"],
            "checked_date": CHECKED_DATE,
        }
        if cov_reason:
            base_row["covered_by"] = cov_reason
            base_row["covered_ref"] = cov_ref
            covered_rows.append(base_row)
        else:
            new_rows.append(base_row)

    next_broad_from = (
        "cursor_exhausted"
        if bool(sum_meta.get("cursor_exhausted", False))
        else (f"{max_num + 25:04d}" if max_num is not None else args.broad_from)
    )

    manifest = {
        "checked_date": CHECKED_DATE,
        "cli_command": f"python3 research/notices/broad-0250/scripts/screen_broad_0250.py --broad-from {args.broad_from} --broad-to {args.broad_to}",
        "parameters": {
            "broad_from": args.broad_from,
            "broad_to": args.broad_to,
            "out_dir": args.out_dir,
        },
        "next_broad_from": next_broad_from,
        "prior_covered_sets": {
            "master_csv": "research/notices/master_notices_audit.csv",
            "prior_direct_shards": PRIOR_DIRECT_SHARDS,
            "prior_direct_notice_keys": len(prior_direct),
            "prior_broad_shards": PRIOR_BROAD_SHARDS,
            "prior_broad_notice_keys": len(prior_broad),
        },
        "broad_summary_json": {
            "query": sum_meta.get("query"),
            "first_total": sum_meta.get("first_total"),
            "last_total": sum_meta.get("last_total"),
            "unique_records": sum_meta.get("unique_records"),
            "repeated_rows": sum_meta.get("repeated_rows"),
            "cursor_exhausted": sum_meta.get("cursor_exhausted"),
            "latest_page_utc": sum_meta.get("latest_page_utc"),
            "counts": sum_meta.get("counts"),
        },
        "included_shards": shard_entries,
        "total_raw_rows": total_raw_rows,
        "total_unique_rows": total_uniq_rows,
        "total_intra_shard_repeats": total_repeats,
        "screen_counts": {
            "union_unique_notice_1": len(all_keys),
            "already_covered": len(covered_rows),
            "already_covered_by_reason": dict(Counter(r["covered_by"] for r in covered_rows)),
            "truly_new_total": len(new_rows),
            "truly_new_by_source": dict(Counter(r["source"] for r in new_rows)),
        },
    }

    cov_cols = [
        "source", "record_id", "doi", "pmcid", "year", "match_field",
        "open_access", "in_epmc", "snapshot_file", "covered_by", "covered_ref",
        "checked_date",
    ]
    new_cols = [
        "source", "record_id", "doi", "pmcid", "year", "match_field",
        "open_access", "in_epmc", "snapshot_file", "checked_date",
    ]

    cov_path = out_dir / "broad_0250_already_covered.csv"
    new_path = scratch_dir / "broad_0250_new_queue.csv"
    man_path = out_dir / "broad_0250_manifest.json"

    with open(cov_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cov_cols)
        w.writeheader()
        w.writerows(covered_rows)

    with open(new_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=new_cols)
        w.writeheader()
        w.writerows(new_rows)

    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"[broad-0250] next_broad_from={next_broad_from}")
    for e in shard_entries:
        print(f"[broad-0250] {e['path']}: raw={e['raw_rows']} uniq={e['unique_rows']} reps={e['intra_shard_repeats']} n1={e['notice_flag_1_rows']} sha256={e['sha256'][:16]}...")
    print(f"[broad-0250] union_unique_notice_1={len(all_keys)}")
    print(f"[broad-0250] already_covered={len(covered_rows)} -> {dict(Counter(r['covered_by'] for r in covered_rows))}")
    print(f"[broad-0250] truly_new={len(new_rows)} -> {dict(Counter(r['source'] for r in new_rows))}")


if __name__ == "__main__":
    main()
