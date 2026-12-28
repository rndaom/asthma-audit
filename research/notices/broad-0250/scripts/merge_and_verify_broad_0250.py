#!/usr/bin/env python3
"""Validate Phase 7 broad-0250 notice audit slices and merge master tables."""

import argparse
import collections
import csv
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
BDIR = REPO_ROOT / "research" / "notices" / "broad-0250"
OUT_ALL = BDIR / "broad_0250_dispositions.csv"
OUT_GENUINE = BDIR / "broad_0250_genuine_missed.csv"
OUT_OUTCOMES = BDIR / "broad_0250_substantive_outcomes.csv"
OUT_JSON = BDIR / "scratch" / "broad_0250_summary.json"

COLS = [
    "b250_id",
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
    "asthma_in_outcome_definition",
    "consequential_health_outcome_error",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
    "ordinary_explanation",
    "access_status_detail",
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
VALID_ASTHMA_OUT = {
    "not_applicable_review",
    "yes_primary_or_secondary_outcome",
    "yes_subgroup_or_covariate",
    "no_non_asthma_outcome",
    "unknown_fulltext_unavailable",
}
VALID_HEALTH_ERR = {
    "dose_reporting_error",
    "primary_outcome_error",
    "both_dose_and_outcome_error",
    "other_substantive_health_outcome_or_figure",
    "none_or_minor",
    "not_applicable_or_unknown",
}
VALID_ACCESS_DETAIL = {
    "recovered_pmc_xml",
    "recovered_pmc_cdn_or_pdf",
    "recovered_pubmed_abstract_or_open_html",
    "xml_body_absent_pdf_unchecked_or_unavailable",
    "verified_paywall_subscription_required",
    "not_applicable_metadata_sufficient",
}

SLICE_SPECS = [
    ("part1", "broad_0250_part1_audit.csv", 52),
    ("part2", "broad_0250_part2_audit.csv", 52),
    ("part3", "broad_0250_part3_audit.csv", 52),
    ("part4", "broad_0250_part4_audit.csv", 52),
]

SHARDS = [
    "data/broad/index-0250.csv",
    "data/broad/index-0275.csv",
]


def load_shard_notice_keys():
    keys = set()
    manifest = []
    for rel in SHARDS:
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


def validate_slice(label, filename, exp_n):
    path = BDIR / filename
    rep = {
        "slice": label,
        "file": filename,
        "row_count": 0,
        "errors": [],
        "disp_counts": {},
        "subtype_counts": {},
        "rel_counts": {},
        "asthma_out_counts": {},
        "health_err_counts": {},
        "access_detail_counts": {},
        "consequential_hits": [],
        "asthma_outcome_hits": [],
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
    if len(rows) != exp_n:
        rep["errors"].append(f"Row count {len(rows)} != expected {exp_n}")

    seen = collections.Counter()
    dc, sc, rc, aoc, hec, adc = [collections.Counter() for _ in range(6)]
    for i, r in enumerate(rows, 1):
        bid = (r.get("b250_id") or "").strip()
        k = ((r.get("source") or "").strip(), (r.get("record_id") or "").strip())
        seen[k] += 1
        d = (r.get("disposition_group") or "").strip()
        s = (r.get("notice_subtype") or "").strip()
        rel = (r.get("asthma_relevance") or "").strip()
        ao = (r.get("asthma_in_outcome_definition") or "").strip()
        he = (r.get("consequential_health_outcome_error") or "").strip()
        ad = (r.get("access_status_detail") or "").strip()
        cs = (r.get("concise_summary") or "").strip()
        for val, allowed, colname in [
            (d, VALID_DISP, "disposition_group"),
            (s, VALID_SUBTYPE, "notice_subtype"),
            (rel, VALID_REL, "asthma_relevance"),
            (ao, VALID_ASTHMA_OUT, "asthma_in_outcome_definition"),
            (he, VALID_HEALTH_ERR, "consequential_health_outcome_error"),
            (ad, VALID_ACCESS_DETAIL, "access_status_detail"),
        ]:
            if val not in allowed:
                rep["errors"].append(f"row {i} ({bid}): invalid {colname} '{val}'")
        if not cs:
            rep["errors"].append(f"row {i} ({bid}): empty concise_summary")
        elif len(cs) > 160:
            rep["errors"].append(f"row {i} ({bid}): concise_summary len={len(cs)} > 160")
        if not (r.get("checked_date") or "").strip():
            rep["errors"].append(f"row {i} ({bid}): empty checked_date")
        dc[d] += 1
        sc[s] += 1
        rc[rel] += 1
        aoc[ao] += 1
        hec[he] += 1
        adc[ad] += 1
        if he in ("dose_reporting_error", "primary_outcome_error", "both_dose_and_outcome_error"):
            rep["consequential_hits"].append((bid, k[0], k[1], s, rel, ao, he, cs[:100]))
        if ao in ("yes_primary_or_secondary_outcome", "yes_subgroup_or_covariate") and d == "genuine_previously_missed_action":
            rep["asthma_outcome_hits"].append((bid, k[0], k[1], s, rel, ao, he, cs[:90]))

    dups = [k for k, c in seen.items() if c > 1]
    if dups:
        rep["errors"].append(f"Duplicate keys: {dups[:10]}")
    rep["disp_counts"] = dict(dc.most_common())
    rep["subtype_counts"] = dict(sc.most_common())
    rep["rel_counts"] = dict(rc.most_common())
    rep["asthma_out_counts"] = dict(aoc.most_common())
    rep["health_err_counts"] = dict(hec.most_common())
    rep["access_detail_counts"] = dict(adc.most_common())
    return rep, rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slices", nargs="*")
    p.add_argument("--merge", action="store_true")
    args = p.parse_args()

    wanted = set(args.slices) if args.slices else {s[0] for s in SLICE_SPECS}
    reps, merged, total_errors = [], [], 0
    for label, fn, exp_n in SLICE_SPECS:
        if label not in wanted:
            continue
        rep, rows = validate_slice(label, fn, exp_n)
        st = "PASS" if not rep["errors"] else "FAIL"
        print(f"\n[{st}] {label}: rows={rep['row_count']}, errors={len(rep['errors'])}")
        for e in rep["errors"][:15]:
            print("  ERROR:", e)
        print("  Disp:        ", rep["disp_counts"])
        print("  Subtype:     ", rep["subtype_counts"])
        print("  Rel:         ", rep["rel_counts"])
        print("  AsthmaOut:   ", rep["asthma_out_counts"])
        print("  HealthErr:   ", rep["health_err_counts"])
        print("  AccessDetail:", rep["access_detail_counts"])
        if rep["consequential_hits"]:
            print(f"  CONSEQUENTIAL ({len(rep['consequential_hits'])}):")
            for x in rep["consequential_hits"]:
                print("   ", x)
        reps.append(rep)
        total_errors += len(rep["errors"])
        for r in rows:
            nr = dict(r)
            nr["audit_slice"] = label
            merged.append(nr)

    closure = {}
    if not args.slices:
        cov_path = BDIR / "broad_0250_already_covered.csv"
        if not cov_path.exists():
            print(f"\n[FAIL] Missing {cov_path}")
            total_errors += 1
        else:
            cov_rows = list(csv.DictReader(cov_path.open(newline="", encoding="utf-8-sig")))
            cov_keys = {(r["source"].strip(), r["record_id"].strip()) for r in cov_rows}
            new_keys = {(r["source"].strip(), r["record_id"].strip()) for r in merged}
            disk_keys, manifest = load_shard_notice_keys()
            overlap_cn = cov_keys & new_keys
            union_keys = cov_keys | new_keys
            missing = sorted(disk_keys - union_keys)
            extra = sorted(union_keys - disk_keys)
            ok = (not overlap_cn and not missing and not extra and len(merged) == len(new_keys))
            closure = {
                "already_covered": len(cov_keys),
                "truly_new": len(new_keys),
                "disk_2_shard_unique_notice1": len(disk_keys),
                "overlap": len(overlap_cn),
                "missing": len(missing),
                "extra": len(extra),
                "manifest": manifest,
            }
            print(f"\n[{'PASS' if ok else 'FAIL'}] SET CLOSURE: disk={len(disk_keys)} | covered={len(cov_keys)} + truly_new={len(new_keys)} | overlap={len(overlap_cn)} | missing={len(missing)} | extra={len(extra)}")
            if not ok:
                total_errors += 1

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
        outcomes = [
            r for r in merged
            if r["consequential_health_outcome_error"] in (
                "dose_reporting_error",
                "primary_outcome_error",
                "both_dose_and_outcome_error",
                "other_substantive_health_outcome_or_figure",
            )
            or r["asthma_in_outcome_definition"] in (
                "yes_primary_or_secondary_outcome",
                "yes_subgroup_or_covariate",
            )
        ]
        with OUT_OUTCOMES.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(outcomes)
        stats = {
            "new_total": len(merged),
            "genuine_total": len(genuine),
            "substantive_or_asthma_outcome_total": len(outcomes),
            "by_disp": dict(collections.Counter(r["disposition_group"] for r in merged).most_common()),
            "by_subtype": dict(collections.Counter(r["notice_subtype"] for r in merged).most_common()),
            "by_rel": dict(collections.Counter(r["asthma_relevance"] for r in merged).most_common()),
            "by_asthma_out": dict(collections.Counter(r["asthma_in_outcome_definition"] for r in merged).most_common()),
            "by_health_err": dict(collections.Counter(r["consequential_health_outcome_error"] for r in merged).most_common()),
            "by_access_detail": dict(collections.Counter(r["access_status_detail"] for r in merged).most_common()),
            "genuine_by_subtype": dict(collections.Counter(r["notice_subtype"] for r in genuine).most_common()),
            "genuine_by_rel": dict(collections.Counter(r["asthma_relevance"] for r in genuine).most_common()),
            "genuine_by_asthma_out": dict(collections.Counter(r["asthma_in_outcome_definition"] for r in genuine).most_common()),
            "genuine_by_health_err": dict(collections.Counter(r["consequential_health_outcome_error"] for r in genuine).most_common()),
        }
        OUT_JSON.write_text(json.dumps({"status": "PASS", "closure": closure, "stats": stats, "slices": reps}, indent=2), encoding="utf-8")
        print(f"\nWrote {OUT_ALL} ({len(merged)} rows), {OUT_GENUINE} ({len(genuine)} rows), {OUT_OUTCOMES} ({len(outcomes)} rows), {OUT_JSON}")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
