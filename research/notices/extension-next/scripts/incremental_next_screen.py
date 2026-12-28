#!/usr/bin/env python3
"""Repeatable checkpoint notice-flag screener for Europe PMC index shards
beyond Phase 4 (direct >= 0175, broad >= 0200).

Deduplicates against all earlier phases:
- master_notices_audit.csv (direct + linked normalized DOI/PMID/PMCID)
- Phase 3 frozen shards (direct 0000..0075, broad 0000..0100 notice==1)
- Phase 4 extension shards (direct 0100..0150, broad 0125..0175 notice==1)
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

PHASE3_SHARDS = {
    "direct": ["0000", "0025", "0050", "0075"],
    "broad": ["0000", "0025", "0050", "0075", "0100"],
}
PHASE4_SHARDS = {
    "direct": ["0100", "0125", "0150"],
    "broad": ["0125", "0150", "0175"],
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


def count_shard_rows(path):
    rows = 0
    seen = set()
    n1 = 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            rows += 1
            seen.add((row["source"].strip(), row["id"].strip()))
            if row.get("notice", "").strip() == "1":
                n1 += 1
    return rows, len(seen), rows - len(seen), n1


def select_shards(feed, from_str, to_str, complete_only=False, summary_meta=None):
    feed_dir = REPO_ROOT / "data" / feed
    lo = int(from_str) if from_str is not None else 0
    hi = int(to_str) if to_str is not None else None
    exhausted = bool((summary_meta or {}).get("cursor_exhausted", False))
    global_repeats = int((summary_meta or {}).get("repeated_rows", 0) or 0)
    included = []
    skipped = []
    for p in sorted(feed_dir.glob("index-*.csv")):
        num = shard_num(p)
        if num is None or num < lo or (hi is not None and num > hi):
            continue
        rows, uniq, intra_rep, n1 = count_shard_rows(p)
        rel = str(p.relative_to(REPO_ROOT))
        if complete_only and not exhausted and (rows + intra_rep) < 25000:
            # Also tolerate small cross-page repeat count reported in summary.json
            if (rows + global_repeats) < 25000:
                skipped.append({
                    "path": rel,
                    "shard_num": num,
                    "rows": rows,
                    "unique_rows": uniq,
                    "intra_shard_repeats": intra_rep,
                    "notice_flag_1_rows": n1,
                    "reason": "incomplete_shard_cursor_not_exhausted",
                })
                continue
        included.append((p, num, rows, uniq, intra_rep, n1))
    return included, skipped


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


def load_shard_notice_keys(spec):
    keys = {}
    for feed, nums in spec.items():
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


def check_covered(source, rec_id, doi, pmcid, master_idx, p3_keys, p4_keys):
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

    if (source, rec_id) in p3_keys:
        return "phase3_frozen", ";".join(sorted(set(p3_keys[(source, rec_id)])))
    if (source, rec_id) in p4_keys:
        return "phase4_extension", ";".join(sorted(set(p4_keys[(source, rec_id)])))

    return "", ""


def main():
    parser = argparse.ArgumentParser(description="Repeatable checkpoint notice==1 screener beyond Phase 4.")
    parser.add_argument("--direct-from", default="0175")
    parser.add_argument("--direct-to", default=None)
    parser.add_argument("--broad-from", default="0200")
    parser.add_argument("--broad-to", default=None)
    parser.add_argument("--broad-complete-only", dest="broad_complete_only", action="store_true", default=True)
    parser.add_argument("--no-broad-complete-only", dest="broad_complete_only", action="store_false")
    parser.add_argument("--out-dir", default="research/notices/extension-next")
    args = parser.parse_args()

    out_dir = REPO_ROOT / args.out_dir
    scratch_dir = out_dir / "scratch" / "screen"
    out_dir.mkdir(parents=True, exist_ok=True)
    scratch_dir.mkdir(parents=True, exist_ok=True)

    master_idx = load_master_covered()
    p3_keys = load_shard_notice_keys(PHASE3_SHARDS)
    p4_keys = load_shard_notice_keys(PHASE4_SHARDS)

    manifest = {
        "checked_date": CHECKED_DATE,
        "parameters": {
            "direct_from": args.direct_from,
            "direct_to": args.direct_to,
            "broad_from": args.broad_from,
            "broad_to": args.broad_to,
            "broad_complete_only": args.broad_complete_only,
            "out_dir": args.out_dir,
        },
        "baseline_counts": {
            "phase3_frozen_notice_keys": len(p3_keys),
            "phase4_extension_notice_keys": len(p4_keys),
        },
        "feeds": {},
    }

    feed_notices = {"direct": {}, "broad": {}}
    next_from = {}

    for feed, lo_s, hi_s, comp_only in (
        ("direct", args.direct_from, args.direct_to, False),
        ("broad", args.broad_from, args.broad_to, args.broad_complete_only),
    ):
        sum_path = REPO_ROOT / "data" / feed / "summary.json"
        sum_meta = json.loads(sum_path.read_text(encoding="utf-8")) if sum_path.exists() else {}
        included, skipped = select_shards(feed, lo_s, hi_s, complete_only=comp_only, summary_meta=sum_meta)
        entries = []
        raw_total = 0
        seen_all = set()
        max_num = None
        for p, num, rows, uniq, intra_rep, n1 in included:
            rel = str(p.relative_to(REPO_ROOT))
            max_num = num if max_num is None else max(max_num, num)
            with open(p, newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    key = (row["source"].strip(), row["id"].strip())
                    seen_all.add(key)
                    if row.get("notice", "").strip() == "1" and key not in feed_notices[feed]:
                        row["_snapshot_file"] = rel
                        feed_notices[feed][key] = row
            raw_total += rows
            entries.append({
                "path": rel,
                "shard_num": num,
                "rows": rows,
                "unique_rows": uniq,
                "intra_shard_repeats": intra_rep,
                "notice_flag_1_rows": n1,
                "sha256": sha256_file(p),
            })

        if bool(sum_meta.get("cursor_exhausted", False)):
            next_val = "cursor_exhausted"
        elif max_num is not None:
            next_val = f"{max_num + 25:04d}"
        else:
            next_val = lo_s
        next_from[feed] = next_val

        manifest["feeds"][feed] = {
            "summary_json": {
                "query": sum_meta.get("query"),
                "first_total": sum_meta.get("first_total"),
                "last_total": sum_meta.get("last_total"),
                "unique_records": sum_meta.get("unique_records"),
                "repeated_rows": sum_meta.get("repeated_rows"),
                "cursor_exhausted": sum_meta.get("cursor_exhausted"),
                "latest_page_utc": sum_meta.get("latest_page_utc"),
                "counts": sum_meta.get("counts"),
            },
            "included_shards": entries,
            "skipped_incomplete_shards": skipped,
            "included_raw_rows": raw_total,
            "included_unique_records": len(seen_all),
            "included_unique_notice_flag_1": len(feed_notices[feed]),
        }

    manifest["next_direct_from"] = next_from["direct"]
    manifest["next_broad_from"] = next_from["broad"]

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
            source, rec_id, rep.get("doi", ""), rep.get("pmcid", ""), master_idx, p3_keys, p4_keys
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

    cov_path = out_dir / "extension_next_already_covered.csv"
    new_path = scratch_dir / "extension_next_queue.csv"
    man_path = out_dir / "extension_next_manifest.json"

    with open(cov_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cov_cols)
        w.writeheader()
        w.writerows(covered_rows)

    with open(new_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=new_cols)
        w.writeheader()
        w.writerows(new_rows)

    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"[next-screen] direct cursor_exhausted={manifest['feeds']['direct']['summary_json']['cursor_exhausted']} next_direct_from={manifest['next_direct_from']}")
    print(f"[next-screen] broad cursor_exhausted={manifest['feeds']['broad']['summary_json']['cursor_exhausted']} next_broad_from={manifest['next_broad_from']}")
    print(f"[next-screen] included direct shards: {[e['path'] for e in manifest['feeds']['direct']['included_shards']]}")
    print(f"[next-screen] included broad shards: {[e['path'] for e in manifest['feeds']['broad']['included_shards']]}")
    print(f"[next-screen] skipped incomplete broad shards: {[(s['path'], s['rows']) for s in manifest['feeds']['broad']['skipped_incomplete_shards']]}")
    print(f"[next-screen] direct={len(feed_notices['direct'])}, broad={len(feed_notices['broad'])}, union={len(all_keys)}")
    print(f"[next-screen] already_covered={len(covered_rows)} -> {dict(Counter(r['covered_by'] for r in covered_rows))}")
    print(
        f"[next-screen] truly_new={len(new_rows)} "
        f"(direct={manifest['screen_counts']['truly_new_in_direct']}, "
        f"broad_only={manifest['screen_counts']['truly_new_broad_only']}, "
        f"by_source={manifest['screen_counts']['truly_new_by_source']})"
    )


if __name__ == "__main__":
    main()
