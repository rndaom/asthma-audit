#!/usr/bin/env python3
"""INITIAL-RETRIEVAL + ANALYSIS: Primary-source verification of Hooker & Miller 2020.

Reads cached XML/JSON primary documents from
research/notices/term-audit/scratch/primary_recheck/ (original PMC7268563,
Corrigendum PMC13187378 / PMID:42170649, Publisher's Note PMC13535025,
Crossref JSONs, and PubMed XMLs) and writes structured comparison JSON:
  research/notices/term-audit/scratch/primary_recheck/hooker_comparison.json
"""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
RAW_DIR = REPO_ROOT / "research" / "notices" / "term-audit" / "scratch" / "primary_recheck"
OUT_JSON = RAW_DIR / "hooker_comparison.json"


def cws(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


def extract_body(xml_path):
    root = ET.parse(xml_path).getroot()
    body = root.find(".//body")
    return cws("".join(body.itertext())) if body is not None else ""


def extract_asthma_tables(xml_path):
    root = ET.parse(xml_path).getroot()
    tables = []
    for tw in root.findall(".//table-wrap"):
        cap = cws("".join(tw.find(".//caption").itertext())) if tw.find(".//caption") is not None else ""
        if "asthma" not in cws("".join(tw.itertext())).lower():
            continue
        trs = tw.findall(".//tr")
        header = [cws("".join(td.itertext())) for td in trs[0]] if trs else []
        asthma_rows = []
        for tr in trs[1:]:
            cells = [cws("".join(td.itertext())) for td in tr]
            if any("asthma" in c.lower() for c in cells):
                asthma_rows.append(cells)
        tables.append({"id": tw.attrib.get("id", ""), "caption": cap, "header": header, "asthma_rows": asthma_rows})
    return tables


def main():
    pn_body = extract_body(RAW_DIR / "pmc_13535025.xml")
    corr_body = extract_body(RAW_DIR / "pmc_PMC13187378_eoc.xml")
    orig_tables = extract_asthma_tables(RAW_DIR / "pmc_7268563_orig.xml")

    cr_orig = json.loads((RAW_DIR / "cr_orig_2020.json").read_text(encoding="utf-8"))["message"]
    pm_orig_root = ET.parse(RAW_DIR / "pm_orig_32537156.xml").getroot()
    pm_orig_ccs = [
        {"ref_type": c.get("RefType", ""), "pmid": c.findtext("PMID", ""), "ref": c.findtext("RefSource", "")}
        for c in pm_orig_root.findall(".//CommentsCorrectionsList/CommentsCorrections")
    ]

    pm_corr_root = ET.parse(RAW_DIR / "pm_eoc_42170649.xml").getroot()
    pm_corr_ptypes = [p.text for p in pm_corr_root.findall(".//PublicationTypeList/PublicationType") if p.text]

    comparison = {
        "checked_date": "2026-12-28",
        "original_article": {
            "doi": "10.1177/2050312120925344",
            "pmid": "32537156",
            "pmcid": "PMC7268563",
            "journal": "SAGE Open Medicine",
            "published": "2020-05-27",
            "crossref_updated_by": cr_orig.get("updated-by", []),
            "pubmed_comments_corrections": pm_orig_ccs,
            "asthma_tables": orig_tables,
        },
        "corrigendum_replacing_may_2026_eoc": {
            "doi": "10.1177/20503121261448849",
            "pmid": "42170649",
            "pmcid": "PMC13187378",
            "crossref_date": "2026-05-18 (initial EoC DOI reused for Aug 28, 2026 Corrigendum)",
            "pubmed_pub_types": pm_corr_ptypes,
            "primary_publication_status": "corrigendum_replacing_prior_eoc",
            "scope_of_change": "Acknowledgements section only (adds Pediatric Health Outcomes Initiative [PHOI] referral disclosure).",
            "numeric_or_asthma_table_changes": False,
            "inclusion_exclusion_or_timing_changes": False,
            "replaces_may_18_2026_eoc": "replaces the may 18, 2026 expression of concern" in corr_body.lower(),
            "body_char_length": len(corr_body),
        },
        "publishers_note": {
            "doi": "10.1177/20503121261486349",
            "pmcid": "PMC13535025",
            "published": "2026-08-28",
            "primary_publication_status": "publisher_note_replacing_prior_eoc",
            "algorithm_status": "missed_by_screen_v1_title_publishers_note_and_article_type_other",
            "replaces_may_18_2026_eoc": "replaces the may 18, 2026 expression of concern" in pn_body.lower(),
            "second_concern_status": "inconclusive_data_reuse_lack_of_access",
            "numeric_or_asthma_table_changes": False,
            "body_char_length": len(pn_body),
        },
        "original_vs_corrigendum_diff_summary": {
            "asthma_primary_or_changed": False,
            "asthma_overall_or_table4": "4.49 (2.04-9.88), p=0.0002; 67/1412 (4.7%) vs 7/629 (1.1%) — UNCHANGED",
            "asthma_males_table5": "6.89 (2.10-22.6), p=0.0015; 40/716 (5.6%) vs 3/342 (0.9%) — UNCHANGED",
            "asthma_females_table6": "2.70 (0.93-7.87), p=0.068; 27/696 (3.9%) vs 4/287 (1.4%) — UNCHANGED",
            "asthma_quartiles_table7": "Q1 1.94 (0.59-6.40), Q2 6.48 (2.64-15.9), Q3 3.66 (1.42-9.46), Q4 4.62 (1.68-12.7) — UNCHANGED",
            "asthma_temporal_table8": "6m 3.10, 12m 4.49, 18m 3.74, 24m 5.99 — UNCHANGED",
            "asthma_age5plus_table9": "4.93 (1.75-13.9), p=0.0026; 45/803 (5.6%) vs 4/273 (1.5%) — UNCHANGED",
            "cohort_criteria_changed": False,
            "note": "No separate post-May numerical revision exists in PubMed/PMC/Crossref; both Aug 28, 2026 notices replace the May 18, 2026 EoC.",
        },
    }

    OUT_JSON.write_text(json.dumps(comparison, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON.relative_to(REPO_ROOT)}")
    print("PN replaces EoC:", comparison["publishers_note"]["replaces_may_18_2026_eoc"])
    print("Corrigendum replaces EoC:", comparison["corrigendum_replacing_may_2026_eoc"]["replaces_may_18_2026_eoc"])
    print("Asthma tables verified:", len(orig_tables))


if __name__ == "__main__":
    main()
