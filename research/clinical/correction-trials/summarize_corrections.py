#!/usr/bin/env python3
"""Merge verified shard audits and deduplicated prior notice audits into summary CSVs."""

import collections
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
CANDIDATES_CSV = BASE / "candidates.csv"
SHARD_CSVS = [BASE / f"shard{i}_audit.csv" for i in (1, 2, 3, 4)]
OUT_MERGED = BASE / "corrections_audit.csv"
OUT_COUNTS = BASE / "summary_counts.csv"

SHARED_COLS = [
    "candidate_id",
    "record",
    "pmid",
    "pmcid",
    "doi",
    "pub_year",
    "journal",
    "study_category",
    "erratum_reference",
    "erratum_pmid_or_doi",
    "erratum_url",
    "access_date",
    "access_status",
    "material_category",
    "clinical_impact_priority",
    "original_vs_corrected_summary",
    "primary_locator",
    "caveats_and_limits",
]

MERGED_COLS = SHARED_COLS + [
    "shard_assignment",
    "dedup_status",
    "oa_flag",
    "study_subtype",
    "trial_pubtype_group",
    "title",
]

VALID_MATERIAL = {
    "dosing_correction",
    "numerical_outcome_or_table_error",
    "clinical_safety_or_adverse_event",
    "sample_size_or_arm_attribution",
    "conflict_of_interest_or_disclosure",
    "minor_author_affiliation_funding_or_typo",
    "multiple_material_issues",
    "indexed_abstract_discrepancy_notice_unverified",
    "access_limited_content_unverified",
    "erratum_not_located_publicly",
}

VALID_PRIORITY = {"high", "moderate", "low", "non_material", "unverified"}

# Verified metadata carried over from research/notices/ for the 5 deduplicated rows.
DEDUP_ROWS = {
    "CT-035": {
        "erratum_pmid_or_doi": "PMID:10464829",
        "erratum_url": "https://pubmed.ncbi.nlm.nih.gov/10464829/",
        "access_date": "2026-12-28",
        "access_status": "prior_notice_audit_ext014_xml_only",
        "material_category": "access_limited_content_unverified",
        "clinical_impact_priority": "unverified",
        "original_vs_corrected_summary": (
            "Prior notice audit (EXT-014): PubMed 'Corrected and Republished Article' "
            "linked to target PMID 10464887 (Respir Med 1999). Full publisher notice text "
            "was not scraped in the prior metadata/XML audit."
        ),
        "primary_locator": "research/notices/master_notices_audit.csv (EXT-014); PubMed XML PMID 10464829",
        "caveats_and_limits": (
            "Deduplicated from novel shard work; prior audit checked PubMed metadata/XML only "
            "without scraping full publisher notice text."
        ),
    },
    "CT-106": {
        "erratum_pmid_or_doi": "PMC3677271; 10.2165/11632060-000000000-00000",
        "erratum_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3677271/",
        "access_date": "2026-12-28",
        "access_status": "prior_notice_audit_pmc_full_text",
        "material_category": "numerical_outcome_or_table_error",
        "clinical_impact_priority": "moderate",
        "original_vs_corrected_summary": (
            "Prior notice audit (EXTD-071, PMC3677271): table values corrected in "
            "budesonide/formoterol pMDI worsening-asthma study (Drugs R&D 2012, target PMC3586061)."
        ),
        "primary_locator": "research/notices/extension/extension_dispositions.csv (EXTD-071); PMC3677271 full text",
        "caveats_and_limits": (
            "Deduplicated from novel shard work; summary carried from prior PMC full-text notice audit."
        ),
    },
    "CT-108": {
        "erratum_pmid_or_doi": "PMC3966895; 10.1371/journal.pone.0093454",
        "erratum_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3966895/",
        "access_date": "2026-12-28",
        "access_status": "prior_notice_audit_pmc_full_text",
        "material_category": "multiple_material_issues",
        "clinical_impact_priority": "moderate",
        "original_vs_corrected_summary": (
            "Prior notice audit (DIR-U098, PMC3966895): numerous errors throughout residential "
            "dampness/molds asthma meta-analysis including incorrect abstract summary effect estimates, "
            "95% CIs, and heterogeneity stats (PLoS One 2014, target PMC3492391)."
        ),
        "primary_locator": "research/notices/reconciliation/true_omissions_audited.csv (DIR-U098); PMC3966895 full text",
        "caveats_and_limits": (
            "Deduplicated from novel shard work; summary carried from prior PMC full-text notice audit."
        ),
    },
    "CT-112": {
        "erratum_pmid_or_doi": "PMC3692717; 10.1371/annotation/8da4be4b-2de1-4c51-9c40-0f49dc212579",
        "erratum_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3692717/",
        "access_date": "2026-12-28",
        "access_status": "prior_notice_audit_pmc_full_text",
        "material_category": "numerical_outcome_or_table_error",
        "clinical_impact_priority": "moderate",
        "original_vs_corrected_summary": (
            "Prior notice audit (DIR-U091, PMC3692717): Figure 4 axis labels 'favours mepolizumab' "
            "and 'favours control' reversed in FEV1 meta-analysis (PLoS One 2013, target PMC3609729; "
            "arithmetic verified exact in adult-reviews report)."
        ),
        "primary_locator": "research/notices/reconciliation/true_omissions_audited.csv (DIR-U091); PMC3692717 full text; research/clinical/adult-reviews/report.md",
        "caveats_and_limits": (
            "Deduplicated from novel shard work; summary carried from prior PMC full-text notice audit "
            "and clinical meta-analysis verification."
        ),
    },
    "CT-118": {
        "erratum_pmid_or_doi": "PMC4201577; 10.1371/journal.pone.0111818",
        "erratum_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4201577/",
        "access_date": "2026-12-28",
        "access_status": "prior_notice_audit_pmc_full_text",
        "material_category": "multiple_material_issues",
        "clinical_impact_priority": "moderate",
        "original_vs_corrected_summary": (
            "Prior notice audit (DIR-U103, PMC4201577): Figures 3 and 4 incorrect in RANTES "
            "polymorphism asthma meta-analysis plus missing funding text (PLoS One 2014, target PMC4070887)."
        ),
        "primary_locator": "research/notices/reconciliation/true_omissions_audited.csv (DIR-U103); PMC4201577 full text",
        "caveats_and_limits": (
            "Deduplicated from novel shard work; summary carried from prior PMC full-text notice audit."
        ),
    },
}


def decade_label(year_str: str) -> str:
    if not year_str.isdigit():
        return "unknown"
    d = (int(year_str) // 10) * 10
    return f"{d}s"


def pubtype_group(pub_types_str: str) -> str:
    pts = {x.strip() for x in pub_types_str.split(";") if x.strip()}
    has_rct = "Randomized Controlled Trial" in pts
    has_cct = "Controlled Clinical Trial" in pts
    has_sr = "Systematic Review" in pts
    has_ma = "Meta-Analysis" in pts
    if (has_rct or has_cct) and (has_sr or has_ma):
        return "Both"
    if has_rct and has_cct:
        return "RCT+CCT"
    if has_rct:
        return "RCT_only"
    if has_cct:
        return "CCT_only"
    if has_sr and has_ma:
        return "SR+MA"
    if has_sr:
        return "SR_only"
    if has_ma:
        return "MA_only"
    return "Other"


def study_subtype(pt_group: str) -> str:
    if pt_group in ("RCT_only", "RCT+CCT"):
        return "randomized_trial_RCT_or_RCT_CCT"
    if pt_group == "CCT_only":
        return "CCT_only"
    if pt_group in ("SR_only", "MA_only", "SR+MA"):
        return "systematic_review_or_meta_analysis"
    return "other"


def access_group(row: dict) -> str:
    mc = row["material_category"]
    st = row["access_status"].lower()
    if row["dedup_status"] == "dedup_prior_notice_audit":
        return "prior_notice_audit_pmc_full_text" if "pmc_full_text" in st else "prior_notice_audit_xml_only"
    if "pubmed_corrected" in st:
        return "verified_pubmed_corrected_marker"
    if "openalex" in st:
        return "verified_openalex_reconstruction"
    if "title_verified" in st:
        return "verified_title_only"
    if mc == "erratum_not_located_publicly":
        return "erratum_not_located_publicly"
    if mc == "access_limited_content_unverified":
        return "access_limited_content_unverified"
    if "pmc" in st or "pdf" in st or "http_200" in st:
        return "verified_open_full_text"
    return "verified_other"


def main() -> None:
    with CANDIDATES_CSV.open(newline="", encoding="utf-8") as f:
        cand_rows = list(csv.DictReader(f))
    cand_by_id = {r["candidate_id"]: r for r in cand_rows}
    if len(cand_by_id) != len(cand_rows):
        raise ValueError("Duplicate candidate_id in candidates.csv")

    merged = {}
    for shard_idx, path in enumerate(SHARD_CSVS, 1):
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)
            if header != SHARED_COLS:
                raise ValueError(f"{path.name}: unexpected header {header}")
            count = 0
            for raw in reader:
                if len(raw) != len(SHARED_COLS):
                    raise ValueError(f"{path.name}: row width {len(raw)} != {len(SHARED_COLS)}")
                row = dict(zip(SHARED_COLS, raw))
                cid = row["candidate_id"]
                if cid in merged:
                    raise ValueError(f"Duplicate candidate_id across shards: {cid}")
                if cid not in cand_by_id:
                    raise ValueError(f"{path.name}: unknown candidate_id {cid}")
                cand = cand_by_id[cid]
                if cand["shard_assignment"] != str(shard_idx):
                    raise ValueError(
                        f"{path.name}: {cid} expected shard {cand['shard_assignment']}, got {shard_idx}"
                    )
                if row["material_category"] not in VALID_MATERIAL:
                    raise ValueError(f"{path.name}: {cid} invalid material_category {row['material_category']!r}")
                if row["clinical_impact_priority"] not in VALID_PRIORITY:
                    raise ValueError(f"{path.name}: {cid} invalid priority {row['clinical_impact_priority']!r}")
                row["shard_assignment"] = cand["shard_assignment"]
                row["dedup_status"] = cand["dedup_status"]
                row["oa_flag"] = cand["oa_flag"]
                pt_grp = pubtype_group(cand["pub_types"])
                row["trial_pubtype_group"] = pt_grp
                row["study_subtype"] = study_subtype(pt_grp)
                row["title"] = cand["title"]
                merged[cid] = row
                count += 1
            if count != sum(1 for c in cand_rows if c["shard_assignment"] == str(shard_idx)):
                raise ValueError(f"{path.name}: row count {count} mismatch vs candidates.csv")

    dedup_cids = [c["candidate_id"] for c in cand_rows if c["dedup_status"] == "dedup_prior_notice_audit"]
    if sorted(dedup_cids) != sorted(DEDUP_ROWS.keys()):
        raise ValueError(f"Dedup IDs mismatch: {sorted(dedup_cids)} vs {sorted(DEDUP_ROWS.keys())}")

    for cid in dedup_cids:
        cand = cand_by_id[cid]
        info = DEDUP_ROWS[cid]
        if info["material_category"] not in VALID_MATERIAL:
            raise ValueError(f"{cid}: invalid dedup material_category")
        if info["clinical_impact_priority"] not in VALID_PRIORITY:
            raise ValueError(f"{cid}: invalid dedup priority")
        pt_grp = pubtype_group(cand["pub_types"])
        row = {
            "candidate_id": cid,
            "record": cand["record"],
            "pmid": cand["pmid"],
            "pmcid": cand["pmcid"],
            "doi": cand["doi"],
            "pub_year": cand["pub_year"],
            "journal": cand["journal"],
            "study_category": cand["study_category"],
            "erratum_reference": cand["erratum_reference"],
            **info,
            "shard_assignment": "",
            "dedup_status": cand["dedup_status"],
            "oa_flag": cand["oa_flag"],
            "study_subtype": study_subtype(pt_grp),
            "trial_pubtype_group": pt_grp,
            "title": cand["title"],
        }
        merged[cid] = row

    ordered = [merged[cid] for cid in sorted(merged.keys())]
    if len(ordered) != len(cand_rows):
        raise ValueError(f"Merged row count {len(ordered)} != candidates {len(cand_rows)}")

    with OUT_MERGED.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MERGED_COLS)
        w.writeheader()
        w.writerows(ordered)

    # Build summary_counts.csv separating novel (n=116) from dedup prior notice audits (n=5).
    novel_rows = [r for r in ordered if r["dedup_status"] != "dedup_prior_notice_audit"]
    dedup_rows = [r for r in ordered if r["dedup_status"] == "dedup_prior_notice_audit"]

    dimensions = [
        ("overall", lambda r: "all_candidates"),
        ("shard", lambda r: f"shard_{r['shard_assignment']}" if r["shard_assignment"] else "dedup_no_shard"),
        ("study_category", lambda r: r["study_category"]),
        ("study_subtype", lambda r: r["study_subtype"]),
        ("trial_pubtype_group", lambda r: r["trial_pubtype_group"]),
        ("oa_flag", lambda r: r["oa_flag"]),
        ("has_pmcid", lambda r: "yes" if r["pmcid"].strip() else "no"),
        ("has_erratum_id", lambda r: "yes" if r["erratum_pmid_or_doi"].strip() else "no"),
        ("decade", lambda r: decade_label(r["pub_year"])),
        ("dedup_status", lambda r: r["dedup_status"]),
        ("material_category", lambda r: r["material_category"]),
        ("clinical_impact_priority", lambda r: r["clinical_impact_priority"]),
        ("access_status_group", access_group),
    ]

    summary_out = []
    for dim, fn in dimensions:
        nc = collections.Counter(fn(r) for r in novel_rows)
        dc = collections.Counter(fn(r) for r in dedup_rows)
        for cat in sorted(set(nc.keys()) | set(dc.keys())):
            n_val = nc[cat]
            d_val = dc[cat]
            summary_out.append(
                {
                    "dimension": dim,
                    "category": cat,
                    "novel_n": n_val,
                    "dedup_prior_n": d_val,
                    "total_n": n_val + d_val,
                }
            )

    with OUT_COUNTS.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["dimension", "category", "novel_n", "dedup_prior_n", "total_n"])
        w.writeheader()
        w.writerows(summary_out)

    print(f"Merged {len(ordered)} rows ({len(novel_rows)} novel + {len(dedup_rows)} dedup) -> {OUT_MERGED.name}")
    print(f"Wrote {len(summary_out)} summary rows -> {OUT_COUNTS.name}")
    for dim in ("study_subtype", "trial_pubtype_group", "material_category", "clinical_impact_priority", "access_status_group", "study_category", "decade"):
        print(f"\n[{dim}]")
        for r in summary_out:
            if r["dimension"] == dim:
                print(f"  {r['category']:42s} novel={r['novel_n']:3d}  dedup={r['dedup_prior_n']:2d}  total={r['total_n']:3d}")


if __name__ == "__main__":
    main()
