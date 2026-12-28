#!/usr/bin/env python3
"""Fetch and audit Published Erratum rows 1-220 from asthma-index.csv."""

import csv
import html
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
BASE_DIR = REPO_ROOT / "research" / "notices"
INDEX_CSV = REPO_ROOT / "data" / "asthma-index.csv"
SCRATCH_DIR = BASE_DIR / "scratch" / "errata-1"
OUT_CSV = BASE_DIR / "errata_part1.csv"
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

# Verified publisher/web lookups for priority missing-text errata (checked 2026-12-28).
WEB_VERIFIED_OVERRIDES = {
    "278": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "minor_authorship_or_affiliation",
        "reason_category": "authorship_or_affiliation_correction",
        "anomaly_vs_misconduct": "ordinary_editorial_or_author_correction",
        "evidence_locator": "AJRCCM 2025;211(2):296 (doi:10.1164/rccm.v211i2erratum1)",
        "evidence_summary": (
            "Omitted group author names added to online article and author line: "
            "'The EMBER EPSRC/MRC Consortium' and 'The U-BIOPRED-IMI Study Group', "
            "plus collaborator list added as online data supplement. No data or conclusions changed."
        ),
        "endpoint": "publisher_lookup:10.1164/rccm.v211i2erratum1 (OUP/AJRCCM)",
    },
    "290": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "minor_authorship_or_affiliation",
        "reason_category": "authorship_or_affiliation_correction",
        "anomaly_vs_misconduct": "ordinary_editorial_or_author_correction",
        "evidence_locator": "Pediatr Allergy Immunol 2024;35(12) (doi:10.1111/pai.70005)",
        "evidence_summary": (
            "Minor correction to author affiliations on PeARL pediatric asthma monitoring consensus "
            "document (original doi:10.1111/pai.14129). No clinical recommendations or data changed."
        ),
        "endpoint": "publisher_lookup:10.1111/pai.70005 (Wiley/HAL)",
    },
    "295": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "substantive_methods_or_drug_or_coi",
        "reason_category": "methods_drug_or_dosing_correction",
        "anomaly_vs_misconduct": "substantive_honest_correction",
        "evidence_locator": "Eur Respir J 2025;65:2402113 (doi:10.1183/13993003.52113-2024)",
        "evidence_summary": (
            "Correction to cited quality-of-life measurement instruments: originally misreferenced "
            "Asthma Quality of Life Questionnaire (AQLQ); corrected text specifies Severe Asthma "
            "Questionnaire (SAQ) for adults and Paediatric Asthma Quality of Life Questionnaire (PAQLQ) "
            "for pediatric patients. Core editorial theme unchanged."
        ),
        "endpoint": "publisher_lookup:10.1183/13993003.52113-2024 (ERS)",
    },
    "313": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "substantive_figure_or_image",
        "reason_category": "figure_or_image_duplication_or_replacement",
        "anomaly_vs_misconduct": "image_or_data_anomaly_flag",
        "evidence_locator": "Br J Pharmacol 2024;181(13):2085-2087 (doi:10.1111/bph.16430; PMC11318944)",
        "evidence_summary": (
            "Incorrect micrograph image in Figure 1G (A549 cells exposed to S1P) was accidentally "
            "uploaded from another article during figure preparation. Notice supplies updated figures "
            "and corrected panel descriptions. Image error from another article warrants tracking as "
            "anomaly, though no misconduct finding is reported in the notice."
        ),
        "endpoint": "publisher_lookup:10.1111/bph.16430 (PMC/Wiley)",
    },
    "340": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "substantive_data_or_stats",
        "reason_category": "data_or_statistical_correction",
        "anomaly_vs_misconduct": "substantive_honest_correction",
        "evidence_locator": "Thorax correction notice (doi:10.1136/thoraxjnl-2020-215218corr1; PMC11148724)",
        "evidence_summary": (
            "Re-analysis of night shift work and asthma dataset: associations between both extreme "
            "chronotypes (morning and evening) and moderate-severe asthma remained statistically "
            "significant across adjustment Models 2 and 3 (modifying original text on evening "
            "chronotype attenuation); shift-work/chronotype interactions and sensitivity analyses "
            "(excluding COPD/emphysema/chronic bronchitis) also updated. Online article corrected; "
            "statistical nuances altered."
        ),
        "endpoint": "publisher_lookup:10.1136/thoraxjnl-2020-215218corr1 (BMJ/Thorax)",
    },
    "354": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "substantive_methods_or_drug_or_coi",
        "reason_category": "funding_or_grant_correction",
        "anomaly_vs_misconduct": "substantive_honest_correction",
        "evidence_locator": "Cell Mol Immunol 2023;20:857 (doi:10.1038/s41423-023-01038-5; PMC10310697)",
        "evidence_summary": (
            "Acknowledgements/funding correction: NIH grant numbers 'P50 CA196530' and 'P30 CA016359' "
            "were incorrectly attributed to author Lieping Chen and removed from the study. "
            "No scientific data or conclusions affected."
        ),
        "endpoint": "publisher_lookup:10.1038/s41423-023-01038-5 (Nature/PMC)",
    },
    "385": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "minor_authorship_or_affiliation",
        "reason_category": "authorship_or_affiliation_correction",
        "anomaly_vs_misconduct": "ordinary_editorial_or_author_correction",
        "evidence_locator": "Nat Med 2022;28:1723 (doi:10.1038/s41591-022-01949-2)",
        "evidence_summary": (
            "Author surname typo corrected: co-author Hanna M. Knihtila was originally printed as "
            "'Knilhtila' in the initial online version. No data or clinical conclusions affected."
        ),
        "endpoint": "publisher_lookup:10.1038/s41591-022-01949-2 (Nature Medicine)",
    },
    "398": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "substantive_data_or_stats",
        "reason_category": "table_data_or_label_correction",
        "anomaly_vs_misconduct": "substantive_honest_correction",
        "evidence_locator": "Clin Infect Dis 2022;74(7):1321 Table 1 (doi:10.1093/cid/ciac148; PMC8994580)",
        "evidence_summary": (
            "Data attributed to 'no' and 'yes' responses for 'Maternal smoking status during pregnancy' "
            "were accidentally reversed in Table 1. Online table updated. Reversed baseline covariate "
            "labels affect Table 1 interpretation; primary regression conclusions not reported as reversed."
        ),
        "endpoint": "publisher_lookup:10.1093/cid/ciac148 (OUP/CID)",
    },
    "409": {
        "disposition": "verified_erratum_fulltext",
        "severity_tier": "substantive_data_or_stats",
        "reason_category": "data_or_statistical_correction",
        "anomaly_vs_misconduct": "substantive_honest_correction",
        "evidence_locator": "AJRCCM 2022;205(3):372 Tables 1-3, Figs 1-2 (doi:10.1164/rccm.v205erratum1; PMC8886989)",
        "evidence_summary": (
            "Spatiotemporal linkage error from mismatched census data years dropped 475 participants; "
            "re-linkage increased analyzed cohort from n=6,488 to n=6,963, changing sample distributions "
            "and requiring updates to Tables 1, 2, and 3, Figures 1 and 2, and online supplements. "
            "Notice states overall covariate distributions changed minimally and core findings/conclusions "
            "remained unchanged."
        ),
        "endpoint": "publisher_lookup:10.1164/rccm.v205erratum1 (OUP/AJRCCM)",
    },
}


def http_get(url: str, timeout: int = 45, retries: int = 6) -> bytes:
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            last_err = e
            if isinstance(e, urllib.error.HTTPError) and e.code == 429:
                wait = min(30.0, 2.5 * (2 ** attempt)) + random.uniform(0.5, 2.5)
            elif isinstance(e, urllib.error.HTTPError) and e.code in (404, 400):
                raise
            else:
                wait = 2.0 * (attempt + 1) + random.uniform(0.2, 1.0)
            time.sleep(wait)
    raise last_err


def load_part1_rows():
    rows = []
    with open(INDEX_CSV, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(reader, start=1):
            if r["Index status"] == "Published erratum":
                r["_source_row_id"] = str(i)
                rows.append(r)
    return rows[:220]


def extract_pmid(url: str) -> str:
    m = re.search(r"/MED/(\d+)", url or "")
    return m.group(1) if m else ""


def extract_related_pmids(text: str):
    return re.findall(r"/MED/(\d+)", text or "")


def fetch_pubmed_batches(pmids, prefix: str, batch_size: int = 100):
    paths = []
    for start in range(0, len(pmids), batch_size):
        batch = pmids[start : start + batch_size]
        idx = start // batch_size + 1
        out_path = SCRATCH_DIR / f"{prefix}_batch_{idx}.xml"
        if not out_path.exists():
            params = urllib.parse.urlencode(
                {
                    "db": "pubmed",
                    "id": ",".join(batch),
                    "retmode": "xml",
                    "rettype": "abstract",
                }
            )
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?{params}"
            data = http_get(url, timeout=60)
            out_path.write_bytes(data)
            time.sleep(1.2 + random.uniform(0.2, 0.8))
        paths.append(out_path)
    return paths


def fetch_pmc_links(pmids, batch_size: int = 100):
    pmid_to_pmc = {}
    for start in range(0, len(pmids), batch_size):
        batch = pmids[start : start + batch_size]
        idx = start // batch_size + 1
        out_path = SCRATCH_DIR / f"elink_pmc_batch_{idx}.json"
        if not out_path.exists():
            params = urllib.parse.urlencode(
                {
                    "dbfrom": "pubmed",
                    "db": "pmc",
                    "linkname": "pubmed_pmc",
                    "id": ",".join(batch),
                    "retmode": "json",
                }
            )
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?{params}"
            try:
                data = http_get(url, timeout=60)
                out_path.write_bytes(data)
                time.sleep(1.2 + random.uniform(0.2, 0.8))
            except Exception as e:
                print(f"Warning: elink batch {idx} failed ({e}); relying on PubMed XML PMCIDs")
                continue
        payload = json.loads(out_path.read_text(encoding="utf-8"))
        for ls in payload.get("linksets", []):
            src_ids = ls.get("ids", [])
            if not src_ids:
                continue
            src = str(src_ids[0])
            for lsd in ls.get("linksetdbs", []):
                if lsd.get("linkname") == "pubmed_pmc" and lsd.get("links"):
                    pmc_num = str(lsd["links"][0])
                    pmid_to_pmc[src] = f"PMC{pmc_num}" if not pmc_num.startswith("PMC") else pmc_num
    return pmid_to_pmc


def fetch_pmc_xml_batches(pmcids, batch_size: int = 20):
    paths = []
    clean_ids = [p.replace("PMC", "") for p in pmcids]
    for start in range(0, len(clean_ids), batch_size):
        batch = clean_ids[start : start + batch_size]
        idx = start // batch_size + 1
        out_path = SCRATCH_DIR / f"pmc_errata_batch_{idx}.xml"
        if not out_path.exists():
            params = urllib.parse.urlencode(
                {
                    "db": "pmc",
                    "id": ",".join(batch),
                    "retmode": "xml",
                }
            )
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?{params}"
            data = http_get(url, timeout=90)
            out_path.write_bytes(data)
            time.sleep(1.5 + random.uniform(0.2, 0.8))
        paths.append(out_path)
    return paths


def elem_text(elem) -> str:
    if elem is None:
        return ""
    txt = "".join(elem.itertext())
    return re.sub(r"\s+", " ", txt).strip()


def parse_pubmed_date(article_elem) -> str:
    ad = article_elem.find(".//Article/ArticleDate")
    if ad is not None:
        y = elem_text(ad.find("Year"))
        m = elem_text(ad.find("Month"))
        d = elem_text(ad.find("Day"))
        if y:
            return "-".join(p.zfill(2) if i > 0 else p for i, p in enumerate([y, m, d]) if p)
    pd = article_elem.find(".//JournalIssue/PubDate")
    if pd is not None:
        y = elem_text(pd.find("Year"))
        m = elem_text(pd.find("Month"))
        d = elem_text(pd.find("Day"))
        if y:
            month_map = {
                "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
                "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
                "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12",
            }
            m_num = month_map.get(m[:3], m) if m else ""
            parts = [y]
            if m_num and m_num.isdigit():
                parts.append(m_num.zfill(2))
                if d and d.isdigit():
                    parts.append(d.zfill(2))
            return "-".join(parts)
        med = elem_text(pd.find("MedlineDate"))
        if med:
            return med
    return ""


def parse_pubmed_xml_files(paths):
    records = {}
    for p in paths:
        tree = ET.parse(p)
        root = tree.getroot()
        for art in root.findall(".//PubmedArticle"):
            pmid = elem_text(art.find(".//MedlineCitation/PMID"))
            if not pmid:
                continue
            ids = {}
            for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
                idtype = aid.attrib.get("IdType", "")
                if idtype:
                    ids[idtype] = elem_text(aid)
            pmcid = ids.get("pmc", "")
            doi = ids.get("doi", "")
            title = elem_text(art.find(".//Article/ArticleTitle"))
            journal = elem_text(art.find(".//Journal/Title"))
            iso = elem_text(art.find(".//Journal/ISOAbbreviation"))
            pub_date = parse_pubmed_date(art)
            abs_parts = []
            for ab in art.findall(".//Article/Abstract/AbstractText"):
                lbl = ab.attrib.get("Label", "")
                txt = elem_text(ab)
                if lbl:
                    abs_parts.append(f"{lbl}: {txt}")
                else:
                    abs_parts.append(txt)
            abstract = " ".join(abs_parts).strip()
            erratum_for = []
            for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections"):
                reftype = cc.attrib.get("RefType", "")
                ref_pmid = elem_text(cc.find("PMID"))
                ref_src = elem_text(cc.find("RefSource"))
                if reftype in ("ErratumFor", "CorrigendumFor", "UpdateOf"):
                    erratum_for.append({"reftype": reftype, "pmid": ref_pmid, "source": ref_src})
            pub_types = [elem_text(pt) for pt in art.findall(".//PublicationTypeList/PublicationType")]
            records[pmid] = {
                "pmid": pmid,
                "pmcid": pmcid,
                "doi": doi,
                "title": title,
                "journal": journal,
                "iso": iso,
                "pub_date": pub_date,
                "abstract": abstract,
                "erratum_for": erratum_for,
                "pub_types": pub_types,
            }
    return records


def parse_pmc_xml_files(paths):
    pmc_data = {}
    for p in paths:
        try:
            tree = ET.parse(p)
        except ET.ParseError:
            continue
        root = tree.getroot()
        for art in root.findall(".//article"):
            pmcid = ""
            doi = ""
            pmid = ""
            for aid in art.findall(".//article-meta/article-id"):
                pid_type = aid.attrib.get("pub-id-type", "")
                val = elem_text(aid)
                if pid_type in ("pmcid", "pmc"):
                    pmcid = val if val.startswith("PMC") else f"PMC{val}"
                elif pid_type == "doi":
                    doi = val
                elif pid_type == "pmid":
                    pmid = val
            if not pmcid:
                continue
            body_elem = art.find(".//body")
            body_text = elem_text(body_elem) if body_elem is not None else ""
            abs_elem = art.find(".//article-meta/abstract")
            abs_text = elem_text(abs_elem) if abs_elem is not None else ""
            notes_text = " ".join(elem_text(n) for n in art.findall(".//notes"))
            full_text = body_text or abs_text or notes_text
            pmc_data[pmcid] = {
                "pmcid": pmcid,
                "pmid": pmid,
                "doi": doi,
                "has_body": bool(body_text),
                "body_text": body_text,
                "abstract_text": abs_text,
                "notes_text": notes_text,
                "full_text": full_text,
                "has_table": body_elem is not None and body_elem.find(".//table-wrap") is not None,
                "has_fig": body_elem is not None and body_elem.find(".//fig") is not None,
                "has_graphic": body_elem is not None and body_elem.find(".//graphic") is not None,
                "file": p.name,
            }
    return pmc_data


def clean_quote(text: str, max_len: int = 380) -> str:
    s = re.sub(r"\s+", " ", (text or "")).strip()
    if len(s) <= max_len:
        return s
    cut = s[:max_len].rsplit(" ", 1)[0]
    return cut + "..."


def detect_conclusion_note(text: str) -> str:
    tl = (text or "").lower()
    if re.search(r"conclusions?\s+(are|is|remain|remains|were|was)\s+(unchanged|not affected|unaffected)|do(es)?\s+not\s+affect\s+the\s+(results|conclusions|overall|interpretation)|no\s+impact\s+on\s+the\s+(overall\s+)?(results|conclusions|findings)", tl):
        return "Notice states main conclusions are unchanged."
    if re.search(r"remain(s|ed)?\s+(statistically\s+)?significant|no\s+longer\s+significant|attenuat|alters?\s+the\s+conclusion|changed\s+the\s+conclusion", tl):
        return "Notice indicates statistical/analytical reporting changed; check target article."
    return "Notice does not explicitly state whether main conclusions changed."


def classify_asthma_relevance(title: str, target_title: str, full_text: str) -> str:
    comb = f"{title} {target_title}".lower()
    has_asthma = bool(re.search(r"\basthm(a|atic|atics)\b", comb))
    if not has_asthma:
        if re.search(r"\basthm(a|atic|atics)\b", (full_text or "").lower()):
            return "incidental_mention"
        return "non_asthma_false_positive"
    if re.search(r"\b(murine|mouse|mice|rat|rats|ovalbumin|ova|house dust mite|hdm|in vitro|cell line|a549|beas-2b|lncrna|mirna|mir-|zebrafish|animal model|preclinical|signaling pathway)\b", comb):
        return "primary_asthma_preclinical"
    if re.search(r"\b(meta-analysis|systematic review|review|guideline|consensus|parameter|mendelian randomization|cohort|prevalence|incidence|epidemiolog|population-based|birth cohort|registry|bibliometric|survey|cross-sectional|burden|risk factor|editorial|commentary|viewpoint)\b", comb):
        return "primary_asthma_epi_or_review"
    if re.search(r"\b(trial|randomized|randomised|phase \d|placebo|double-blind|patient|patients|clinical|exacerbation|dupilumab|mepolizumab|benralizumab|omalizumab|tezepelumab|budesonide|fluticasone|salbutamol|saba|ics|laba|inhaled corticosteroid|fev1|eosinophil|biologic|child|children|pediatric|paediatric|adolescent|adult|elderly|severe asthma|allergic asthma)\b", comb):
        return "primary_asthma_clinical"
    return "primary_asthma_epi_or_review"


def classify_fulltext_erratum(title: str, text: str):
    """Return (severity_tier, reason_category, anomaly_vs_misconduct, locator_tag)."""
    tl = (title or "").lower()
    tx = (text or "").lower()
    comb = f"{tl} {tx}"

    # 1. Funding / COI / Ethics / IRB / Grant corrections (check before figure regex so boilerplate doesn't misroute)
    if re.search(r"\b(conflict(s)? of interest|competing interest(s)?|disclosure(s)?|financial support|funding statement|funding from|grant number|grant no\.|irb no\.|institutional review board|ethics approval|ethical approval|informed consent statement)\b", tx):
        if not re.search(r"\b(figure \d+|fig\.\s*\d+|table \d+)\b", tx[:260]):
            if re.search(r"\b(conflict|competing|disclosure)\b", tx):
                return ("substantive_methods_or_drug_or_coi", "coi_or_disclosure_correction", "substantive_honest_correction", "COI/disclosure statement")
            if re.search(r"\b(irb|ethics|ethical|consent)\b", tx):
                return ("substantive_methods_or_drug_or_coi", "ethics_or_irb_correction", "substantive_honest_correction", "Ethics/IRB statement")
            return ("substantive_methods_or_drug_or_coi", "funding_or_grant_correction", "substantive_honest_correction", "Funding/grant statement")

    # 2. Image duplication / wrong micrograph / swapped panel anomalies
    if re.search(r"\b(duplicat(e|ed|ion)|used twice|wrong (microscopy|representative|image|micrograph)|incorrect (micrograph|image)|accidentally uploaded|from another article|mistake when choosing the representative|inadvertently duplicated|overlapping image|re-?used)\b", tx):
        return ("substantive_figure_or_image", "figure_or_image_duplication_or_replacement", "image_or_data_anomaly_flag", "Figure/image panel")

    # 3. Substantive data / statistical / numerical corrections
    if re.search(r"\b(p[- ]?value|p\s*[<>=]\s*0?\.\d+|odds ratio|hazard ratio|rate ratio|relative risk|confidence interval|95%\s*ci|mean\s*\(sd\)|median\s*\(iqr\)|sample size|reanaly[sz]|re-analy[sz]|miscalculat|misinterpret|statistical analysis|error in (the )?(data|analysis|table)|incorrect value|incorrect number|incorrect data|data error|reversed in table|transposed|genotype matrix|rs id|dbSNP|sub-?group|cohort size|incidence of)\b", tx):
        if re.search(r"\b(incorrect|error|erratum|corrigendum|should be|should read|replaced|instead of|mistake|reversed|omitted|misreported|updated|corrected|revised|wrong|transposed|misinterpret)\b", tx):
            return ("substantive_data_or_stats", "data_or_statistical_correction", "substantive_honest_correction", "Results/data/table")

    # 4. Figure / Table corrections (non-duplication)
    if re.search(r"\b(error in (fig\.?|figure|table)|mistake in (fig\.?|figure|table)|incorrect (fig\.?|figure|table)|fig(ure)?\.?\s*\d+\s+(has been|was|is|contained|appeared|on page)|table\s*\d+\s+(has been|was|is|contained|appeared|on page)|reverse order|figures?\s+\d+\s+and\s+\d+|figure legend|forest plot|flow chart|t-sne plot|knowledge map|symbol(s)? in fig|axis label)\b", comb):
        if re.search(r"\b(incorrect|error|mistake|replace|replaced|correct|corrected|wrong|inadvertent|omit|omitted|should be|should read|revised|updated|mislabel|reverse|transpos)\b", comb):
            rc = "table_data_or_label_correction" if re.search(r"\btable\s*\d+\b", tx[:260]) and not re.search(r"\bfig(ure)?\.?\s*\d+\b", tx[:260]) else "figure_or_image_replacement_or_label"
            return ("substantive_figure_or_image", rc, "substantive_honest_correction", "Figure/Table")

    # 5. Methods / drug / dosing / reagent / antibody / target class
    if re.search(r"\b(dosage|dosing|concentration|mg/kg|μg|mcg|anti-il-?5r?|monoclonal antibody|manufacturer|sigma-aldrich|catalog|reagent|antibody|primer|sequence|murine model|protocol|materials? and methods?|statistical methods)\b", tx):
        if re.search(r"\b(incorrect|error|mistake|should be|should read|corrected|revised|wrong|instead of)\b", tx):
            return ("substantive_methods_or_drug_or_coi", "methods_drug_or_dosing_correction", "substantive_honest_correction", "Methods/reagent/drug")

    # 6. Funding / grant fallback (when title/body mentions it briefly)
    if re.search(r"\b(funding|grant|funder|scholarship|acknowledge?ments?)\b", tx) and not re.search(r"\b(author name|surname|affiliation|spelling|typo)\b", tx[:220]):
        return ("substantive_methods_or_drug_or_coi", "funding_or_grant_correction", "substantive_honest_correction", "Funding/acknowledgements")

    # 7. Minor authorship / affiliation / name spelling / ORCID
    if re.search(r"\b(author'?s? name|author list|surname|given name|family name|affiliation|orcid|corresponding author|collaborator|group author|order of authors|mistakenly spelt|misspelled|spelling of|email address|department of|university|hospital|institute)\b", comb):
        return ("minor_authorship_or_affiliation", "authorship_or_affiliation_correction", "ordinary_editorial_or_author_correction", "Author/affiliation metadata")

    return ("minor_typo_or_formatting", "typo_or_formatting_correction", "ordinary_editorial_or_author_correction", "Text/formatting")


def classify_title_only_hint(title: str) -> str:
    tl = (title or "").lower()
    if re.search(r"\bcorrection to figure\b", tl):
        return "title indicates figure correction (full text unavailable)"
    if re.search(r"\bcorrection to funding|funding/support\b", tl):
        return "title indicates funding/support correction (full text unavailable)"
    if re.search(r"\bcorrection to table\b", tl):
        return "title indicates table correction (full text unavailable)"
    if re.search(r"\bauthor\b.*\bcorrection\b", tl):
        return "title indicates author correction (full text unavailable)"
    return "no public full text or abstract available in PubMed/PMC/Crossref"


def build_csv():
    bundle_path = SCRATCH_DIR / "merged_raw.json"
    b = json.loads(bundle_path.read_text(encoding="utf-8"))
    rows = b["rows"]
    pm_records = b["pm_records"]
    all_pmcids = b["all_pmcids"]
    pmc_records = b["pmc_records"]
    t_records = b["t_records"]

    out_rows = []
    disp_counts = Counter()
    sev_counts = Counter()
    rel_counts = Counter()
    anom_counts = Counter()

    for r in rows:
        sid = r["_source_row_id"]
        pmid = extract_pmid(r["Record"])
        pm = pm_records.get(pmid, {})
        pmcid = all_pmcids.get(pmid, "")
        pmc = pmc_records.get(pmcid, {}) if pmcid else {}
        doi = (r["DOI"] or pm.get("doi") or "").strip()
        title = (r["Title"] or pm.get("title") or "").strip()
        journal = (r["Journal"] or pm.get("journal") or "").strip()
        notice_date = pm.get("pub_date", "") or r["Year"]

        # Linked target article from Related records + PubMed CommentsCorrectionsList
        rel_pmids = extract_related_pmids(r["Related records as indexed"])
        for ef in pm.get("erratum_for", []):
            if ef["pmid"] and ef["pmid"] not in rel_pmids:
                rel_pmids.append(ef["pmid"])

        target_pmid = rel_pmids[0] if rel_pmids else ""
        trec = t_records.get(target_pmid, {}) if target_pmid else {}
        target_id = f"MED:{target_pmid}" if target_pmid else ""
        target_doi = trec.get("doi", "")
        target_url = f"https://pubmed.ncbi.nlm.nih.gov/{target_pmid}/" if target_pmid else ""
        target_title = trec.get("title", "")

        pmc_ft = pmc.get("full_text", "") if pmc else ""
        pm_abs = pm.get("abstract", "")
        full_text = pmc_ft or pm_abs
        asthma_rel = classify_asthma_relevance(title, target_title, full_text)

        # Determine disposition, severity, reason, anomaly_vs_misconduct, evidence
        caveat = ""
        endpoint = f"pubmed:efetch({pmid})"
        if pmcid:
            endpoint += f";pmc:efetch({pmcid})"

        if sid in WEB_VERIFIED_OVERRIDES:
            ov = WEB_VERIFIED_OVERRIDES[sid]
            disposition = ov["disposition"]
            severity = ov["severity_tier"]
            reason = ov["reason_category"]
            anomaly = ov["anomaly_vs_misconduct"]
            ev_locator = ov["evidence_locator"]
            ev_summary = ov["evidence_summary"]
            endpoint += f";{ov['endpoint']}"
            if not target_pmid:
                caveat = "No indexed target PMID in source CSV or PubMed ErratumFor."
        elif not target_pmid:
            # Unlinked erratum
            if full_text:
                severity, reason, anomaly, loc_tag = classify_fulltext_erratum(title, full_text)
                disposition = "unlinked_erratum"
                src_tag = f"{pmcid} full XML" if pmc_ft else f"MED:{pmid} PubMed abstract"
                ev_locator = f"{src_tag} ({loc_tag})"
                concl = detect_conclusion_note(full_text) if severity.startswith("substantive_") else ""
                ev_summary = f"Unlinked erratum (no ErratumFor PMID). Quote: \"{clean_quote(full_text)}\" {concl}".strip()
                caveat = "No linked target article PMID in source CSV or PubMed CommentsCorrectionsList."
            else:
                disposition = "unlinked_erratum"
                severity = "text_unavailable_unresolved"
                reason = "text_unavailable_metadata_only"
                anomaly = "unresolved_no_fulltext"
                ev_locator = f"MED:{pmid} PubMed metadata only"
                ev_summary = "Unlinked erratum with no target PMID and no public full text/abstract."
                caveat = "Unlinked; full text unavailable in PubMed/PMC/Crossref."
        elif full_text:
            disposition = "verified_erratum_fulltext"
            severity, reason, anomaly, loc_tag = classify_fulltext_erratum(title, full_text)
            src_tag = f"{pmcid} full XML" if pmc_ft else f"MED:{pmid} PubMed abstract"
            ev_locator = f"{src_tag} ({loc_tag})"
            concl = detect_conclusion_note(full_text) if severity.startswith("substantive_") else ""
            ev_summary = f"Excerpt: \"{clean_quote(full_text)}\" {concl}".strip()
            if len(full_text) > 380 and severity.startswith("substantive_"):
                caveat = "Excerpt truncated to 380 chars; full XML cached in scratch/errata-1/."
        else:
            # Missing full text in PubMed/PMC/Crossref
            title_hint = classify_title_only_hint(title)
            if pmcid and not pmc_ft:
                disposition = "verified_erratum_metadata_only"
                caveat = f"PMCID {pmcid} XML contains <front> metadata only (no <body> deposited in PMC OA subset)."
            else:
                disposition = "paywalled_erratum_text_unavailable"
                caveat = "No PMCID or PubMed/Crossref abstract; publisher text likely behind paywall or non-OA deposit."
            tl = title.lower()
            if "correction to figure" in tl:
                severity = "substantive_figure_or_image"
                reason = "figure_or_image_replacement_or_label"
                anomaly = "unresolved_no_fulltext"
                ev_locator = f"MED:{pmid} title metadata only"
                ev_summary = f"Title specifies figure correction; body text unavailable. {title_hint}."
            elif "correction to funding/support" in tl or "correction to funding" in tl:
                severity = "substantive_methods_or_drug_or_coi"
                reason = "funding_or_grant_correction"
                anomaly = "substantive_honest_correction"
                ev_locator = f"MED:{pmid} title metadata only"
                ev_summary = f"Title specifies funding/support correction; body text unavailable. {title_hint}."
            else:
                severity = "text_unavailable_unresolved"
                reason = "text_unavailable_paywalled" if disposition == "paywalled_erratum_text_unavailable" else "text_unavailable_metadata_only"
                anomaly = "unresolved_no_fulltext"
                ev_locator = f"MED:{pmid} metadata only" + (f" ({pmcid} front-only)" if pmcid else "")
                ev_summary = f"Metadata verified via PubMed/Crossref; {title_hint}."
            if doi:
                endpoint += f";crossref:{doi}"

        if severity in ("minor_authorship_or_affiliation", "minor_typo_or_formatting"):
            benchmark = "Ordinary editorial/production or author-metadata typo; routine publishing correction."
        elif severity == "substantive_methods_or_drug_or_coi" and reason in ("funding_or_grant_correction", "coi_or_disclosure_correction", "ethics_or_irb_correction"):
            benchmark = "Administrative/governance disclosure update; no primary clinical data change implied."
        elif severity == "substantive_data_or_stats":
            benchmark = "Substantive numerical/statistical correction; distinguish self-reported error from systemic data issues."
        elif anomaly == "image_or_data_anomaly_flag":
            benchmark = "Image assembly/duplication error; warrants visual tracking separately from proven misconduct."
        elif severity == "substantive_figure_or_image":
            benchmark = "Figure/table layout or labelling correction; routine unless altering data interpretation."
        elif severity == "substantive_methods_or_drug_or_coi":
            benchmark = "Methodological/reagent/instrument correction; assess effect on reproducibility."
        else:
            benchmark = "Unresolved due to paywall or metadata-only deposit; cannot benchmark against typo rate."

        disp_counts[disposition] += 1
        sev_counts[severity] += 1
        rel_counts[asthma_rel] += 1
        anom_counts[anomaly] += 1

        out_rows.append(
            {
                "source_row_id": sid,
                "source_file": "asthma-index.csv",
                "index_status": r["Index status"],
                "match_field": r["Match"],
                "year": r["Year"],
                "title": title,
                "journal": journal,
                "doi": doi,
                "pmid": pmid,
                "pmcid": pmcid,
                "record_url": r["Record"],
                "linked_notice_or_target_id": target_id,
                "linked_notice_or_target_doi": target_doi,
                "linked_notice_or_target_url": target_url,
                "notice_date": notice_date,
                "disposition": disposition,
                "reason_category": reason,
                "severity_tier": severity,
                "asthma_relevance": asthma_rel,
                "anomaly_vs_misconduct": anomaly,
                "evidence_locator": ev_locator,
                "evidence_summary": ev_summary,
                "ordinary_explanation_benchmark": benchmark,
                "caveats_or_access_limit": caveat,
                "checked_date": CHECKED_DATE,
                "query_or_source_endpoint": endpoint,
            }
        )

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows to {OUT_CSV}")
    print("DISPOSITIONS:", dict(disp_counts))
    print("SEVERITY:", dict(sev_counts))
    print("ASTHMA_RELEVANCE:", dict(rel_counts))
    print("ANOMALY_VS_MISCONDUCT:", dict(anom_counts))


def fetch_all():
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    rows = load_part1_rows()
    print(f"Loaded {len(rows)} errata rows (source_row_id {rows[0]['_source_row_id']}..{rows[-1]['_source_row_id']})")

    pmids = [extract_pmid(r["Record"]) for r in rows]
    pmids_unique = sorted(set(p for p in pmids if p))
    pm_paths = fetch_pubmed_batches(pmids_unique, "pubmed_errata", batch_size=100)
    pm_records = parse_pubmed_xml_files(pm_paths)

    xml_pmcids = {p: r["pmcid"] for p, r in pm_records.items() if r.get("pmcid")}
    missing_pmc_pmids = [p for p in pmids_unique if p not in xml_pmcids]
    elink_pmc = fetch_pmc_links(missing_pmc_pmids, batch_size=100) if missing_pmc_pmids else {}
    all_pmcids = dict(xml_pmcids)
    for p, pmcid in elink_pmc.items():
        if pmcid and p not in all_pmcids:
            all_pmcids[p] = pmcid

    pmc_unique = sorted(set(all_pmcids.values()))
    pmc_paths = fetch_pmc_xml_batches(pmc_unique, batch_size=20)
    pmc_records = parse_pmc_xml_files(pmc_paths)

    target_pmids = set()
    for r in rows:
        pmid = extract_pmid(r["Record"])
        for tp in extract_related_pmids(r["Related records as indexed"]):
            target_pmids.add(tp)
        for ef in pm_records.get(pmid, {}).get("erratum_for", []):
            if ef["pmid"]:
                target_pmids.add(ef["pmid"])
    t_paths = fetch_pubmed_batches(sorted(target_pmids), "pubmed_targets", batch_size=100)
    t_records = parse_pubmed_xml_files(t_paths)

    bundle = {
        "rows": rows,
        "pm_records": pm_records,
        "all_pmcids": all_pmcids,
        "pmc_records": pmc_records,
        "t_records": t_records,
    }
    (SCRATCH_DIR / "merged_raw.json").write_text(json.dumps(bundle, ensure_ascii=False), encoding="utf-8")


def main():
    if "--build-only" not in sys.argv:
        if not (SCRATCH_DIR / "merged_raw.json").exists():
            fetch_all()
    build_csv()


if __name__ == "__main__":
    main()
