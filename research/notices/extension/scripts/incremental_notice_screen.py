#!/usr/bin/env python3
"""Repeatable incremental notice-flag screener for Europe PMC index shards.

Loads already-covered keys from research/notices/master_notices_audit.csv
(direct and linked DOI/PMID/PMCID) plus frozen Phase 3 notice==1 shards
(data/direct/index-{0000,0025,0050,0075}.csv and
data/broad/index-{0000,0025,0050,0075,0100}.csv), then screens requested
extension shards for truly new vs already-covered notice==1 records.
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

FROZEN_SHARDS = {
    "direct": ["0000", "0025", "0050", "0075"],
    "broad": ["0000", "0025", "0050", "0075", "0100"],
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


def select_shards(feed, from_str, to_str):
    feed_dir = REPO_ROOT / "data" / feed
    lo = int(from_str) if from_str is not None else 0
    hi = int(to_str) if to_str is not None else None
    selected = []
    for p in sorted(feed_dir.glob("index-*.csv")):
        num = shard_num(p)
        if num is None:
            continue
        if num < lo:
            continue
        if hi is not None and num > hi:
            continue
        selected.append(p)
    return selected


def load_master_covered():
    direct_doi = defaultdict(list)
    direct_pmid = defaultdict(list)
    direct_pmcid = defaultdict(list)
    linked_doi = defaultdict(list)
    linked_pmid = defaultdict(list)
    linked_pmcid = defaultdict(list)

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


def load_frozen_notice_keys():
    frozen = {}
    for feed, nums in FROZEN_SHARDS.items():
        for n in nums:
            rel = f"data/{feed}/index-{n}.csv"
            p = REPO_ROOT / rel
            if not p.exists():
                continue
            with open(p, newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    if row.get("notice", "").strip() == "1":
                        key = (row["source"].strip(), row["id"].strip())
                        frozen.setdefault(key, []).append(rel)
    return frozen


def check_covered(source, rec_id, doi, pmcid, master_idx, frozen_keys):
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

    if (source, rec_id) in frozen_keys:
        return "reconciliation_frozen", ";".join(sorted(set(frozen_keys[(source, rec_id)])))

    return "", ""


def main():
    parser = argparse.ArgumentParser(description="Incremental notice==1 screener for Europe PMC shards.")
    parser.add_argument("--direct-from", default="0100")
    parser.add_argument("--direct-to", default=None)
    parser.add_argument("--broad-from", default="0125")
    parser.add_argument("--broad-to", default=None)
    parser.add_argument("--out-dir", default="research/notices/extension")
    args = parser.parse_args()

    out_dir = REPO_ROOT / args.out_dir
    scratch_dir = out_dir / "scratch" / "screen"
    out_dir.mkdir(parents=True, exist_ok=True)
    scratch_dir.mkdir(parents=True, exist_ok=True)

    master_idx = load_master_covered()
    frozen_keys = load_frozen_notice_keys()

    direct_shards = select_shards("direct", args.direct_from, args.direct_to)
    broad_shards = select_shards("broad", args.broad_from, args.broad_to)

    manifest = {
        "checked_date": CHECKED_DATE,
        "parameters": {
            "direct_from": args.direct_from,
            "direct_to": args.direct_to,
            "broad_from": args.broad_from,
            "broad_to": args.broad_to,
            "out_dir": args.out_dir,
        },
        "baseline_frozen_notice_keys": len(frozen_keys),
        "feeds": {},
    }

    feed_notices = {"direct": {}, "broad": {}}
    for feed, shards in (("direct", direct_shards), ("broad", broad_shards)):
        sum_path = REPO_ROOT / "data" / feed / "summary.json"
        sum_meta = json.loads(sum_path.read_text(encoding="utf-8")) if sum_path.exists() else {}
        shard_entries = []
        raw_total = 0
        seen_all = set()
        for p in shards:
            rel = str(p.relative_to(REPO_ROOT))
            cnt = 0
            n1 = 0
            with open(p, newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    cnt += 1
                    key = (row["source"].strip(), row["id"].strip())
                    seen_all.add(key)
                    if row.get("notice", "").strip() == "1":
                        n1 += 1
                        if key not in feed_notices[feed]:
                            row["_snapshot_file"] = rel
                            feed_notices[feed][key] = row
            raw_total += cnt
            shard_entries.append({
                "path": rel,
                "rows": cnt,
                "notice_flag_1_rows": n1,
                "sha256": sha256_file(p),
            })
        manifest["feeds"][feed] = {
            "summary_json": {
                "query": sum_meta.get("query"),
                "first_total": sum_meta.get("first_total"),
                "last_total": sum_meta.get("last_total"),
                "unique_records": sum_meta.get("unique_records"),
                "cursor_exhausted": sum_meta.get("cursor_exhausted"),
                "latest_page_utc": sum_meta.get("latest_page_utc"),
                "counts": sum_meta.get("counts"),
            },
            "selected_shards": shard_entries,
            "selected_raw_rows": raw_total,
            "selected_unique_records": len(seen_all),
            "selected_unique_notice_flag_1": len(feed_notices[feed]),
        }

    all_keys = sorted(set(feed_notices["direct"].keys()) | set(feed_notices["broad"].keys()))
    covered_rows = []
    new_rows = []

    for source, rec_id in all_keys:
        d_rec = feed_notices["direct"].get((source, rec_id))
        b_rec = feed_notices["broad"].get((source, rec_id))
        rep = d_rec or b_rec
        in_d = d_rec is not None
        in_b = b_rec is not None
        if in_d and in_b:
            fp = "direct_and_broad"
        elif in_d:
            fp = "direct_only"
        else:
            fp = "broad_only"

        cov_reason, cov_ref = check_covered(
            source, rec_id, rep.get("doi", ""), rep.get("pmcid", ""), master_idx, frozen_keys
        )
        base_row = {
            "source": source,
            "record_id": rec_id,
            "doi": rep.get("doi", ""),
            "pmcid": rep.get("pmcid", ""),
            "year": rep.get("year", ""),
            "match_field": rep.get("match", ""),
            "open_access": rep.get("open_access", ""),
            "in_epmc": rep.get("in_epmc", ""),
            "feed_presence": fp,
            "snapshot_file": d_rec["_snapshot_file"] if in_d else b_rec["_snapshot_file"],
            "direct_snapshot_file": d_rec["_snapshot_file"] if in_d else "",
            "broad_snapshot_file": b_rec["_snapshot_file"] if in_b else "",
            "checked_date": CHECKED_DATE,
        }
        if cov_reason:
            base_row["covered_by"] = cov_reason
            base_row["covered_ref"] = cov_ref
            covered_rows.append(base_row)
        else:
            new_rows.append(base_row)

    manifest["screen_counts"] = {
        "direct_unique_notice_1": len(feed_notices["direct"]),
        "broad_unique_notice_1": len(feed_notices["broad"]),
        "union_unique_notice_1": len(all_keys),
        "already_covered": len(covered_rows),
        "already_covered_by_reason": dict(Counter(r["covered_by"] for r in covered_rows)),
        "truly_new_total": len(new_rows),
        "truly_new_in_direct": sum(1 for r in new_rows if r["feed_presence"] in ("direct_only", "direct_and_broad")),
        "truly_new_broad_only": sum(1 for r in new_rows if r["feed_presence"] == "broad_only"),
        "truly_new_by_source": dict(Counter(r["source"] for r in new_rows)),
    }

    cov_cols = [
        "source", "record_id", "doi", "pmcid", "year", "match_field",
        "open_access", "in_epmc", "feed_presence", "snapshot_file",
        "direct_snapshot_file", "broad_snapshot_file", "covered_by", "covered_ref",
        "checked_date",
    ]
    new_cols = [
        "source", "record_id", "doi", "pmcid", "year", "match_field",
        "open_access", "in_epmc", "feed_presence", "snapshot_file",
        "direct_snapshot_file", "broad_snapshot_file", "checked_date",
    ]

    cov_path = out_dir / "extension_already_covered.csv"
    new_path = scratch_dir / "extension_new_queue.csv"
    man_path = out_dir / "extension_snapshot_manifest.json"

    with open(cov_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cov_cols)
        w.writeheader()
        w.writerows(covered_rows)

    with open(new_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=new_cols)
        w.writeheader()
        w.writerows(new_rows)

    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"[screen] Direct unique notice==1: {len(feed_notices['direct'])}")
    print(f"[screen] Broad unique notice==1: {len(feed_notices['broad'])}")
    print(f"[screen] Union unique notice==1: {len(all_keys)}")
    print(f"[screen] Already covered: {len(covered_rows)} -> {dict(Counter(r['covered_by'] for r in covered_rows))}")
    print(
        f"[screen] Truly new: {len(new_rows)} "
        f"(direct={manifest['screen_counts']['truly_new_in_direct']}, "
        f"broad_only={manifest['screen_counts']['truly_new_broad_only']}, "
        f"by_source={manifest['screen_counts']['truly_new_by_source']})"
    )
    print(f"[screen] Wrote {cov_path.relative_to(REPO_ROOT)}")
    print(f"[screen] Wrote {man_path.relative_to(REPO_ROOT)}")
    print(f"[screen] Wrote {new_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
