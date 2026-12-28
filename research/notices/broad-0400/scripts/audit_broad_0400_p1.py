#!/usr/bin/env python3
"""INITIAL-RETRIEVAL: Audit Part 1 (queue_index 0..53, 54 rows) of broad-0400.

Fetches PubMed efetch XML (primary + linked target/notice articles) and PMC
efetch XML into research/notices/broad-0400/scratch/p1/, saving
broad_0400_part1_audit.csv (54 rows, 31 columns).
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
QUEUE_CSV = REPO_ROOT / "research" / "notices" / "broad-0400" / "scratch" / "screen" / "broad_0400_new_queue.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0400"
SCRATCH = OUT_DIR / "scratch" / "p1"
OUT_CSV = OUT_DIR / "broad_0400_part1_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

CSV_COLS = [
    "b400_id",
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
    return rows[:54]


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


def cmd_fetch():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    items = select_slice()
    print(f"Selected {len(items)} rows in broad-0400 Part 1 (0..53).", flush=True)

    med_ids = [x["record_id"] for x in items if x.get("source") == "MED"]
    pm_data = {}
    if med_ids:
        pm_cache = SCRATCH / "pubmed_med54.xml"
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
        rec["b400_id"] = f"B400-P1-{i:03d}"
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
        enriched.append(rec)

        dump.append(
            f"=== {rec['b400_id']} | {src}:{rid} | yr={x['year']} | pmc={rec['pmc_status']} | {rec['pub_types']} ===\n"
            f"TITLE: {title}\n"
            f"JOURNAL: {journal} | DOI: {rec['doi_resolved']} | PMCID: {pmcid} | TARGET: {t_pmid} {t_doi}\n"
            f"T_TITLE: {t_title[:120]}\n"
            f"TEXT: {body[:360]}\n"
            f"T_ABS: {t_abs[:200]}\n"
        )

    (SCRATCH / "enriched_54.json").write_text(json.dumps(enriched, indent=2, ensure_ascii=False), encoding="utf-8")
    (SCRATCH / "dump_54.txt").write_text("\n".join(dump), encoding="utf-8")
    print(f"FETCH DONE. Enriched={len(enriched)} records, wrote dump_54.txt")


OVERRIDES = {
    "B400-P1-001": ("genuine_previously_missed_action", "retraction_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "not_applicable_metadata_sufficient", "Retraction notice for breast-feeding and atopic dermatitis paper (PMID:17301435) in Iran J Allergy Asthma Immunol."),
    "B400-P1-002": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted betamethasone-17-valerate nebulization formulation study (notice PMID:19533370)."),
    "B400-P1-003": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "PubMed [corrected] letter on inhaled protozoa/dust mites in respiratory allergy; no separate erratum body."),
    "B400-P1-004": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: surgical correction of funnel chest (pectus excavatum) deformity in children."),
    "B400-P1-005": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: case report of uncorrected tetralogy of Fallot."),
    "B400-P1-006": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted review of Brazilian cardiovascular, hematological, and pneumological articles (notice PMID:24212850)."),
    "B400-P1-007": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted A549 ATP/ROS/COX-2/PGE2 airway-inflammation signaling study (notice PMID:35587471)."),
    "B400-P1-008": ("genuine_previously_missed_action", "minor_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Minor wording correction in rheumatoid arthritis medication adherence protocol (BMJ Open)."),
    "B400-P1-009": ("genuine_previously_missed_action", "minor_erratum", "direct_asthma", "no_non_asthma_outcome", "yes_asthma_secondary_or_covariate_or_text", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Abstract study-design phrasing corrected ('cross-sectional case-control' to 'case-control') in bronchial asthma FVC spirometry study."),
    "B400-P1-010": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "PubMed [corrected] IUPHAR chemokine-receptor nomenclature review; PMC XML restricted stub."),
    "B400-P1-011": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted COPD microarray PPI network analysis (GSE29133; notice PMID:26283029)."),
    "B400-P1-012": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Withdrawn Cochrane review on prophylactic antibiotics for chronic bronchitis, replaced by CD009764."),
    "B400-P1-013": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted COPD Th17/non-neuronal acetylcholine study (notice PMID:38944553)."),
    "B400-P1-014": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted intranasal dental analgesic study (notice PMID:25214746)."),
    "B400-P1-015": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Withdrawn Portuguese COPD CAT/BODE article (editorial duplicate removal for English-only journal policy)."),
    "B400-P1-016": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted COPD ATF3/ECM microarray study (GSE1650; notice PMID:26283030)."),
    "B400-P1-017": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted COPD COX2/MMP12 genetic polymorphism meta-analysis (notice PMID:26285946)."),
    "B400-P1-018": ("genuine_previously_missed_action", "eoc", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Expression of concern for AJRCCM 2008 NRF2/ER-stress COPD lungs paper (PMID:18556627); PMC XML stub only."),
    "B400-P1-019": ("genuine_previously_missed_action", "retraction_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Retraction notice for JCI HDAC2/Nrf2 steroid-sensitivity COPD macrophages paper (PMID:22005302); PMC XML stub only."),
    "B400-P1-020": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted JACI TEWL atopic-dermatitis prediction study (notice PMID:33832697)."),
    "B400-P1-021": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: review of splice-correction strategies for X-linked agammaglobulinemia."),
    "B400-P1-022": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted hepatocellular carcinoma IL-13 polymorphism study (notice PMID:28704528)."),
    "B400-P1-023": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Author name spelling corrected (Robert F. Foronjy) in COPD EPAS1 DNA methylation paper."),
    "B400-P1-024": ("unknown_or_access_limited", "unknown_erratum_or_notice", "non_asthma_broad_hit", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "PubMed [corrected] GERD Tanzania study; no separate erratum body identified."),
    "B400-P1-025": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "AJRCCM erratum for bioactive lipids in emphysema editorial (PMID:25635483); PMC XML restricted stub."),
    "B400-P1-026": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted ECCO2R refractory hypercapnia/COPD case report (notice PMID:26180446)."),
    "B400-P1-027": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "ERJ author correction for tiotropium/olodaterol COPD GOLD 2-4 trial (PMID:25573406)."),
    "B400-P1-028": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted mouse CT26 colon cancer Th2/Th9 study (notice PMID:34135453)."),
    "B400-P1-029": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: experimental paper using 'corrected by lymphocyte transfer' in title."),
    "B400-P1-030": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Erratum for European chronic cough survey (PMID:25787221); no PMC XML or abstract available."),
    "B400-P1-031": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: review titled 'Correction of Iron Deficiency' in heart failure."),
    "B400-P1-032": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: Ukrainian COPD article using 'correction' for therapeutic modulation of macrophages."),
    "B400-P1-033": ("false_positive_notice_flag", "not_a_notice", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: Ukrainian COPD RCT using 'correction' for treating immunological disorders."),
    "B400-P1-034": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "AnnalsATS erratum for bone density/vertebral fractures in smokers and COPD (PMID:25719895); PMC XML stub."),
    "B400-P1-035": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted Allium cepa/quercetin osteoclastogenesis study (notice PMID:31511781)."),
    "B400-P1-036": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "Author affiliations corrected (#3 to #2) in mouse cigarette-smoke COPD mesenchymal cell paper."),
    "B400-P1-037": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: microscopy article using 'Depth-of-Focus Correction' in title."),
    "B400-P1-038": ("unknown_or_access_limited", "unknown_erratum_or_notice", "adjacent_respiratory_or_allergy", "unknown_fulltext_unavailable", "unknown_unrecovered", "not_applicable_retraction_eoc_or_non_notice", "xml_body_absent_pdf_unchecked_or_unavailable", "Erratum for safety considerations of ICS in elderly (PMID:25212953); no PMC XML (abstract duplicates target)."),
    "B400-P1-039": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Replaces Figure 1 diagnostic flow chart in adult food allergy guideline; conclusions unchanged."),
    "B400-P1-040": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: prenatal vitamin D RCT using 'Partial Correction of Vitamin D Deficiency' in title."),
    "B400-P1-041": ("genuine_previously_missed_action", "substantive_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Replaces S1-S6 supplementary figures and corrects author affiliation in US county mortality paper."),
    "B400-P1-042": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Replaces incorrect Figure 2 in COPD pulmonary rehabilitation physical-activity counselling RCT."),
    "B400-P1-043": ("genuine_previously_missed_action", "retraction", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted Job's syndrome case report (notice PMID:28695886)."),
    "B400-P1-044": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "Retracted AMIA EHR temporal-signature methodology paper (notice PMID:27746858)."),
    "B400-P1-045": ("genuine_previously_missed_action", "minor_erratum", "direct_asthma", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata", "recovered_pmc_xml", "License update (CC BY-NC-SA 4.0 to CC BY 4.0) on SETDB2/IgE asthma-locus genetics paper."),
    "B400-P1-046": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Replaces Figure 2, fixes city/country typo, and clarifies FEV1/FVC log-transformation note in Japanese COPD RCT."),
    "B400-P1-047": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted Frontiers Public Health weather-modification aerosol article (EoC PMID:27453891)."),
    "B400-P1-048": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: botanical species substring 'errata' in 'Boswellia serrata'."),
    "B400-P1-049": ("genuine_previously_missed_action", "substantive_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error", "recovered_pmc_xml", "Replaces incorrect Figure 4 panel c in exertional dyspnoea in COPD review (Eur Respir Rev)."),
    "B400-P1-050": ("genuine_previously_missed_action", "minor_erratum", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Corrigendum clarifies prior ethnomedicine recipe attribution in Table 2."),
    "B400-P1-051": ("genuine_previously_missed_action", "retraction", "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "Retracted Oncotarget matrine intestinal inflammation study (notice PMID:38039405)."),
    "B400-P1-052": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pubmed_abstract_or_open_html", "False positive: surgical curve correction for severe spinal deformity."),
    "B400-P1-053": ("genuine_previously_missed_action", "minor_erratum", "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error", "recovered_pmc_xml", "Corrigendum updates MMAS-8 sentence on p. 882 in Continuing to Confront COPD patient survey."),
    "B400-P1-054": ("false_positive_notice_flag", "not_a_notice", "non_asthma_broad_hit", "no_non_asthma_outcome", "not_applicable_non_notice", "not_applicable_retraction_eoc_or_non_notice", "recovered_pmc_xml", "False positive: botanical species substring 'errata' in 'Boswellia serrata'."),
}


def cmd_build():
    items = json.loads((SCRATCH / "enriched_54.json").read_text(encoding="utf-8"))
    assert len(items) == 54
    rows = []
    for rec in items:
        bid = rec["b400_id"]
        disp, subtype, rel, out_def, err_asth, err_cat, acc_detail, summary = OVERRIDES[bid]
        assert len(summary) <= 160, f"{bid} too long ({len(summary)}): {summary}"

        if disp == "false_positive_notice_flag":
            prim_status = "verified_non_notice_false_positive"
            alg_status = "broad_0400_flag1_false_positive"
            ord_exp = "Ordinary clinical/surgical/statistical 'correction' wording or botanical substring 'errata'."
        elif subtype in ("retraction", "retraction_notice", "eoc"):
            prim_status = "verified_editorial_notice_or_action"
            alg_status = "broad_0400_flag1_true_positive"
            ord_exp = "Formal publisher retraction, withdrawal, retraction notice, or expression of concern."
        elif disp == "unknown_or_access_limited":
            prim_status = "unverified_access_limited_notice"
            alg_status = "broad_0400_flag1_unverified"
            ord_exp = "Erratum or [corrected] record without retrievable notice body in PMC XML."
        else:
            prim_status = "verified_editorial_notice_or_action"
            alg_status = "broad_0400_flag1_true_positive"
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
            "b400_id": bid,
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
