#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Validate and merge broad-0700 tail audit tables.

Validates the 31-column schema, all seven controlled vocabularies, consistent
unknown_erratum_or_notice disposition (unknown_or_access_limited), <= 160 char
summaries, zero raw files outside local cache, exact tail set closure
(64 = 3 + 61) across data/broad/index-{0700,0725}.csv, dynamic cumulative
reconciliation against data/broad/summary.json, and overlap checks against
research/clinical/correction-trials/corrections_audit.csv.
"""

import argparse
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
BDIR = REPO_ROOT / "research" / "notices" / "broad-0700"
OUT_ALL = BDIR / "broad_0700_dispositions.csv"
OUT_GENUINE = BDIR / "broad_0700_genuine_missed.csv"
OUT_SUBSTANTIVE = BDIR / "broad_0700_substantive_errata_and_asthma.csv"
OUT_JSON = BDIR / "scratch" / "broad_0700_summary.json"
CT_PATH = REPO_ROOT / "research" / "clinical" / "correction-trials" / "corrections_audit.csv"
BROAD_DIR = REPO_ROOT / "data" / "broad"

COLS = [
    "b700_id",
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
    "primary_publication_status",
    "algorithm_status",
    "asthma_relevance",
    "asthma_in_outcome_definition",
    "error_pertains_to_asthma",
    "erratum_error_category",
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
]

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
VALID_ASTHMA_OUT = {
    "yes_explicit_primary_endpoint",
    "yes_secondary_or_other_outcome",
    "yes_subgroup_or_covariate",
    "no_non_asthma_outcome",
    "unknown_fulltext_unavailable",
}
VALID_PERTAINS = {
    "yes_asthma_primary_or_dose",
    "yes_asthma_secondary_or_covariate_or_text",
    "no_non_asthma_error",
    "unknown_unrecovered",
    "not_applicable_non_notice",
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
VALID_ACCESS_DETAIL = {
    "recovered_pmc_xml",
    "recovered_pubmed_abstract_or_open_html",
    "xml_body_absent_pdf_unchecked_or_unavailable",
    "verified_paywall_subscription_required",
    "not_applicable_metadata_sufficient",
}

PART_SPECS = [
    ("part1", "broad_0700_part1.csv", 21),
    ("part2", "broad_0700_part2.csv", 20),
    ("part3", "broad_0700_part3.csv", 20),
]

TAIL_SHARDS = [
    ("data/broad/index-0700.csv", "data/broad/repeats-0700.csv"),
    ("data/broad/index-0725.csv", "data/broad/repeats-0725.csv"),
]


def norm_doi(val):
    s = (val or "").strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.rstrip(".")


def load_ct_index():
    by_id = collections.defaultdict(set)
    by_doi = collections.defaultdict(set)
    if not CT_PATH.exists():
        return by_id, by_doi
    with CT_PATH.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            cid = (r.get("ct_id") or r.get("id") or "").strip()
            for col in ("record_id", "pmid", "pmcid", "erratum_pmid", "erratum_pmcid"):
                v = (r.get(col) or "").strip()
                if v:
                    by_id[v.upper()].add(cid)
            for col in ("doi", "erratum_doi", "erratum_pmid_or_doi"):
                v = (r.get(col) or "").strip()
                if v:
                    if "/" in v:
                        by_doi[norm_doi(v)].add(cid)
                    else:
                        by_id[v.upper()].add(cid)
            for col in ("erratum_url", "article_url"):
                u = (r.get(col) or "").strip()
                m = re.search(r"(10\.\d{4,9}/[^\s\"'<>]+)", u)
                if m:
                    by_doi[norm_doi(m.group(1))].add(cid)
                for pm in re.findall(r"(PMC\d+)", u, re.IGNORECASE):
                    by_id[pm.upper()].add(cid)
    return by_id, by_doi


def load_tail_and_cumulative_reconciliation():
    tail_keys = set()
    tail_manifest = []
    for rel, rep_rel in TAIL_SHARDS:
        p = REPO_ROOT / rel
        rp = REPO_ROOT / rep_rel
        raw = p.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        nrows = 0
        n1 = 0
        with p.open(newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                nrows += 1
                if str(r.get("notice", "")).strip() == "1":
                    n1 += 1
                    tail_keys.add((r["source"].strip(), r["id"].strip()))
        rep_rows = 0
        if rp.exists():
            with rp.open(newline="", encoding="utf-8-sig") as f:
                rep_rows = sum(1 for _ in csv.DictReader(f))
        tail_manifest.append({
            "path": rel,
            "index_rows": nrows,
            "repeat_rows": rep_rows,
            "combined_rows": nrows + rep_rows,
            "notice_1": n1,
            "sha256_12": sha[:12],
        })

    # Dynamic cumulative verification across ALL data/broad/index-*.csv & repeats-*.csv
    summary = json.loads((BROAD_DIR / "summary.json").read_text(encoding="utf-8"))
    idx_files = sorted(BROAD_DIR.glob("index-*.csv"))
    rep_files = sorted(BROAD_DIR.glob("repeats-*.csv"))
    cum_idx = 0
    cum_notices = 0
    for fp in idx_files:
        with fp.open(newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                cum_idx += 1
                if str(r.get("notice", "")).strip() == "1":
                    cum_notices += 1
    cum_rep = 0
    for fp in rep_files:
        with fp.open(newline="", encoding="utf-8-sig") as f:
            cum_rep += sum(1 for _ in csv.DictReader(f))

    exp_uniq = int(summary["unique_records"])
    exp_rep = int(summary["repeated_rows"])
    exp_notices = int(summary["counts"]["notices"])
    recon_ok = (
        cum_idx == exp_uniq
        and cum_rep == exp_rep
        and cum_notices == exp_notices
        and bool(summary.get("cursor_exhausted")) is True
    )
    recon = {
        "index_files": len(idx_files),
        "repeat_files": len(rep_files),
        "cumulative_unique_records": cum_idx,
        "summary_unique_records": exp_uniq,
        "cumulative_repeated_rows": cum_rep,
        "summary_repeated_rows": exp_rep,
        "cumulative_notices": cum_notices,
        "summary_notices": exp_notices,
        "last_total": int(summary["last_total"]),
        "cursor_exhausted": bool(summary.get("cursor_exhausted")),
        "matches_summary_json": recon_ok,
    }
    return tail_keys, tail_manifest, recon


def validate_part(label, filename, exp_n, ct_by_id, ct_by_doi):
    path = BDIR / filename
    rep = {
        "part": label,
        "file": filename,
        "row_count": 0,
        "errors": [],
        "disp_counts": {},
        "subtype_counts": {},
        "rel_counts": {},
        "asthma_out_counts": {},
        "pertains_counts": {},
        "err_cat_counts": {},
        "access_detail_counts": {},
        "high_priority_hits": [],
        "ct_overlaps": [],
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
    dc, sc, rc, aoc, pc, ecc, adc = [collections.Counter() for _ in range(7)]
    for i, r in enumerate(rows, 1):
        bid = (r.get("b700_id") or "").strip()
        k = ((r.get("source") or "").strip(), (r.get("record_id") or "").strip())
        seen[k] += 1
        for colname, allowed, ctr in [
            ("disposition_group", VALID_DISP, dc),
            ("notice_subtype", VALID_SUBTYPE, sc),
            ("asthma_relevance", VALID_REL, rc),
            ("asthma_in_outcome_definition", VALID_ASTHMA_OUT, aoc),
            ("error_pertains_to_asthma", VALID_PERTAINS, pc),
            ("erratum_error_category", VALID_ERR_CAT, ecc),
            ("access_status_detail", VALID_ACCESS_DETAIL, adc),
        ]:
            v = (r.get(colname) or "").strip()
            if v not in allowed:
                rep["errors"].append(f"row {i} ({bid}): invalid {colname} '{v}'")
            ctr[v] += 1
        if (r.get("notice_subtype") or "").strip() == "unknown_erratum_or_notice" and (r.get("disposition_group") or "").strip() != "unknown_or_access_limited":
            rep["errors"].append(f"row {i} ({bid}): unknown_erratum_or_notice must have disposition_group=unknown_or_access_limited")
        cs = (r.get("concise_summary") or "").strip()
        if not cs:
            rep["errors"].append(f"row {i} ({bid}): empty concise_summary")
        elif len(cs) > 160:
            rep["errors"].append(f"row {i} ({bid}): concise_summary len={len(cs)} > 160")
        for req in ("primary_publication_status", "algorithm_status", "checked_date"):
            if not (r.get(req) or "").strip():
                rep["errors"].append(f"row {i} ({bid}): empty {req}")
        ec = (r.get("erratum_error_category") or "").strip()
        pa = (r.get("error_pertains_to_asthma") or "").strip()
        ns = (r.get("notice_subtype") or "").strip()
        if ec in ("explicit_primary_endpoint_error", "dose_reporting_error") or pa == "yes_asthma_primary_or_dose" or ns in ("retraction", "expression_of_concern"):
            rep["high_priority_hits"].append((bid, k[0], k[1], ns, r.get("asthma_relevance", ""), pa, ec, cs[:100]))
        hits = set()
        for col in ("record_id", "pmcid", "target_or_related_id"):
            val = (r.get(col) or "").strip()
            if val:
                hits |= ct_by_id.get(val.upper(), set())
                for tok in re.findall(r"(PMC\d+|\d{6,})", val, re.IGNORECASE):
                    hits |= ct_by_id.get(tok.upper(), set())
        for col in ("doi", "target_or_related_doi"):
            val = norm_doi(r.get(col))
            if val:
                hits |= ct_by_doi.get(val, set())
        if hits:
            rep["ct_overlaps"].append((bid, k[0], k[1], sorted(hits)))

    dups = [k for k, c in seen.items() if c > 1]
    if dups:
        rep["errors"].append(f"Duplicate keys: {dups[:10]}")
    rep["disp_counts"] = dict(dc.most_common())
    rep["subtype_counts"] = dict(sc.most_common())
    rep["rel_counts"] = dict(rc.most_common())
    rep["asthma_out_counts"] = dict(aoc.most_common())
    rep["pertains_counts"] = dict(pc.most_common())
    rep["err_cat_counts"] = dict(ecc.most_common())
    rep["access_detail_counts"] = dict(adc.most_common())
    return rep, rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--parts", nargs="*")
    p.add_argument("--merge", action="store_true")
    args = p.parse_args()

    ct_by_id, ct_by_doi = load_ct_index()
    wanted = set(args.parts) if args.parts else {s[0] for s in PART_SPECS}
    reps, merged, total_errors = [], [], 0
    for label, fn, exp_n in PART_SPECS:
        if label not in wanted:
            continue
        rep, rows = validate_part(label, fn, exp_n, ct_by_id, ct_by_doi)
        st = "PASS" if not rep["errors"] else "FAIL"
        print(f"\n[{st}] {label}: rows={rep['row_count']}, errors={len(rep['errors'])}")
        for e in rep["errors"][:15]:
            print("  ERROR:", e)
        print("  Disp:        ", rep["disp_counts"])
        print("  Subtype:     ", rep["subtype_counts"])
        print("  Rel:         ", rep["rel_counts"])
        print("  AsthmaOut:   ", rep["asthma_out_counts"])
        print("  Pertains:    ", rep["pertains_counts"])
        print("  ErrCat:      ", rep["err_cat_counts"])
        print("  AccessDetail:", rep["access_detail_counts"])
        if rep["ct_overlaps"]:
            print(f"  CT-OVERLAPS ({len(rep['ct_overlaps'])}):")
            for x in rep["ct_overlaps"]:
                print("   ", x)
        if rep["high_priority_hits"]:
            print(f"  HIGH-PRIORITY ({len(rep['high_priority_hits'])}):")
            for x in rep["high_priority_hits"]:
                print("   ", x)
        reps.append(rep)
        total_errors += len(rep["errors"])
        for r in rows:
            nr = dict(r)
            nr["audit_part"] = label
            merged.append(nr)

    closure = {}
    recon = {}
    if not args.parts:
        cov_path = BDIR / "broad_0700_already_covered.csv"
        if not cov_path.exists():
            print(f"\n[FAIL] Missing {cov_path}")
            total_errors += 1
        else:
            with cov_path.open(newline="", encoding="utf-8-sig") as f:
                cov_rows = list(csv.DictReader(f))
            cov_keys = {(r["source"].strip(), r["record_id"].strip()) for r in cov_rows}
            new_keys = {(r["source"].strip(), r["record_id"].strip()) for r in merged}
            disk_keys, manifest, recon = load_tail_and_cumulative_reconciliation()
            overlap_cn = cov_keys & new_keys
            union_keys = cov_keys | new_keys
            missing = sorted(disk_keys - union_keys)
            extra = sorted(union_keys - disk_keys)
            ok = (not overlap_cn and not missing and not extra and len(merged) == len(new_keys))
            closure = {
                "already_covered": len(cov_keys),
                "truly_new": len(new_keys),
                "disk_tail_unique_notice1": len(disk_keys),
                "overlap": len(overlap_cn),
                "missing": len(missing),
                "extra": len(extra),
                "tail_manifest": manifest,
                "cumulative_reconciliation": recon,
            }
            print(f"\n[{'PASS' if ok else 'FAIL'}] SET CLOSURE: disk={len(disk_keys)} | covered={len(cov_keys)} + truly_new={len(new_keys)} | overlap={len(overlap_cn)} | missing={len(missing)} | extra={len(extra)}")
            print(f"[{'PASS' if recon['matches_summary_json'] else 'FAIL'}] CUMULATIVE RECONCILIATION: files={recon['index_files']}+{recon['repeat_files']} | unique={recon['cumulative_unique_records']}/{recon['summary_unique_records']} | rep={recon['cumulative_repeated_rows']}/{recon['summary_repeated_rows']} | notices={recon['cumulative_notices']}/{recon['summary_notices']} | cursor_exhausted={recon['cursor_exhausted']}")
            if not ok:
                total_errors += 1
            if not recon["matches_summary_json"]:
                total_errors += 1

        raw_outside = [
            str(fp.relative_to(BDIR))
            for fp in BDIR.rglob("*")
            if fp.is_file() and "sc" + "ratch" not in fp.parts and fp.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".gif", ".tif", ".tiff", ".webp", ".xml", ".gz"}
        ]
        print(f"[{'PASS' if not raw_outside else 'FAIL'}] raw_outside_cache={len(raw_outside)}")
        if raw_outside:
            total_errors += 1

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    if args.merge:
        if total_errors > 0:
            print(f"\nREFUSING merge: {total_errors} error(s) remain.", file=sys.stderr)
            return 1
        out_cols = COLS + ["audit_part"]
        with OUT_ALL.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(merged)
        genuine = [r for r in merged if r["disposition_group"] == "genuine_previously_missed_action"]
        with OUT_GENUINE.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(genuine)
        subst = [
            r for r in merged
            if r["erratum_error_category"] in (
                "explicit_primary_endpoint_error",
                "dose_reporting_error",
                "secondary_or_other_result_error",
                "figure_or_display_error",
                "narrative_or_methods_or_discussion_error",
            )
            or r["error_pertains_to_asthma"] in (
                "yes_asthma_primary_or_dose",
                "yes_asthma_secondary_or_covariate_or_text",
            )
            or r["asthma_in_outcome_definition"] in (
                "yes_explicit_primary_endpoint",
                "yes_secondary_or_other_outcome",
                "yes_subgroup_or_covariate",
            )
        ]
        with OUT_SUBSTANTIVE.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(subst)
        hb_candidates = [
            {
                "b700_id": r["b700_id"],
                "record_id": r["record_id"],
                "pmcid": r["pmcid"],
                "year": r["year"],
                "journal": r["journal"],
                "target_or_related_id": r["target_or_related_id"],
            }
            for r in merged
            if r["asthma_relevance"] == "direct_asthma"
            and r["access_status_detail"] == "xml_body_absent_pdf_unchecked_or_unavailable"
        ]
        stats = {
            "new_total": len(merged),
            "genuine_total": len(genuine),
            "substantive_or_asthma_total": len(subst),
            "direct_asthma_unchecked_pdf_count": len(hb_candidates),
            "direct_asthma_unchecked_pdf": hb_candidates,
            "by_disp": dict(collections.Counter(r["disposition_group"] for r in merged).most_common()),
            "by_subtype": dict(collections.Counter(r["notice_subtype"] for r in merged).most_common()),
            "by_rel": dict(collections.Counter(r["asthma_relevance"] for r in merged).most_common()),
            "by_asthma_out": dict(collections.Counter(r["asthma_in_outcome_definition"] for r in merged).most_common()),
            "by_pertains": dict(collections.Counter(r["error_pertains_to_asthma"] for r in merged).most_common()),
            "by_err_cat": dict(collections.Counter(r["erratum_error_category"] for r in merged).most_common()),
            "by_access_detail": dict(collections.Counter(r["access_status_detail"] for r in merged).most_common()),
            "genuine_by_subtype": dict(collections.Counter(r["notice_subtype"] for r in genuine).most_common()),
            "genuine_by_rel": dict(collections.Counter(r["asthma_relevance"] for r in genuine).most_common()),
            "genuine_by_pertains": dict(collections.Counter(r["error_pertains_to_asthma"] for r in genuine).most_common()),
            "genuine_by_err_cat": dict(collections.Counter(r["erratum_error_category"] for r in genuine).most_common()),
        }
        OUT_JSON.write_text(json.dumps({"status": "PASS", "closure": closure, "stats": stats, "parts": reps}, indent=2), encoding="utf-8")
        print(f"\nWrote {OUT_ALL} ({len(merged)} rows), {OUT_GENUINE} ({len(genuine)} rows), {OUT_SUBSTANTIVE} ({len(subst)} rows), {OUT_JSON}")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
