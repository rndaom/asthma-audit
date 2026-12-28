#!/usr/bin/env python3
"""INITIAL-RETRIEVAL: Audit Part 1 (queue_index 0..40, 41 rows) of broad-0500.

Fetches PubMed efetch XML (primary + linked target/notice records) and PMC
efetch XML into research/notices/broad-0500/scratch/p1/, saving
broad_0500_part1_audit.csv (41 rows, 31 columns).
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
QUEUE_CSV = REPO_ROOT / "research" / "notices" / "broad-0500" / "scratch" / "screen" / "broad_0500_new_queue.csv"
CT_CSV = REPO_ROOT / "research" / "clinical" / "correction-trials" / "corrections_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0500"
SCRATCH = OUT_DIR / "scratch" / "p1"
OUT_CSV = OUT_DIR / "broad_0500_part1_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

CSV_COLS = [
    "b500_id",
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


def select_rows() -> list[dict]:
    with QUEUE_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows[:41]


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
        return {"status": "empty", "body": "", "title": "", "journal": ""}
    if "does not allow downloading of the full text in XML" in xml_text:
        return {"status": "restricted_stub", "body": "", "title": "", "journal": ""}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return {"status": "parse_error", "body": "", "title": "", "journal": ""}
    title = text_of(root.find(".//article-meta/title-group/article-title"))
    journal = text_of(root.find(".//journal-meta/journal-title-group/journal-title"))
    body_txt = " ".join(text_of(n) for n in root.findall(".//body"))
    abs_txt = " ".join(text_of(n) for n in root.findall(".//abstract"))
    return {
        "status": "fulltext_ok" if body_txt.strip() else ("abs_only" if abs_txt.strip() else "no_body"),
        "body": (body_txt or abs_txt)[:1600],
        "title": title,
        "journal": journal,
    }


def load_ct_keys() -> dict[str, str]:
    keys = {}
    if not CT_CSV.exists():
        return keys
    with CT_CSV.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ct_id = row.get("ct_id") or row.get("id") or ""
            for col in ("pmid", "doi", "pmcid", "erratum_pmid_or_doi"):
                val = (row.get(col) or "").strip().lower()
                if val:
                    keys[val] = ct_id
    return keys


def cmd_fetch():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    items = select_rows()
    print(f"Selected {len(items)} rows in broad-0500 Part 1 (0..40).", flush=True)

    med_ids = [x["record_id"] for x in items if x.get("source") == "MED"]
    pm_data = {}
    if med_ids:
        pm_cache = SCRATCH / "pubmed_med41.xml"
        if pm_cache.exists():
            pm_xml = pm_cache.read_text(encoding="utf-8", errors="replace")
        else:
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(med_ids)}"
            code, pm_xml = http_get(url, timeout=45)
            print(f"[pubmed MED {len(med_ids)}] HTTP {code} ({len(pm_xml)} bytes)", flush=True)
            if code == 200 and pm_xml.strip().startswith("<"):
                pm_cache.write_text(pm_xml, encoding="utf-8")
            time.sleep(0.45)
        pm_data = parse_pubmed_xml(pm_xml)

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
            time.sleep(0.45)
        linked_data = parse_pubmed_xml(lxml)

    pmc_ids = set()
    for x in items:
        if x.get("source") == "PMC":
            p = npmcid(x.get("record_id")) or npmcid(x.get("pmcid"))
            if p:
                pmc_ids.add(p)
        else:
            pm = pm_data.get(x["record_id"], {})
            p = npmcid(x.get("pmcid")) or pm.get("pmcid", "")
            if p:
                pmc_ids.add(p)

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
            time.sleep(0.45)
        pmc_parsed[pmcid] = parse_pmc_xml(xml_text)

    ct_keys = load_ct_keys()
    enriched = []
    dump = []
    for i, x in enumerate(items, start=1):
        src = x.get("source", "MED")
        rid = x["record_id"]
        pm = pm_data.get(rid, {}) if src == "MED" else {}
        pmcid = (npmcid(rid) if src == "PMC" else "") or npmcid(x.get("pmcid")) or pm.get("pmcid", "")
        pmc = pmc_parsed.get(pmcid, {}) if pmcid else {}
        title = pm.get("title") or pmc.get("title") or ""
        journal = pm.get("journal") or pmc.get("journal") or ""
        body = pmc.get("body") or pm.get("abstract") or ""

        # Prioritize RetractionIn over EoC/ErratumIn
        t_pmid, t_doi, t_title, t_abs = "", "", "", ""
        ranked = sorted(
            pm.get("comments", []),
            key=lambda c: {"RetractionIn": 0, "RetractionOf": 1, "ExpressionOfConcernIn": 2, "ExpressionOfConcernFor": 3, "ErratumFor": 4}.get(c.get("ref_type", ""), 9),
        )
        for cc in ranked:
            if cc.get("ref_type") in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernFor", "ErratumFor"):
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

        ct_hit = ""
        for cand_k in (rid, x.get("doi"), pm.get("doi"), pmcid, t_pmid, t_doi):
            if cand_k and cand_k.strip().lower() in ct_keys:
                ct_hit = ct_keys[cand_k.strip().lower()]
                break

        rec = dict(x)
        rec["b500_id"] = f"B500-P1-{i:03d}"
        rec["doi_resolved"] = x.get("doi") or pm.get("doi", "")
        rec["pmcid_resolved"] = pmcid
        rec["title"] = title
        rec["journal"] = journal
        rec["pub_types"] = "; ".join(pm.get("pub_types", []))
        rec["comments"] = pm.get("comments", [])
        rec["pmc_status"] = pmc.get("status", "none")
        rec["body_snippet"] = body[:1200]
        rec["target_pmid"] = t_pmid
        rec["target_doi"] = t_doi
        rec["target_title"] = t_title
        rec["target_abs_snippet"] = t_abs[:400]
        rec["ct_hit"] = ct_hit
        enriched.append(rec)

        dump.append(
            f"=== {rec['b500_id']} | {src}:{rid} | yr={x['year']} | pmc={rec['pmc_status']} | CT={ct_hit or 'none'} | {rec['pub_types']} ===\n"
            f"TITLE: {title}\n"
            f"JOURNAL: {journal} | DOI: {rec['doi_resolved']} | PMCID: {pmcid} | TARGET: {t_pmid} {t_doi}\n"
            f"T_TITLE: {t_title[:120]}\n"
            f"TEXT: {body[:360]}\n"
            f"T_ABS: {t_abs[:200]}\n"
        )

    (SCRATCH / "enriched_41.json").write_text(json.dumps(enriched, indent=2, ensure_ascii=False), encoding="utf-8")
    (SCRATCH / "dump_41.txt").write_text("\n".join(dump), encoding="utf-8")
    print(f"FETCH DONE. Enriched={len(enriched)} records, wrote dump_41.txt")


OVERRIDES = {
    "B500-P1-001": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted mouse allergic airway inflammation B7-DC/PD-L2 antibody study (notice PMID:20483793)."),
    "B500-P1-002": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted PNAS S1P3 lung barrier integrity study (notice PMID:19590011)."),
    "B500-P1-003": ("genuine_previously_missed_action", "substantive_erratum", "direct_asthma", "yes_subgroup_or_covariate", "yes_asthma_secondary_or_covariate_or_text", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Corrects printed ICD-10 definition for the 'COPD / asthma' index-admission group (and ACS) in UK readmission study."),
    "B500-P1-004": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: statistical 'correction for bias due to exposure measurement error' in infant wheeze study."),
    "B500-P1-005": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted J Virol human rhinovirus IRF-3/type I interferon study (notice PMID:17496231)."),
    "B500-P1-006": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "PubMed [corrected] article on sitting posture and pulmonary function in COPD; no separate erratum body."),
    "B500-P1-007": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: SCID case report using 'correction with haploidentical bone marrow transplantation' in title."),
    "B500-P1-008": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted J Immunol B7-DC/PD-L2 dendritic-cell survival study (notice PMID:20483794)."),
    "B500-P1-009": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted breast-feeding and atopic dermatitis study (notice PMID:18357658)."),
    "B500-P1-010": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: meta-research paper studying 'Correction and use of biomedical literature affected by scientific misconduct'."),
    "B500-P1-011": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted COPD pre-operative tiotropium vs oxitropium study (notice PMID:18825845)."),
    "B500-P1-012": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "False positive: BMJ News item saying peanut-avoidance advice 'should be withdrawn'."),
    "B500-P1-013": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "PubMed [corrected] ERJ article on lipolysis in sarcopenic COPD; no separate erratum body."),
    "B500-P1-014": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "not_applicable_metadata_sufficient", "False positive: botanical species substring 'errata' in 'Boswellia serrata' monograph."),
    "B500-P1-015": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: COPD oxygen-therapy RCT using 'correction of exercise-induced desaturation' in title."),
    "B500-P1-016": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted J Immunol TREM-2 dendritic-cell antigen uptake study (notice PMID:20483797)."),
    "B500-P1-017": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted eCAM ultra-high diluted arsenic trioxide mouse study (notice PMID:33542743)."),
    "B500-P1-018": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted PNAS IL-33 anaphylactic shock study (notice PMID:22891328)."),
    "B500-P1-019": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: pediatric urology article on vesicoureteral reflux endoscopic management."),
    "B500-P1-020": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted AJRCCM COPD Nrf2/ER-stress lung study (notice PMID:26829430)."),
    "B500-P1-021": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted AJRCMB nitric oxide/LPS airway responsiveness mouse study (notice PMID:27797625)."),
    "B500-P1-022": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted Proc R Soc B parasite prevalence and cognitive ability paper (notice PMID:38442866)."),
    "B500-P1-023": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted nail disorders in the elderly letter (notice PMID:22470224)."),
    "B500-P1-024": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: botanical species substring 'errata' in 'Boswellia serrata'."),
    "B500-P1-025": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted COPD CD8+ T-cell apoptosis anticholinergic study (notice PMID:38641460)."),
    "B500-P1-026": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted turmeric extract Alzheimer's mouse study (notice PMID:40442971)."),
    "B500-P1-027": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted oscillating positive expiratory pressure mucus-clearance study (notice PMID:22867648)."),
    "B500-P1-028": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted female stress urinary incontinence review (notice PMID:22802902)."),
    "B500-P1-029": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: surgical 'Synframe retractor system' substring match."),
    "B500-P1-030": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted stress urinary incontinence article (shared notice PMID:22802902)."),
    "B500-P1-031": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: imaging study using 'CT density correction' in title."),
    "B500-P1-032": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: obstetric anesthesia case report of 'uncorrected Pentology of Fallot'."),
    "B500-P1-033": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: case report after 'surgical correction of scimitar syndrome'."),
    "B500-P1-034": ("unknown_or_access_limited", "unknown_erratum_or_notice", "non_asthma_broad_hit", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "PubMed [corrected] Acridocarpus orientalis chemistry study; no separate erratum body."),
    "B500-P1-035": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: botanical species substring 'errata' in 'Boswellia serrata'."),
    "B500-P1-036": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: obesity epidemiology study using 'correction equations' in title."),
    "B500-P1-037": ("genuine_previously_missed_action", "substantive_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Corrected and republished Qual Life Res paper on interpersonal discrimination and HRQoL."),
    "B500-P1-038": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "PubMed [corrected] CHEST article on smartphone COPD exacerbation diaries; no separate erratum body."),
    "B500-P1-039": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted PLoS One cigarette-smoke autophagy/Nrf2 study (notice PMID:37624835)."),
    "B500-P1-040": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted intracoronary vs intravenous adenosine PCI study (notice PMID:24455302)."),
    "B500-P1-041": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted Kenya biomass-fuel catering workers respiratory study (unresolved authorship dispute; notice PMID:24520425)."),
}


def cmd_build():
    items = json.loads((SCRATCH / "enriched_41.json").read_text(encoding="utf-8"))
    assert len(items) == 41
    rows = []
    for rec in items:
        bid = rec["b500_id"]
        disp, subtype, rel, out_def, err_asth, err_cat, acc_detail, summary = OVERRIDES[bid]
        assert len(summary) <= 160, f"{bid} too long ({len(summary)}): {summary}"

        if disp == "false_positive_notice_flag":
            prim_status = "verified_non_notice_false_positive"
            alg_status = "broad_0500_flag1_false_positive"
            ord_exp = "Ordinary clinical, surgical, imaging, statistical, or botanical substring match."
        elif subtype in ("retraction", "retraction_notice", "eoc"):
            prim_status = "verified_editorial_notice_or_action"
            alg_status = "broad_0500_flag1_true_positive"
            ord_exp = "Formal publisher retraction, retraction notice, or expression of concern."
        elif disp == "unknown_or_access_limited":
            prim_status = "unverified_access_limited_notice"
            alg_status = "broad_0500_flag1_unverified"
            ord_exp = "PubMed [corrected] record without retrievable standalone erratum body."
        else:
            prim_status = "verified_editorial_notice_or_action"
            alg_status = "broad_0500_flag1_true_positive"
            ord_exp = "Standard post-publication correction or corrected republication."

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
            "b500_id": bid,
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
