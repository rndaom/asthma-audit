#!/usr/bin/env python3
"""INITIAL-RETRIEVAL: Audit Part 1 (queue_index 0..79, 80 MED rows) of broad-0300.

Fetches PubMed efetch XML (primary + linked target articles) and PMC efetch XML
into research/notices/broad-0300/scratch/p1/, saving broad_0300_part1_audit.csv
(80 rows, 31 columns).
"""

import argparse
import csv
import json
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
QUEUE_CSV = REPO_ROOT / "research" / "notices" / "broad-0300" / "scratch" / "screen" / "broad_0300_new_queue.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0300"
SCRATCH = OUT_DIR / "scratch" / "p1"
OUT_CSV = OUT_DIR / "broad_0300_part1_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

CSV_COLS = [
    "b300_id",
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


def http_get(url: str, timeout: int = 35) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, f"ERROR: {e}"


def npmcid(p: str) -> str:
    m = re.search(r"(PMC\d+)", str(p or ""), re.I)
    return m.group(1).upper() if m else ""


def text_of(el) -> str:
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


def select_slice() -> list[dict]:
    with QUEUE_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows[:80]


def parse_pubmed_xml(xml_text: str) -> dict[str, dict]:
    out = {}
    if not xml_text or not xml_text.strip().startswith("<"):
        return out
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return out
    for art in root.findall(".//PubmedArticle"):
        p_el = art.find("./MedlineCitation/PMID")
        if p_el is None or not p_el.text:
            continue
        pmid = p_el.text.strip()
        doi, pmcid = "", ""
        for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
            t = aid.attrib.get("IdType", "")
            if t == "doi" and not doi and aid.text:
                doi = aid.text.strip()
            elif t == "pmc" and not pmcid and aid.text:
                pmcid = npmcid(aid.text)
        title = text_of(art.find("./MedlineCitation/Article/ArticleTitle"))
        journal = text_of(art.find("./MedlineCitation/Article/Journal/Title"))
        ptypes = [text_of(pt) for pt in art.findall("./MedlineCitation/Article/PublicationTypeList/PublicationType")]
        abs_parts = [text_of(ab) for ab in art.findall("./MedlineCitation/Article/Abstract/AbstractText")]
        comments = []
        for cc in art.findall("./MedlineCitation/CommentsCorrectionsList/CommentsCorrections"):
            comments.append({
                "ref_type": cc.attrib.get("RefType", ""),
                "ref_source": text_of(cc.find("RefSource")),
                "pmid": text_of(cc.find("PMID")),
            })
        out[pmid] = {
            "pmid": pmid,
            "doi": doi,
            "pmcid": pmcid,
            "title": title,
            "journal": journal,
            "pub_types": ptypes,
            "abstract": " ".join(x for x in abs_parts if x),
            "comments": comments,
        }
    return out


def parse_pmc_xml(xml_text: str) -> dict:
    if not xml_text or not xml_text.strip().startswith("<"):
        return {"status": "empty", "body": ""}
    if "does not allow downloading of the full text in XML" in xml_text:
        return {"status": "restricted_stub", "body": ""}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return {"status": "parse_error", "body": ""}
    body_txt = " ".join(text_of(n) for n in root.findall(".//body"))
    abs_txt = " ".join(text_of(n) for n in root.findall(".//abstract"))
    return {"status": "fulltext_ok", "body": (body_txt or abs_txt)[:1600]}


def cmd_fetch():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    items = select_slice()
    print(f"Selected {len(items)} rows in broad-0300 Part 1 (0..79).", flush=True)

    med_ids = [x["record_id"] for x in items]
    pm_cache = SCRATCH / "pubmed_med80.xml"
    if pm_cache.exists():
        pm_xml = pm_cache.read_text(encoding="utf-8", errors="replace")
    else:
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(med_ids)}"
        code, pm_xml = http_get(url, timeout=45)
        print(f"[pubmed MED {len(med_ids)}] HTTP {code} ({len(pm_xml)} bytes)", flush=True)
        if code == 200 and pm_xml.strip().startswith("<"):
            pm_cache.write_text(pm_xml, encoding="utf-8")
        time.sleep(0.4)
    pm_data = parse_pubmed_xml(pm_xml)

    # Linked target/notice PMIDs
    linked_ids = set()
    for rec in pm_data.values():
        for cc in rec.get("comments", []):
            if cc.get("pmid") and cc["pmid"] not in pm_data and cc.get("ref_type") in (
                "ErratumFor", "RetractionOf", "RetractionIn", "ExpressionOfConcernFor", "ExpressionOfConcernIn"
            ):
                linked_ids.add(cc["pmid"])

    linked_data = {}
    if linked_ids:
        lcache = SCRATCH / "pubmed_linked.xml"
        if lcache.exists():
            lxml = lcache.read_text(encoding="utf-8", errors="replace")
        else:
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(sorted(linked_ids))}"
            code, lxml = http_get(url, timeout=45)
            print(f"[pubmed linked {len(linked_ids)}] HTTP {code} ({len(lxml)} bytes)", flush=True)
            if code == 200 and lxml.strip().startswith("<"):
                lcache.write_text(lxml, encoding="utf-8")
            time.sleep(0.4)
        linked_data = parse_pubmed_xml(lxml)

    # Fetch PMC XML for every record with a PMCID
    pmc_ids = set()
    for x in items:
        pm = pm_data.get(x["record_id"], {})
        pmcid = npmcid(x.get("pmcid")) or pm.get("pmcid", "")
        if pmcid:
            pmc_ids.add(pmcid)

    print(f"Fetching PMC XML for {len(pmc_ids)} PMCIDs...", flush=True)
    pmc_parsed = {}
    for pmcid in sorted(pmc_ids):
        p = SCRATCH / f"pmc_{pmcid}.xml"
        if p.exists():
            xml_text = p.read_text(encoding="utf-8", errors="replace")
        else:
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&retmode=xml&id={pmcid}"
            code, xml_text = http_get(url, timeout=30)
            if code == 429:
                time.sleep(2.0)
                code, xml_text = http_get(url, timeout=30)
            print(f"  [pmc {pmcid}] HTTP {code} ({len(xml_text)} bytes)", flush=True)
            if code == 200 and xml_text.strip().startswith("<"):
                p.write_text(xml_text, encoding="utf-8")
            time.sleep(0.5)
        pmc_parsed[pmcid] = parse_pmc_xml(xml_text)

    enriched = []
    dump = []
    for i, x in enumerate(items, start=1):
        rid = x["record_id"]
        pm = pm_data.get(rid, {})
        pmcid = npmcid(x.get("pmcid")) or pm.get("pmcid", "")
        pmc = pmc_parsed.get(pmcid, {}) if pmcid else {}
        body = pmc.get("body") or pm.get("abstract") or ""

        t_pmid, t_doi, t_title, t_abs = "", "", "", ""
        for cc in pm.get("comments", []):
            if cc.get("ref_type") in ("ErratumFor", "RetractionOf", "RetractionIn", "ExpressionOfConcernFor", "ExpressionOfConcernIn"):
                t_pmid = cc.get("pmid", "")
                md = re.search(r"doi:\s*(\S+)", cc.get("ref_source") or "", re.I)
                if md:
                    t_doi = md.group(1).rstrip(".")
                if t_pmid in linked_data:
                    t_title = linked_data[t_pmid].get("title", "")
                    t_abs = linked_data[t_pmid].get("abstract", "")
                elif t_pmid in pm_data:
                    t_title = pm_data[t_pmid].get("title", "")
                    t_abs = pm_data[t_pmid].get("abstract", "")
                break

        rec = dict(x)
        rec["b300_id"] = f"B300-P1-{i:03d}"
        rec["doi_resolved"] = x.get("doi") or pm.get("doi", "")
        rec["pmcid_resolved"] = pmcid
        rec["title"] = pm.get("title", "")
        rec["journal"] = pm.get("journal", "")
        rec["pub_types"] = "; ".join(pm.get("pub_types", []))
        rec["comments"] = pm.get("comments", [])
        rec["pmc_status"] = pmc.get("status", "none")
        rec["body_snippet"] = body[:1200]
        rec["target_pmid"] = t_pmid
        rec["target_doi"] = t_doi
        rec["target_title"] = t_title
        rec["target_abs_snippet"] = t_abs[:400]
        enriched.append(rec)

        dump.append(
            f"=== {rec['b300_id']} | MED:{rid} | yr={x['year']} | pmc={rec['pmc_status']} | {rec['pub_types']} ===\n"
            f"TITLE: {rec['title']}\n"
            f"JOURNAL: {rec['journal']} | DOI: {rec['doi_resolved']} | PMCID: {pmcid} | TARGET: {t_pmid} {t_doi}\n"
            f"T_TITLE: {t_title[:120]}\n"
            f"TEXT: {body[:340]}\n"
            f"T_ABS: {t_abs[:200]}\n"
        )

    (SCRATCH / "enriched_80.json").write_text(json.dumps(enriched, indent=2, ensure_ascii=False), encoding="utf-8")
    (SCRATCH / "dump_80.txt").write_text("\n".join(dump), encoding="utf-8")
    print(f"FETCH DONE. Enriched={len(enriched)} records, wrote dump_80.txt")


OVERRIDES = {
    # Retractions & retraction notices
    "B300-P1-001": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted snoring/oropharyngeal airway imaging paper (redundant publication; PMC2698137)."),
    "B300-P1-002": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted camomile severe contact dermatitis case report; patient consent withdrawn (notice PMID:23937888)."),
    "B300-P1-003": ("genuine_previously_missed_action", "retraction_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retraction notice for camomile contact dermatitis case report (PMID:23855780); consent withdrawn."),
    "B300-P1-005": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "not_applicable_metadata_sufficient", "Retracted nephrology letter in Iran J Allergy Asthma Immunol (retraction notice PMID:25780891)."),
    "B300-P1-006": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "not_applicable_metadata_sufficient", "Retracted IgA nephropathy letter in Iran J Allergy Asthma Immunol (retraction notice PMID:25780891)."),
    "B300-P1-007": ("genuine_previously_missed_action", "retraction_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Retraction notice comment on safe exposure level for diacetyl (occupational airway hazard); PMC XML body absent."),
    "B300-P1-008": ("genuine_previously_missed_action", "retraction_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "not_applicable_metadata_sufficient", "Shared retraction announcement in Iran J Allergy Asthma Immunol covering nephrology letters (PMID:24338261, 24659127)."),
    "B300-P1-029": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted Lantana camara pollen allergy proteomics study (retraction notice PMID:39748234)."),
    "B300-P1-032": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted mouse COPD salidroside study: authors lacked required animal ethics approval (notice PMID:36725472)."),
    "B300-P1-043": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Ahead-of-print COPD action plans study withdrawn by publisher (reason not specified in PubMed)."),
    "B300-P1-046": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted NSCLC miR-181a-5p/IL-17/VCAM-1 study (retraction notice PMID:37697991)."),
    "B300-P1-057": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted COPD cigarette smoke ER-stress study (retraction notice PMID:42024883)."),
    "B300-P1-071": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted RCT on sufentanil dose selection for cough suppression (PMC5894202)."),
    "B300-P1-074": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted COPD airway smooth muscle H2S anti-inflammatory study (PMC5944010)."),
    "B300-P1-078": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted Tremella polysaccharides A549 LPS apoptosis/autophagy study (PMC5958729)."),
    "B300-P1-079": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted NHANES low-testosterone and kidney stones study (PMC5984232)."),
    # False positives (not_a_notice)
    "B300-P1-026": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: Russian COPD spa-therapy article using 'correction' for treating comorbid anxiety/depression."),
    "B300-P1-034": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: late surfactant RCT in preterm infants using '1-Year Corrected Age' in title."),
    "B300-P1-045": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: childhood food allergy prevalence study using 'Correction of Unnecessary Avoidance' in title."),
    # High-value / verified substantive & minor errata
    "B300-P1-004": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "secondary_or_other_result_error", "recovered_pmc_xml", "Results errors in egg-allergy IgE/IgG4 paper: PFC/NFC labels swapped (4.83 vs 46.71) and significance reversed; conclusions unchanged."),
    "B300-P1-010": ("genuine_previously_missed_action", "minor_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Minor erratum in high-throughput screening paper (PMC4832979); non-asthma."),
    "B300-P1-013": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Corrected republication of transcutaneous vs arterial CO2 concordance study (PMC4647282)."),
    "B300-P1-015": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Replaces Tables 1-3 (pp. 30-31) and Figure 3 (p. 33) in rupatadine vs cetirizine perennial allergic rhinitis RCT."),
    "B300-P1-016": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Minor erratum for butter tolerance in cow's-milk-allergic children (PMC4713883)."),
    "B300-P1-019": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Table 4 column heading changed from 'Odds ratio' to 'Hazard ratio' in COPD eosinophilia readmission/mortality study."),
    "B300-P1-020": ("genuine_previously_missed_action", "substantive_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "secondary_or_other_result_error", "recovered_pmc_xml", "Table 3 OR (95% CI) for non-vaccine serotypes in IPD 28-day mortality corrected to 1.5 (0.8-3.0)."),
    "B300-P1-021": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Acknowledgments funding text correction in COPD Short Physical Performance Battery study."),
    "B300-P1-022": ("genuine_previously_missed_action", "minor_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Funding statement corrected in SCID NK-cell immunity JACI paper (journal match only)."),
    "B300-P1-023": ("genuine_previously_missed_action", "substantive_erratum", "direct_asthma", "yes_secondary_or_other_outcome", "yes_asthma_secondary_or_covariate_or_text", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "ERICA Brazilian adolescent asthma prevalence: p. 3 items a/b replaced English wheezing and doctor-diagnosed asthma questions with Portuguese."),
    "B300-P1-024": ("genuine_previously_missed_action", "minor_erratum", "direct_asthma", "yes_subgroup_or_covariate", "yes_asthma_secondary_or_covariate_or_text", "figure_or_display_error", "recovered_pmc_xml", "Table 1 footnote (c) wording corrected for linear regression P-values with natural log-transformed FeNO (asthma covariate shown)."),
    "B300-P1-025": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Food allergy multi-OIT supplemental methods ll. 86-88 corrected: food flours dispensed separately, not mixed in one cup."),
    "B300-P1-028": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Author institutional affiliation corrected in COPD triple-therapy inhaler withdrawal study."),
    "B300-P1-031": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Adds omitted last author (Ciro Casanova) in CHAIN COPD phenotype study (abstract mentions asthma-COPD overlap)."),
    "B300-P1-033": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Replaces duplicated left two micrographs in Fig. 7C of WNT-5A COPD lung-repair study; online HTML/PDF corrected."),
    "B300-P1-035": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Author name spelling corrected (Vera van Kempen to Vera van Kampen) in WAO allergology safety statement."),
    "B300-P1-036": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Inclusion period corrected to Jan 1, 2010–Dec 31, 2011 (from 2009 on p. 2749 and 2011 on p. 2750) in COPD ICS/LABA study."),
    "B300-P1-037": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Abstract Results adds omitted 48 paucigranulocytic COPD exacerbations excluded from eosinophilic vs neutrophilic comparison."),
    "B300-P1-038": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "dose_reporting_error", "recovered_pmc_xml", "SHINE COPD Fig. 5 x-axis dose labels corrected: IND 110 to 150 ug od, GLY 110 to 50 ug od."),
    "B300-P1-039": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Adds omitted Momento Medico srl funding/editorial-assistance disclosure in COPD aclidinium review."),
    "B300-P1-040": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Author surname spelling corrected (M. R. Kaitov to M. R. Khaitov) in EIP on AHA chronic respiratory programme paper."),
    "B300-P1-041": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Adds missing Flight Attendant Medical Research Institute funding note in COPD sulforaphane RCT."),
    "B300-P1-042": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Corrects eighth author name spelling (Goran Dellgren) in COPD BET-protein gene expression paper."),
    "B300-P1-048": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Removes duplicated 'in UK primary care:' phrase in typeset title of COPD prescribing study."),
    "B300-P1-049": ("genuine_previously_missed_action", "substantive_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "dose_reporting_error", "recovered_pmc_xml", "Corrects probiotic dose in Tables 1-2 and Results text from 2x10^10 to 1x10^10 CFU/day (20x to 10x product dose)."),
    "B300-P1-050": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Clarifies WHO FRAX fracture-risk tool description in osteoporosis-in-COPD recommendations."),
    "B300-P1-051": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Corrects fourth author name spelling in COPD N-acetylcysteine vs theophylline CABG paper."),
    "B300-P1-052": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Restores omitted key defining symbols in Fig. 3 of peanut allergy/filaggrin mutation JACI study."),
    "B300-P1-053": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Adds omitted BM4SIT EU grant 601763 funding in allergic rhinoconjunctivitis AIT protocol."),
    "B300-P1-054": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Adds omitted BM4SIT EU grant 601763 funding in insect venom allergy AIT protocol."),
    "B300-P1-055": ("genuine_previously_missed_action", "minor_erratum", "direct_asthma", "no_non_asthma_outcome", "yes_asthma_secondary_or_covariate_or_text", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Corrects author spelling (Malayka Rahmen to Malayka Rahman) in U-BIOPRED EU asthma patient-involvement commentary."),
    "B300-P1-056": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Corrects affiliation #4 in mouse OVA Th2 allergic airway inflammation ferulic acid paper."),
    "B300-P1-066": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Reverses affiliations and corrects Fig. 4 title/legend in COPD SUV39H1 inflammation paper."),
    "B300-P1-067": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Minor erratum in serum response factor paper (PMC5819583)."),
    "B300-P1-068": ("genuine_previously_missed_action", "minor_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Minor erratum in IRAK4 deficiency recurrent pneumococcal infection case report."),
    "B300-P1-069": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Minor author correction in home NIV pressure study (PMC5864719)."),
    "B300-P1-070": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "secondary_or_other_result_error", "recovered_pmc_xml", "Table 3 PPSV23 titer inequality signs (> / < to >= / <=) and 1000x unit error (mg/mL to ug/mL) corrected; footnote updated."),
    "B300-P1-072": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Abstract Conclusions direction reversed in COPD bronchodilator review: 'decrease of basal IC' corrected to 'increase of basal IC'."),
    "B300-P1-073": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "secondary_or_other_result_error", "recovered_pmc_xml", "Replaces Table 1 FEV1/FVC values in tobacco-smoke vs biomass-smoke COPD comparison study."),
    "B300-P1-075": ("genuine_previously_missed_action", "minor_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Minor correction in adjuvant probiotics/microbiome paper (PMC6027069)."),
    "B300-P1-076": ("genuine_previously_missed_action", "substantive_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "secondary_or_other_result_error", "recovered_pmc_xml", "Reports statistical errors in text and Tables 1+ of dexmedetomidine epiduroscopy retrospective study."),
    "B300-P1-080": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pubmed_abstract_or_open_html", "Nature Author Correction: 2 misassigned mouse genotypes in Extended Data Fig. 9d (Treg %; significance unchanged)."),
    # Unrecovered / XML-body-absent errata
    "B300-P1-009": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Published erratum for NPAS3 lung-development paper; PMC XML body absent (PDF unchecked)."),
    "B300-P1-011": ("unknown_or_access_limited", "unknown_erratum_or_notice", "direct_asthma", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "J Asthma erratum for acute childhood asthma treatment systematic review (PMID:26303207); no PMC XML."),
    "B300-P1-012": ("unknown_or_access_limited", "unknown_erratum_or_notice", "direct_asthma", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Corrigendum for CTS/CPS preschooler asthma position statement (PMID:25893310); PMC XML restricted stub."),
    "B300-P1-014": ("unknown_or_access_limited", "unknown_erratum_or_notice", "non_asthma_broad_hit", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "HIV microarray correction; no PMC XML or abstract available."),
    "B300-P1-017": ("unknown_or_access_limited", "unknown_erratum_or_notice", "unknown_or_unverified", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Corrigendum with restricted PMC XML stub and no retrieved target text."),
    "B300-P1-018": ("unknown_or_access_limited", "unknown_erratum_or_notice", "direct_asthma", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Corrigendum for pediatric uncontrolled asthma ED trial stakeholder paper (PMID:26690579); PMC XML stub only."),
    "B300-P1-027": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Erratum for Der f 27 house dust mite allergen study (PMID:26328010); PMC XML restricted stub."),
    "B300-P1-030": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "JBC erratum for hyaluronan/ozone airway hyperresponsiveness mouse study (PMID:19164299); PMC XML stub only."),
    "B300-P1-044": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Erratum for fluticasone/salmeterol spacer lung-bioavailability study (PMID:21240480); no PMC XML."),
    "B300-P1-047": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Corrigendum for ventilated newborn pulmonary dead space study (PMID:28371672); no PMC XML."),
    "B300-P1-058": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "CHEST cough guideline endorsement correction (PMID:28108179); PMC XML restricted stub."),
    "B300-P1-059": ("unknown_or_access_limited", "unknown_erratum_or_notice", "unknown_or_unverified", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Allergy Asthma Proc erratum stub with no linked target PMID, abstract, or PMC XML."),
    "B300-P1-060": ("unknown_or_access_limited", "unknown_erratum_or_notice", "unknown_or_unverified", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Allergy Asthma Proc erratum stub with no linked target PMID, abstract, or PMC XML."),
    "B300-P1-061": ("unknown_or_access_limited", "unknown_erratum_or_notice", "unknown_or_unverified", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Allergy Asthma Proc erratum stub with no linked target PMID, abstract, or PMC XML."),
    "B300-P1-062": ("unknown_or_access_limited", "unknown_erratum_or_notice", "unknown_or_unverified", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Allergy Asthma Proc erratum stub with no linked target PMID, abstract, or PMC XML."),
    "B300-P1-063": ("unknown_or_access_limited", "unknown_erratum_or_notice", "unknown_or_unverified", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Allergy Asthma Proc erratum stub with no linked target PMID, abstract, or PMC XML."),
    "B300-P1-064": ("unknown_or_access_limited", "unknown_erratum_or_notice", "unknown_or_unverified", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Allergy Asthma Proc erratum stub with no linked target PMID, abstract, or PMC XML."),
    "B300-P1-065": ("unknown_or_access_limited", "unknown_erratum_or_notice", "direct_asthma", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Erratum for FeNO biomarker assessment paper (PMC3974113); PMC XML restricted stub."),
    "B300-P1-077": ("unknown_or_access_limited", "unknown_erratum_or_notice", "non_asthma_broad_hit", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Correction for primary immunodeficiency genetic testing paper; no PMC XML."),
}


def cmd_build():
    enriched_path = SCRATCH / "enriched_80.json"
    items = json.loads(enriched_path.read_text(encoding="utf-8"))
    if len(items) != 80:
        raise SystemExit(f"Expected 80 enriched items, got {len(items)}")

    rows = []
    for rec in items:
        bid = rec["b300_id"]
        if bid not in OVERRIDES:
            raise SystemExit(f"Missing override for {bid}")
        disp, subtype, rel, out_def, err_asth, err_cat, acc_detail, summary = OVERRIDES[bid]
        assert len(summary) <= 160, f"{bid} concise_summary too long ({len(summary)} chars): {summary}"

        if disp == "false_positive_notice_flag":
            prim_status = "verified_non_notice_false_positive"
            alg_status = "broad_0300_flag1_false_positive"
            ord_exp = "Ordinary clinical, developmental, or statistical use of 'correction'/'corrected' in title."
        elif subtype in ("retraction", "retraction_notice"):
            prim_status = "verified_editorial_notice_or_action"
            alg_status = "broad_0300_flag1_true_positive"
            ord_exp = "Formal publisher retraction or retraction notice indexed in PubMed/PMC."
        elif disp == "unknown_or_access_limited":
            prim_status = "unverified_access_limited_notice"
            alg_status = "broad_0300_flag1_unverified"
            ord_exp = "Published erratum record without publicly retrievable full notice body in PMC XML."
        else:
            prim_status = "verified_editorial_notice_or_action"
            alg_status = "broad_0300_flag1_true_positive"
            ord_exp = "Standard post-publication author/publisher correction or corrigendum."

        pmcid = rec.get("pmcid_resolved", "")
        pmid = rec.get("record_id", "")
        ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        ev_loc = f"PMC XML {pmcid} body" if rec.get("pmc_status") == "fulltext_ok" else f"PubMed XML PMID:{pmid}"
        methods = "pubmed_efetch_xml; pmc_efetch_xml" if pmcid else "pubmed_efetch_xml"
        if rec.get("target_pmid"):
            methods += "; pubmed_linked_efetch_xml"
        limit_detail = ""
        if acc_detail == "xml_body_absent_pdf_unchecked_or_unavailable":
            limit_detail = "PMC XML body absent or restricted stub; PDF not checked." if pmcid else "No PMC XML available; publisher page not fetched."

        rows.append({
            "b300_id": bid,
            "snapshot_file": rec.get("snapshot_file", ""),
            "source": rec.get("source", "MED"),
            "record_id": pmid,
            "doi": rec.get("doi_resolved", ""),
            "pmcid": pmcid,
            "year": rec.get("year", ""),
            "match_field": rec.get("match_field", ""),
            "open_access": rec.get("open_access", ""),
            "in_epmc": rec.get("in_epmc", ""),
            "title": rec.get("title", ""),
            "journal": rec.get("journal", ""),
            "pub_types": rec.get("pub_types", ""),
            "disposition_group": disp,
            "notice_subtype": subtype,
            "primary_publication_status": prim_status,
            "algorithm_status": alg_status,
            "asthma_relevance": rel,
            "asthma_in_outcome_definition": out_def,
            "error_pertains_to_asthma": err_asth,
            "erratum_error_category": err_cat,
            "target_or_related_id": f"PMID:{rec['target_pmid']}" if rec.get("target_pmid") else "",
            "target_or_related_doi": rec.get("target_doi", ""),
            "evidence_url": ev_url,
            "evidence_locator": ev_loc,
            "concise_summary": summary,
            "ordinary_explanation": ord_exp,
            "access_status_detail": acc_detail,
            "access_methods_tried": methods,
            "access_limit_detail": limit_detail,
            "checked_date": CHECKED_DATE,
        })

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {OUT_CSV}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    if args.fetch:
        cmd_fetch()
    if args.build:
        cmd_build()
    if not args.fetch and not args.build:
        print("Use --fetch and/or --build.")


if __name__ == "__main__":
    main()
