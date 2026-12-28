#!/usr/bin/env python3
"""Validate Phase 5 extension-next notice audit slices and merge master tables."""

import argparse
import collections
import csv
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
EXT_DIR = REPO_ROOT / "research" / "notices" / "extension-next"
OUT_ALL = EXT_DIR / "extension_next_dispositions.csv"
OUT_GENUINE = EXT_DIR / "extension_next_genuine_missed.csv"
OUT_JSON = EXT_DIR / "scratch" / "extension_next_summary.json"

COLS = [
    "ext_next_id",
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
    "consequential_dose_or_outcome_error",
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
VALID_DOSE_OUT = {
    "dose_reporting_error",
    "primary_outcome_error",
    "both_dose_and_outcome_error",
    "other_substantive_data_or_figure",
    "none_or_minor",
    "not_applicable_or_unknown",
}

SLICE_SPECS = [
    ("direct_0175", "ext_next_direct_0175.csv", 38),
    ("direct_0200", "ext_next_direct_0200.csv", 30),
    ("broad_0200_p1", "ext_next_broad_0200_p1.csv", 50),
    ("broad_0200_p2", "ext_next_broad_0200_p2.csv", 49),
    ("broad_0225_p1", "ext_next_broad_0225_p1.csv", 57),
    ("broad_0225_p2", "ext_next_broad_0225_p2.csv", 56),
]

SHARDS = [
    "data/direct/index-0175.csv",
    "data/direct/index-0200.csv",
    "data/broad/index-0200.csv",
    "data/broad/index-0225.csv",
]


def load_shard_notice_keys():
    keys = set()
    frozen = json.loads((EXT_DIR / "extension_next_manifest.json").read_text())
    hashes = {row["path"]: row["sha256"] for feed in frozen["feeds"].values()
              for row in feed["included_shards"]}
    manifest = []
    for rel in SHARDS:
        p = REPO_ROOT / rel
        raw = p.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        if hashes.get(rel) != sha:
            raise ValueError(f"Shard changed since screening: {rel}")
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
        "disp_counts": {},
        "subtype_counts": {},
        "rel_counts": {},
        "dose_out_counts": {},
        "direct_genuine": [],
        "dose_or_outcome_hits": [],
    }
    if not path.exists():
        rep["errors"].append(f"Missing file: {path}")
        return rep, []

    with path.open(newline="", encoding="utf-8-sig") as f:
        rdr = csv.DictReader(f)
        if (rdr.fieldnames or []) != COLS:
            miss = [c for c in COLS if c not in (rdr.fieldnames or [])]
            extra = [c for c in (rdr.fieldnames or []) if c not in COLS]
            rep["errors"].append(f"Column mismatch: missing={miss}, extra={extra}")
        rows = list(rdr)

    rep["row_count"] = len(rows)
    if len(rows) != exp_count:
        rep["errors"].append(f"Row count {len(rows)} != expected {exp_count}")

    seen = collections.Counter()
    dc, sc, rc, doc = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    for i, r in enumerate(rows, 1):
        eid = (r.get("ext_next_id") or "").strip()
        k = ((r.get("source") or "").strip(), (r.get("record_id") or "").strip())
        seen[k] += 1
        d = (r.get("disposition_group") or "").strip()
        s = (r.get("notice_subtype") or "").strip()
        rel = (r.get("asthma_relevance") or "").strip()
        do = (r.get("consequential_dose_or_outcome_error") or "").strip()
        if d not in VALID_DISP:
            rep["errors"].append(f"row {i} ({eid}): invalid disposition_group '{d}'")
        if s not in VALID_SUBTYPE:
            rep["errors"].append(f"row {i} ({eid}): invalid notice_subtype '{s}'")
        if rel not in VALID_REL:
            rep["errors"].append(f"row {i} ({eid}): invalid asthma_relevance '{rel}'")
        if do not in VALID_DOSE_OUT:
            rep["errors"].append(f"row {i} ({eid}): invalid consequential_dose_or_outcome_error '{do}'")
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
        doc[do] += 1
        if d == "genuine_previously_missed_action" and rel == "direct_asthma":
            rep["direct_genuine"].append((eid, k[0], k[1], s, do, r.get("doi", ""), (r.get("title") or "")[:70]))
        if do in ("dose_reporting_error", "primary_outcome_error", "both_dose_and_outcome_error"):
            rep["dose_or_outcome_hits"].append((eid, k[0], k[1], s, rel, do, r.get("doi", ""), cs[:100]))

    dups = [k for k, c in seen.items() if c > 1]
    if dups:
        rep["errors"].append(f"Duplicate keys: {dups[:10]}")

    rep["disp_counts"] = dict(dc.most_common())
    rep["subtype_counts"] = dict(sc.most_common())
    rep["rel_counts"] = dict(rc.most_common())
    rep["dose_out_counts"] = dict(doc.most_common())
    return rep, rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slices", nargs="*")
    p.add_argument("--merge", action="store_true")
    args = p.parse_args()

    wanted = set(args.slices) if args.slices else {s[0] for s in SLICE_SPECS}
    reps, merged, total_errors = [], [], 0

    for label, fn, cnt in SLICE_SPECS:
        if label not in wanted:
            continue
        rep, rows = validate_slice(label, fn, cnt)
        st = "PASS" if not rep["errors"] else "FAIL"
        print(f"\n[{st}] {label}: rows={rep['row_count']}, errors={len(rep['errors'])}")
        for e in rep["errors"][:15]:
            print(f"  ERROR: {e}")
        print("  Disp:     ", rep["disp_counts"])
        print("  Subtype:  ", rep["subtype_counts"])
        print("  Rel:      ", rep["rel_counts"])
        print("  Dose/Out: ", rep["dose_out_counts"])
        if rep["direct_genuine"]:
            print(f"  direct_asthma genuine ({len(rep['direct_genuine'])}):")
            for x in rep["direct_genuine"]:
                print("   ", x)
        if rep["dose_or_outcome_hits"]:
            print(f"  DOSE/OUTCOME HITS ({len(rep['dose_or_outcome_hits'])}):")
            for x in rep["dose_or_outcome_hits"]:
                print("   ", x)
        reps.append(rep)
        total_errors += len(rep["errors"])
        for r in rows:
            nr = dict(r)
            nr["audit_slice"] = label
            merged.append(nr)

    closure = {}
    if not args.slices:
        cov_path = EXT_DIR / "extension_next_already_covered.csv"
        if not cov_path.exists():
            print(f"\n[FAIL] Missing {cov_path}")
            total_errors += 1
        else:
            with cov_path.open(newline="", encoding="utf-8-sig") as f:
                cov_rows = list(csv.DictReader(f))
            cov_keys = {(r["source"].strip(), r["record_id"].strip()) for r in cov_rows}
            new_keys = {(r["source"].strip(), r["record_id"].strip()) for r in merged}
            overlap_cn = cov_keys & new_keys
            overlap_details = [
                {"ext_next_id": r["ext_next_id"], "source": r["source"], "record_id": r["record_id"], "slice": r["audit_slice"]}
                for r in merged
                if (r["source"].strip(), r["record_id"].strip()) in overlap_cn
            ]
            merged_new = [r for r in merged if (r["source"].strip(), r["record_id"].strip()) not in overlap_cn]
            truly_new_keys = {(r["source"].strip(), r["record_id"].strip()) for r in merged_new}
            disk_keys, manifest = load_shard_notice_keys()
            union_keys = cov_keys | truly_new_keys
            missing = sorted(disk_keys - union_keys)
            extra = sorted(union_keys - disk_keys)
            ok = (not missing and not extra and not overlap_cn and len(cov_keys) == len(cov_rows) and len(merged_new) == len(truly_new_keys))
            closure = {
                "already_covered_rows": len(cov_rows),
                "already_covered_unique": len(cov_keys),
                "raw_slice_rows": len(merged),
                "overlap_excluded": overlap_details,
                "truly_new_unique": len(truly_new_keys),
                "disk_4_shard_unique_notice1": len(disk_keys),
                "missing": len(missing),
                "extra": len(extra),
                "manifest": manifest,
            }
            print(f"\n[{'PASS' if ok else 'FAIL'}] SET CLOSURE: disk={len(disk_keys)} | covered={len(cov_keys)} + truly_new={len(truly_new_keys)} (raw={len(merged)}, overlap_excluded={len(overlap_cn)}) | missing={len(missing)} | extra={len(extra)}")
            if not ok:
                total_errors += 1
                if missing:
                    print("  MISSING sample:", missing[:10])
                if extra:
                    print("  EXTRA sample:", extra[:10])
            merged = merged_new

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    if args.merge:
        if total_errors > 0:
            print(f"\nREFUSING merge: {total_errors} error(s) remain.", file=sys.stderr)
            return 1
        out_cols = COLS + ["audit_slice"]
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
            "by_dose_out": dict(collections.Counter(r["consequential_dose_or_outcome_error"] for r in merged).most_common()),
            "genuine_by_subtype": dict(collections.Counter(r["notice_subtype"] for r in genuine).most_common()),
            "genuine_by_rel": dict(collections.Counter(r["asthma_relevance"] for r in genuine).most_common()),
            "genuine_by_dose_out": dict(collections.Counter(r["consequential_dose_or_outcome_error"] for r in genuine).most_common()),
        }
        OUT_JSON.write_text(json.dumps({"status": "PASS", "closure": closure, "stats": stats, "slices": reps}, indent=2), encoding="utf-8")
        print(f"\nWrote {OUT_ALL} ({len(merged)} rows), {OUT_GENUINE} ({len(genuine)} rows), {OUT_JSON}")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
