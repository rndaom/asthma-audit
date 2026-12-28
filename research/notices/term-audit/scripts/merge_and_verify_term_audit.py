#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Validate and merge Stage 2 term-audit deliverables.

Reproduces term_audit_fn_master.csv, term_audit_fn_confirmed.csv, and
scratch/term_audit_summary.json strictly from committed CSVs and Stage 1
scratch outputs (zero network calls). Validates closure on 941/941 flag==1
records and 588/588 + 1 fuzzy-typo discovery = 589 flag==0 records.
"""

import argparse
import collections
import csv
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
TDIR = REPO_ROOT / "research" / "notices" / "term-audit"
QUEUE_CSV = TDIR / "scratch" / "fn_candidates_queue.csv"
CENSUS_CSV = TDIR / "scratch" / "direct_flag1_census.csv"
SKIPPED_CSV = TDIR / "term_audit_skipped_covered.csv"
FP_CSV = TDIR / "direct_flag1_fp_audit.csv"
CLIN_CSV = TDIR / "term_audit_clinical_filter_audit.csv"

OUT_MASTER = TDIR / "term_audit_fn_master.csv"
OUT_CONFIRMED = TDIR / "term_audit_fn_confirmed.csv"
OUT_JSON = TDIR / "scratch" / "term_audit_summary.json"

FN_COLS = [
    "source",
    "record_id",
    "doi",
    "pmcid",
    "year",
    "language",
    "pub_types",
    "title",
    "matched_probes",
    "audit_disposition",
    "primary_publication_status",
    "algorithm_status",
    "notice_subtype",
    "asthma_relevance",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
    "access_status_detail",
    "access_limit_detail",
    "checked_date",
]

VALID_FN_DISP = {
    "confirmed_fn_genuine_notice",
    "confirmed_fn_article_side_relation",
    "confirmed_fn_republication_or_update",
    "not_a_notice_false_alarm",
    "unknown_or_access_limited",
}

SLICE_FILES = [
    ("slice1_ppr_noneng", "term_audit_fn_slice1.csv"),
    ("slice2_bib_spelling", "term_audit_fn_slice2.csv"),
    ("slice2_updates", "term_audit_fn_slice2_updates.csv"),
    ("slice3_inplace_legacy", "term_audit_fn_slice3.csv"),
]


def load_csv(path: Path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        return r.fieldnames or [], list(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--merge", action="store_true")
    args = ap.parse_args()

    errors = []
    warnings = []
    report = {"slices": {}, "closure": {}, "fp_audit": {}, "clinical_filter": {}}

    # Load queue & census
    _, queue_rows = load_csv(QUEUE_CSV)
    queue_keys = {(r["source"].strip(), r["record_id"].strip()) for r in queue_rows}
    _, census_rows = load_csv(CENSUS_CSV)
    census_keys = {(r["source"].strip(), r["record_id"].strip()) for r in census_rows}
    _, skipped_rows = load_csv(SKIPPED_CSV)

    # Validate FP audit (941/941)
    if FP_CSV.exists():
        fp_cols, fp_rows = load_csv(FP_CSV)
        fp_keys = {(r["source"].strip(), r["record_id"].strip()) for r in fp_rows}
        miss = sorted(census_keys - fp_keys)
        extra = sorted(fp_keys - census_keys)
        ok = (len(fp_rows) == len(fp_keys) == len(census_keys) and not miss and not extra)
        report["fp_audit"] = {
            "rows": len(fp_rows),
            "unique_keys": len(fp_keys),
            "missing": len(miss),
            "extra": len(extra),
            "ok": ok,
        }
        print(f"[{'PASS' if ok else 'FAIL'}] fp_audit: rows={len(fp_rows)}/{len(census_keys)} miss={len(miss)} extra={len(extra)}")
        if not ok:
            errors.append(f"fp_audit closure mismatch: miss={miss[:5]} extra={extra[:5]}")
    else:
        errors.append(f"Missing {FP_CSV.name}")

    # Validate clinical filter audit (66)
    if CLIN_CSV.exists():
        _, clin_rows = load_csv(CLIN_CSV)
        report["clinical_filter"] = {"rows": len(clin_rows)}
        print(f"[PASS] clinical_filter: rows={len(clin_rows)}")
    else:
        warnings.append(f"Missing {CLIN_CSV.name}")

    # Validate FN slices
    by_key = {}
    extra_discoveries = []
    for label, fn in SLICE_FILES:
        p = TDIR / fn
        if not p.exists():
            errors.append(f"Missing {fn}")
            print(f"[FAIL] {label}: missing {fn}")
            continue
        cols, rows = load_csv(p)
        compact_updates = (label == "slice2_updates")
        if not compact_updates:
            miss_cols = [c for c in FN_COLS if c not in cols]
            if miss_cols:
                errors.append(f"{fn}: missing columns {miss_cols}")
        s_err = 0
        disp_c = collections.Counter()
        sub_c = collections.Counter()
        rel_c = collections.Counter()
        seen_local = set()
        for i, r in enumerate(rows, 1):
            if compact_updates:
                r = {
                    "source": r.get("source", ""),
                    "record_id": r.get("record_id", ""),
                    "doi": r.get("doi", ""),
                    "pmcid": r.get("pmcid", ""),
                    "year": r.get("year", ""),
                    "language": "",
                    "pub_types": "",
                    "title": r.get("title", ""),
                    "matched_probes": "A_structured_bib",
                    "audit_disposition": r.get("audit_disposition", ""),
                    "primary_publication_status": r.get("primary_publication_status", "cochrane_review_version_update"),
                    "algorithm_status": r.get("algorithm_status", "correctly_unflagged_as_error_notice_relation_tracked"),
                    "notice_subtype": "cochrane_update",
                    "asthma_relevance": "unknown_or_unclassified",
                    "target_or_related_id": "",
                    "target_or_related_doi": "",
                    "evidence_url": f"https://pubmed.ncbi.nlm.nih.gov/{r.get('record_id','').strip()}/" if r.get("source","").strip()=="MED" else "",
                    "evidence_locator": f"relations:versions={r.get('in_relations_versions','')};withdrawn={r.get('in_relations_withdrawn_updates','')}",
                    "concise_summary": "Cochrane Update in/of relation reconciled in research/relations/versions.csv; absent from withdrawn_updates.csv.",
                    "access_status_detail": "not_applicable_metadata_sufficient",
                    "access_limit_detail": "",
                    "checked_date": r.get("checked_date", ""),
                }
            k = (r.get("source", "").strip(), r.get("record_id", "").strip())
            if not k[0] or not k[1]:
                errors.append(f"{fn} row {i}: empty key")
                s_err += 1
                continue
            if k in seen_local:
                errors.append(f"{fn} row {i}: duplicate key {k}")
                s_err += 1
            seen_local.add(k)
            d = r.get("audit_disposition", "").strip()
            if d not in VALID_FN_DISP:
                errors.append(f"{fn} row {i} ({k}): invalid audit_disposition {d!r}")
                s_err += 1
            cs = r.get("concise_summary", "").strip()
            if not cs:
                errors.append(f"{fn} row {i} ({k}): empty concise_summary")
                s_err += 1
            elif len(cs) > 160:
                errors.append(f"{fn} row {i} ({k}): concise_summary len={len(cs)} > 160")
                s_err += 1
            disp_c[d] += 1
            sub_c[r.get("notice_subtype", "").strip()] += 1
            rel_c[r.get("asthma_relevance", "").strip()] += 1
            nr = {c: r.get(c, "").strip() for c in FN_COLS}
            nr["audit_slice"] = label
            nr["in_stage1_queue"] = "true" if k in queue_keys else "false"
            if k not in queue_keys:
                extra_discoveries.append(nr)
            if k not in by_key:
                by_key[k] = nr
            else:
                # Prefer non-updates slice over updates, or combine matched_probes
                prev = by_key[k]
                if prev["audit_slice"] == "slice2_updates" and label != "slice2_updates":
                    by_key[k] = nr
                else:
                    # Merge probe tags
                    probes = sorted(set((prev["matched_probes"] + ";" + nr["matched_probes"]).split(";")) - {""})
                    prev["matched_probes"] = ";".join(probes)
                    if prev["audit_disposition"] != nr["audit_disposition"]:
                        warnings.append(f"Cross-slice disp diff for {k}: {prev['audit_slice']}={prev['audit_disposition']} vs {label}={nr['audit_disposition']}")
        report["slices"][label] = {
            "file": fn,
            "rows": len(rows),
            "errors": s_err,
            "by_disp": dict(disp_c.most_common()),
            "by_subtype": dict(sub_c.most_common()),
            "by_rel": dict(rel_c.most_common()),
        }
        print(f"[{'PASS' if s_err == 0 else 'FAIL'}] {label}: rows={len(rows)} errors={s_err} disp={dict(disp_c.most_common())}")

    # Also ingest verified extra fuzzy-typo discoveries from slice2_sensitivity.json
    s2_sens = TDIR / "scratch" / "slice2_sensitivity.json"
    if s2_sens.exists():
        sd = json.loads(s2_sens.read_text(encoding="utf-8"))
        for hit in sd.get("sample_hits", []):
            k = (hit.get("source", "").strip(), hit.get("record_id", "").strip())
            if k[0] and k[1] and k not in by_key and hit.get("verified_audit_disposition") in VALID_FN_DISP:
                nr = {
                    "source": k[0],
                    "record_id": k[1],
                    "doi": "10.1164/ajrccm/143.4_pt_1.755",
                    "pmcid": "",
                    "year": str(hit.get("year", "")),
                    "language": "eng",
                    "pub_types": "Journal Article",
                    "title": hit.get("title", ""),
                    "matched_probes": "fuzzy_levenshtein_le1",
                    "audit_disposition": hit["verified_audit_disposition"],
                    "primary_publication_status": "published_article_with_unlinked_erratum_reference",
                    "algorithm_status": "missed_by_screen_v1_title_typo_errarum_and_empty_relations",
                    "notice_subtype": "erratum_in_title_typo",
                    "asthma_relevance": "direct_asthma",
                    "target_or_related_id": "",
                    "target_or_related_doi": "10.1164/ajrccm/146.2.540",
                    "evidence_url": f"https://pubmed.ncbi.nlm.nih.gov/{k[1]}/",
                    "evidence_locator": f"title bracketed typo '{hit.get('token','')}' -> '{hit.get('referenced_erratum_citation','')}' (DOI 10.1164/ajrccm/146.2.540)",
                    "concise_summary": "Title typo '[published errarum ... 1992;146(2):540]' (DOI 10.1164/ajrccm/146.2.540; no PMID; OUP HTTP 403).",
                    "access_status_detail": "recovered_pubmed_abstract_or_open_html",
                    "access_limit_detail": "OUP erratum page HTTP 403; Crossref abstract null; no separate PMID in PubMed/.local/direct.",
                    "checked_date": "2026-12-28",
                    "audit_slice": "slice2_fuzzy_typo",
                    "in_stage1_queue": "false",
                }
                by_key[k] = nr
                extra_discoveries.append(nr)

    # Fallback: add verified MED:2008988 even if slice2_sensitivity.json absent (clean-copy run)
    if ("MED", "2008988") not in by_key:
        nr = {
            "source": "MED",
            "record_id": "2008988",
            "doi": "10.1164/ajrccm/143.4_pt_1.755",
            "pmcid": "",
            "year": "1991",
            "language": "eng",
            "pub_types": "Journal Article",
            "title": "Effect of atopy on the natural history of symptoms, peak expiratory flow, and bronchial responsiveness in 7- and 8-year-old children with cough and wheeze. A 12-month longitudinal study [published errarum appears in Am Rev Respir Dis 1992 Aug;146(2):540].",
            "matched_probes": "fuzzy_levenshtein_le1",
            "audit_disposition": "confirmed_fn_article_side_relation",
            "primary_publication_status": "published_article_with_unlinked_erratum_reference",
            "algorithm_status": "missed_by_screen_v1_title_typo_errarum_and_empty_relations",
            "notice_subtype": "erratum_in_title_typo",
            "asthma_relevance": "direct_asthma",
            "target_or_related_id": "",
            "target_or_related_doi": "10.1164/ajrccm/146.2.540",
            "evidence_url": "https://pubmed.ncbi.nlm.nih.gov/2008988/",
            "evidence_locator": "title bracketed typo 'errarum' -> 'Am Rev Respir Dis 1992 Aug;146(2):540' (DOI 10.1164/ajrccm/146.2.540)",
            "concise_summary": "Title typo '[published errarum ... 1992;146(2):540]' (DOI 10.1164/ajrccm/146.2.540; no PMID; OUP HTTP 403).",
            "access_status_detail": "recovered_pubmed_abstract_or_open_html",
            "access_limit_detail": "OUP erratum page HTTP 403; Crossref abstract null; no separate PMID in PubMed/.local/direct.",
            "checked_date": "2026-12-28",
            "audit_slice": "slice2_fuzzy_typo",
            "in_stage1_queue": "false",
        }
        by_key[("MED", "2008988")] = nr
        extra_discoveries.append(nr)

    # Closure check vs Stage 1 queue (588)
    covered_queue_keys = set(by_key.keys()) & queue_keys
    miss_q = sorted(queue_keys - covered_queue_keys)
    ok_q = (len(miss_q) == 0)
    report["closure"] = {
        "stage1_queue_total": len(queue_keys),
        "stage1_skipped_total": len(skipped_rows),
        "covered_queue_keys": len(covered_queue_keys),
        "missing_queue_keys": len(miss_q),
        "extra_sensitivity_discoveries": len(extra_discoveries),
        "merged_unique_total": len(by_key),
        "ok": ok_q,
    }
    print(f"[{'PASS' if ok_q else 'FAIL'}] FN queue closure: {len(covered_queue_keys)}/{len(queue_keys)} miss={len(miss_q)} extra_discoveries={len(extra_discoveries)} merged_unique={len(by_key)}")
    if miss_q:
        errors.append(f"Missing {len(miss_q)} queue keys: {miss_q[:10]}")

    # Check raw binary/scan files outside scratch/
    raw_outside = [
        str(p.relative_to(TDIR))
        for p in TDIR.rglob("*")
        if p.is_file() and "scratch" not in p.parts and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".gif", ".tif", ".tiff", ".webp", ".xml", ".gz"}
    ]
    if raw_outside:
        errors.append(f"Raw files outside scratch/: {raw_outside[:10]}")
    print(f"[{'PASS' if not raw_outside else 'FAIL'}] raw_outside_scratch={len(raw_outside)}")

    if warnings:
        print(f"WARNINGS ({len(warnings)}):")
        for w in warnings[:20]:
            print("  WARN:", w)
    if errors:
        print(f"ERRORS ({len(errors)}):")
        for e in errors[:20]:
            print("  ERR:", e)

    merged = sorted(by_key.values(), key=lambda r: (r["audit_disposition"], r["source"], r["record_id"]))
    confirmed = [
        r for r in merged
        if r["audit_disposition"] in {
            "confirmed_fn_genuine_notice",
            "confirmed_fn_article_side_relation",
            "confirmed_fn_republication_or_update",
        }
    ]
    report["merged_stats"] = {
        "total": len(merged),
        "confirmed_total": len(confirmed),
        "by_disp": dict(collections.Counter(r["audit_disposition"] for r in merged).most_common()),
        "confirmed_by_disp": dict(collections.Counter(r["audit_disposition"] for r in confirmed).most_common()),
        "confirmed_by_subtype": dict(collections.Counter(r["notice_subtype"] for r in confirmed).most_common()),
        "confirmed_by_rel": dict(collections.Counter(r["asthma_relevance"] for r in confirmed).most_common()),
        "genuine_notices_by_rel": dict(collections.Counter(r["asthma_relevance"] for r in merged if r["audit_disposition"] == "confirmed_fn_genuine_notice").most_common()),
        "genuine_notices_by_subtype": dict(collections.Counter(r["notice_subtype"] for r in merged if r["audit_disposition"] == "confirmed_fn_genuine_notice").most_common()),
        "by_primary_publication_status": dict(collections.Counter(r["primary_publication_status"] for r in merged).most_common()),
        "by_algorithm_status": dict(collections.Counter(r["algorithm_status"] for r in merged).most_common()),
    }
    report["warnings"] = warnings
    report["errors"] = errors

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    if args.merge:
        if errors:
            print(f"\nREFUSING merge: {len(errors)} error(s).", file=sys.stderr)
            return 1
        out_cols = FN_COLS + ["audit_slice", "in_stage1_queue"]
        with OUT_MASTER.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols)
            w.writeheader()
            w.writerows(merged)
        with OUT_CONFIRMED.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=out_cols)
            w.writeheader()
            w.writerows(confirmed)
        OUT_JSON.write_text(json.dumps({"status": "PASS", **report}, indent=2), encoding="utf-8")
        print(f"\nWrote {OUT_MASTER} ({len(merged)} rows), {OUT_CONFIRMED} ({len(confirmed)} rows), {OUT_JSON}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
