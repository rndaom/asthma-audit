#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Targeted notice==0 sensitivity supplement across all
222,757 unflagged direct records in .local/direct/.

Offline, Python 3 stdlib only. Requires no pre-existing scratch/ directory and
no network access:

1. Adjudicates all 66 filtered clinical withdrawal/removal hits from Stage 1
   to prove whether any editorial notices were hidden by the noise filter.
2. Inventories every distinct pubType across all 222,757 notice==0 records.
3. Checks all commentCorrectionList retraction/withdrawal/concern relations
   against research/relations/ to confirm 0 untracked records.
4. Audits all extCommentList (CRD) records for notice/withdrawal cues.
"""

import csv
import gzip
import json
import re
from collections import Counter
from pathlib import Path

from build_term_audit_candidates import (
    CLINICAL_REMOVAL_RE,
    CLINICAL_WITHDRAWAL_RE,
    PROBE_B_RE,
    PROBE_D_CUE_RE,
    PROBE_E_ABS_RE,
    PROBE_E_TITLE_RE,
    SCREEN_NOTICE_RE,
    get_comment_corrections,
    get_pub_types,
    norm_doi,
    norm_key,
    norm_pmcid,
    norm_text,
)

REPO_ROOT = Path(__file__).resolve().parents[4]
DIRECT_DIR = REPO_ROOT / ".local" / "direct"
OUT_DIR = REPO_ROOT / "research" / "notices" / "term-audit"
SCRATCH_DIR = OUT_DIR / "scratch"
OUT_CSV = OUT_DIR / "term_audit_clinical_filter_audit.csv"
OUT_JSON = SCRATCH_DIR / "sensitivity_supplement.json"
CHECKED_DATE = "2026-12-28"

EDITORIAL_WITHDRAW_CHECK_RE = re.compile(
    r"\b(?:this\s+(?:article|paper|manuscript|preprint|study|review)\s+has\s+been\s+(?:withdrawn|retracted|removed)|"
    r"retracted\s+by|withdrawn\s+by|notice\s+of\s+(?:withdrawal|retraction|removal)|"
    r"editorial\s+(?:withdrawal|retraction|note|notice)|publisher.{0,3}s?\s+note|"
    r"author.{0,3}s?\s+(?:withdrawal|retraction)|duplicate\s+publication)\b",
    re.I,
)
CRD_CUE_RE = re.compile(
    r"\b(?:retract\w*|withdraw\w*|errat\w*|corrig\w*|correct\w*|concern|removed|amend\w*|supersede\w*|cancel\w*|out[- ]of[- ]date)\b",
    re.I,
)


def load_relations_keys():
    rel_keys = set()
    for fn in ("actions.csv", "withdrawn_updates.csv"):
        p = REPO_ROOT / "research" / "relations" / fn
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                for col in ("target", "linked_record"):
                    k = norm_key(r.get(col, ""))
                    if k:
                        rel_keys.add(k)
    unres_keys = set()
    with open(REPO_ROOT / "research" / "relations" / "unresolved.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            k = norm_key(r.get("record", ""))
            if k:
                unres_keys.add(k)
    return rel_keys, unres_keys


def get_ext_comments(rec):
    ecl = rec.get("extCommentList")
    if isinstance(ecl, dict):
        items = ecl.get("extComment", [])
        return [items] if isinstance(items, dict) else (items if isinstance(items, list) else [])
    if isinstance(ecl, list):
        return ecl
    return []


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

    rel_keys, unres_keys = load_relations_keys()
    gz_files = sorted(DIRECT_DIR.glob("*.json.gz"))
    assert len(gz_files) == 225, f"Expected 225 pages, found {len(gz_files)}"

    seen = set()
    filtered_rows = []
    pubtype_counts = Counter()
    retraction_rel_hits = []
    retracted_pubtype_hits = []
    ext_comment_total = 0
    ext_comment_crd = 0
    ext_comment_cue_hits = []
    notice0_total = 0

    for page_idx, gz_path in enumerate(gz_files):
        with gzip.open(gz_path, "rt", encoding="utf-8") as f:
            items = json.load(f)
        for rec in items:
            src = str(rec.get("source", "")).strip()
            rid = str(rec.get("id", "")).strip()
            k = (src, rid)
            if k in seen:
                continue
            seen.add(k)

            title = norm_text(rec.get("title", ""))
            body = norm_text(rec.get("abstractText", ""))
            pub_types = get_pub_types(rec)
            typ_str = " ".join(pub_types)
            doi = norm_doi(rec.get("doi", ""))
            pmcid = norm_pmcid(rec.get("pmcid", ""))
            yr_str = str(rec.get("pubYear", "")).strip()
            lang = str(rec.get("language", "")).strip().lower()
            ccs = get_comment_corrections(rec)

            if SCREEN_NOTICE_RE.search(typ_str + " " + title):
                continue

            notice0_total += 1
            full_key = f"{src}:{rid}"

            # 1. Distinct pubTypes across all 222,757 notice==0 records
            for pt in pub_types:
                pubtype_counts[pt] += 1
                if "retract" in pt.lower() or "errat" in pt.lower() or "corrigend" in pt.lower() or "withdraw" in pt.lower():
                    retracted_pubtype_hits.append({
                        "key": full_key,
                        "pub_type": pt,
                        "title": title[:160],
                        "in_relations": full_key in rel_keys or full_key in unres_keys,
                    })

            # 2. commentCorrectionList retraction/concern/withdrawal relations
            for cc in ccs:
                rt = str(cc.get("type", "")).strip()
                rtl = rt.lower()
                if any(tok in rtl for tok in ("retract", "concern", "withdraw", "partial retraction")):
                    retraction_rel_hits.append({
                        "key": full_key,
                        "relation_type": rt,
                        "ref_id": str(cc.get("id", "")).strip(),
                        "in_relations_actions": full_key in rel_keys,
                        "in_relations_unresolved": full_key in unres_keys,
                        "title": title[:160],
                    })

            # 3. extCommentList (CRD / external commentary)
            ecs = get_ext_comments(rec)
            if ecs:
                ext_comment_total += 1
                ec_str = norm_text(ecs)
                is_crd = "crd" in ec_str.lower() or any(
                    str(x.get("extCommentSource", "")).strip().upper() == "CRD"
                    for x in ecs if isinstance(x, dict)
                )
                if is_crd:
                    ext_comment_crd += 1
                if CRD_CUE_RE.search(ec_str):
                    ext_comment_cue_hits.append({
                        "key": full_key,
                        "year": yr_str,
                        "doi": doi,
                        "is_crd": is_crd,
                        "ext_comment_snippet": ec_str[:180],
                        "title": title[:140],
                    })

            # 4. Exact 66 filtered clinical withdrawal/removal hits
            filter_reasons = []
            bm = PROBE_B_RE.findall(typ_str + " " + title)
            if bm and CLINICAL_WITHDRAWAL_RE.search(title) and not re.search(
                r"\b(?:corrections|correcting|erratums|erratas|corrigendums|eratum|errtaum|corigendum|corrigedum|retrac[a-z]{0,5}on|rectification|re-?publication|republished|duplicate\s+publication|expression|concern)\b",
                title,
                re.I,
            ):
                filter_reasons.append("probe_b_clinical_withdrawal_filtered")

            is_preprint = src == "PPR" or any("preprint" in pt.lower() for pt in pub_types)
            if is_preprint:
                vnum_gt1 = False
                try:
                    vnum_gt1 = rec.get("versionNumber") is not None and int(rec.get("versionNumber")) > 1
                except ValueError:
                    pass
                dm = PROBE_D_CUE_RE.findall(title + " " + body[:600])
                if dm and (
                    vnum_gt1
                    or any(re.search(r"withdraw|retract|remov", x, re.I) for x in dm)
                    or re.search(r"\b(?:withdraw|retract|remov)\w*", title, re.I)
                ):
                    if CLINICAL_WITHDRAWAL_RE.search(title) and not re.search(r"\b(?:retract|remov|errat|corrig|amend|replac)\w*", title, re.I):
                        filter_reasons.append("probe_d_preprint_clinical_withdrawal_filtered")

            etm = PROBE_E_TITLE_RE.findall(title)
            eam = PROBE_E_ABS_RE.findall(body)
            if etm and all(x.lower() == "removed" for x in etm) and not eam and CLINICAL_REMOVAL_RE.search(title):
                filter_reasons.append("probe_e_clinical_removal_filtered")

            if filter_reasons:
                has_ed_cue = bool(EDITORIAL_WITHDRAW_CHECK_RE.search(title + " " + body))
                disp = "possible_editorial_notice_review" if has_ed_cue else "verified_clinical_noise_not_a_notice"
                match_txt = (CLINICAL_WITHDRAWAL_RE.search(title) or CLINICAL_REMOVAL_RE.search(title))
                matched_phrase = match_txt.group(0) if match_txt else ""
                summary = (
                    f"Filtered as {';'.join(filter_reasons)} (matched '{matched_phrase}'); "
                    + ("editorial withdrawal/notice cue detected in abstract/title." if has_ed_cue else "confirmed clinical/experimental wording, no editorial notice cue.")
                )
                filtered_rows.append({
                    "source": src,
                    "record_id": rid,
                    "doi": doi,
                    "pmcid": pmcid,
                    "year": yr_str,
                    "language": lang,
                    "pub_types": "; ".join(pub_types),
                    "filter_bucket": ";".join(filter_reasons),
                    "matched_clinical_phrase": matched_phrase,
                    "has_editorial_cue_in_title_or_abs": "1" if has_ed_cue else "0",
                    "audit_disposition": disp,
                    "title": title[:200],
                    "concise_summary": summary[:160],
                    "checked_date": CHECKED_DATE,
                })

    filtered_rows.sort(key=lambda r: (r["filter_bucket"], r["source"], r["record_id"]))
    csv_cols = [
        "source", "record_id", "doi", "pmcid", "year", "language", "pub_types",
        "filter_bucket", "matched_clinical_phrase", "has_editorial_cue_in_title_or_abs",
        "audit_disposition", "title", "concise_summary", "checked_date",
    ]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_cols)
        w.writeheader()
        w.writerows(filtered_rows)

    untracked_rel = [x for x in retraction_rel_hits if not x["in_relations_actions"] and not x["in_relations_unresolved"]]
    untracked_pt = [x for x in retracted_pubtype_hits if not x["in_relations"]]

    summary = {
        "checked_date": CHECKED_DATE,
        "notice0_records_scanned": notice0_total,
        "filtered_clinical_audit": {
            "total_rows": len(filtered_rows),
            "by_bucket": dict(Counter(r["filter_bucket"] for r in filtered_rows)),
            "by_disposition": dict(Counter(r["audit_disposition"] for r in filtered_rows)),
            "editorial_cues_detected": [r for r in filtered_rows if r["has_editorial_cue_in_title_or_abs"] == "1"],
        },
        "pubtype_audit": {
            "distinct_pubtypes_count": len(pubtype_counts),
            "top_30_pubtypes": pubtype_counts.most_common(30),
            "all_pubtypes_sorted": dict(sorted(pubtype_counts.items())),
            "notice_like_pubtype_hits_count": len(retracted_pubtype_hits),
            "untracked_notice_like_pubtype_hits": untracked_pt,
        },
        "retraction_relation_audit": {
            "total_retraction_concern_withdrawal_rel_hits": len(retraction_rel_hits),
            "untracked_beyond_relations": len(untracked_rel),
            "untracked_details": untracked_rel[:20],
        },
        "ext_comment_audit": {
            "records_with_ext_comment_list": ext_comment_total,
            "records_with_crd_source": ext_comment_crd,
            "cue_hits_count": len(ext_comment_cue_hits),
            "cue_hits_sample": ext_comment_cue_hits[:20],
        },
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"[supp] notice==0 scanned: {notice0_total}")
    print(f"[supp] filtered clinical rows: {len(filtered_rows)} -> {summary['filtered_clinical_audit']['by_disposition']}")
    print(f"[supp] filtered buckets: {summary['filtered_clinical_audit']['by_bucket']}")
    print(f"[supp] distinct pubTypes: {len(pubtype_counts)}, notice-like pubType hits={len(retracted_pubtype_hits)} (untracked={len(untracked_pt)})")
    print(f"[supp] retraction/concern/withdrawal rel hits: {len(retraction_rel_hits)} (untracked beyond relations={len(untracked_rel)})")
    print(f"[supp] extCommentList total={ext_comment_total}, CRD={ext_comment_crd}, cue_hits={len(ext_comment_cue_hits)}")
    for h in summary["filtered_clinical_audit"]["editorial_cues_detected"]:
        print("  ED_CUE:", h["source"], h["record_id"], h["title"][:90])
    for h in ext_comment_cue_hits[:5]:
        print("  CRD_CUE:", h["key"], h["ext_comment_snippet"][:110])


if __name__ == "__main__":
    main()
