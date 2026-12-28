#!/usr/bin/env python3
"""Validate audit part CSVs against data/asthma-index.csv and merge master CSV."""

import argparse
import collections
import csv
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
INDEX_PATH = str(REPO_ROOT / "data" / "asthma-index.csv")
NOTICES_DIR = str(REPO_ROOT / "research" / "notices")
DEFAULT_OUT_CSV = os.path.join(NOTICES_DIR, "master_notices_audit.csv")
DEFAULT_SUMMARY_JSON = os.path.join(NOTICES_DIR, "scratch", "merge_summary.json")

REQUIRED_COLS = [
    "source_row_id",
    "source_file",
    "index_status",
    "match_field",
    "year",
    "title",
    "journal",
    "doi",
    "pmid",
    "pmcid",
    "record_url",
    "linked_notice_or_target_id",
    "linked_notice_or_target_doi",
    "linked_notice_or_target_url",
    "notice_date",
    "disposition",
    "reason_category",
    "severity_tier",
    "asthma_relevance",
    "anomaly_vs_misconduct",
    "evidence_locator",
    "evidence_summary",
    "ordinary_explanation_benchmark",
    "caveats_or_access_limit",
    "checked_date",
    "query_or_source_endpoint",
]

MASTER_EXTRA_COLS = ["record_origin", "index_pair_flag"]

COHORT_VOCAB = {
    "retracted": {
        "disposition": {
            "paywalled_notice_only",
            "verified_notice_fulltext",
            "verified_notice_metadata",
            "no_notice_found_after_search",
        },
        "reason_category": {
            "compromised_peer_review_or_papermill",
            "data_fabrication_or_falsification",
            "data_or_statistical_error",
            "duplicate_or_plagiarism",
            "ethics_irb_or_authorship",
            "image_or_figure_manipulation",
            "publisher_or_admin_withdrawal",
            "unspecified_or_paywalled",
        },
        "severity_tier": {
            "retraction_honest_or_method_error",
            "retraction_misconduct_or_papermill",
            "retraction_unspecified",
        },
        "asthma_relevance": {
            "incidental_mention",
            "non_asthma_false_positive",
            "primary_asthma_clinical",
            "primary_asthma_epi_or_review",
            "primary_asthma_preclinical",
        },
        "anomaly_vs_misconduct": {
            "administrative_or_unclear",
            "editorial_integrity_retraction",
            "honest_error_or_reanalysis",
            "proven_misconduct_or_fraud",
        },
    },
    "eoc": {
        "disposition": {
            "paywalled_notice_only",
            "verified_notice_fulltext",
            "verified_notice_metadata",
            "no_notice_found_after_search",
        },
        "reason_category": {
            "data_fabrication_or_falsification",
            "data_or_statistical_error",
            "image_or_figure_manipulation",
        },
        "severity_tier": {
            "eoc_active",
            "eoc_resolved_to_retraction",
        },
        "asthma_relevance": {
            "primary_asthma_clinical",
            "primary_asthma_epi_or_review",
            "primary_asthma_preclinical",
        },
        "anomaly_vs_misconduct": {
            "editorial_integrity_retraction",
            "proven_misconduct_or_fraud",
            "unverified_concern",
        },
    },
    "retraction_notice": {
        "disposition": {
            "paywalled_notice_only",
            "verified_notice_fulltext",
            "verified_notice_metadata",
            "no_notice_found_after_search",
        },
        "reason_category": {
            "compromised_peer_review_or_papermill",
            "data_fabrication_or_falsification",
            "data_or_statistical_error",
            "duplicate_or_plagiarism",
            "ethics_irb_or_authorship",
            "image_or_figure_manipulation",
            "publisher_or_admin_withdrawal",
            "unspecified_or_paywalled",
        },
        "severity_tier": {
            "retraction_honest_or_method_error",
            "retraction_misconduct_or_papermill",
            "retraction_unspecified",
        },
        "asthma_relevance": {
            "primary_asthma_clinical",
            "primary_asthma_epi_or_review",
            "primary_asthma_preclinical",
        },
        "anomaly_vs_misconduct": {
            "administrative_or_unclear",
            "editorial_integrity_retraction",
            "honest_error_or_reanalysis",
            "proven_misconduct_or_fraud",
        },
    },
    "errata": {
        "disposition": {
            "paywalled_erratum_text_unavailable",
            "unlinked_erratum",
            "verified_erratum_fulltext",
            "verified_erratum_metadata_only",
        },
        "reason_category": {
            "authorship_or_affiliation",
            "authorship_or_affiliation_correction",
            "coi_or_disclosure_correction",
            "data_fabrication_or_falsification",
            "data_or_statistical_correction",
            "data_or_statistical_error",
            "figure_or_image_duplication_or_replacement",
            "figure_or_image_error",
            "figure_or_image_replacement_or_label",
            "funding_or_grant_correction",
            "methods_drug_or_dosing_correction",
            "methods_or_drug_or_coi",
            "table_data_or_label_correction",
            "text_unavailable_metadata_only",
            "text_unavailable_paywalled",
            "typo_or_formatting",
            "typo_or_formatting_correction",
            "unspecified_or_paywalled",
        },
        "severity_tier": {
            "minor_authorship_or_affiliation",
            "minor_typo_or_formatting",
            "substantive_data_or_stats",
            "substantive_figure_or_image",
            "substantive_methods_or_drug_or_coi",
            "text_unavailable_unresolved",
        },
        "asthma_relevance": {
            "incidental_mention",
            "non_asthma_false_positive",
            "primary_asthma_clinical",
            "primary_asthma_epi_or_review",
            "primary_asthma_preclinical",
        },
        "anomaly_vs_misconduct": {
            "administrative_or_unclear",
            "editorial_integrity_disclosure",
            "honest_error_or_reanalysis",
            "image_or_data_anomaly_flag",
            "ordinary_editorial_or_author_correction",
            "proven_misconduct_or_fraud",
            "substantive_honest_correction",
            "unresolved_no_fulltext",
        },
    },
    "external": {
        "disposition": {
            "external_regulatory_ori_linked_retraction",
            "external_regulatory_ori_notice",
            "external_verified_corrected_republished",
            "external_verified_republication_not_error",
            "external_verified_retraction",
            "external_verified_retraction_and_replacement",
            "external_verified_withdrawal",
            "false_positive_erratum_not_retraction",
            "false_positive_non_asthma_or_incidental",
            "false_positive_openalex_cochrane_superseded",
            "false_positive_pubmed_clot_or_lung_retraction",
        },
        "reason_category": {
            "analytic_or_data_error_retracted_and_replaced",
            "compromised_peer_review_or_papermill",
            "corrected_and_republished",
            "cross_journal_republication",
            "crossref_erratum_labeled_retraction",
            "fabrication_and_falsification_proven_misconduct",
            "incidental_asthma_mention",
            "non_english_retraction",
            "retracted_conference_or_chapter",
            "retracted_publication",
            "retracted_publication_author_linked",
            "retracted_publication_non_epmc",
            "retraction_notice",
            "retraction_notice_crossref",
            "superseded_cochrane_non_asthma",
            "superseded_or_withdrawn_cochrane_review",
            "terminology_homonym_false_positive",
            "withdrawn_article_in_press",
            "withdrawn_conference_abstract",
        },
        "severity_tier": {
            "minor_conference_abstract_withdrawn",
            "minor_not_error",
            "not_applicable_false_positive",
            "substantive_correction_historical",
            "substantive_data_or_stats",
            "substantive_proven_misconduct",
            "substantive_retraction",
            "substantive_withdrawal_notice",
        },
        "asthma_relevance": {
            "airway_hyperreactivity_or_pulmonary_model",
            "direct_asthma",
            "direct_asthma_and_airway",
            "direct_or_adjacent_asthma",
            "engineering_or_ml_asthma_adjacent",
            "high_asthma_topic_not_notice",
            "incidental_or_non_asthma",
            "indirect_allergy_or_prevention",
            "non_asthma",
            "pulmonary_fibrosis_non_asthma",
        },
        "anomaly_vs_misconduct": {
            "anomaly_unresolved_without_notice_text",
            "anomaly_unspecified_without_notice_text",
            "editorial_integrity_retraction",
            "not_a_notice",
            "not_applicable",
            "ordinary_correction_non_asthma",
            "ordinary_correction_or_anomaly",
            "ordinary_editorial",
            "ordinary_editorial_versioning",
            "ordinary_error_retracted_and_replaced",
            "ordinary_metadata_quirk",
            "ordinary_withdrawal_or_unresolved",
            "proven_misconduct_ori",
        },
    },
}

FILE_SPECS = [
    ("retracted_part1.csv", "retracted", 77, range(1, 78)),
    ("eoc_audit.csv", "eoc", 6, range(155, 161)),
    ("retracted_part2.csv", "retracted", 77, range(78, 155)),
    ("retraction_notices_reconciliation.csv", "retraction_notice", 45, range(161, 206)),
    ("errata_part1.csv", "errata", 220, range(206, 426)),
    ("errata_part2.csv", "errata", 220, range(426, 646)),
]

URL_RE = re.compile(r"^https?://\S+$")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$", re.I)
PMID_RE = re.compile(r"^\d+$")
PMCID_RE = re.compile(r"^PMC\d+$", re.I)
DATE_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")


def norm_doi(val):
    if not val:
        return ""
    s = val.strip().lower()
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.strip()


def extract_rec_id(url):
    if not url:
        return ""
    m = re.search(r"/(MED|PMC|PPR|NBK)/([A-Za-z0-9]+)", url)
    return f"{m.group(1)}:{m.group(2)}" if m else ""


def extract_pmid_from_url(url):
    m = re.search(r"/MED/(\d+)", url or "")
    return m.group(1) if m else ""


def extract_pmcid_from_url(url):
    m = re.search(r"/PMC/(PMC\d+)", url or "")
    return m.group(1) if m else ""


def load_index(path=INDEX_PATH):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    by_rownum = {}
    by_recid = {}
    by_doi = {}
    by_pmid = {}
    for i, r in enumerate(rows, 1):
        recid = extract_rec_id(r["Record"])
        doi = norm_doi(r["DOI"])
        pmid = extract_pmid_from_url(r["Record"])
        entry = {
            "row_num": i,
            "raw": r,
            "rec_id": recid,
            "doi": doi,
            "pmid": pmid,
            "pmcid": extract_pmcid_from_url(r["Record"]),
        }
        by_rownum[i] = entry
        if recid:
            by_recid[recid] = entry
        if doi:
            by_doi[doi] = entry
        if pmid:
            by_pmid[pmid] = entry
    return rows, by_rownum, by_recid, by_doi, by_pmid


def build_internal_pair_map(index_rows):
    ret_ids = {}
    notice_ids = {}
    eoc_ids = {}
    for i, r in enumerate(index_rows, 1):
        rid = extract_rec_id(r["Record"])
        s = r["Index status"]
        if s == "Retracted publication":
            ret_ids[rid] = i
        elif s == "Retraction notice":
            notice_ids[rid] = i
        elif s == "Expression of concern":
            eoc_ids[rid] = i

    pair_flags = {}
    for i, r in enumerate(index_rows, 1):
        rid = extract_rec_id(r["Record"])
        s = r["Index status"]
        rel = r["Related records as indexed"]
        linked_ids = [extract_rec_id(p) for p in rel.split(" | ") if p.strip()]
        if s == "Retracted publication":
            paired_notices = [notice_ids[x] for x in linked_ids if x in notice_ids]
            paired_eocs = [eoc_ids[x] for x in linked_ids if x in eoc_ids]
            parts = []
            if paired_notices:
                parts.append("paired_notice_row:" + ",".join(str(x) for x in paired_notices))
            elif not rel.strip():
                parts.append("no_indexed_relation")
            else:
                parts.append("notice_outside_index")
            if paired_eocs:
                parts.append("paired_eoc_row:" + ",".join(str(x) for x in paired_eocs))
            pair_flags[i] = ";".join(parts)
        elif s == "Retraction notice":
            paired_rets = [ret_ids[x] for x in linked_ids if x in ret_ids]
            if paired_rets:
                pair_flags[i] = "paired_retracted_row:" + ",".join(str(x) for x in paired_rets)
            elif not rel.strip():
                pair_flags[i] = "unlinked_notice_no_indexed_relation"
            else:
                pair_flags[i] = "orphan_notice_target_outside_154"
        elif s == "Expression of concern":
            paired_rets = [ret_ids[x] for x in linked_ids if x in ret_ids]
            if paired_rets:
                pair_flags[i] = "paired_retracted_row:" + ",".join(str(x) for x in paired_rets)
            else:
                pair_flags[i] = "target_outside_154"
        else:
            pair_flags[i] = "erratum_linked" if rel.strip() else "erratum_no_indexed_relation"
    return pair_flags


def match_row_to_index(row, by_recid, by_doi, by_pmid, by_rownum):
    recid = extract_rec_id(row.get("record_url", ""))
    if recid and recid in by_recid:
        return by_recid[recid]["row_num"], "record_url"
    pmid = (row.get("pmid") or "").strip()
    if pmid and pmid in by_pmid:
        return by_pmid[pmid]["row_num"], "pmid"
    doi = norm_doi(row.get("doi", ""))
    if doi and doi in by_doi:
        return by_doi[doi]["row_num"], "doi"
    srid = (row.get("source_row_id") or "").strip()
    m = re.match(r"^(?:IDX-|ROW[-_]?|R)?(\d+)$", srid, re.I)
    if m:
        num = int(m.group(1))
        if num in by_rownum:
            return num, "source_row_id"
    return None, None


def validate_csv(path, kind, expected_count, expected_rows, index_data, is_external=False):
    _, by_rownum, by_recid, by_doi, by_pmid = index_data
    report = {
        "file": os.path.basename(path),
        "path": path,
        "exists": os.path.exists(path),
        "errors": [],
        "warnings": [],
        "row_count": 0,
        "expected_count": expected_count,
        "matched_index_rows": [],
        "unmatched_rows": [],
        "stats": {},
    }
    if not os.path.exists(path):
        report["errors"].append(f"Missing file: {path}")
        return report, []

    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        if cols != REQUIRED_COLS:
            missing = [c for c in REQUIRED_COLS if c not in cols]
            extra = [c for c in cols if c not in REQUIRED_COLS]
            if missing or extra:
                report["errors"].append(f"Column mismatch. missing={missing}, extra={extra}")
            else:
                report["warnings"].append(f"Column order differs from required order: {cols}")
        rows = list(reader)

    report["row_count"] = len(rows)
    if expected_count is not None and len(rows) != expected_count:
        report["errors"].append(f"Row count {len(rows)} != expected {expected_count}")

    seen_srid = collections.Counter()
    seen_doi = collections.defaultdict(list)
    seen_pmid = collections.defaultdict(list)
    seen_rec = collections.defaultdict(list)
    matched_nums = []

    disp_counts = collections.Counter()
    reason_counts = collections.Counter()
    sev_counts = collections.Counter()
    rel_counts = collections.Counter()
    anom_counts = collections.Counter()
    year_counts = collections.Counter()

    vocab = COHORT_VOCAB[kind]

    for idx, r in enumerate(rows, 1):
        srid = (r.get("source_row_id") or "").strip()
        seen_srid[srid] += 1
        if not srid:
            report["errors"].append(f"row {idx}: empty source_row_id")

        for req in ("source_file", "index_status", "title", "disposition", "checked_date", "query_or_source_endpoint"):
            if not (r.get(req) or "").strip():
                report["errors"].append(f"row {idx} ({srid}): empty required field '{req}'")

        disp = (r.get("disposition") or "").strip()
        if disp and disp not in vocab["disposition"]:
            report["warnings"].append(f"row {idx} ({srid}): unexpected disposition '{disp}' for cohort '{kind}'")
        disp_counts[disp] += 1

        sev = (r.get("severity_tier") or "").strip()
        if sev and sev not in vocab["severity_tier"]:
            report["warnings"].append(f"row {idx} ({srid}): unexpected severity_tier '{sev}' for cohort '{kind}'")
        sev_counts[sev] += 1

        rcat = (r.get("reason_category") or "").strip()
        if rcat and rcat not in vocab["reason_category"]:
            report["warnings"].append(f"row {idx} ({srid}): unexpected reason_category '{rcat}' for cohort '{kind}'")
        reason_counts[rcat] += 1

        arel = (r.get("asthma_relevance") or "").strip()
        if arel and arel not in vocab["asthma_relevance"]:
            report["warnings"].append(f"row {idx} ({srid}): unexpected asthma_relevance '{arel}' for cohort '{kind}'")
        rel_counts[arel] += 1

        anom = (r.get("anomaly_vs_misconduct") or "").strip()
        if anom and anom not in vocab["anomaly_vs_misconduct"]:
            report["warnings"].append(f"row {idx} ({srid}): unexpected anomaly_vs_misconduct '{anom}' for cohort '{kind}'")
        anom_counts[anom] += 1

        year_counts[(r.get("year") or "").strip()] += 1

        cdate = (r.get("checked_date") or "").strip()
        if cdate and not DATE_RE.match(cdate):
            report["errors"].append(f"row {idx} ({srid}): invalid checked_date '{cdate}'")

        ndate = (r.get("notice_date") or "").strip()
        if ndate and ndate.lower() not in ("unknown", "n/a", "unavailable", "not_found", "none") and not DATE_RE.match(ndate):
            report["warnings"].append(f"row {idx} ({srid}): non-ISO notice_date '{ndate}'")

        doi = (r.get("doi") or "").strip()
        if doi:
            nd = norm_doi(doi)
            if not DOI_RE.match(nd):
                report["warnings"].append(f"row {idx} ({srid}): malformed doi '{doi}'")
            seen_doi[nd].append(idx)

        ldoi = (r.get("linked_notice_or_target_doi") or "").strip()
        if ldoi and not any(DOI_RE.match(norm_doi(part)) for part in re.split(r"[;|,]\s*", ldoi) if part.strip()):
            report["warnings"].append(f"row {idx} ({srid}): malformed linked_notice_or_target_doi '{ldoi}'")

        pmid = (r.get("pmid") or "").strip()
        if pmid:
            if not PMID_RE.match(pmid):
                report["warnings"].append(f"row {idx} ({srid}): non-numeric pmid '{pmid}'")
            seen_pmid[pmid].append(idx)

        pmcid = (r.get("pmcid") or "").strip()
        if pmcid and not PMCID_RE.match(pmcid):
            report["warnings"].append(f"row {idx} ({srid}): malformed pmcid '{pmcid}'")

        for ucol in ("record_url", "linked_notice_or_target_url"):
            uval = (r.get(ucol) or "").strip()
            if uval:
                for part in re.split(r"\s*[|;]\s*", uval):
                    part = part.strip()
                    if part and not URL_RE.match(part):
                        report["warnings"].append(f"row {idx} ({srid}): invalid URL in {ucol}: '{part[:80]}'")

        rec_url = (r.get("record_url") or "").strip()
        if rec_url:
            seen_rec[rec_url].append(idx)

        if sev.startswith("substantive_"):
            if not (r.get("evidence_locator") or "").strip():
                report["errors"].append(f"row {idx} ({srid}): substantive erratum missing evidence_locator")
            if not (r.get("evidence_summary") or "").strip():
                report["errors"].append(f"row {idx} ({srid}): substantive erratum missing evidence_summary")

        if disp.startswith("verified_"):
            if not (r.get("evidence_locator") or "").strip():
                report["warnings"].append(f"row {idx} ({srid}): verified disposition missing evidence_locator")

        # Match against index
        mnum, mhow = match_row_to_index(r, by_recid, by_doi, by_pmid, by_rownum)
        if is_external:
            if mnum is not None and mhow != "source_row_id":
                report["errors"].append(
                    f"row {idx} ({srid}): external addition duplicates index row {mnum} via {mhow}"
                )
        else:
            if mnum is None:
                report["unmatched_rows"].append((idx, srid, r.get("doi", ""), r.get("record_url", "")))
                report["errors"].append(f"row {idx} ({srid}): could not match to data/asthma-index.csv")
            else:
                matched_nums.append(mnum)

    # Duplicate checks inside file
    for k, c in seen_srid.items():
        if k and c > 1:
            report["errors"].append(f"Duplicate source_row_id '{k}' appears {c} times")
    for k, idxs in seen_doi.items():
        if len(idxs) > 1:
            report["warnings"].append(f"Duplicate DOI '{k}' at rows {idxs}")
    for k, idxs in seen_pmid.items():
        if len(idxs) > 1:
            report["warnings"].append(f"Duplicate PMID '{k}' at rows {idxs}")
    for k, idxs in seen_rec.items():
        if len(idxs) > 1:
            report["warnings"].append(f"Duplicate record_url '{k}' at rows {idxs}")

    if not is_external and expected_rows is not None:
        exp_set = set(expected_rows)
        got_set = set(matched_nums)
        missing_nums = sorted(exp_set - got_set)
        extra_nums = sorted(got_set - exp_set)
        if missing_nums:
            report["errors"].append(f"Missing expected index rows ({len(missing_nums)}): {missing_nums[:20]}")
        if extra_nums:
            report["errors"].append(f"Unexpected index rows ({len(extra_nums)}): {extra_nums[:20]}")
        dup_nums = [n for n, c in collections.Counter(matched_nums).items() if c > 1]
        if dup_nums:
            report["errors"].append(f"Duplicate matched index rows: {dup_nums[:20]}")

    report["matched_index_rows"] = sorted(set(matched_nums))
    report["stats"] = {
        "dispositions": dict(disp_counts.most_common()),
        "reason_categories": dict(reason_counts.most_common()),
        "severity_tiers": dict(sev_counts.most_common()),
        "asthma_relevance": dict(rel_counts.most_common()),
        "anomaly_vs_misconduct": dict(anom_counts.most_common()),
        "years": dict(sorted(year_counts.items())),
    }
    return report, rows


def print_report(rep):
    status = "PASS" if not rep["errors"] else "FAIL"
    print(f"\n[{status}] {rep['file']} (rows={rep['row_count']}, expected={rep['expected_count']}, errors={len(rep['errors'])}, warnings={len(rep['warnings'])})")
    for e in rep["errors"][:25]:
        print(f"  ERROR: {e}")
    if len(rep["errors"]) > 25:
        print(f"  ... ({len(rep['errors']) - 25} more errors)")
    for w in rep["warnings"][:15]:
        print(f"  WARN:  {w}")
    if len(rep["warnings"]) > 15:
        print(f"  ... ({len(rep['warnings']) - 15} more warnings)")
    if rep["stats"].get("dispositions"):
        print("  Dispositions:", rep["stats"]["dispositions"])
    if rep["stats"].get("severity_tiers"):
        print("  Severity:    ", rep["stats"]["severity_tiers"])
    if rep["stats"].get("reason_categories"):
        print("  Reasons:     ", rep["stats"]["reason_categories"])


def main():
    parser = argparse.ArgumentParser(description="Validate and merge asthma notice audit CSVs.")
    parser.add_argument("--files", nargs="*", help="Specific CSV basenames or paths to validate.")
    parser.add_argument("--merge", action="store_true", help="Merge all validated CSVs into master_notices_audit.csv.")
    parser.add_argument("--check-index-only", action="store_true", help="Validate data/asthma-index.csv structure only.")
    parser.add_argument("--out-csv", default=DEFAULT_OUT_CSV)
    parser.add_argument("--out-json", default=DEFAULT_SUMMARY_JSON)
    args = parser.parse_args()

    index_data = load_index(INDEX_PATH)
    index_rows, by_rownum, by_recid, by_doi, by_pmid = index_data
    pair_flags = build_internal_pair_map(index_rows)

    if args.check_index_only:
        print(f"Index loaded: {len(index_rows)} rows")
        print("Status counts:", dict(collections.Counter(r["Index status"] for r in index_rows)))
        print("Pair flags summary:", dict(collections.Counter(pair_flags.values())))
        return 0

    spec_map = {name: (kind, count, rng) for name, kind, count, rng in FILE_SPECS}
    targets = []
    if args.files:
        for farg in args.files:
            base = os.path.basename(farg)
            path = farg if os.path.isabs(farg) else os.path.join(NOTICES_DIR, farg)
            if base in spec_map:
                kind, cnt, rng = spec_map[base]
                targets.append((path, kind, cnt, rng, False))
            elif base == "external_additions.csv":
                targets.append((path, "external", None, None, True))
            else:
                targets.append((path, "external", None, None, False))
    else:
        for name, kind, cnt, rng in FILE_SPECS:
            targets.append((os.path.join(NOTICES_DIR, name), kind, cnt, rng, False))
        targets.append((os.path.join(NOTICES_DIR, "external_additions.csv"), "external", None, None, True))

    all_reports = []
    indexed_merged = {}
    external_rows = []
    total_errors = 0

    for path, kind, cnt, rng, is_ext in targets:
        rep, rows = validate_csv(path, kind, cnt, rng, index_data, is_external=is_ext)
        print_report(rep)
        all_reports.append(rep)
        total_errors += len(rep["errors"])
        if is_ext:
            external_rows.extend(rows)
        else:
            for r in rows:
                mnum, _ = match_row_to_index(r, by_recid, by_doi, by_pmid, by_rownum)
                if mnum is not None:
                    indexed_merged[mnum] = r

    # Check index completeness if running full suite
    if not args.files:
        missing_global = sorted(set(range(1, len(index_rows) + 1)) - set(indexed_merged.keys()))
        if missing_global:
            print(f"\n[FAIL] GLOBAL INDEX COVERAGE: missing {len(missing_global)} rows: {missing_global[:30]}")
            total_errors += len(missing_global)
        else:
            print(f"\n[PASS] GLOBAL INDEX COVERAGE: all {len(index_rows)}/645 index rows accounted for.")

    # Write merged master CSV if requested and clean
    if args.merge:
        if total_errors > 0:
            print(f"\nREFUSING to write master CSV because {total_errors} validation error(s) remain.", file=sys.stderr)
            os.makedirs(os.path.dirname(args.out_json), exist_ok=True)
            with open(args.out_json, "w", encoding="utf-8") as f:
                json.dump({"status": "FAIL", "total_errors": total_errors, "reports": all_reports}, f, indent=2)
            return 1

        master_rows = []
        for i in range(1, len(index_rows) + 1):
            r = dict(indexed_merged[i])
            r["source_row_id"] = f"IDX-{i:03d}"
            r["source_file"] = "asthma-index.csv"
            r["record_origin"] = "index"
            r["index_pair_flag"] = pair_flags.get(i, "")
            master_rows.append(r)

        ext_seen_doi = set()
        ext_seen_pmid = set()
        ext_counter = 0
        ext_dedup_dropped = []
        for r in external_rows:
            nd = norm_doi(r.get("doi", ""))
            pm = (r.get("pmid") or "").strip()
            if (nd and nd in ext_seen_doi) or (pm and pm in ext_seen_pmid):
                ext_dedup_dropped.append({"srid": r.get("source_row_id"), "doi": nd, "pmid": pm})
                continue
            if nd:
                ext_seen_doi.add(nd)
            if pm:
                ext_seen_pmid.add(pm)
            ext_counter += 1
            mr = dict(r)
            mr["source_row_id"] = f"EXT-{ext_counter:03d}"
            mr["record_origin"] = "external_addition"
            mr["index_pair_flag"] = "external_not_in_asthma_index"
            master_rows.append(mr)

        out_cols = REQUIRED_COLS + MASTER_EXTRA_COLS
        os.makedirs(os.path.dirname(args.out_csv), exist_ok=True)
        with open(args.out_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
            writer.writeheader()
            for mr in master_rows:
                writer.writerow({c: mr.get(c, "") for c in out_cols})

        # Compute master deterministic statistics
        master_stats = {
            "total_master_rows": len(master_rows),
            "index_rows": len(index_rows),
            "external_rows_kept": ext_counter,
            "external_rows_dedup_dropped": ext_dedup_dropped,
            "by_origin_and_status": dict(
                collections.Counter(f"{r['record_origin']}|{r['index_status']}" for r in master_rows).most_common()
            ),
            "by_status_and_disposition": dict(
                collections.Counter(f"{r['index_status']}|{r['disposition']}" for r in master_rows).most_common()
            ),
            "by_status_and_severity": dict(
                collections.Counter(f"{r['index_status']}|{r['severity_tier']}" for r in master_rows).most_common()
            ),
            "by_status_and_reason": dict(
                collections.Counter(f"{r['index_status']}|{r['reason_category']}" for r in master_rows).most_common()
            ),
            "by_status_and_relevance": dict(
                collections.Counter(f"{r['index_status']}|{r['asthma_relevance']}" for r in master_rows).most_common()
            ),
            "by_status_and_anomaly": dict(
                collections.Counter(f"{r['index_status']}|{r['anomaly_vs_misconduct']}" for r in master_rows).most_common()
            ),
            "retracted_top_journals": collections.Counter(
                r["journal"] for r in master_rows if r["record_origin"] == "index" and r["index_status"] == "Retracted publication"
            ).most_common(20),
            "errata_substantive_count": sum(
                1 for r in master_rows if r["index_status"] == "Published erratum" and r["severity_tier"].startswith("substantive_")
            ),
            "index_pair_flags": dict(collections.Counter(pair_flags.values()).most_common()),
        }

        os.makedirs(os.path.dirname(args.out_json), exist_ok=True)
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(
                {"status": "PASS", "total_errors": 0, "master_stats": master_stats, "reports": all_reports},
                f,
                indent=2,
            )
        print(f"\nWrote {args.out_csv} ({len(master_rows)} rows) and {args.out_json}")
    else:
        os.makedirs(os.path.dirname(args.out_json), exist_ok=True)
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(
                {"status": "PASS" if total_errors == 0 else "FAIL", "total_errors": total_errors, "reports": all_reports},
                f,
                indent=2,
            )

    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
