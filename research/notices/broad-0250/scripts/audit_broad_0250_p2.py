#!/usr/bin/env python3
"""Audit Slice 2 (indices 52..103, 52 MED rows) of broad-0250 truly new notice==1 records."""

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
QUEUE_CSV = REPO_ROOT / "research" / "notices" / "broad-0250" / "scratch" / "screen" / "broad_0250_new_queue.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0250"
SCRATCH = OUT_DIR / "scratch" / "part2"
OUT_CSV = OUT_DIR / "broad_0250_part2_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

CSV_COLS = [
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
    return rows[52:104]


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
    print(f"Selected {len(items)} rows in broad-0250 Slice 2 (52..103).", flush=True)

    med_ids = [x["record_id"] for x in items]
    pm_cache = SCRATCH / "pubmed_med52.xml"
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

    # Fetch target/linked PMIDs to inspect asthma in target outcome definitions
    linked_ids = set()
    for pmid, rec in pm_data.items():
        for cc in rec.get("comments", []):
            if cc.get("pmid") and cc["pmid"] not in pm_data and cc.get("ref_type") in ("ErratumFor", "RetractionOf", "RetractionIn", "ExpressionOfConcernFor"):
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
                time.sleep(1.5)
                code, xml_text = http_get(url, timeout=30)
            print(f"  [pmc {pmcid}] HTTP {code} ({len(xml_text)} bytes)", flush=True)
            if code == 200 and xml_text.strip().startswith("<"):
                p.write_text(xml_text, encoding="utf-8")
            time.sleep(0.42)
        pmc_parsed[pmcid] = parse_pmc_xml(xml_text)

    enriched = []
    dump = []
    for i, x in enumerate(items, start=1):
        rid = x["record_id"]
        pm = pm_data.get(rid, {})
        pmcid = npmcid(x.get("pmcid")) or pm.get("pmcid", "")
        pmc = pmc_parsed.get(pmcid, {}) if pmcid else {}
        body = pmc.get("body") or pm.get("abstract") or ""

        # Linked target abstract check for "asthma"
        t_pmid = ""
        t_doi = ""
        t_abs = ""
        for cc in pm.get("comments", []):
            if cc.get("ref_type") in ("ErratumFor", "RetractionOf", "RetractionIn", "ExpressionOfConcernFor"):
                t_pmid = cc.get("pmid", "")
                md = re.search(r"doi:\s*(\S+)", cc.get("ref_source") or "", re.I)
                if md:
                    t_doi = md.group(1).rstrip(".")
                if t_pmid in linked_data:
                    t_abs = linked_data[t_pmid].get("abstract", "")
                break
        asthma_in_target = "asthma" in (t_abs + " " + pm.get("abstract", "") + " " + pm.get("title", "")).lower()

        rec = dict(x)
        rec["b250_id"] = f"B250P2-{i:03d}"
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
        rec["target_abs_snippet"] = t_abs[:400]
        rec["asthma_hit"] = asthma_in_target
        enriched.append(rec)
        dump.append(
            f"=== {rec['b250_id']} | MED:{rid} | yr={x['year']} | pmc={rec['pmc_status']} | asthma_hit={asthma_in_target} | {rec['pub_types']} ===\n"
            f"TITLE: {rec['title']}\n"
            f"JOURNAL: {rec['journal']} | DOI: {rec['doi_resolved']} | PMCID: {pmcid} | TARGET: {t_pmid} {t_doi}\n"
            f"TEXT: {body[:340]}\n"
            f"T_ABS: {t_abs[:220]}\n"
        )

    (SCRATCH / "enriched_52.json").write_text(json.dumps(enriched, indent=2, ensure_ascii=False), encoding="utf-8")
    (SCRATCH / "dump_52.txt").write_text("\n".join(dump), encoding="utf-8")
    print(f"FETCH DONE. Enriched={len(enriched)} records, wrote dump_52.txt")


def classify_row(rec: dict) -> dict:
    bid = rec["b250_id"]
    rid = rec["record_id"]
    ptypes = (rec.get("pub_types") or "").lower()
    pmc_status = rec.get("pmc_status", "none")
    target_id = f"MED:{rec['target_pmid']}" if rec.get("target_pmid") else ""
    target_doi = rec.get("target_doi", "")
    asthma_hit = rec.get("asthma_hit", False)

    # 1. False positives (3)
    fp_map = {
        "B250P2-010": ("adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "Ordinary 2020 COPD/obesity paper using 'correction' for clinical therapy, not a journal notice."),
        "B250P2-027": ("adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "Econometric paper using 'panel error correction model' in title; not a journal erratum notice."),
        "B250P2-036": ("non_asthma_broad_hit", "no_non_asthma_outcome", "Cardiology case report; notice=1 triggered by 'congenitally corrected transposition'."),
    }
    if bid in fp_map:
        rel, a_out, summ = fp_map[bid]
        return {
            "disposition_group": "false_positive_notice_flag",
            "notice_subtype": "not_a_notice",
            "asthma_relevance": rel,
            "asthma_in_outcome_definition": a_out,
            "consequential_health_outcome_error": "not_applicable_or_unknown",
            "target_or_related_id": "",
            "target_or_related_doi": "",
            "evidence_locator": f"PubMed PMID:{rid} title/pub_type",
            "concise_summary": summ,
            "ordinary_explanation": "Substring match on 'correct'/'corrected'/'correction' in ordinary article title.",
            "access_status_detail": "not_applicable_metadata_sufficient",
            "access_limit_detail": "",
        }

    # 2. Expression of concern (1)
    if bid == "B250P2-012":
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": "eoc",
            "asthma_relevance": "adjacent_respiratory_or_allergy",
            "asthma_in_outcome_definition": "no_non_asthma_outcome",
            "consequential_health_outcome_error": "not_applicable_or_unknown",
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": "PMC7385586 full text (Expression of Concern)",
            "concise_summary": "Bioscience Reports EoC over validity of rat COPD autophagy study; later retracted in 2021 (BSR-20170803_RET).",
            "ordinary_explanation": "Editorial integrity EoC resolved to retraction (covered in extension-next/broad-0225 p1).",
            "access_status_detail": "recovered_pmc_xml",
            "access_limit_detail": "",
        }

    # 3. Retraction notice (1)
    if bid == "B250P2-044":
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": "retraction_notice",
            "asthma_relevance": "adjacent_respiratory_or_allergy",
            "asthma_in_outcome_definition": "no_non_asthma_outcome",
            "consequential_health_outcome_error": "not_applicable_or_unknown",
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": "PMC8385973 full text (Retraction Note)",
            "concise_summary": "Respiratory Research retraction of COPD ASM H2S study over duplicated blots in Figs 3a and 5a.",
            "ordinary_explanation": "Editorial integrity retraction for image duplication in COPD preclinical study.",
            "access_status_detail": "recovered_pmc_xml",
            "access_limit_detail": "",
        }

    # 4. Specific verified errata (substantive + minor)
    specific = {
        "B250P2-001": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC6794100 full text", "Typesetting error replaced 'air-liquid interface' with 'acute lung injury' in Figs 1, 2, 7 legends."),
        "B250P2-002": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC6829966 full text", "Author first-name spelling typo corrected ('Batoutl' to 'Batoul') in IPAH FeNO study."),
        "B250P2-004": ("substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "other_substantive_health_outcome_or_figure", "recovered_pmc_xml", "PMC7007496 full text", "A COPD mortality study replaced Figure 3 Kaplan-Meier survival plots. The notice does not specify any change to numeric estimates."),
        "B250P2-006": ("minor_erratum", "adjacent_respiratory_or_allergy", "yes_subgroup_or_covariate", "none_or_minor", "recovered_pmc_xml", "PMC7190388 full text", "Funding grant-number correction in SPIROMICS COPD bronchodilator responsiveness study."),
        "B250P2-007": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC7245043 full text", "Author name formatting fixed (duplicate forename/initials) in COPD activity paper."),
        "B250P2-008": ("substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "other_substantive_health_outcome_or_figure", "recovered_pubmed_abstract_or_open_html", "PubMed PMID:32554775 abstract", "IMPACT COPD trial Methods typo corrected CAT score range from 0-400 to 0-40."),
        "B250P2-009": ("substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "other_substantive_health_outcome_or_figure", "recovered_pmc_xml", "PMC7267784 full text", "GOLDEN 3/4 pooled COPD subgroup analysis corrected a placebo Q2 label in Figure 4 from -0.012 to 0.012."),
        "B250P2-014": ("substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "other_substantive_health_outcome_or_figure", "recovered_pmc_xml", "PMC7422234 full text", "Discussion revised after authors noted references 26 and 27 had been retracted in 2016."),
        "B250P2-015": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC7383098 full text", "Text wording correction in Results subgroup sentence of COPD exercise BP study."),
        "B250P2-017": ("minor_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC7474053 full text", "Author affiliation correction in Nature Communications RNA-seq Ig repertoire paper."),
        "B250P2-019": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC7586361 full text", "Split author affiliation in Clin Transl Allergy COVID-19 diet commentary."),
        "B250P2-020": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC7585275 full text", "Corrected ethics protocol identifier (ISAC 17_118) in UK CPRD COPD study."),
        "B250P2-023": ("minor_erratum", "adjacent_respiratory_or_allergy", "yes_subgroup_or_covariate", "none_or_minor", "recovered_pmc_xml", "PMC7685596 full text", "Added omitted sponsor declaration (L3medical) in Rescue2-monitor COPD NIV trial."),
        "B250P2-024": ("substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "other_substantive_health_outcome_or_figure", "recovered_pmc_xml", "PMC7665177 full text", "RESCUE COPD abstract corrected exacerbation events to 18 vs 34. The primary efficacy outcome was symptom recovery measured by CAT."),
        "B250P2-028": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC7885365 full text", "Restored omitted second corresponding author in air-pollution COPD mortality paper."),
        "B250P2-029": ("substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "other_substantive_health_outcome_or_figure", "recovered_pmc_xml", "PMC7894957 full text", "Restored missing panels Fig 4B and Fig 5B-C in COPD non-invasive ventilation study."),
        "B250P2-030": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC7962225 full text", "Marked last author as co-corresponding author in COPD vaccination referral study."),
        "B250P2-031": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC7962218 full text", "Swapped first and last author names restored in AIRFLOW-1 COPD denervation study."),
        "B250P2-040": ("minor_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC8328349 full text", "Replaced 'mild-moderate' with 'severe' in Methods severity sentence (Nature COVID-19)."),
        "B250P2-041": ("minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "none_or_minor", "recovered_pmc_xml", "PMC8351333 full text", "Fixed Table 1 label typo ('FF' to 'GFF') in KRONOS COPD post-hoc analysis."),
        "B250P2-052": ("substantive_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "other_substantive_health_outcome_or_figure", "recovered_pmc_xml", "PMC8515255 full text", "Corrected Table 2 mistakes plus spelling typos in COVID-19 survival cohort study."),
    }
    if bid in specific:
        sub, rel, a_out, h_err, a_stat, loc, summ = specific[bid]
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": sub,
            "asthma_relevance": rel,
            "asthma_in_outcome_definition": a_out,
            "consequential_health_outcome_error": h_err,
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": loc,
            "concise_summary": summ,
            "ordinary_explanation": "Broad-query 2019-2021 erratum outside baseline asthma-title index.",
            "access_status_detail": a_stat,
            "access_limit_detail": "" if a_stat == "recovered_pmc_xml" else "PMC8016214 XML returned HTTP 429; exact correction recovered from PubMed abstract.",
        }

    # 5. Retracted publications (17)
    if "retracted publication" in ptypes:
        rel = (
            "adjacent_respiratory_or_allergy"
            if bid in ("B250P2-016", "B250P2-018", "B250P2-022", "B250P2-035", "B250P2-042", "B250P2-043", "B250P2-048", "B250P2-050")
            else "non_asthma_broad_hit"
        )
        a_stat = "recovered_pmc_xml" if pmc_status == "fulltext_ok" else "recovered_pubmed_abstract_or_open_html"
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": "retraction",
            "asthma_relevance": rel,
            "asthma_in_outcome_definition": "no_non_asthma_outcome",
            "consequential_health_outcome_error": "not_applicable_or_unknown",
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": f"PubMed PMID:{rid} Retracted Publication (notice {target_id})",
            "concise_summary": f"Retracted broad-query article ({rec.get('journal','')[:35]}); linked retraction {target_id or target_doi}.",
            "ordinary_explanation": "Matched broad query via COPD/airway/allergy/incidental terms; zero direct asthma title scope.",
            "access_status_detail": a_stat,
            "access_limit_detail": "Linked retraction notice full text not separately fetched for non-asthma broad hit.",
        }

    # 6. Remaining errata without open body text (B250P2-005, 011, 021, 025, 032, 038, 049)
    rel = "adjacent_respiratory_or_allergy" if bid in ("B250P2-005", "B250P2-011", "B250P2-021", "B250P2-032", "B250P2-038") else "non_asthma_broad_hit"
    return {
        "disposition_group": "unknown_or_access_limited",
        "notice_subtype": "unknown_erratum_or_notice",
        "asthma_relevance": rel,
        "asthma_in_outcome_definition": "yes_primary_or_secondary_outcome" if asthma_hit else "unknown_fulltext_unavailable",
        "consequential_health_outcome_error": "not_applicable_or_unknown",
        "target_or_related_id": target_id,
        "target_or_related_doi": target_doi,
        "evidence_locator": f"PubMed PMID:{rid} metadata (pmc={pmc_status})",
        "concise_summary": "Published erratum without open XML body text; PDF/publisher HTML unchecked so severity remains unknown.",
        "ordinary_explanation": "XML body absent or restricted stub; not assumed paywalled without checking publisher page.",
        "access_status_detail": "xml_body_absent_pdf_unchecked_or_unavailable",
        "access_limit_detail": f"PMC status={pmc_status}; no open abstract body text.",
    }


def cmd_build():
    enriched = json.loads((SCRATCH / "enriched_52.json").read_text(encoding="utf-8"))
    rows = []
    for rec in enriched:
        info = classify_row(rec)
        assert len(info["concise_summary"]) <= 160, f"Too long {rec['b250_id']}: {len(info['concise_summary'])}"
        rid = rec["record_id"]
        methods = "pubmed_efetch" + ("; pmc_efetch" if rec.get("pmc_status") != "none" else "")
        rows.append({
            "b250_id": rec["b250_id"],
            "snapshot_file": rec["snapshot_file"],
            "source": "MED",
            "record_id": rid,
            "doi": rec["doi_resolved"],
            "pmcid": rec["pmcid_resolved"],
            "year": rec["year"],
            "match_field": rec["match_field"],
            "open_access": rec["open_access"],
            "in_epmc": rec["in_epmc"],
            "title": rec["title"],
            "journal": rec["journal"],
            "pub_types": rec["pub_types"],
            "disposition_group": info["disposition_group"],
            "notice_subtype": info["notice_subtype"],
            "asthma_relevance": info["asthma_relevance"],
            "asthma_in_outcome_definition": info["asthma_in_outcome_definition"],
            "consequential_health_outcome_error": info["consequential_health_outcome_error"],
            "target_or_related_id": info["target_or_related_id"],
            "target_or_related_doi": info["target_or_related_doi"],
            "evidence_url": f"https://pubmed.ncbi.nlm.nih.gov/{rid}/",
            "evidence_locator": info["evidence_locator"],
            "concise_summary": info["concise_summary"],
            "ordinary_explanation": info["ordinary_explanation"],
            "access_status_detail": info["access_status_detail"],
            "access_methods_tried": methods,
            "access_limit_detail": info["access_limit_detail"],
            "checked_date": CHECKED_DATE,
            "query_endpoint": "eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed",
        })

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
    elif args.build:
        cmd_build()
    else:
        print("Use --fetch or --build.")


if __name__ == "__main__":
    main()
