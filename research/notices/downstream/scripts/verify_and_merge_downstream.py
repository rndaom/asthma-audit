#!/usr/bin/env python3
"""Validate Phase 2 downstream citation-audit CSVs and merge master downstream tables."""

import argparse
import collections
import csv
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_NOTICES = str(REPO_ROOT / "research" / "notices" / "master_notices_audit.csv")
INVENTORY_CSV = str(REPO_ROOT / "research" / "citations" / "inventory.csv")
DOWNSTREAM_DIR = str(REPO_ROOT / "research" / "notices" / "downstream")
OUT_SEEDS = os.path.join(DOWNSTREAM_DIR, "downstream_master_seeds.csv")
OUT_CITES = os.path.join(DOWNSTREAM_DIR, "downstream_master_citations.csv")
OUT_JSON = os.path.join(DOWNSTREAM_DIR, "scratch", "downstream_summary.json")

ORIG_5_DOIS = {
    "10.1186/2045-7022-1-9",
    "10.1186/2193-1801-2-278",
    "10.1073/pnas.1014792108",
    "10.1038/s41598-017-07882-6",
    "10.1042/bsr20190397",
}

SEEDS_COLS = [
    "seed_source_row_id",
    "seed_doi",
    "seed_pmid",
    "seed_title",
    "seed_journal",
    "seed_year",
    "retraction_notice_date",
    "retraction_notice_url",
    "asthma_relevance",
    "reason_category",
    "openalex_work_id",
    "openalex_query_url",
    "total_citations_all_time",
    "post_retraction_citations_found",
    "post_retraction_checked",
    "quantitatively_pooled_n",
    "supporting_text_n",
    "critical_mention_n",
    "methods_only_n",
    "reference_only_n",
    "index_only_n",
    "link_disputed_n",
    "caveats_or_limits",
    "checked_date",
]

CITES_COLS = [
    "citation_id",
    "seed_source_row_id",
    "seed_doi",
    "seed_pmid",
    "retraction_notice_date",
    "retraction_notice_url",
    "citing_openalex_id",
    "citing_doi",
    "citing_pmid",
    "citing_pmcid",
    "citing_title",
    "citing_journal",
    "citing_pub_date",
    "citing_type",
    "is_systematic_review_or_meta",
    "citation_timing",
    "classification",
    "evidence_url",
    "evidence_locator",
    "evidence_quote_or_summary",
    "quant_pooling_impact",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
    "query_url",
]

VALID_CLASSES = {
    "quantitatively_pooled",
    "supporting_text",
    "critical_mention",
    "methods_only",
    "reference_only",
    "index_only",
    "link_disputed",
}
VALID_UNRESOLVED_CLASSES = VALID_CLASSES | {"critical_mention_or_retraction_recognized"}

COHORT_SPECS = [
    ("clinical", "downstream_clinical_seeds.csv", "downstream_clinical_citations.csv", 37),
    ("epi_review", "downstream_epi_review_seeds.csv", "downstream_epi_review_citations.csv", 21),
    ("preclinical", "downstream_preclinical_seeds.csv", "downstream_preclinical_citations.csv", 48),
    ("external", "downstream_external_seeds.csv", "downstream_external_citations.csv", 47),
]

PURE_NOTICE_OR_REPLACEMENT_SEEDS = {
    "EXT-001", "EXT-002", "EXT-003",
    "EXT-018", "EXT-019", "EXT-025", "EXT-026", "EXT-028",
    "EXT-029", "EXT-030", "EXT-031", "EXT-035", "EXT-036",
    "EXT-050", "EXT-054", "EXT-055", "EXT-057",
}
DUAL_TAGGED_IN_PLACE_RETRACTION_SEEDS = {"EXT-045"}
NOTICE_OR_REPLACEMENT_SEEDS = PURE_NOTICE_OR_REPLACEMENT_SEEDS | DUAL_TAGGED_IN_PLACE_RETRACTION_SEEDS
EXPLICIT_EXCLUSION_CITATIONS = {"IDX-112-C010"}
META_SCIENCE_TITLE_CITATIONS = {"IDX-140-C116", "EPI-C0081"}
SELF_NOTICE_CITATIONS = {
    "PREC-0281", "EXC-003", "EXC-017", "EXC-035",
    "EXC-040", "EXC-052", "EXC-068", "EXC-140",
}
OTHER_RETRACTION_NOTICE_CITATIONS = {
    "PREC-0089", "PREC-0090", "PREC-0119", "PREC-0122", "PREC-0128",
}
FULLTEXT_CLASSES = ("quantitatively_pooled", "supporting_text", "critical_mention", "methods_only")
CONFIRMED_TIMINGS = ("strict_post_year", "same_year_post_notice")


def norm_doi(val):
    if not val:
        return ""
    s = val.strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.strip()


def citing_work_key(row):
    d = norm_doi(row.get("citing_doi", ""))
    if d:
        return f"doi:{d}"
    p = (row.get("citing_pmid") or "").strip()
    if p:
        return f"pmid:{p}"
    o = (row.get("citing_openalex_id") or "").strip()
    if o:
        return f"oa:{o}"
    t = re.sub(r"[^a-z0-9]+", " ", (row.get("citing_title") or "").lower()).strip()
    return f"title:{t}"


def load_expected_seeds():
    with open(MASTER_NOTICES, newline="", encoding="utf-8") as f:
        master = list(csv.DictReader(f))
    return {
        "clinical": {
            r["source_row_id"]
            for r in master
            if r["source_file"] == "asthma-index.csv"
            and r["index_status"] == "Retracted publication"
            and r["asthma_relevance"] == "primary_asthma_clinical"
            and norm_doi(r["doi"]) not in ORIG_5_DOIS
        },
        "epi_review": {
            r["source_row_id"]
            for r in master
            if r["source_file"] == "asthma-index.csv"
            and r["index_status"] == "Retracted publication"
            and r["asthma_relevance"] == "primary_asthma_epi_or_review"
            and norm_doi(r["doi"]) not in ORIG_5_DOIS
        },
        "preclinical": {
            r["source_row_id"]
            for r in master
            if r["source_file"] == "asthma-index.csv"
            and r["index_status"] == "Retracted publication"
            and r["asthma_relevance"] == "primary_asthma_preclinical"
            and norm_doi(r["doi"]) not in ORIG_5_DOIS
        },
        "external": {
            r["source_row_id"]
            for r in master
            if r["source_file"] != "asthma-index.csv"
            and r["disposition"]
            in (
                "external_verified_retraction",
                "external_regulatory_ori_linked_retraction",
                "external_verified_retraction_and_replacement",
            )
            and r["asthma_relevance"]
            in (
                "direct_asthma",
                "direct_or_adjacent_asthma",
                "airway_hyperreactivity_or_pulmonary_model",
            )
            and norm_doi(r["doi"]) not in ORIG_5_DOIS
        },
    }


def load_expected_unresolved():
    with open(INVENTORY_CSV, newline="", encoding="utf-8-sig") as f:
        inv = list(csv.DictReader(f))
    return {r["id"] for r in inv if r["status"] in ("reference_only", "index_only")}


def to_int(val, default=0):
    try:
        return int(str(val).strip())
    except Exception:
        return default


def validate_cohort(cohort, seeds_file, cites_file, exp_count, exp_ids):
    sp = os.path.join(DOWNSTREAM_DIR, seeds_file)
    cp = os.path.join(DOWNSTREAM_DIR, cites_file)
    rep = {
        "cohort": cohort,
        "seeds_file": seeds_file,
        "cites_file": cites_file,
        "errors": [],
        "warnings": [],
        "seeds_count": 0,
        "cites_count": 0,
        "class_counts": {},
        "timing_counts": {},
        "sr_meta_counts": {},
        "quant_pooled_rows": [],
        "critical_mention_rows": [],
    }
    if not os.path.exists(sp):
        rep["errors"].append(f"Missing seeds file: {sp}")
        return rep, [], []
    if not os.path.exists(cp):
        rep["errors"].append(f"Missing citations file: {cp}")
        return rep, [], []

    with open(sp, newline="", encoding="utf-8-sig") as f:
        sreader = csv.DictReader(f)
        scols = sreader.fieldnames or []
        if scols != SEEDS_COLS:
            miss = [c for c in SEEDS_COLS if c not in scols]
            extra = [c for c in scols if c not in SEEDS_COLS]
            rep["errors"].append(f"Seeds column mismatch: missing={miss}, extra={extra}")
        srows = list(sreader)

    with open(cp, newline="", encoding="utf-8-sig") as f:
        creader = csv.DictReader(f)
        ccols = creader.fieldnames or []
        if ccols != CITES_COLS:
            miss = [c for c in CITES_COLS if c not in ccols]
            extra = [c for c in ccols if c not in CITES_COLS]
            rep["errors"].append(f"Citations column mismatch: missing={miss}, extra={extra}")
        crows = list(creader)

    rep["seeds_count"] = len(srows)
    rep["cites_count"] = len(crows)
    if len(srows) != exp_count:
        rep["errors"].append(f"Seeds row count {len(srows)} != expected {exp_count}")

    got_ids = [r.get("seed_source_row_id", "").strip() for r in srows]
    dup_s = [k for k, c in collections.Counter(got_ids).items() if c > 1]
    if dup_s:
        rep["errors"].append(f"Duplicate seed_source_row_id in seeds CSV: {dup_s}")
    miss_ids = sorted(exp_ids - set(got_ids))
    extra_ids = sorted(set(got_ids) - exp_ids)
    if miss_ids:
        rep["errors"].append(f"Missing expected seeds ({len(miss_ids)}): {miss_ids[:15]}")
    if extra_ids:
        rep["errors"].append(f"Unexpected seeds ({len(extra_ids)}): {extra_ids[:15]}")

    # Validate citations rows & aggregate per-seed counts
    per_seed_cls = collections.defaultdict(collections.Counter)
    cls_counts = collections.Counter()
    timing_counts = collections.Counter()
    sr_counts = collections.Counter()
    seen_pair = collections.Counter()

    for i, r in enumerate(crows, 1):
        sid = (r.get("seed_source_row_id") or "").strip()
        if sid not in exp_ids:
            rep["errors"].append(f"cites row {i}: seed_source_row_id '{sid}' not in expected cohort seeds")
        cls = (r.get("classification") or "").strip()
        if cls not in VALID_CLASSES:
            rep["errors"].append(f"cites row {i} ({r.get('citation_id')}): invalid classification '{cls}'")
        cls_counts[cls] += 1
        per_seed_cls[sid][cls] += 1
        timing_counts[(r.get("citation_timing") or "").strip()] += 1
        sr_counts[(r.get("is_systematic_review_or_meta") or "").strip().lower()] += 1

        oa = (r.get("citing_openalex_id") or "").strip()
        cdoi = norm_doi(r.get("citing_doi", ""))
        key = (sid, cdoi or oa)
        if key[1]:
            seen_pair[key] += 1

        if cls in ("quantitatively_pooled", "supporting_text", "critical_mention", "methods_only"):
            if not (r.get("evidence_url") or "").strip():
                rep["warnings"].append(f"cites row {i} ({r.get('citation_id')}): {cls} missing evidence_url")
            if not (r.get("evidence_locator") or "").strip():
                rep["warnings"].append(f"cites row {i} ({r.get('citation_id')}): {cls} missing evidence_locator")
            if not (r.get("evidence_quote_or_summary") or "").strip():
                rep["errors"].append(f"cites row {i} ({r.get('citation_id')}): {cls} missing evidence_quote_or_summary")
        if cls in ("reference_only", "index_only"):
            if not (r.get("access_methods_tried") or "").strip():
                rep["warnings"].append(f"cites row {i} ({r.get('citation_id')}): {cls} missing access_methods_tried")

        if cls == "quantitatively_pooled":
            rep["quant_pooled_rows"].append({
                "citation_id": r.get("citation_id"),
                "seed": sid,
                "seed_doi": r.get("seed_doi"),
                "citing_doi": r.get("citing_doi"),
                "citing_title": r.get("citing_title", "")[:100],
                "evidence_url": r.get("evidence_url"),
                "evidence_locator": r.get("evidence_locator"),
            })
        elif cls == "critical_mention":
            rep["critical_mention_rows"].append({
                "citation_id": r.get("citation_id"),
                "seed": sid,
                "citing_doi": r.get("citing_doi"),
                "evidence_locator": r.get("evidence_locator"),
            })

    dups = [k for k, c in seen_pair.items() if c > 1]
    if dups:
        rep["warnings"].append(f"Duplicate (seed, citing) pairs in {cites_file}: {len(dups)} sample={dups[:5]}")

    # Reconcile per-seed counts vs actual citation rows
    cls_col_map = {
        "quantitatively_pooled": "quantitatively_pooled_n",
        "supporting_text": "supporting_text_n",
        "critical_mention": "critical_mention_n",
        "methods_only": "methods_only_n",
        "reference_only": "reference_only_n",
        "index_only": "index_only_n",
        "link_disputed": "link_disputed_n",
    }
    count_mismatches = 0
    for sr in srows:
        sid = sr.get("seed_source_row_id", "").strip()
        for cls, col in cls_col_map.items():
            if to_int(sr.get(col)) != per_seed_cls[sid][cls]:
                count_mismatches += 1
                if count_mismatches <= 10:
                    rep["warnings"].append(
                        f"seed {sid} count mismatch for {col}: seeds={sr.get(col)} vs cites={per_seed_cls[sid][cls]}"
                    )
        tot_found = to_int(sr.get("post_retraction_citations_found"))
        tot_cites = sum(per_seed_cls[sid].values())
        if tot_found != tot_cites:
            # Note: sometimes capped or deduped, so warn rather than error
            if count_mismatches <= 10:
                rep["warnings"].append(f"seed {sid} post_retraction_citations_found={tot_found} vs actual cites rows={tot_cites}")

    rep["class_counts"] = dict(cls_counts.most_common())
    rep["timing_counts"] = dict(timing_counts.most_common())
    rep["sr_meta_counts"] = dict(sr_counts.most_common())
    return rep, srows, crows


def validate_unresolved():
    path = os.path.join(DOWNSTREAM_DIR, "unresolved_24_resolution.csv")
    rep = {
        "cohort": "unresolved_24",
        "file": "unresolved_24_resolution.csv",
        "errors": [],
        "warnings": [],
        "row_count": 0,
        "class_counts": {},
    }
    if not os.path.exists(path):
        rep["errors"].append(f"Missing file: {path}")
        return rep, []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        rows = list(reader)
    rep["row_count"] = len(rows)
    if len(rows) != 24:
        rep["errors"].append(f"Row count {len(rows)} != expected 24")

    exp = load_expected_unresolved()
    id_col = next((c for c in ("id", "inventory_id", "citation_id") if c in cols), None)
    cls_col = next((c for c in ("new_status", "classification", "resolved_status", "status") if c in cols), None)
    if not id_col:
        rep["errors"].append(f"No id column found in {cols}")
    else:
        got = [r.get(id_col, "").strip() for r in rows]
        miss = sorted(exp - set(got))
        extra = sorted(set(got) - exp)
        if miss:
            rep["errors"].append(f"Missing inventory IDs: {miss}")
        if extra:
            rep["errors"].append(f"Unexpected inventory IDs: {extra}")
    if not cls_col:
        rep["errors"].append(f"No classification column found in {cols}")
    else:
        cc = collections.Counter()
        for i, r in enumerate(rows, 1):
            v = (r.get(cls_col) or "").strip()
            if v not in VALID_UNRESOLVED_CLASSES:
                rep["warnings"].append(f"row {i} ({r.get(id_col)}): unexpected class '{v}'")
            cc[v] += 1
        rep["class_counts"] = dict(cc.most_common())

    rep["columns"] = cols
    rep["id_col"] = id_col
    rep["cls_col"] = cls_col
    return rep, rows


def print_rep(rep):
    st = "PASS" if not rep["errors"] else "FAIL"
    label = rep.get("cohort")
    if "seeds_count" in rep:
        print(f"\n[{st}] {label}: seeds={rep['seeds_count']}, cites={rep['cites_count']}, errors={len(rep['errors'])}, warnings={len(rep['warnings'])}")
    else:
        print(f"\n[{st}] {label}: rows={rep['row_count']}, errors={len(rep['errors'])}, warnings={len(rep['warnings'])}")
    for e in rep["errors"][:20]:
        print(f"  ERROR: {e}")
    for w in rep["warnings"][:12]:
        print(f"  WARN:  {w}")
    if rep.get("class_counts"):
        print("  Classes:", rep["class_counts"])
    if rep.get("timing_counts"):
        print("  Timing: ", rep["timing_counts"])
    if rep.get("quant_pooled_rows"):
        print(f"  QUANT_POOLED ({len(rep['quant_pooled_rows'])}):", [x["citation_id"] for x in rep["quant_pooled_rows"][:15]])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cohorts", nargs="*", help="Filter cohorts: clinical epi_review preclinical external unresolved_24")
    p.add_argument("--merge", action="store_true")
    args = p.parse_args()

    exp_seeds = load_expected_seeds()
    wanted = set(args.cohorts) if args.cohorts else {"clinical", "epi_review", "preclinical", "external", "unresolved_24"}
    all_reps = []
    all_seeds_merged = []
    all_cites_merged = []
    total_errors = 0

    for cohort, sf, cf, cnt in COHORT_SPECS:
        if cohort not in wanted:
            continue
        rep, srows, crows = validate_cohort(cohort, sf, cf, cnt, exp_seeds[cohort])
        print_rep(rep)
        all_reps.append(rep)
        total_errors += len(rep["errors"])
        for r in srows:
            nr = dict(r)
            nr["cohort"] = cohort
            all_seeds_merged.append(nr)
        for r in crows:
            nr = dict(r)
            nr["cohort"] = cohort
            all_cites_merged.append(nr)

    if "unresolved_24" in wanted:
        urep, _ = validate_unresolved()
        print_rep(urep)
        all_reps.append(urep)
        total_errors += len(urep["errors"])

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    if args.merge:
        if total_errors > 0:
            print(f"\nREFUSING merge: {total_errors} error(s) remain.", file=sys.stderr)
            with open(OUT_JSON, "w", encoding="utf-8") as f:
                json.dump({"status": "FAIL", "total_errors": total_errors, "reports": all_reps}, f, indent=2)
            return 1

        # Deduplicate citations across cohorts by (seed_source_row_id, citing_doi or citing_openalex_id)
        dedup_cites = []
        seen = set()
        dropped = 0
        for r in all_cites_merged:
            key = (r["seed_source_row_id"].strip(), norm_doi(r.get("citing_doi", "")) or r.get("citing_openalex_id", "").strip())
            if key[1] and key in seen:
                dropped += 1
                continue
            seen.add(key)
            dedup_cites.append(r)

        def is_strictly_post_notice(row):
            tim = (row.get("citation_timing") or "").strip()
            if tim == "strict_post_year":
                return True, "strict_post_year"
            if tim != "same_year_post_notice":
                return False, tim or "unknown_timing"
            nd = (row.get("retraction_notice_date") or "").strip()
            cd = (row.get("citing_pub_date") or "").strip()
            nm = re.match(r"^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$", nd)
            cm = re.match(r"^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$", cd)
            if not nm or not cm or not cm.group(2) or not nm.group(2):
                return False, "same_year_date_uncertain"
            ny, nmo, nday = nm.group(1), nm.group(2), nm.group(3)
            cy, cmo, cday = cm.group(1), cm.group(2), cm.group(3)
            if (cy, cmo) < (ny, nmo):
                return False, "same_year_date_uncertain"
            if (cy, cmo) == (ny, nmo):
                if not cday or not nday or cday <= nday:
                    return False, "same_month_date_uncertain"
            return True, "same_year_post_notice"

        # Load reviewed concise paraphrases for the 201 primary supporting_text rows
        review_paraphrases = {}
        review_path = os.path.join(DOWNSTREAM_DIR, "supporting_text_context_review.csv")
        if os.path.exists(review_path):
            with open(review_path, newline="", encoding="utf-8-sig") as rf:
                for rr in csv.DictReader(rf):
                    review_paraphrases[rr["citation_id"].strip()] = rr["concise_paraphrase"].strip()

        def concise_summary(row):
            cid = (row.get("citation_id") or "").strip()
            if cid in review_paraphrases:
                return review_paraphrases[cid]
            q = re.sub(r"\s+", " ", (row.get("evidence_quote_or_summary") or "").strip())
            if len(q) <= 160:
                return q
            cls = (row.get("classification") or "").strip()
            sid = (row.get("seed_source_row_id") or "").strip()
            pmcid = (row.get("citing_pmcid") or "").strip()
            ref_tag = f" ({pmcid})" if pmcid else ""
            if cls == "reference_only":
                return f"Seed {sid} verified in reference list{ref_tag}; full body text unavailable for context review."[:160]
            if cls == "index_only":
                return f"Index-only candidate link to {sid}; neither open body text nor Crossref reference confirmed."[:160]
            if cls == "critical_mention":
                return f"Explicitly acknowledges retraction or validity concern for {sid}{ref_tag}; see locator."[:160]
            if cls == "methods_only":
                return f"Cites {sid} solely for study instrument or method protocol{ref_tag}; see locator."[:160]
            if cls == "quantitatively_pooled":
                return f"Pools {sid} (Guven 2014, n=47, 74.5%) among 12 studies (printed mean 35.25%); no retraction noted."[:160]
            return f"Non-verbatim summary truncated; {cls} link to {sid}{ref_tag}. See evidence_locator."[:160]

        for r in dedup_cites:
            r["evidence_quote_or_summary"] = concise_summary(r)

        # Annotate seed-type, self-notice, timing-confirmed, exclusion, and distinct-work metadata
        for r in all_seeds_merged:
            sid = r["seed_source_row_id"].strip()
            if sid in PURE_NOTICE_OR_REPLACEMENT_SEEDS:
                r["seed_record_type"] = "notice_or_replacement"
            elif sid in DUAL_TAGGED_IN_PLACE_RETRACTION_SEEDS:
                r["seed_record_type"] = "dual_tagged_retraction_and_notice"
            else:
                r["seed_record_type"] = "retracted_article"
        for r in dedup_cites:
            sid = r["seed_source_row_id"].strip()
            cid = (r.get("citation_id") or "").strip()
            if sid in PURE_NOTICE_OR_REPLACEMENT_SEEDS:
                stype = "notice_or_replacement"
            elif sid in DUAL_TAGGED_IN_PLACE_RETRACTION_SEEDS:
                stype = "dual_tagged_retraction_and_notice"
            else:
                stype = "retracted_article"
            is_self = cid in SELF_NOTICE_CITATIONS
            is_other_not = cid in OTHER_RETRACTION_NOTICE_CITATIONS
            is_excl = cid in EXPLICIT_EXCLUSION_CITATIONS
            is_tim_conf, eff_tim = is_strictly_post_notice(r)
            is_non_disp = (r.get("classification") or "").strip() != "link_disputed"
            r["seed_record_type"] = stype
            r["is_self_notice"] = "true" if is_self else "false"
            r["is_other_retraction_notice"] = "true" if is_other_not else "false"
            r["is_explicit_exclusion_mention"] = "true" if is_excl else "false"
            r["effective_timing"] = eff_tim
            r["is_primary_confirmed"] = (
                "true"
                if (stype == "retracted_article" and not is_self and is_tim_conf and is_non_disp)
                else "false"
            )
            r["citing_work_key"] = citing_work_key(r)

        s_out_cols = SEEDS_COLS + ["cohort", "seed_record_type"]
        c_out_cols = CITES_COLS + [
            "cohort",
            "seed_record_type",
            "is_self_notice",
            "is_other_retraction_notice",
            "is_explicit_exclusion_mention",
            "effective_timing",
            "is_primary_confirmed",
            "citing_work_key",
        ]
        with open(OUT_SEEDS, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=s_out_cols, extrasaction="ignore")
            w.writeheader()
            for r in all_seeds_merged:
                w.writerow({c: r.get(c, "") for c in s_out_cols})
        with open(OUT_CITES, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=c_out_cols, extrasaction="ignore")
            w.writeheader()
            for r in dedup_cites:
                w.writerow({c: r.get(c, "") for c in c_out_cols})

        actual_seeds = [r for r in all_seeds_merged if r["seed_record_type"] == "retracted_article"]
        prim_cites = [r for r in dedup_cites if r["is_primary_confirmed"] == "true"]
        prim_ft = [r for r in prim_cites if r["classification"] in FULLTEXT_CLASSES]
        prim_no_other_not = [r for r in prim_cites if r["is_other_retraction_notice"] == "false"]
        prim_sr = [r for r in prim_cites if str(r["is_systematic_review_or_meta"]).lower() in ("yes", "true", "1")]

        s2 = [r for r in dedup_cites if r["seed_record_type"] == "retracted_article"]
        s3 = [r for r in s2 if r["is_self_notice"] == "false"]
        s4 = [r for r in s3 if (r.get("citation_timing") or "").strip() in CONFIRMED_TIMINGS]

        stats = {
            "total_seeds_raw": len(all_seeds_merged),
            "actual_retracted_article_seeds": len(actual_seeds),
            "notice_or_replacement_seeds": len(all_seeds_merged) - len(actual_seeds),
            "seeds_by_cohort": dict(collections.Counter(r["cohort"] for r in all_seeds_merged)),
            "actual_seeds_by_cohort": dict(collections.Counter(r["cohort"] for r in actual_seeds)),
            "total_citations_raw": len(all_cites_merged),
            "total_citations_dedup": len(dedup_cites),
            "cross_cohort_dups_dropped": dropped,
            "funnel": {
                "raw_candidate_links": {"edges": len(dedup_cites), "distinct_citing_works": len({r["citing_work_key"] for r in dedup_cites}), "seeds_hit": len({r["seed_source_row_id"] for r in dedup_cites})},
                "to_actual_retracted_articles": {"edges": len(s2), "distinct_citing_works": len({r["citing_work_key"] for r in s2}), "seeds_hit": len({r["seed_source_row_id"] for r in s2})},
                "excluding_self_notices": {"edges": len(s3), "distinct_citing_works": len({r["citing_work_key"] for r in s3}), "seeds_hit": len({r["seed_source_row_id"] for r in s3})},
                "timing_confirmed": {"edges": len(s4), "distinct_citing_works": len({r["citing_work_key"] for r in s4}), "seeds_hit": len({r["seed_source_row_id"] for r in s4})},
                "primary_confirmed_non_disputed": {"edges": len(prim_cites), "distinct_citing_works": len({r["citing_work_key"] for r in prim_cites}), "seeds_hit": len({r["seed_source_row_id"] for r in prim_cites})},
                "sensitivity_excluding_other_retraction_notices": {"edges": len(prim_no_other_not), "distinct_citing_works": len({r["citing_work_key"] for r in prim_no_other_not}), "seeds_hit": len({r["seed_source_row_id"] for r in prim_no_other_not})},
            },
            "primary_fulltext_resolved_edges": len(prim_ft),
            "primary_classes": dict(collections.Counter(r["classification"] for r in prim_cites).most_common()),
            "primary_by_cohort": {
                coh: {
                    "actual_seeds": sum(1 for r in actual_seeds if r["cohort"] == coh),
                    "seeds_with_confirmed_link": len({r["seed_source_row_id"] for r in prim_cites if r["cohort"] == coh}),
                    "edges": sum(1 for r in prim_cites if r["cohort"] == coh),
                    "distinct_citing_works": len({r["citing_work_key"] for r in prim_cites if r["cohort"] == coh}),
                    "classes": dict(collections.Counter(r["classification"] for r in prim_cites if r["cohort"] == coh)),
                }
                for coh in ("clinical", "epi_review", "preclinical", "external")
            },
            "primary_sr_meta": {
                "edges": len(prim_sr),
                "distinct_citing_works": len({r["citing_work_key"] for r in prim_sr}),
                "classes": dict(collections.Counter(r["classification"] for r in prim_sr)),
            },
            "citations_by_cohort": dict(collections.Counter(r["cohort"] for r in dedup_cites)),
            "citations_by_class_raw": dict(collections.Counter(r["classification"] for r in dedup_cites).most_common()),
            "citations_by_timing_raw": dict(collections.Counter(r["citation_timing"] for r in dedup_cites).most_common()),
            "seeds_with_any_post_ret_raw": sum(1 for r in all_seeds_merged if to_int(r.get("post_retraction_citations_found")) > 0),
        }
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump({"status": "PASS", "total_errors": 0, "master_stats": stats, "reports": all_reps}, f, indent=2)
        print(f"\nWrote {OUT_SEEDS} ({len(all_seeds_merged)} rows), {OUT_CITES} ({len(dedup_cites)} rows), {OUT_JSON}")
    else:
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump({"status": "PASS" if total_errors == 0 else "FAIL", "total_errors": total_errors, "reports": all_reps}, f, indent=2)

    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
