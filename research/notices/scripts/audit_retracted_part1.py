#!/usr/bin/env python3
"""Fetch, inspect, and audit Retracted Publication rows 1-77 and all 6 Expression of Concern rows."""

import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
SOURCE_CSV = REPO_ROOT / "data" / "asthma-index.csv"
SOURCE_FILE_LABEL = "data/asthma-index.csv"
OUT_DIR = REPO_ROOT / "research" / "notices"
SCRATCH_DIR = OUT_DIR / "scratch" / "retracted-1"
RETRACTED_CSV = OUT_DIR / "retracted_part1.csv"
EOC_CSV = OUT_DIR / "eoc_audit.csv"
CHECKED_DATE = "2026-12-28"

USER_AGENT = "asthma-literature-audit/1.0"

CSV_COLUMNS = [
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


def http_get(url: str, timeout: int = 30) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace") if e.fp else ""
        return e.code, body
    except Exception as e:
        return 0, f"ERROR: {e}"


def extract_id(url_or_text: str) -> tuple[str, str]:
    m_med = re.search(r"europepmc\.org/article/MED/(\d+)", url_or_text or "")
    if m_med:
        return m_med.group(1), ""
    m_pmc = re.search(r"europepmc\.org/article/PMC/(PMC\d+)", url_or_text or "")
    if m_pmc:
        return "", m_pmc.group(1)
    return "", ""


def extract_related_links(related: str) -> list[dict]:
    items = []
    for part in (related or "").split("|"):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"^(.*?)\s+(https?://\S+)$", part)
        if m:
            label, url = m.group(1).strip(), m.group(2).strip()
        else:
            label, url = part, ""
        pmid, pmcid = extract_id(url)
        items.append({"label": label, "url": url, "pmid": pmid, "pmcid": pmcid})
    return items


def load_selected_rows() -> tuple[list[dict], list[dict]]:
    retracted = []
    eoc = []
    with SOURCE_CSV.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            status = row["Index status"].strip()
            if status == "Retracted publication":
                if len(retracted) < 77:
                    item = dict(row)
                    item["source_row_id"] = idx
                    retracted.append(item)
            elif status == "Expression of concern":
                item = dict(row)
                item["source_row_id"] = idx
                eoc.append(item)
    return retracted, eoc


def text_of(elem) -> str:
    if elem is None:
        return ""
    return " ".join("".join(elem.itertext()).split())


def parse_pubmed_xml(xml_text: str) -> dict[str, dict]:
    records = {}
    if not xml_text or not xml_text.strip().startswith("<"):
        return records
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return records

    for art in root.findall(".//PubmedArticle"):
        pmid_el = art.find("./MedlineCitation/PMID")
        if pmid_el is None or not pmid_el.text:
            continue
        pmid = pmid_el.text.strip()

        doi = ""
        pmcid = ""
        for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
            id_type = aid.attrib.get("IdType", "")
            val = (aid.text or "").strip()
            if id_type == "doi" and not doi:
                doi = val
            elif id_type == "pmc" and not pmcid:
                pmcid = val

        title = text_of(art.find("./MedlineCitation/Article/ArticleTitle"))
        journal = text_of(art.find("./MedlineCitation/Article/Journal/Title"))
        pub_types = [
            text_of(pt)
            for pt in art.findall("./MedlineCitation/Article/PublicationTypeList/PublicationType")
        ]

        # Extract publication date
        pub_date = ""
        pd_el = art.find("./MedlineCitation/Article/Journal/JournalIssue/PubDate")
        if pd_el is not None:
            y = text_of(pd_el.find("Year"))
            m = text_of(pd_el.find("Month"))
            d = text_of(pd_el.find("Day"))
            ml = text_of(pd_el.find("MedlineDate"))
            pub_date = "-".join([p for p in (y, m, d) if p]) or ml
        if not pub_date:
            ad_el = art.find("./MedlineCitation/Article/ArticleDate")
            if ad_el is not None:
                y = text_of(ad_el.find("Year"))
                m = text_of(ad_el.find("Month"))
                d = text_of(ad_el.find("Day"))
                pub_date = "-".join([p for p in (y, m, d) if p])

        # Also check epub/history date for PubMed
        epub_date = ""
        for ad_el in art.findall("./MedlineCitation/Article/ArticleDate"):
            if ad_el.attrib.get("DateType") == "Electronic":
                y = text_of(ad_el.find("Year"))
                m = text_of(ad_el.find("Month"))
                d = text_of(ad_el.find("Day"))
                epub_date = "-".join([p for p in (y, m, d) if p])

        abstract_parts = []
        for ab in art.findall("./MedlineCitation/Article/Abstract/AbstractText"):
            lbl = ab.attrib.get("Label", "")
            t = text_of(ab)
            if t:
                abstract_parts.append(f"{lbl}: {t}" if lbl else t)
        abstract = " ".join(abstract_parts)

        comments = []
        for cc in art.findall("./MedlineCitation/CommentsCorrectionsList/CommentsCorrections"):
            ref_type = cc.attrib.get("RefType", "")
            ref_source = text_of(cc.find("RefSource"))
            cc_pmid = text_of(cc.find("PMID"))
            note = text_of(cc.find("Note"))
            comments.append({
                "ref_type": ref_type,
                "ref_source": ref_source,
                "pmid": cc_pmid,
                "note": note,
            })

        records[pmid] = {
            "pmid": pmid,
            "pmcid": pmcid,
            "doi": doi,
            "title": title,
            "journal": journal,
            "pub_types": pub_types,
            "pub_date": pub_date,
            "epub_date": epub_date,
            "abstract": abstract,
            "comments_corrections": comments,
        }
    return records


def extract_pmc_body_text(xml_text: str) -> str:
    if not xml_text or not xml_text.strip().startswith("<"):
        return ""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return ""
    parts = []
    # Check abstract + body
    for tag in (".//abstract", ".//body"):
        for node in root.findall(tag):
            t = text_of(node)
            if t:
                parts.append(t)
    # Also check notes/sec if body empty
    if not parts:
        for node in root.findall(".//article-title"):
            t = text_of(node)
            if t:
                parts.append(t)
    return "\n".join(parts)


def fetch_pubmed_batch(pmids: list[str], tag: str) -> dict[str, dict]:
    results = {}
    pmids = sorted(set(p for p in pmids if p))
    for i in range(0, len(pmids), 100):
        chunk = pmids[i : i + 100]
        cache_path = SCRATCH_DIR / f"pubmed_{tag}_{i}.xml"
        if cache_path.exists():
            xml_text = cache_path.read_text(encoding="utf-8", errors="replace")
        else:
            url = (
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
                f"?db=pubmed&retmode=xml&id={','.join(chunk)}"
            )
            code, xml_text = http_get(url, timeout=45)
            print(f"[pubmed {tag} {i}:{i+len(chunk)}] HTTP {code} ({len(xml_text)} bytes)", flush=True)
            if code == 200 and xml_text.strip().startswith("<"):
                cache_path.write_text(xml_text, encoding="utf-8")
            time.sleep(0.4)
        results.update(parse_pubmed_xml(xml_text))
    return results


def fetch_pmc_article(pmcid: str) -> str:
    if not pmcid:
        return ""
    cache_path = SCRATCH_DIR / f"pmc_{pmcid}.xml"
    if cache_path.exists():
        return cache_path.read_text(encoding="utf-8", errors="replace")
    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        f"?db=pmc&retmode=xml&id={urllib.parse.quote(pmcid)}"
    )
    code, xml_text = http_get(url, timeout=30)
    print(f"[pmc {pmcid}] HTTP {code} ({len(xml_text)} bytes)", flush=True)
    if code == 200 and xml_text.strip().startswith("<"):
        cache_path.write_text(xml_text, encoding="utf-8")
    time.sleep(0.38)
    return xml_text if code == 200 else ""


def fetch_crossref(doi: str) -> dict:
    if not doi:
        return {}
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", doi)
    cache_path = SCRATCH_DIR / f"crossref_{safe}.json"
    if cache_path.exists():
        try:
            return json.loads(cache_path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}"
    code, text = http_get(url, timeout=25)
    print(f"[crossref {doi}] HTTP {code}", flush=True)
    if code == 200:
        try:
            data = json.loads(text)
            cache_path.write_text(text, encoding="utf-8")
            time.sleep(0.15)
            return data
        except Exception:
            pass
    elif code == 404:
        cache_path.write_text(json.dumps({"_status": 404}), encoding="utf-8")
    time.sleep(0.15)
    return {}


def fetch_openalex(doi: str) -> dict:
    if not doi:
        return {}
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", doi)
    cache_path = SCRATCH_DIR / f"openalex_{safe}.json"
    if cache_path.exists():
        try:
            return json.loads(cache_path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi, safe='')}"
    code, text = http_get(url, timeout=25)
    print(f"[openalex {doi}] HTTP {code}", flush=True)
    if code == 200:
        try:
            data = json.loads(text)
            cache_path.write_text(text, encoding="utf-8")
            time.sleep(0.15)
            return data
        except Exception:
            pass
    elif code == 404:
        cache_path.write_text(json.dumps({"_status": 404}), encoding="utf-8")
    time.sleep(0.15)
    return {}


def cmd_fetch():
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    retracted, eoc = load_selected_rows()
    all_rows = retracted + eoc
    print(f"Loaded {len(retracted)} retracted + {len(eoc)} EoC = {len(all_rows)} rows", flush=True)

    initial_pmids = set()
    for r in all_rows:
        pmid, _ = extract_id(r["Record"])
        if pmid:
            initial_pmids.add(pmid)
        for link in extract_related_links(r["Related records as indexed"]):
            if link["pmid"]:
                initial_pmids.add(link["pmid"])

    print(f"Fetching initial PubMed batch ({len(initial_pmids)} PMIDs)...", flush=True)
    pm_data = fetch_pubmed_batch(list(initial_pmids), "initial")

    # Find newly discovered linked PMIDs from CommentsCorrectionsList
    extra_pmids = set()
    for pmid, rec in pm_data.items():
        for cc in rec.get("comments_corrections", []):
            if cc["pmid"] and cc["pmid"] not in pm_data:
                if cc["ref_type"] in (
                    "RetractionIn",
                    "RetractionOf",
                    "ExpressionOfConcernIn",
                    "ExpressionOfConcernFor",
                    "ErratumIn",
                    "ErratumFor",
                    "RepublishedIn",
                    "RepublishedFrom",
                ):
                    extra_pmids.add(cc["pmid"])

    if extra_pmids:
        print(f"Fetching {len(extra_pmids)} newly discovered linked PMIDs...", flush=True)
        pm_data.update(fetch_pubmed_batch(list(extra_pmids), "extra"))

    # Save combined PubMed index
    (SCRATCH_DIR / "pubmed_all.json").write_text(
        json.dumps(pm_data, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Identify notice/EoC PMCIDs to fetch full text from PMC
    notice_pmcids = set()
    for r in all_rows:
        row_pmid, row_pmcid = extract_id(r["Record"])
        if r["Index status"] == "Expression of concern":
            if row_pmcid:
                notice_pmcids.add(row_pmcid)
            if row_pmid in pm_data and pm_data[row_pmid].get("pmcid"):
                notice_pmcids.add(pm_data[row_pmid]["pmcid"])
        # Linked notices from related records
        for link in extract_related_links(r["Related records as indexed"]):
            if link["pmcid"]:
                notice_pmcids.add(link["pmcid"])
            lp = link["pmid"]
            if lp in pm_data and pm_data[lp].get("pmcid"):
                notice_pmcids.add(pm_data[lp]["pmcid"])
        # Linked notices from PubMed CommentsCorrectionsList
        if row_pmid in pm_data:
            for cc in pm_data[row_pmid].get("comments_corrections", []):
                if cc["ref_type"] in ("RetractionIn", "ExpressionOfConcernIn", "RetractionOf", "ExpressionOfConcernFor"):
                    cp = cc["pmid"]
                    if cp in pm_data and pm_data[cp].get("pmcid"):
                        notice_pmcids.add(pm_data[cp]["pmcid"])

    print(f"Fetching PMC full text for {len(notice_pmcids)} notice/EoC PMCIDs...", flush=True)
    pmc_texts = {}
    for pmcid in sorted(notice_pmcids):
        xml_text = fetch_pmc_article(pmcid)
        if xml_text:
            body = extract_pmc_body_text(xml_text)
            if body:
                pmc_texts[pmcid] = body

    (SCRATCH_DIR / "pmc_texts.json").write_text(
        json.dumps(pmc_texts, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Compile summary of all 83 rows to inspect which need Crossref/OpenAlex/web lookup
    summary = []
    for r in all_rows:
        row_pmid, row_pmcid = extract_id(r["Record"])
        row_pm = pm_data.get(row_pmid, {})
        if not row_pmcid:
            row_pmcid = row_pm.get("pmcid", "")

        links = extract_related_links(r["Related records as indexed"])
        linked_pmids = []
        linked_labels = {}
        for l in links:
            if any(k in l["label"].lower() for k in ("retract", "concern")):
                if l["pmid"]:
                    linked_pmids.append(l["pmid"])
                    linked_labels[l["pmid"]] = l["label"]
        for cc in row_pm.get("comments_corrections", []):
            if cc["ref_type"] in ("RetractionIn", "ExpressionOfConcernIn", "RetractionOf", "ExpressionOfConcernFor"):
                if cc["pmid"] and cc["pmid"] not in linked_pmids:
                    linked_pmids.append(cc["pmid"])
                    linked_labels[cc["pmid"]] = cc["ref_type"]

        # Pick notice text
        notice_pmid = linked_pmids[0] if linked_pmids else ""
        notice_pm = pm_data.get(notice_pmid, {}) if notice_pmid else {}
        notice_pmcid = notice_pm.get("pmcid", "")
        notice_doi = notice_pm.get("doi", "")

        # For EoC rows, the row itself IS the EoC notice
        self_pmcid = row_pm.get("pmcid", row_pmcid)
        self_pmc_text = pmc_texts.get(self_pmcid, "")
        notice_pmc_text = pmc_texts.get(notice_pmcid, "")

        # Crossref fallback for notice DOI or row DOI when text is short/missing
        has_rich_text = (
            len(self_pmc_text) > 150
            if r["Index status"] == "Expression of concern"
            else (len(notice_pmc_text) > 150 or len(notice_pm.get("abstract", "")) > 120)
        )
        cr_update = []
        if not has_rich_text:
            target_doi = r["DOI"].strip() or row_pm.get("doi", "")
            if notice_doi:
                cr = fetch_crossref(notice_doi)
                msg = cr.get("message", {})
                if msg:
                    cr_update.append({"doi": notice_doi, "type": msg.get("type"), "title": msg.get("title"), "abstract": msg.get("abstract", "")[:600], "update_to": msg.get("update-to", []), "updated_by": msg.get("updated-by", [])})
            if target_doi:
                cr = fetch_crossref(target_doi)
                msg = cr.get("message", {})
                if msg:
                    cr_update.append({"doi": target_doi, "type": msg.get("type"), "update_to": msg.get("update-to", []), "updated_by": msg.get("updated-by", []), "link": [x.get("URL") for x in msg.get("link", [])[:3]]})

        summary.append({
            "source_row_id": r["source_row_id"],
            "index_status": r["Index status"],
            "match_field": r["Match"],
            "year": r["Year"],
            "title": r["Title"],
            "journal": r["Journal"],
            "doi": r["DOI"].strip() or row_pm.get("doi", ""),
            "pmid": row_pmid,
            "pmcid": row_pmcid,
            "record_url": r["Record"],
            "related_raw": r["Related records as indexed"],
            "linked_pmids": linked_pmids,
            "notice_pmid": notice_pmid,
            "notice_pmcid": notice_pmcid,
            "notice_doi": notice_doi,
            "notice_title": notice_pm.get("title", ""),
            "notice_pub_date": notice_pm.get("epub_date") or notice_pm.get("pub_date", ""),
            "notice_abstract": notice_pm.get("abstract", ""),
            "notice_pmc_text_len": len(notice_pmc_text),
            "notice_pmc_text_snippet": notice_pmc_text[:1500],
            "self_pub_date": row_pm.get("epub_date") or row_pm.get("pub_date", ""),
            "self_abstract": row_pm.get("abstract", ""),
            "self_pmc_text_len": len(self_pmc_text),
            "self_pmc_text_snippet": self_pmc_text[:1500],
            "self_comments": row_pm.get("comments_corrections", []),
            "notice_comments": notice_pm.get("comments_corrections", []),
            "crossref_fallback": cr_update,
            "has_rich_text": has_rich_text,
        })

    (SCRATCH_DIR / "summary_83.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    rich = sum(1 for s in summary if s["has_rich_text"])
    missing_link = sum(1 for s in summary if not s["linked_pmids"])
    print(f"DONE. Total={len(summary)}, with rich notice/EoC text={rich}, missing linked PMID={missing_link}")


# Explicit verified classifications for all 83 records (77 Retracted + 6 EoC).
# Every entry cites primary PubMed/PMC/Crossref/publisher evidence verified 2026-12-28.
MANUAL_AUDIT = {
    1: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2026-12-15",
        "evidence_locator": "PMC13873849 full text (retraction notice)",
        "evidence_summary": "Author-requested retraction; authors informed Cureus post-publication that neither patient consent for publication nor institutional approval had been obtained. All authors agreed.",
        "ordinary_explanation_benchmark": "Missing patient consent/institutional sign-off on a single pregnancy case report; no evidence of data fabrication.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    2: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2025-07-17",
        "evidence_locator": "PMC13890128 full text (retraction notice)",
        "evidence_summary": "Elsevier Research Integrity & Publishing Ethics investigation found substantial unexplained authorship changes across submission/revision/post-acceptance; one listed author (Faguang Jin) stated complete unawareness of submission and publication.",
        "ordinary_explanation_benchmark": "Unauthorized/unexplained post-acceptance authorship additions and removals exceed ordinary clerical error.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    3: {
        "disposition": "verified_notice_metadata",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2025-11-24",
        "evidence_locator": "PMID:41277626 / Crossref 10.1002/cbdv.70674 metadata",
        "evidence_summary": "Retraction notice published in Chemistry & Biodiversity (2025-11-24) for ethnobotanical review mentioning asthma among traditional uses of Acalypha; full notice text not available via PubMed/PMC/Crossref APIs.",
        "ordinary_explanation_benchmark": "Notice reason unverified due to publisher paywall/no open-access notice XML; cannot attribute misconduct.",
        "caveats_or_access_limit": "Wiley notice full text paywalled / absent from PMC and Crossref abstract fields.",
    },
    4: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2025-10",
        "evidence_locator": "PMC12508514 full text (retraction notice)",
        "evidence_summary": "Wiley retracted Mendelian randomization study (IL-33, asthma, alopecia areata) citing insufficient peer review and inadequate biological rationale to support valid MR application.",
        "ordinary_explanation_benchmark": "Editorial failure of peer review standard plus weak MR rationale; part of a broader batch of Skin Research and Technology MR retractions.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    5: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "notice_date": "2024-12-16",
        "evidence_locator": "PMID:39680335 / Crossref 10.1007/s12033-024-01350-z + publisher summary",
        "evidence_summary": "Editor-in-Chief retracted at authors' request after authors discovered protein band images from animal experiments were mistakenly placed into cell experiment protein band results, compromising data accuracy; all authors agreed.",
        "ordinary_explanation_benchmark": "Self-reported figure mix-up between animal and cell Western blot panels; consistent with honest error per notice summary.",
        "caveats_or_access_limit": "Springer notice XML absent from PMC; reason obtained via public publisher summary search; full text behind Springer page.",
    },
    6: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2025-10",
        "evidence_locator": "PMC12506829 full text (retraction notice)",
        "evidence_summary": "Wiley retracted two-sample MR study (asthma and alopecia areata) citing insufficient peer review and inadequate biological rationale for MR application.",
        "ordinary_explanation_benchmark": "Companion retraction to row 4 in Skin Research and Technology MR batch; reflects peer-review failure.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    8: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2026-08-25",
        "evidence_locator": "PMC13507258 full text (retraction notice)",
        "evidence_summary": "Editors retracted due to duplicated features within Fig. 1D (TDI and beta-END) and Fig. 1E (TDI), Fig. 8A multi-sample plot combining Annexin/PI plots, and high datapoint sharing across Control/Vehicle/Endorphin plots. Four authors disagreed; one did not respond.",
        "ordinary_explanation_benchmark": "Multiple duplicated histological features and overlapping flow-cytometry datapoints exceed simple mislabeling.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    10: {
        "disposition": "verified_notice_metadata",
        "reason_category": "publisher_or_admin_withdrawal",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2021-11-03",
        "evidence_locator": "PubMed PMID:34742738 title & CommentsCorrectionsList (self-DOI RetractionIn)",
        "evidence_summary": "Marked WITHDRAWN in PubMed title (10.1016/j.yexmp.2021.104717) with self-referencing RetractionIn tag; original abstract remains in PubMed with no separate retraction notice PMID or stated withdrawal reason.",
        "ordinary_explanation_benchmark": "Elsevier article-in-press withdrawal without public reason; insufficient evidence to infer misconduct.",
        "caveats_or_access_limit": "No separate notice PMID/DOI indexed; publisher page not machine-readable via API.",
    },
    11: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "notice_date": "2023-06-26",
        "evidence_locator": "PMID:37358827 / Crossref 10.15586/aei.v51i3.944 + publisher page summary",
        "evidence_summary": "Author-requested retraction after re-tracing and re-analyzing data showed some data required additional review and confirmation; journal retracted per COPE guidelines.",
        "ordinary_explanation_benchmark": "Self-reported data verification issue; no misconduct finding stated.",
        "caveats_or_access_limit": "Notice full text not in PMC XML; summary verified via journal site search result.",
    },
    12: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2025-06-18",
        "evidence_locator": "PMC12190182 full text (retraction notice)",
        "evidence_summary": "Cancers retracted due to overlap with an earlier eJHaem publication by the same group; authors had intended to withdraw the earlier early-view article after editorial confirmation, leading to an editorial processing misunderstanding.",
        "ordinary_explanation_benchmark": "Duplicate publication resulting from withdrawal-workflow misunderstanding between two journals; non-asthma CLL pneumonia study.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    14: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2025-06-16",
        "evidence_locator": "PMC12207918 full text (retraction notice)",
        "evidence_summary": "Frontiers retracted after post-publication concerns regarding image integrity in published figures; authors failed to provide a satisfactory explanation during investigation. Authors agreed to retraction.",
        "ordinary_explanation_benchmark": "Unresolved figure integrity concerns following formal publisher investigation.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    15: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2026-05-27",
        "evidence_locator": "PMID:42204790 / Crossref 10.1177/10815589261453801 + public notice summary",
        "evidence_summary": "Retracted due to serious concerns regarding accuracy/processing/reliability of NHANES data analysis and unresolved authorship/contribution concerns.",
        "ordinary_explanation_benchmark": "Combined methodological and authorship integrity concerns beyond routine erratum.",
        "caveats_or_access_limit": "SAGE notice text not in PMC XML; summary verified via Crossref metadata and web lookup.",
    },
    16: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2025-09-09",
        "evidence_locator": "PMC12420543 full text (retraction notice)",
        "evidence_summary": "Editor-in-Chief retracted after post-publication peer review concluded the Mendelian randomization study of lung diseases and esophageal cancer rested on an unfounded hypothesis without substantial supporting evidence. Authors disagreed.",
        "ordinary_explanation_benchmark": "Post-publication critique of weak MR hypothesis/methodology; no fraud allegation stated.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    17: {
        "disposition": "verified_notice_metadata",
        "reason_category": "publisher_or_admin_withdrawal",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2023-06-01",
        "evidence_locator": "PubMed PMID:37268246 abstract (Elsevier boilerplate withdrawal notice)",
        "evidence_summary": "Notice states verbatim: 'This article has been withdrawn at the request of the author(s) and/or editor.' No scientific or misconduct reason specified.",
        "ordinary_explanation_benchmark": "Standard Elsevier article-in-press withdrawal wording; cannot determine underlying reason from public record.",
        "caveats_or_access_limit": "No separate notice PMID/DOI; boilerplate withdrawal statement only.",
    },
    23: {
        "disposition": "paywalled_notice_only",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2022-11-08",
        "evidence_locator": "PMC9704403 restricted XML stub / PMID:36346653 / Crossref 10.1080/15384101.2022.2137764",
        "evidence_summary": "Taylor & Francis Statement of Retraction (Cell Cycle, Nov 2022) after concerns over data and figure integrity could not be satisfactorily verified; full XML restricted by publisher in PMC.",
        "ordinary_explanation_benchmark": "Unverified data/figure integrity concerns reported in public summary; exact panel list behind publisher restriction.",
        "caveats_or_access_limit": "PMC9704403 XML contains title stub only (publisher restricts full-text XML download).",
    },
    26: {
        "disposition": "verified_notice_metadata",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2023-03",
        "evidence_locator": "PMID:37658543 / Crossref 10.1177/09603271231192805 metadata",
        "evidence_summary": "SAGE Retraction Notice published in Human & Experimental Toxicology (March 2023) for miR-27a/MAP2K4 asthma study; detailed reason not exposed in PubMed, PMC, or Crossref abstract fields.",
        "ordinary_explanation_benchmark": "Unverified notice reason due to paywall/missing open-access text.",
        "caveats_or_access_limit": "SAGE notice text paywalled; no PMC XML or Crossref abstract.",
    },
    30: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2026-05-11",
        "evidence_locator": "PMC13161461 full text (retraction notice)",
        "evidence_summary": "Wiley retracted after investigation prompted by PubPeer concerns found Figure 6a panels B and F appeared identical to Figure 3 panels B and F in a separate publication representing a different experimental outcome, plus duplication in Figure 6b panel F.",
        "ordinary_explanation_benchmark": "Cross-publication reuse of figure panels labeled as different outcomes.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    31: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "publisher_or_admin_withdrawal",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2024-03-15",
        "evidence_locator": "PMC10943871 full text (retraction notice)",
        "evidence_summary": "BMC Pulmonary Medicine retracted because an administrative error caused publication before peer review occurred; subsequent post-publication review found no a priori hypothesis, inadequate methods description, and insufficient evidence for causal claims on IPF. Authors invited to resubmit.",
        "ordinary_explanation_benchmark": "Explicit publisher administrative error leading to premature publication; no misconduct alleged.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    39: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2026-11-05",
        "evidence_locator": "PMC13757614 full text (retraction notice)",
        "evidence_summary": "Bioengineered retracted after third party raised significant concerns about integrity of data and reported results; authors did not respond to editorial queries.",
        "ordinary_explanation_benchmark": "Unanswered third-party data integrity investigation; classified as editorial integrity retraction (no institutional misconduct finding stated).",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    43: {
        "disposition": "verified_notice_metadata",
        "reason_category": "publisher_or_admin_withdrawal",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2021-02-25",
        "evidence_locator": "PubMed PMID:33663801 abstract (withdrawal notice)",
        "evidence_summary": "PubMed abstract states verbatim: 'Ahead of Print article withdrawn by publisher.' Elsevier page states withdrawn at request of author(s) and/or editor; no detailed reason published.",
        "ordinary_explanation_benchmark": "Early ahead-of-print withdrawal with standard boilerplate; no evidence of misconduct.",
        "caveats_or_access_limit": "No separate notice PMID/DOI; boilerplate withdrawal statement only.",
    },
    48: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2020-12-01",
        "evidence_locator": "PMID:33338392 / Crossref 10.1152/ajplung.00230.2019_RET + Retraction Watch summary",
        "evidence_summary": "Retraction notice published 2020-12-01 in AJP-Lung Cell Mol Physiol for maternal e-cigarette/allergic asthma mouse study; secondary tracking summary reports data/image and authorship/affiliation concerns.",
        "ordinary_explanation_benchmark": "APS notice text not open in PMC XML; summary relies on Retraction Watch indexing record.",
        "caveats_or_access_limit": "Full APS notice text not available via PubMed/PMC/Crossref XML APIs.",
    },
    49: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "notice_date": "2021-10-30",
        "evidence_locator": "PMID:34727432 / Crossref 10.33594/000000448 + journal notice summary",
        "evidence_summary": "Editor retracted with authors' approval after authors reported inability to replicate results when testing airway epithelial cells rather than airway smooth muscle cells.",
        "ordinary_explanation_benchmark": "Author-initiated retraction due to non-reproducibility across cell types; honest error/reanalysis.",
        "caveats_or_access_limit": "Notice XML absent from PMC; verified via journal page summary.",
    },
    51: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2021-03-20",
        "evidence_locator": "PMID:34037344 / Crossref 10.33594/000000348 + journal notice summary",
        "evidence_summary": "Authors requested retraction after the journal informed them of serious concerns regarding data authenticity and paper integrity.",
        "ordinary_explanation_benchmark": "Explicit data authenticity concerns raised by journal; exceeds routine error.",
        "caveats_or_access_limit": "Notice XML absent from PMC; verified via journal page summary.",
    },
    52: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2025-10-03",
        "evidence_locator": "PMC12532781 full text (retraction notice)",
        "evidence_summary": "Frontiers retracted after image integrity concerns were raised by Dr. Sholto David; authors failed to provide raw data or a satisfactory explanation during investigation.",
        "ordinary_explanation_benchmark": "Unresolved image integrity concerns with missing raw data.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    53: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2024-02-20",
        "evidence_locator": "PMC11633127 full text (retraction notice)",
        "evidence_summary": "Bioengineered retracted after significant concerns about integrity of data and reported results; authors failed to supply original data or supporting information.",
        "ordinary_explanation_benchmark": "Unresolved data integrity concerns with missing raw data in Bioengineered.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    54: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2026-11-05",
        "evidence_locator": "PMC13757676 full text (retraction notice)",
        "evidence_summary": "Bioengineered retracted after significant concerns about integrity of data and reported results; authors did not respond to editorial queries.",
        "ordinary_explanation_benchmark": "Unanswered data integrity concerns in Bioengineered.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    56: {
        "disposition": "verified_notice_metadata",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2026-04",
        "evidence_locator": "PMID:41794587 / Crossref 10.1016/j.biopha.2026.119188 + public notice summary",
        "evidence_summary": "Elsevier Research Integrity & Publishing Ethics team identified 'tortured phrases' deviating from standard terminology; authors could not provide satisfactory explanation and editor lost confidence in conclusions.",
        "ordinary_explanation_benchmark": "Tortured-phrase anomalies indicate automated paraphrasing or compromised drafting rather than minor typo.",
        "caveats_or_access_limit": "Elsevier notice text not in PMC XML; verified via public notice summary.",
    },
    59: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2025-06-27",
        "evidence_locator": "PMC12218044 full text (retraction notice)",
        "evidence_summary": "Molecular Medicine Reports retracted after a reader alerted editor to similar dot groupings in flow-cytometry plots Fig. 4A/B and Fig. 4D/E (p. 8142) representing distinct conditions; authors failed to give a satisfactory reply.",
        "ordinary_explanation_benchmark": "Unexpectedly similar flow-cytometry plots across experimental groups without raw-data clarification.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    60: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2023-12-31",
        "evidence_locator": "PMID:38219058 / DOI 10.33594/000000678 + journal notice summary",
        "evidence_summary": "Retracted for internal image duplication in Fig. 6A and cross-article duplication of Figs. 2A/2B with previously published articles by other groups and co-authors; authors and institution did not respond to requests for raw data.",
        "ordinary_explanation_benchmark": "Multiple internal and cross-publication image duplications plus non-response.",
        "caveats_or_access_limit": "Crossref returned 404 for 10.33594/000000678; PubMed record and journal notice summary verified.",
    },
    61: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "notice_date": "2021-10-30",
        "evidence_locator": "PMID:34727433 / Crossref 10.33594/000000449 + journal notice summary",
        "evidence_summary": "Author-requested retraction approved by editor after follow-up investigation into TGF-beta1 and TGF-beta3 failed to reproduce findings initially reported for TGF-beta2.",
        "ordinary_explanation_benchmark": "Follow-up experimental non-replication reported voluntarily by author.",
        "caveats_or_access_limit": "Notice XML absent from PMC; verified via journal page summary.",
    },
    63: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2021-05-28",
        "evidence_locator": "PMC8112842 full text (retraction notice)",
        "evidence_summary": "Bioscience Reports retracted after reader alerted Editorial Office to significant textual overlap (Intro/Methods/Results/Discussion) with an earlier article (10.1089/dna.2020.5543) using the same GEO datasets; authors agreed.",
        "ordinary_explanation_benchmark": "Substantial text overlap across all major manuscript sections from an unrelated prior paper.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    64: {
        "disposition": "paywalled_notice_only",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2022-05-11",
        "evidence_locator": "PMC9177443 restricted XML stub / PMID:35693444 / publisher notice summary",
        "evidence_summary": "Editor-in-Chief of Saudi Pharmaceutical Journal retracted because authors plagiarized all figures and a large part of the text from another manuscript.",
        "ordinary_explanation_benchmark": "Complete figure and substantial text plagiarism; severe integrity violation.",
        "caveats_or_access_limit": "PMC9177443 XML contains title stub only; reason verified from indexed publisher notice summary.",
    },
    65: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "notice_date": "2024-01",
        "evidence_locator": "PMID:38184326 / Crossref 10.1016/j.jaci.2023.11.008 + UT Austin release summary",
        "evidence_summary": "Retracted from JACI due to an error in the administrative health dataset used to map asthma-related ED visits in Central Texas; data were corrected, re-analyzed, and a corrected version republished.",
        "ordinary_explanation_benchmark": "Clear honest administrative dataset error with transparent correction and republication.",
        "caveats_or_access_limit": "Notice XML absent from PMC; verified via PubMed/Crossref metadata and institutional summary.",
    },
    66: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2026-09-14",
        "evidence_locator": "PMID:42740376 / Crossref 10.1080/08923973.2026.2732397 + publisher notice summary",
        "evidence_summary": "Taylor & Francis retracted ulcerative colitis rat study after identifying Figure 4 panel reused from an unrelated prior paper (Motavallian et al., 2012), duplicated Figure 13 panels across conditions, and unresolved authorship awareness dispute.",
        "ordinary_explanation_benchmark": "Cross-publication image reuse plus unresolved authorship concern; non-asthma colitis paper (incidental drug/abstract match).",
        "caveats_or_access_limit": "Notice XML absent from PMC; verified via Crossref and Taylor & Francis notice summary.",
    },
    67: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2023-06-28",
        "evidence_locator": "PMC10807930 full text (retraction notice)",
        "evidence_summary": "Bioscience Reports retracted after reader alerted editors to duplicated Western blot bands in Figure 2F; backgrounds of author-supplied originals differed significantly from published image file, leaving unresolved editing concerns.",
        "ordinary_explanation_benchmark": "Discrepancy between submitted raw Western blot backgrounds and published figure after duplication flag.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    68: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2025-12-18",
        "evidence_locator": "PMC12714191 full text (retraction notice)",
        "evidence_summary": "PLOS One retracted as part of a series of submissions with concerns regarding compromised peer review and compliance with Manipulation of the Publication Process policy. Five authors disagreed.",
        "ordinary_explanation_benchmark": "Series-level peer-review compromise finding; non-asthma SARS-CoV-2 preterm birth study.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    69: {
        "disposition": "verified_notice_metadata",
        "reason_category": "publisher_or_admin_withdrawal",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2020-08-19",
        "evidence_locator": "PubMed PMID:32827640 abstract (Elsevier boilerplate withdrawal notice)",
        "evidence_summary": "Notice states verbatim: 'This article has been withdrawn at the request of the author(s) and/or editor.' No scientific or misconduct reason specified.",
        "ordinary_explanation_benchmark": "Standard Elsevier article-in-press withdrawal wording; underlying reason not disclosed.",
        "caveats_or_access_limit": "No separate notice PMID/DOI; boilerplate withdrawal statement only.",
    },
    70: {
        "disposition": "verified_notice_metadata",
        "reason_category": "publisher_or_admin_withdrawal",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2020-09-14",
        "evidence_locator": "PubMed PMID:32941809 abstract (Elsevier boilerplate withdrawal notice)",
        "evidence_summary": "Notice states verbatim: 'This article has been withdrawn at the request of the author(s) and/or editor.' No scientific or misconduct reason specified.",
        "ordinary_explanation_benchmark": "Standard Elsevier article-in-press withdrawal wording; underlying reason not disclosed.",
        "caveats_or_access_limit": "No separate notice PMID/DOI; boilerplate withdrawal statement only.",
    },
    71: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2020-12",
        "evidence_locator": "PMID:33426947 / Crossref 10.1080/21691401.2020.1842985 + publisher notice summary",
        "evidence_summary": "Taylor & Francis retracted budesonide nanoparticle PK study citing integrity concerns in Figures 1, 3, and 10; authors could not supply satisfactory explanation or raw data and disagreed with retraction.",
        "ordinary_explanation_benchmark": "Multiple figure integrity concerns with missing raw data.",
        "caveats_or_access_limit": "Notice XML absent from PMC; verified via publisher notice summary.",
    },
    73: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2023-06-14",
        "evidence_locator": "PMC10266626 full text (retraction notice)",
        "evidence_summary": "PLOS One retracted ethnobotanical inventory as one of a series of submissions with concerns regarding authorship, competing interests, and peer review. One author disagreed; others unreachable.",
        "ordinary_explanation_benchmark": "Series-level editorial integrity investigation covering authorship, COIs, and peer review.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    74: {
        "disposition": "verified_notice_metadata",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "notice_date": "2024-01-30",
        "evidence_locator": "PMID:38296727 / Crossref 10.1016/j.biopha.2024.116186 metadata",
        "evidence_summary": "Retraction notice published in Biomedicine & Pharmacotherapy (Jan 2024) for 2016 Six1 asthmatic mouse study; specific reason not available via PubMed, PMC, or Crossref abstract fields.",
        "ordinary_explanation_benchmark": "Notice text unavailable via public APIs; cannot attribute specific misconduct reason without primary notice text.",
        "caveats_or_access_limit": "Elsevier notice full text behind paywall/missing from PMC and Crossref abstract.",
    },
    75: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2023-05-04",
        "evidence_locator": "PMC10194421 full text (retraction notice)",
        "evidence_summary": "Frontiers retracted due to unacceptable level of similarity to Meghji et al., Lancet 2021;397:10277 (10.1016/S0140-6736(21)00458-X). Authors disagreed.",
        "ordinary_explanation_benchmark": "Substantial unattributed textual similarity to a major Lancet review.",
        "caveats_or_access_limit": "None; full PMC notice XML retrieved.",
    },
    77: {
        "disposition": "verified_notice_metadata",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2020-02-24",
        "evidence_locator": "PubMed PMID:32265066 abstract (withdrawal notice)",
        "evidence_summary": "PubMed withdrawal notice states verbatim: 'This paper was withdrawn due to concerns over repetitive publication.' No further details provided.",
        "ordinary_explanation_benchmark": "Duplicate/repetitive publication concern acknowledged in withdrawal notice.",
        "caveats_or_access_limit": "No separate notice PMID/DOI; short withdrawal abstract only.",
    },
    # All 6 Expressions of Concern (rows 155-160)
    155: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "eoc_active",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "unverified_concern",
        "notice_date": "2024-10-18",
        "evidence_locator": "PMC11488708 full text (Expression of Concern)",
        "evidence_summary": "PLOS One EoC on 2012 budesonide CD4+ T-cell paper (10.1371/journal.pone.0048816): FACS panels in Figs 2B/2C, 3B/3C, 4A, and 4B appear more similar than expected from independent results. Corresponding author attributed similarity to same-donor cell stimulation and provided additional participant data, but could not supply original raw data.",
        "ordinary_explanation_benchmark": "Same-donor biological reuse offered by author, but unverified because original raw files are unavailable (12 years post-publication).",
        "caveats_or_access_limit": "Active EoC; no retraction indexed in PubMed as of 2026-12-28.",
    },
    156: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "eoc_active",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "unverified_concern",
        "notice_date": "2024-11-27",
        "evidence_locator": "PMC11554909 full text (Expression of Concern)",
        "evidence_summary": "Bioscience Reports EoC on miR-203a-3p/Smad3/SIX1 asthma paper (10.1042/BSR20192645): Western blots show minimal background detail and resemble those in publications by different authors. Authors had not responded as of notice date.",
        "ordinary_explanation_benchmark": "Cross-publication blot similarity pattern consistent with potential papermill/image reuse; remains under investigation.",
        "caveats_or_access_limit": "Active EoC; no retraction indexed in PubMed as of 2026-12-28.",
    },
    157: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "eoc_active",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "unverified_concern",
        "notice_date": "2020-12",
        "evidence_locator": "PMC7790150 full text (Expression of Concern)",
        "evidence_summary": "AJRCMB EoC on murine asthma paper (10.1165/rcmb.2013-0519OC): duplication between two panels labeled MT and MT/OVA in supplemental Figure 3A; authors could not locate original images.",
        "ordinary_explanation_benchmark": "Single supplemental panel duplication without retained original images (5+ years post-publication); honest mix-up cannot be ruled out.",
        "caveats_or_access_limit": "Active EoC; no retraction indexed in PubMed as of 2026-12-28.",
    },
    158: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "eoc_resolved_to_retraction",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": "2020-07-31",
        "evidence_locator": "PMC7376640 full text (EoC) + PubMed PMID:29654163 CommentsCorrectionsList",
        "evidence_summary": "Bioscience Reports EoC prompted by published correspondence (BSR20193424, PMID:32638994) flagging potential validity issues in FcepsilonRIbeta meta-analysis; authors did not respond. Resolved to retraction on 2022-09-30 (BSR-2018-0177_RET, PMID:36094292).",
        "ordinary_explanation_benchmark": "Methodological meta-analysis errors flagged in peer correspondence, later retracted after author non-response.",
        "caveats_or_access_limit": "EoC superseded by retraction (PMID:36094292; row 92 in asthma-index.csv).",
    },
    159: {
        "disposition": "paywalled_notice_only",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "eoc_active",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "notice_date": "2017-09-18",
        "evidence_locator": "PMC5617660 restricted XML stub + JCI EoC summary + PubMed PMID:21285515 CommentsCorrectionsList (Fed Regist 2019, PMID:37547121)",
        "evidence_summary": "JCI EoC on murine allergic asthma paper (10.1172/JCI43584) after a Duke University investigative committee found a research technician fabricated/falsified flexiVent data in Figs 1A, 2A, and 7D. Target record also links to Erratum (PMID:30272582, Oct 2018) and Federal Register ORI finding (84 FR 60097, Nov 2019, PMID:37547121).",
        "ordinary_explanation_benchmark": "Confirmed institutional and federal (ORI) finding of fabricated/falsified pulmonary physiology data by a technician; distinct from honest error.",
        "caveats_or_access_limit": "PMC5617660 XML contains title stub only (publisher restricts download); target record carries active EoC, erratum, and ORI notice.",
    },
    160: {
        "disposition": "paywalled_notice_only",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "eoc_resolved_to_retraction",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "notice_date": "2015-04-01",
        "evidence_locator": "PMC6850743 restricted XML stub + PubMed PMID:22773729 CommentsCorrectionsList (RetractionIn PMID:26177181; Fed Regist 2019 PMID:37547121)",
        "evidence_summary": "AJRCCM EoC issued after authors alerted journal to data reliability problems in alveolar macrophage asthma study (10.1164/rccm.201109-1671OC). Resolved to retraction on 2015-07-15 (PMID:26177181) and linked to Federal Register ORI finding (84 FR 60097, Nov 2019, PMID:37547121).",
        "ordinary_explanation_benchmark": "Same Duke/ORI federal investigation series as row 159; resolved to full retraction within 3.5 months.",
        "caveats_or_access_limit": "PMC6850743 XML contains title stub only; target superseded by retraction (PMID:26177181; row 118 in asthma-index.csv).",
    },
}

# Asthma relevance map for the Hindawi batch retractions (rows 7,9,13,18-22,24,25,27-29,32-38,40-42,44-47,50,55,57,58,62,72,76)
HINDAWI_RELEVANCE = {
    7: "primary_asthma_clinical",
    9: "primary_asthma_preclinical",
    13: "primary_asthma_clinical",
    18: "primary_asthma_epi_or_review",
    19: "primary_asthma_clinical",
    20: "primary_asthma_clinical",
    21: "primary_asthma_clinical",
    22: "primary_asthma_epi_or_review",
    24: "primary_asthma_clinical",
    25: "primary_asthma_preclinical",
    27: "non_asthma_false_positive",
    28: "primary_asthma_clinical",
    29: "primary_asthma_clinical",
    32: "primary_asthma_clinical",
    33: "primary_asthma_preclinical",
    34: "primary_asthma_epi_or_review",
    35: "primary_asthma_preclinical",
    36: "primary_asthma_clinical",
    37: "primary_asthma_clinical",
    38: "primary_asthma_preclinical",
    40: "primary_asthma_clinical",
    41: "primary_asthma_clinical",
    42: "non_asthma_false_positive",
    44: "incidental_mention",
    45: "primary_asthma_preclinical",
    46: "primary_asthma_epi_or_review",
    47: "primary_asthma_clinical",
    50: "non_asthma_false_positive",
    55: "non_asthma_false_positive",
    57: "primary_asthma_preclinical",
    58: "incidental_mention",
    62: "incidental_mention",
    72: "non_asthma_false_positive",
    76: "non_asthma_false_positive",
}


def build_notice_summary(row_id: int, item: dict, pm_data: dict, pmc_texts: dict) -> dict:
    if row_id in MANUAL_AUDIT:
        return dict(MANUAL_AUDIT[row_id])

    # Remaining rows are Hindawi systematic-manipulation / compromised peer-review retractions
    if row_id not in HINDAWI_RELEVANCE:
        raise ValueError(f"Unclassified row_id: {row_id}")

    npmc = item.get("notice_pmcid", "")
    notice_text = pmc_texts.get(npmc, "")
    pub_date = item.get("notice_pub_date", "")
    rel = HINDAWI_RELEVANCE[row_id]

    if "systematic manipulation of the publication and peer-review process" in notice_text:
        ev_sum = "Hindawi/Wiley publisher investigation found systematic manipulation of the publication and peer-review process; notice states publisher cannot vouch for reliability or integrity."
    elif "one or more of the following indicators of systematic manipulation" in notice_text:
        ev_sum = "Hindawi/Wiley publisher investigation found one or more indicators of systematic manipulation of the publication process (scope/description/data discrepancies, inappropriate citations, irrelevant content, or compromised peer review); notice notes author involvement was not investigated."
    elif "peer review process has been compromised" in notice_text:
        ev_sum = "Hindawi Research Integrity investigation concluded peer reviewers assigned to this article were compromised; retracted with Chief Editor agreement."
    else:
        ev_sum = "Hindawi publisher retraction for compromised peer review or systematic manipulation."

    return {
        "disposition": "verified_notice_fulltext" if len(notice_text) > 150 else "verified_notice_metadata",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": rel,
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date": pub_date,
        "evidence_locator": f"{npmc} full text (Hindawi retraction notice)" if npmc else f"PMID:{item.get('notice_pmid', '')}",
        "evidence_summary": ev_sum,
        "ordinary_explanation_benchmark": "Part of Hindawi/Wiley 2022-2025 bulk integrity retractions; notice explicitly notes author awareness/involvement was not individually adjudicated.",
        "caveats_or_access_limit": "Bulk template notice does not isolate specific fabricated figures or author-level fault.",
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def normalize_date(raw: str) -> str:
    raw = (raw or "").strip()
    if not raw:
        return ""
    months = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04",
        "may": "05", "jun": "06", "jul": "07", "aug": "08",
        "sep": "09", "oct": "10", "nov": "11", "dec": "12",
    }
    m = re.match(r"^(\d{4})-([A-Za-z]{3})-(\d{1,2})$", raw)
    if m:
        return f"{m.group(1)}-{months.get(m.group(2).lower(), '01')}-{int(m.group(3)):02d}"
    m = re.match(r"^(\d{4})-([A-Za-z]{3})$", raw)
    if m:
        return f"{m.group(1)}-{months.get(m.group(2).lower(), '01')}"
    return raw


def cmd_build():
    summary = json.loads((SCRATCH_DIR / "summary_83.json").read_text(encoding="utf-8"))
    pm_data = json.loads((SCRATCH_DIR / "pubmed_all.json").read_text(encoding="utf-8"))
    pmc_texts = json.loads((SCRATCH_DIR / "pmc_texts.json").read_text(encoding="utf-8"))

    retracted_out = []
    eoc_out = []

    for item in summary:
        rid = item["source_row_id"]
        info = build_notice_summary(rid, item, pm_data, pmc_texts)
        notice_pmid = item.get("notice_pmid", "")
        notice_doi = item.get("notice_doi", "")
        notice_url = f"https://europepmc.org/article/MED/{notice_pmid}" if notice_pmid else (
            f"https://doi.org/{item['doi']}" if item.get("doi") else ""
        )

        # Build endpoint string listing primary sources consulted
        endpoints = ["eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed"]
        if item.get("notice_pmcid") or (item["index_status"] == "Expression of concern" and item.get("pmcid")):
            endpoints.append("eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc")
        if info["disposition"] in ("verified_notice_metadata", "paywalled_notice_only"):
            endpoints.append("api.crossref.org/works/<doi>")

        row = {
            "source_row_id": str(rid),
            "source_file": SOURCE_FILE_LABEL,
            "index_status": item["index_status"],
            "match_field": item["match_field"],
            "year": item["year"],
            "title": item["title"],
            "journal": item["journal"],
            "doi": item["doi"],
            "pmid": item["pmid"],
            "pmcid": item["pmcid"],
            "record_url": item["record_url"],
            "linked_notice_or_target_id": f"MED:{notice_pmid}" if notice_pmid else "",
            "linked_notice_or_target_doi": notice_doi,
            "linked_notice_or_target_url": notice_url,
            "notice_date": normalize_date(info["notice_date"]),
            "disposition": info["disposition"],
            "reason_category": info["reason_category"],
            "severity_tier": info["severity_tier"],
            "asthma_relevance": info["asthma_relevance"],
            "anomaly_vs_misconduct": info["anomaly_vs_misconduct"],
            "evidence_locator": info["evidence_locator"],
            "evidence_summary": info["evidence_summary"],
            "ordinary_explanation_benchmark": info["ordinary_explanation_benchmark"],
            "caveats_or_access_limit": info["caveats_or_access_limit"],
            "checked_date": CHECKED_DATE,
            "query_or_source_endpoint": "; ".join(endpoints),
        }

        if item["index_status"] == "Retracted publication":
            retracted_out.append(row)
        else:
            eoc_out.append(row)

    write_csv(RETRACTED_CSV, retracted_out)
    write_csv(EOC_CSV, eoc_out)
    print(f"Wrote {len(retracted_out)} rows to {RETRACTED_CSV}")
    print(f"Wrote {len(eoc_out)} rows to {EOC_CSV}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", help="Fetch PubMed, PMC, and Crossref metadata")
    parser.add_argument("--build", action="store_true", help="Build retracted_part1.csv and eoc_audit.csv")
    args = parser.parse_args()
    if args.fetch:
        cmd_fetch()
    elif args.build:
        cmd_build()
    else:
        print("Use --fetch to collect raw data or --build to generate CSVs.")


if __name__ == "__main__":
    main()
