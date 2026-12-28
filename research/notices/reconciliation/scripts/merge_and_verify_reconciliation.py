#!/usr/bin/env python3
"""Validate Phase 3 snapshot reconciliation CSVs and build master & true-omission tables."""

import argparse
import collections
import csv
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
RECON_DIR = REPO_ROOT / "research" / "notices" / "reconciliation"
OUT_MASTER = RECON_DIR / "reconciliation_master.csv"
OUT_OMISSIONS = RECON_DIR / "true_omissions_audited.csv"
OUT_JSON = RECON_DIR / "scratch" / "reconciliation_summary.json"

RECON_COLS = [
    "recon_id",
    "feed_presence",
    "snapshot_file",
    "source",
    "record_id",
    "doi",
    "pmcid",
    "year",
    "match_field",
    "notice_flag",
    "open_access",
    "in_epmc",
    "title",
    "journal",
    "pub_types",
    "reconciliation_status",
    "notice_subtype",
    "asthma_relevance",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "evidence_summary",
    "ordinary_explanation",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
    "query_endpoint",
]

VALID_RECON_STATUS = {
    "true_omission_retraction",
    "true_omission_eoc",
    "true_omission_retraction_notice",
    "true_omission_substantive_erratum",
    "true_omission_minor_erratum",
    "true_omission_preprint_withdrawal_or_notice",
    "linked_or_duplicate_of_master",
    "false_positive_notice_flag",
    "access_limited_unresolved",
}

TRUE_OMISSION_STATUSES = {
    "true_omission_retraction",
    "true_omission_eoc",
    "true_omission_retraction_notice",
    "true_omission_substantive_erratum",
    "true_omission_minor_erratum",
    "true_omission_preprint_withdrawal_or_notice",
}

SLICE_SPECS = [
    ("direct_unmatched", "direct_unmatched_audit.csv", 121),
    ("broad_only_part1", "broad_only_part1_audit.csv", 134),
    ("broad_only_part2", "broad_only_part2_audit.csv", None),  # 133 or 142 depending on frozen index-0100 row count
]


def validate_unmatched_csv(label, filename, exp_count):
    path = RECON_DIR / filename
    rep = {
        "slice": label,
        "file": filename,
        "exists": path.exists(),
        "row_count": 0,
        "errors": [],
        "warnings": [],
        "status_counts": {},
        "relevance_counts": {},
        "direct_asthma_omissions": [],
    }
    if not path.exists():
        rep["errors"].append(f"Missing file: {path}")
        return rep, []

    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        if cols != RECON_COLS:
            miss = [c for c in RECON_COLS if c not in cols]
            extra = [c for c in cols if c not in RECON_COLS]
            rep["errors"].append(f"Column mismatch: missing={miss}, extra={extra}")
        rows = list(reader)

    rep["row_count"] = len(rows)
    if exp_count is not None and len(rows) != exp_count:
        rep["errors"].append(f"Row count {len(rows)} != expected {exp_count}")

    seen_key = collections.Counter()
    seen_rid = collections.Counter()
    st_cnt = collections.Counter()
    rel_cnt = collections.Counter()

    for i, r in enumerate(rows, 1):
        rid = (r.get("recon_id") or "").strip()
        seen_rid[rid] += 1
        key = ((r.get("source") or "").strip(), (r.get("record_id") or "").strip())
        seen_key[key] += 1

        st = (r.get("reconciliation_status") or "").strip()
        if st not in VALID_RECON_STATUS:
            rep["errors"].append(f"row {i} ({rid}): invalid reconciliation_status '{st}'")
        st_cnt[st] += 1

        rel = (r.get("asthma_relevance") or "").strip()
        rel_cnt[rel] += 1

        if not (r.get("checked_date") or "").strip():
            rep["errors"].append(f"row {i} ({rid}): empty checked_date")
        if not (r.get("evidence_summary") or "").strip():
            rep["warnings"].append(f"row {i} ({rid}): empty evidence_summary")
        if st in TRUE_OMISSION_STATUSES and rel == "direct_asthma":
            rep["direct_asthma_omissions"].append({
                "recon_id": rid,
                "source": key[0],
                "record_id": key[1],
                "doi": r.get("doi", ""),
                "year": r.get("year", ""),
                "status": st,
                "title": (r.get("title") or "")[:90],
            })

    dups = [k for k, c in seen_key.items() if c > 1]
    if dups:
        rep["errors"].append(f"Duplicate (source, record_id) keys: {dups[:10]}")
    dup_rids = [k for k, c in seen_rid.items() if k and c > 1]
    if dup_rids:
        rep["errors"].append(f"Duplicate recon_id: {dup_rids[:10]}")

    rep["status_counts"] = dict(st_cnt.most_common())
    rep["relevance_counts"] = dict(rel_cnt.most_common())
    return rep, rows


def validate_auxiliary_tables():
    reports = []
    checks = [
        ("matched_notice_reconciliation", RECON_DIR / "matched_notice_reconciliation.csv"),
        ("master_reverse_coverage", RECON_DIR / "master_reverse_coverage.csv"),
        ("notice_zero_master_audit", RECON_DIR / "notice_zero_master_audit.csv"),
    ]
    for label, path in checks:
        rep = {"table": label, "exists": path.exists(), "row_count": 0, "errors": []}
        if not path.exists():
            rep["errors"].append(f"Missing file: {path}")
        else:
            with open(path, newline="", encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
            rep["row_count"] = len(rows)
            if label == "master_reverse_coverage" and len(rows) != 747:
                rep["errors"].append(f"Expected 747 master rows, got {len(rows)}")
        reports.append(rep)
    return reports


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slices", nargs="*", help="Filter slices: direct_unmatched broad_only_part1 broad_only_part2")
    p.add_argument("--merge", action="store_true")
    args = p.parse_args()

    wanted = set(args.slices) if args.slices else {s[0] for s in SLICE_SPECS}
    reps = []
    merged_rows = []
    total_errors = 0

    for label, fn, exp in SLICE_SPECS:
        if label not in wanted:
            continue
        rep, rows = validate_unmatched_csv(label, fn, exp)
        st = "PASS" if not rep["errors"] else "FAIL"
        print(f"\n[{st}] {label}: rows={rep['row_count']}, errors={len(rep['errors'])}, warnings={len(rep['warnings'])}")
        for e in rep["errors"][:15]:
            print(f"  ERROR: {e}")
        for w in rep["warnings"][:10]:
            print(f"  WARN:  {w}")
        if rep["status_counts"]:
            print("  Status:   ", rep["status_counts"])
        if rep["relevance_counts"]:
            print("  Relevance:", rep["relevance_counts"])
        if rep["direct_asthma_omissions"]:
            print(f"  direct_asthma true omissions ({len(rep['direct_asthma_omissions'])}):")
            for x in rep["direct_asthma_omissions"][:15]:
                print(f"    {x['recon_id']} {x['source']}:{x['record_id']} {x['status']} yr={x['year']} | {x['title']}")
        reps.append(rep)
        total_errors += len(rep["errors"])
        for r in rows:
            nr = dict(r)
            nr["audit_slice"] = label
            merged_rows.append(nr)

    aux = validate_auxiliary_tables()
    if not args.slices:
        for a in aux:
            st = "PASS" if not a["errors"] else "FAIL"
            print(f"[{st}] aux:{a['table']} rows={a['row_count']} errors={len(a['errors'])}")
            total_errors += len(a["errors"])

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    if args.merge:
        if total_errors > 0:
            print(f"\nREFUSING merge: {total_errors} error(s) remain.", file=sys.stderr)
            with open(OUT_JSON, "w", encoding="utf-8") as f:
                json.dump({"status": "FAIL", "total_errors": total_errors, "slices": reps, "auxiliary": aux}, f, indent=2)
            return 1

        # Deduplicate across slices by (source, record_id)
        dedup = []
        seen = {}
        dups = []
        for r in merged_rows:
            k = (r["source"].strip(), r["record_id"].strip())
            if k in seen:
                dups.append({"key": k, "kept": seen[k], "dropped": r["recon_id"]})
                continue
            seen[k] = r["recon_id"]
            dedup.append(r)

        out_cols = RECON_COLS + ["audit_slice"]
        with open(OUT_MASTER, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            for r in dedup:
                w.writerow({c: r.get(c, "") for c in out_cols})

        omissions = [r for r in dedup if r["reconciliation_status"] in TRUE_OMISSION_STATUSES]
        with open(OUT_OMISSIONS, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            for r in omissions:
                w.writerow({c: r.get(c, "") for c in out_cols})

        stats = {
            "total_unmatched_raw": len(merged_rows),
            "total_unmatched_dedup": len(dedup),
            "cross_slice_dups_dropped": dups,
            "by_slice": dict(collections.Counter(r["audit_slice"] for r in dedup)),
            "by_status": dict(collections.Counter(r["reconciliation_status"] for r in dedup).most_common()),
            "by_relevance": dict(collections.Counter(r["asthma_relevance"] for r in dedup).most_common()),
            "by_status_and_relevance": dict(
                collections.Counter(f"{r['reconciliation_status']}|{r['asthma_relevance']}" for r in dedup).most_common()
            ),
            "true_omissions_total": len(omissions),
            "true_omissions_by_status": dict(collections.Counter(r["reconciliation_status"] for r in omissions).most_common()),
            "true_omissions_by_relevance": dict(collections.Counter(r["asthma_relevance"] for r in omissions).most_common()),
            "true_omissions_direct_asthma": [
                {
                    "recon_id": r["recon_id"],
                    "slice": r["audit_slice"],
                    "source": r["source"],
                    "record_id": r["record_id"],
                    "doi": r["doi"],
                    "year": r["year"],
                    "status": r["reconciliation_status"],
                    "title": r["title"],
                }
                for r in omissions
                if r["asthma_relevance"] == "direct_asthma"
            ],
        }
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump({"status": "PASS", "total_errors": 0, "stats": stats, "slices": reps, "auxiliary": aux}, f, indent=2)
        print(f"\nWrote {OUT_MASTER} ({len(dedup)} rows), {OUT_OMISSIONS} ({len(omissions)} rows), {OUT_JSON}")
    else:
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump({"status": "PASS" if total_errors == 0 else "FAIL", "total_errors": total_errors, "slices": reps, "auxiliary": aux}, f, indent=2)
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
