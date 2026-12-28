#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Validate and merge historical-broad recovery tables.

Validates the 28-column schema, controlled vocabularies, <= 160 char text
fields, exclusion of PMC1884626 (CT-054 in clinical/correction-trials), exact
36-row set closure against scratch/historical_broad_queue.csv, zero raw media
or downloads outside local cache, and writes historical_broad_recovery.csv plus
scratch/historical_broad_summary.json.
"""

import collections
import csv
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
HDIR = REPO_ROOT / "research" / "notices" / "historical-broad"
QUEUE_CSV = HDIR / "scratch" / "historical_broad_queue.csv"
CT_CSV = REPO_ROOT / "research" / "clinical" / "correction-trials" / "corrections_audit.csv"
OUT_CSV = HDIR / "historical_broad_recovery.csv"
OUT_JSON = HDIR / "scratch" / "historical_broad_summary.json"

PART_FILES = [
    ("part1", HDIR / "historical_broad_part1.csv", 17),
    ("part2", HDIR / "historical_broad_part2.csv", 15),
    ("part3", HDIR / "historical_broad_part3.csv", 5),
]

COLS = [
    "hb_id",
    "origin_batch",
    "origin_row_id",
    "snapshot_file",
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
    "erratum_error_category",
    "error_pertains_to_asthma",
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
    "recovered_full_notice_visual_verified",
    "recovered_full_notice_text_or_html",
    "metadata_only_target_linked_body_unavailable",
    "unrecovered_paywall_or_challenge",
    "unrecovered_no_public_scan_or_pdf",
}
VALID_DISP = {
    "genuine_previously_missed_action",
    "false_positive_notice_flag",
    "unknown_or_access_limited",
}
VALID_SUBTYPE = {
    "substantive_erratum",
    "minor_erratum",
    "retraction",
    "expression_of_concern",
    "publisher_note_or_replacement",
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
VALID_ERR_CAT = {
    "explicit_primary_endpoint_error",
    "dose_reporting_error",
    "secondary_or_other_result_error",
    "figure_or_display_error",
    "narrative_or_methods_or_discussion_error",
    "minor_typo_or_author_metadata",
    "not_applicable_retraction_eoc_or_non_notice",
}
VALID_PERTAINS = {
    "yes_asthma_primary_or_dose",
    "yes_asthma_secondary_or_covariate_or_text",
    "no_non_asthma_error",
    "unknown_unrecovered",
    "not_applicable_non_notice",
}

UNRECOVERED_STATUSES = {
    "metadata_only_target_linked_body_unavailable",
    "unrecovered_paywall_or_challenge",
    "unrecovered_no_public_scan_or_pdf",
}


def load_ct_keys():
    ids = set()
    with CT_CSV.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for col in ("record", "pmid", "pmcid", "erratum_pmid_or_doi"):
                v = (r.get(col) or "").strip().upper()
                if v:
                    ids.add(v)
    return ids


def main():
    errors = []
    ct_ids = load_ct_keys()

    all_input = []
    for label, path, exp_n in PART_FILES:
        if not path.exists():
            errors.append(f"Missing part file: {path}")
            continue
        with path.open(newline="", encoding="utf-8-sig") as f:
            rdr = csv.DictReader(f)
            if (rdr.fieldnames or []) != COLS:
                miss = [c for c in COLS if c not in (rdr.fieldnames or [])]
                extra = [c for c in (rdr.fieldnames or []) if c not in COLS]
                errors.append(f"{label}: column mismatch missing={miss} extra={extra}")
            rows = list(rdr)
        if len(rows) != exp_n:
            errors.append(f"{label}: row count {len(rows)} != expected {exp_n}")
        for r in rows:
            nr = dict(r)
            nr["_origin_part"] = label
            all_input.append(nr)

    excluded = []
    kept = []
    for r in all_input:
        rec = (r.get("record_id") or "").strip().upper()
        pmc = (r.get("pmcid") or "").strip().upper()
        if rec in ct_ids or pmc in ct_ids:
            excluded.append({
                "original_hb_id": r.get("hb_id", ""),
                "origin_batch": r.get("origin_batch", ""),
                "origin_row_id": r.get("origin_row_id", ""),
                "record_id": r.get("record_id", ""),
                "pmcid": r.get("pmcid", ""),
                "reason": "already_in_clinical_correction_trials (CT-054)",
            })
        else:
            kept.append(r)

    # Sort deterministically by origin_batch and origin_row_id, renumber HB-001..HB-N
    kept.sort(key=lambda r: (r["origin_batch"], r["origin_row_id"]))
    out_rows = []
    seen_keys = collections.Counter()
    for i, r in enumerate(kept, 1):
        new_id = f"HB-{i:03d}"
        out = {c: (r.get(c) or "").strip() for c in COLS}
        out["hb_id"] = new_id
        cc = out["classification_changed"].lower()
        if cc in ("yes", "true"):
            out["classification_changed"] = "true"
        elif cc in ("no", "false"):
            out["classification_changed"] = "false"
        k = (out["source"], out["record_id"])
        seen_keys[k] += 1

        for col, allowed in [
            ("recovery_status", VALID_RECOVERY),
            ("verified_disposition_group", VALID_DISP),
            ("verified_notice_subtype", VALID_SUBTYPE),
            ("asthma_relevance", VALID_REL),
            ("erratum_error_category", VALID_ERR_CAT),
            ("error_pertains_to_asthma", VALID_PERTAINS),
        ]:
            if out[col] not in allowed:
                errors.append(f"{new_id} ({k}): invalid {col} '{out[col]}'")

        if out["recovery_status"] in UNRECOVERED_STATUSES:
            if out["verified_disposition_group"] != "unknown_or_access_limited" or out["verified_notice_subtype"] != "unknown_erratum_or_notice":
                errors.append(f"{new_id}: unrecovered row must be unknown_or_access_limited / unknown_erratum_or_notice")
        if out["erratum_error_category"] == "explicit_primary_endpoint_error":
            errors.append(f"{new_id}: unexpected explicit_primary_endpoint_error — verify manually")

        for col in ("concise_correction_summary", "ordinary_explanation", "access_limit_detail", "exact_page_and_locus"):
            if len(out[col]) > 160:
                errors.append(f"{new_id}: {col} len={len(out[col])} > 160")
        if not out["concise_correction_summary"]:
            errors.append(f"{new_id}: empty concise_correction_summary")

        out_rows.append(out)

    dups = [k for k, c in seen_keys.items() if c > 1]
    if dups:
        errors.append(f"Duplicate keys: {dups}")

    # Set closure against scratch/historical_broad_queue.csv
    if not QUEUE_CSV.exists():
        errors.append(f"Missing queue CSV: {QUEUE_CSV}")
        queue_keys = set()
    else:
        with QUEUE_CSV.open(newline="", encoding="utf-8-sig") as f:
            queue_keys = {(r["source"].strip(), r["record_id"].strip()) for r in csv.DictReader(f)}
    merged_keys = {(r["source"], r["record_id"]) for r in out_rows}
    missing = sorted(queue_keys - merged_keys)
    extra = sorted(merged_keys - queue_keys)
    if missing or extra:
        errors.append(f"Queue closure mismatch: missing={missing}, extra={extra}")

    raw_outside = [
        str(fp.relative_to(HDIR))
        for fp in HDIR.rglob("*")
        if fp.is_file()
        and "sc" + "ratch" not in fp.parts
        and fp.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".gif", ".tif", ".tiff", ".webp", ".xml", ".html", ".gz"}
    ]
    if raw_outside:
        errors.append(f"Raw media/downloads outside cache: {raw_outside}")

    if errors:
        print(f"[FAIL] {len(errors)} error(s):")
        for e in errors[:20]:
            print("  ERROR:", e)
        return 1

    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out_rows)

    summary = {
        "status": "PASS",
        "total_input_rows": len(all_input),
        "excluded_overlaps": excluded,
        "merged_unique_rows": len(out_rows),
        "queue_rows": len(queue_keys),
        "closure_missing": len(missing),
        "closure_extra": len(extra),
        "raw_outside_cache": len(raw_outside),
        "by_batch": dict(collections.Counter(r["origin_batch"] for r in out_rows).most_common()),
        "by_recovery_status": dict(collections.Counter(r["recovery_status"] for r in out_rows).most_common()),
        "by_verified_disp": dict(collections.Counter(r["verified_disposition_group"] for r in out_rows).most_common()),
        "by_verified_subtype": dict(collections.Counter(r["verified_notice_subtype"] for r in out_rows).most_common()),
        "by_asthma_relevance": dict(collections.Counter(r["asthma_relevance"] for r in out_rows).most_common()),
        "by_err_cat": dict(collections.Counter(r["erratum_error_category"] for r in out_rows).most_common()),
        "by_pertains": dict(collections.Counter(r["error_pertains_to_asthma"] for r in out_rows).most_common()),
        "classification_changed": dict(collections.Counter(r["classification_changed"] for r in out_rows).most_common()),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"[PASS] Wrote {OUT_CSV} ({len(out_rows)} rows, 28 cols) and {OUT_JSON}")
    print(f"       Excluded overlaps: {len(excluded)} ({[e['pmcid'] for e in excluded]})")
    print(f"       Closure: queue={len(queue_keys)} merged={len(out_rows)} missing=0 extra=0 raw_outside_cache=0")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
