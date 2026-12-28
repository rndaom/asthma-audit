#!/usr/bin/env python3
"""Validate Phase 4 extension notice audit slices and merge master extension tables."""

import argparse
import collections
import csv
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
EXT_DIR = REPO_ROOT / "research" / "notices" / "extension"
OUT_ALL = EXT_DIR / "extension_dispositions.csv"
OUT_GENUINE = EXT_DIR / "extension_genuine_missed.csv"
OUT_JSON = EXT_DIR / "scratch" / "extension_summary.json"

EXT_COLS = [
    "ext_id",
    "feed_presence",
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
    "asthma_relevance",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
    "ordinary_explanation",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
    "query_endpoint",
]

VALID_DISP = {
    "genuine_previously_missed_action",
    "false_positive_notice_flag",
    "linked_or_duplicate_of_covered",
    "unknown_or_access_limited",
}
VALID_SUBTYPE = {
    "retraction",
    "eoc",
    "retraction_notice",
    "substantive_erratum",
    "minor_erratum",
    "preprint_withdrawal_or_notice",
    "patent_or_non_notice",
    "not_a_notice",
    "unknown_erratum_or_notice",
}
VALID_REL = {
    "direct_asthma",
    "adjacent_respiratory_or_allergy",
    "incidental_mention",
    "non_asthma_broad_hit",
    "unknown_or_unverified",
}

SLICE_SPECS = [
    ("direct_new", "ext_direct_audit.csv", 79),
    ("broad_p1", "ext_broad_part1_audit.csv", 67),
    ("broad_p2", "ext_broad_part2_audit.csv", 67),
    ("broad_p3", "ext_broad_part3_audit.csv", 66),
]

NEW_SHARDS = [
    "data/direct/index-0100.csv",
    "data/direct/index-0125.csv",
    "data/direct/index-0150.csv",
    "data/broad/index-0125.csv",
    "data/broad/index-0150.csv",
    "data/broad/index-0175.csv",
]


def load_shard_notice_keys():
    keys = set()
    manifest = []
    for rel in NEW_SHARDS:
        p = REPO_ROOT / rel
        raw = p.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        nrows = 0
        n1 = 0
        with p.open(newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                nrows += 1
                if str(r.get("notice", "")).strip() == "1":
                    n1 += 1
                    keys.add((r["source"].strip(), r["id"].strip()))
        manifest.append({"path": rel, "rows": nrows, "notice_1": n1, "sha256_12": sha[:12]})
    return keys, manifest


def validate_slice(label, filename, exp_count):
    path = EXT_DIR / filename
    rep = {
        "slice": label,
        "file": filename,
        "row_count": 0,
        "errors": [],
        "warnings": [],
        "disp_counts": {},
        "subtype_counts": {},
        "rel_counts": {},
        "direct_genuine": [],
        "high_severity_genuine": [],
    }
    if not path.exists():
        rep["errors"].append(f"Missing file: {path}")
        return rep, []

    with path.open(newline="", encoding="utf-8-sig") as f:
        rdr = csv.DictReader(f)
        if (rdr.fieldnames or []) != EXT_COLS:
            miss = [c for c in EXT_COLS if c not in (rdr.fieldnames or [])]
            extra = [c for c in (rdr.fieldnames or []) if c not in EXT_COLS]
            rep["errors"].append(f"Column mismatch: missing={miss}, extra={extra}")
        rows = list(rdr)

    rep["row_count"] = len(rows)
    if len(rows) != exp_count:
        rep["errors"].append(f"Row count {len(rows)} != expected {exp_count}")

    seen_keys = collections.Counter()
    dc, sc, rc = collections.Counter(), collections.Counter(), collections.Counter()
    for i, r in enumerate(rows, 1):
        eid = (r.get("ext_id") or "").strip()
        k = ((r.get("source") or "").strip(), (r.get("record_id") or "").strip())
        seen_keys[k] += 1
        d = (r.get("disposition_group") or "").strip()
        s = (r.get("notice_subtype") or "").strip()
        rel = (r.get("asthma_relevance") or "").strip()
        if d not in VALID_DISP:
            rep["errors"].append(f"row {i} ({eid}): invalid disposition_group '{d}'")
        if s not in VALID_SUBTYPE:
            rep["errors"].append(f"row {i} ({eid}): invalid notice_subtype '{s}'")
        if rel not in VALID_REL:
            rep["errors"].append(f"row {i} ({eid}): invalid asthma_relevance '{rel}'")
        cs = (r.get("concise_summary") or "").strip()
        if not cs:
            rep["errors"].append(f"row {i} ({eid}): empty concise_summary")
        elif len(cs) > 160:
            rep["errors"].append(f"row {i} ({eid}): concise_summary len={len(cs)} > 160")
        if not (r.get("checked_date") or "").strip():
            rep["errors"].append(f"row {i} ({eid}): empty checked_date")
        dc[d] += 1
        sc[s] += 1
        rc[rel] += 1
        if d == "genuine_previously_missed_action" and rel == "direct_asthma":
            rep["direct_genuine"].append((eid, k[0], k[1], s, r.get("doi", ""), (r.get("title") or "")[:75]))
        if d == "genuine_previously_missed_action" and s in ("retraction", "eoc", "retraction_notice"):
            rep["high_severity_genuine"].append((eid, k[0], k[1], s, rel, r.get("doi", ""), (r.get("title") or "")[:70]))

    dups = [k for k, c in seen_keys.items() if c > 1]
    if dups:
        rep["errors"].append(f"Duplicate (source, record_id) keys: {dups[:10]}")

    rep["disp_counts"] = dict(dc.most_common())
    rep["subtype_counts"] = dict(sc.most_common())
    rep["rel_counts"] = dict(rc.most_common())
    return rep, rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slices", nargs="*")
    p.add_argument("--merge", action="store_true")
    args = p.parse_args()

    wanted = set(args.slices) if args.slices else {s[0] for s in SLICE_SPECS}
    reps = []
    merged = []
    total_errors = 0

    for label, fn, cnt in SLICE_SPECS:
        if label not in wanted:
            continue
        rep, rows = validate_slice(label, fn, cnt)
        st = "PASS" if not rep["errors"] else "FAIL"
        print(f"\n[{st}] {label}: rows={rep['row_count']}, errors={len(rep['errors'])}, warnings={len(rep['warnings'])}")
        for e in rep["errors"][:15]:
            print(f"  ERROR: {e}")
        print("  Disp:    ", rep["disp_counts"])
        print("  Subtype: ", rep["subtype_counts"])
        print("  Rel:     ", rep["rel_counts"])
        if rep["direct_genuine"]:
            print(f"  direct_asthma genuine ({len(rep['direct_genuine'])}):")
            for x in rep["direct_genuine"]:
                print("   ", x)
        if rep["high_severity_genuine"]:
            print(f"  retraction/eoc/notice genuine ({len(rep['high_severity_genuine'])}):")
            for x in rep["high_severity_genuine"]:
                print("   ", x)
        reps.append(rep)
        total_errors += len(rep["errors"])
        for r in rows:
            nr = dict(r)
            nr["audit_slice"] = label
            merged.append(nr)

    closure = {}
    if not args.slices:
        cov_path = EXT_DIR / "extension_already_covered.csv"
        if not cov_path.exists():
            print(f"\n[FAIL] Missing {cov_path}")
            total_errors += 1
        else:
            with cov_path.open(newline="", encoding="utf-8-sig") as f:
                cov_rows = list(csv.DictReader(f))
            cov_keys = {(r["source"].strip(), r["record_id"].strip()) for r in cov_rows}
            # Exclude any rows already present in extension_already_covered.csv (e.g. master_linked notices)
            new_keys = {(r["source"].strip(), r["record_id"].strip()) for r in merged}
            overlap_cn = cov_keys & new_keys
            overlap_details = [
                {
                    "source": r["source"].strip(),
                    "record_id": r["record_id"].strip(),
                    "ext_id": r["ext_id"],
                    "slice": r["audit_slice"],
                    "target_or_related_id": r.get("target_or_related_id", ""),
                    "original_disp": r["disposition_group"],
                }
                for r in merged
                if (r["source"].strip(), r["record_id"].strip()) in overlap_cn
            ]
            merged_truly_new = [
                r for r in merged if (r["source"].strip(), r["record_id"].strip()) not in overlap_cn
            ]
            truly_new_keys = {(r["source"].strip(), r["record_id"].strip()) for r in merged_truly_new}
            disk_keys, manifest = load_shard_notice_keys()
            union_keys = cov_keys | truly_new_keys
            missing = sorted(disk_keys - union_keys)
            extra = sorted(union_keys - disk_keys)
            closure = {
                "already_covered_rows": len(cov_rows),
                "already_covered_unique": len(cov_keys),
                "raw_slice_rows": len(merged),
                "excluded_overlap_with_already_covered": overlap_details,
                "truly_new_merged_rows": len(merged_truly_new),
                "truly_new_unique": len(truly_new_keys),
                "disk_6_shard_unique_notice1": len(disk_keys),
                "missing_from_audit": len(missing),
                "extra_in_audit": len(extra),
                "manifest": manifest,
            }
            ok = (not missing and not extra and len(merged_truly_new) == len(truly_new_keys))
            print(f"\n[{'PASS' if ok else 'FAIL'}] SET CLOSURE: disk={len(disk_keys)} | covered={len(cov_keys)} + truly_new={len(truly_new_keys)} (raw={len(merged)}, overlap_excluded={len(overlap_cn)}) | missing={len(missing)} | extra={len(extra)}")
            if overlap_details:
                print("  Excluded master_linked overlaps:", [(x['ext_id'], x['source']+':'+x['record_id'], x['target_or_related_id']) for x in overlap_details])
            if not ok:
                total_errors += 1
                if missing:
                    print("  MISSING sample:", missing[:10])
                if extra:
                    print("  EXTRA sample:", extra[:10])
            merged = merged_truly_new

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    if args.merge:
        if total_errors > 0:
            print(f"\nREFUSING merge: {total_errors} error(s) remain.", file=sys.stderr)
            return 1
        out_cols = EXT_COLS + ["audit_slice"]
        with OUT_ALL.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(merged)
        genuine = [r for r in merged if r["disposition_group"] == "genuine_previously_missed_action"]
        with OUT_GENUINE.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(genuine)
        stats = {
            "new_total": len(merged),
            "genuine_total": len(genuine),
            "by_slice": dict(collections.Counter(r["audit_slice"] for r in merged)),
            "by_disp": dict(collections.Counter(r["disposition_group"] for r in merged).most_common()),
            "by_subtype": dict(collections.Counter(r["notice_subtype"] for r in merged).most_common()),
            "by_rel": dict(collections.Counter(r["asthma_relevance"] for r in merged).most_common()),
            "genuine_by_subtype": dict(collections.Counter(r["notice_subtype"] for r in genuine).most_common()),
            "genuine_by_rel": dict(collections.Counter(r["asthma_relevance"] for r in genuine).most_common()),
            "genuine_by_subtype_and_rel": dict(
                collections.Counter(f"{r['notice_subtype']}|{r['asthma_relevance']}" for r in genuine).most_common()
            ),
        }
        OUT_JSON.write_text(json.dumps({"status": "PASS", "closure": closure, "stats": stats, "slices": reps}, indent=2), encoding="utf-8")
        print(f"\nWrote {OUT_ALL} ({len(merged)} rows), {OUT_GENUINE} ({len(genuine)} rows), {OUT_JSON}")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
