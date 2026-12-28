#!/usr/bin/env python3
"""Validate Phase 6 historical scan recovery slices and merge historical_recovery.csv."""

import argparse
import collections
import csv
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
HIST_DIR = REPO_ROOT / "research" / "notices" / "historical"
OUT_CSV = HIST_DIR / "historical_recovery.csv"
OUT_JSON = HIST_DIR / "scratch" / "historical_summary.json"

COLS = [
    "hist_id",
    "phase5_ext_next_id",
    "phase5_shard",
    "source",
    "record_id",
    "pmcid",
    "doi",
    "year",
    "journal",
    "title",
    "previous_disposition_group",
    "previous_notice_subtype",
    "recovery_status",
    "verified_disposition_group",
    "verified_notice_subtype",
    "classification_changed",
    "asthma_relevance",
    "consequential_dose_or_outcome_error",
    "source_pdf_or_page_url",
    "exact_page_and_locus",
    "ocr_or_extraction_method",
    "concise_correction_summary",
    "ordinary_explanation",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
]

VALID_RECOVERY = {
    "recovered_full_text_verified",
    "recovered_partial_or_snippet",
    "paywalled_or_restricted_unavailable",
}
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
VALID_DOSE_OUT = {
    "dose_reporting_error",
    "primary_outcome_error",
    "both_dose_and_outcome_error",
    "other_substantive_data_or_figure",
    "none_or_minor",
    "not_applicable_or_unknown",
}

EXPECTED_IDS = {
    "EXTND-002", "EXTND-020", "EXTND-021", "EXTND-022", "EXTND-023",
    "EXTND-024", "EXTND-025", "EXTND-026", "EXTND-027", "EXTND-028",
    "EXTND-029", "EXTND-030", "EXTND-031", "EXTND-032", "EXTND-033",
    "EXTND-034", "EXTND-035", "EXTND-036", "EXTND-037", "EXTND-038",
    "EXN-D200-07", "EXN-D200-08", "EXN-D200-09", "EXN-D200-13", "EXN-D200-14",
    "EXN-D200-15", "EXN-D200-16", "EXN-D200-17", "EXN-D200-18", "EXN-D200-19",
    "EXN-D200-20",
    "EXN-D200-21", "EXN-D200-22", "EXN-D200-23", "EXN-D200-24", "EXN-D200-25",
    "EXN-D200-26", "EXN-D200-27", "EXN-D200-28", "EXN-D200-29", "EXN-D200-30",
}

SLICE_SPECS = [
    ("slice1", "historical_slice1.csv", 10),
    ("slice2", "historical_slice2.csv", 10),
    ("slice3", "historical_slice3.csv", 11),
    ("slice4", "historical_slice4.csv", 10),
]


def validate_slice(label, filename, exp_n):
    path = HIST_DIR / filename
    rep = {"slice": label, "file": filename, "row_count": 0, "errors": [], "recovery_counts": {}, "changed": [], "consequential": []}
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
    if len(rows) != exp_n:
        rep["errors"].append(f"Row count {len(rows)} != expected {exp_n}")

    rc = collections.Counter()
    for i, r in enumerate(rows, 1):
        hid = (r.get("hist_id") or "").strip()
        p5 = (r.get("phase5_ext_next_id") or "").strip()
        rec = (r.get("recovery_status") or "").strip()
        vd = (r.get("verified_disposition_group") or "").strip()
        vs = (r.get("verified_notice_subtype") or "").strip()
        do = (r.get("consequential_dose_or_outcome_error") or "").strip()
        cs = (r.get("concise_correction_summary") or "").strip()
        if rec not in VALID_RECOVERY:
            rep["errors"].append(f"row {i} ({hid}): invalid recovery_status '{rec}'")
        if vd not in VALID_DISP:
            rep["errors"].append(f"row {i} ({hid}): invalid verified_disposition_group '{vd}'")
        if vs not in VALID_SUBTYPE:
            rep["errors"].append(f"row {i} ({hid}): invalid verified_notice_subtype '{vs}'")
        if do not in VALID_DOSE_OUT:
            rep["errors"].append(f"row {i} ({hid}): invalid consequential_dose_or_outcome_error '{do}'")
        if len(cs) > 160:
            rep["errors"].append(f"row {i} ({hid}): concise_correction_summary len={len(cs)} > 160")
        if not cs:
            rep["errors"].append(f"row {i} ({hid}): empty concise_correction_summary")
        if not (r.get("checked_date") or "").strip():
            rep["errors"].append(f"row {i} ({hid}): empty checked_date")
        rc[rec] += 1
        if str(r.get("classification_changed", "")).strip().lower() in ("true", "yes", "1"):
            rep["changed"].append((hid, p5, r.get("pmcid") or r.get("record_id"), r.get("previous_notice_subtype"), vs, vd))
        if do in ("dose_reporting_error", "primary_outcome_error", "both_dose_and_outcome_error"):
            rep["consequential"].append((hid, p5, r.get("pmcid") or r.get("record_id"), r.get("year"), do, cs[:120]))
    rep["recovery_counts"] = dict(rc.most_common())
    return rep, rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--merge", action="store_true")
    args = p.parse_args()

    reps, merged, total_errors = [], [], 0
    for label, fn, exp_n in SLICE_SPECS:
        rep, rows = validate_slice(label, fn, exp_n)
        st = "PASS" if not rep["errors"] else "FAIL"
        print(f"\n[{st}] {label}: rows={rep['row_count']}, errors={len(rep['errors'])}, recovery={rep['recovery_counts']}")
        for e in rep["errors"]:
            print("  ERROR:", e)
        if rep["changed"]:
            print(f"  Changed ({len(rep['changed'])}):", rep["changed"])
        if rep["consequential"]:
            print(f"  Consequential ({len(rep['consequential'])}):", rep["consequential"])
        reps.append(rep)
        total_errors += len(rep["errors"])
        for r in rows:
            nr = dict(r)
            nr["slice"] = label
            merged.append(nr)

    got_ids = [r["phase5_ext_next_id"].strip() for r in merged]
    miss = sorted(EXPECTED_IDS - set(got_ids))
    extra = sorted(set(got_ids) - EXPECTED_IDS)
    dups = [k for k, c in collections.Counter(got_ids).items() if c > 1]
    ok_closure = (not miss and not extra and not dups and len(merged) == 41)
    print(f"\n[{'PASS' if ok_closure else 'FAIL'}] CLOSURE: rows={len(merged)}/41 | miss={miss} | extra={extra} | dups={dups}")
    if not ok_closure:
        total_errors += 1

    # Verify ZERO raw binary/scan files exist outside scratch/
    bad_raw = [
        str(fp.relative_to(REPO_ROOT))
        for fp in HIST_DIR.rglob("*")
        if fp.is_file() and "scratch" not in fp.parts and fp.suffix.lower() in (".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".xml", ".html")
    ]
    print(f"[{'PASS' if not bad_raw else 'FAIL'}] NO RAW SCANS OUTSIDE scratch/: {len(bad_raw)} {bad_raw}")
    if bad_raw:
        total_errors += len(bad_raw)

    if args.merge:
        if total_errors > 0:
            print(f"\nREFUSING merge: {total_errors} error(s) remain.", file=sys.stderr)
            return 1
        out_cols = COLS + ["slice"]
        with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(merged)
        stats = {
            "total": len(merged),
            "by_recovery": dict(collections.Counter(r["recovery_status"] for r in merged).most_common()),
            "by_disp": dict(collections.Counter(r["verified_disposition_group"] for r in merged).most_common()),
            "by_subtype": dict(collections.Counter(r["verified_notice_subtype"] for r in merged).most_common()),
            "by_dose_out": dict(collections.Counter(r["consequential_dose_or_outcome_error"] for r in merged).most_common()),
            "classification_changed_n": sum(1 for r in merged if str(r["classification_changed"]).strip().lower() in ("true", "yes", "1")),
        }
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps({"status": "PASS", "stats": stats, "slices": reps}, indent=2), encoding="utf-8")
        print(f"\nWrote {OUT_CSV} ({len(merged)} rows) and {OUT_JSON}")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
