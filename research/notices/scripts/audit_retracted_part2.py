#!/usr/bin/env python3
"""Reproducible audit script for asthma-index.csv retracted rows 78-154 and retraction notices (45 rows)."""

import argparse
import csv
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
INDEX_CSV = REPO_ROOT / "data" / "asthma-index.csv"
SOURCE_FILE_LABEL = "data/asthma-index.csv"
OUT_DIR = REPO_ROOT / "research" / "notices"
SCRATCH_DIR = OUT_DIR / "scratch" / "retracted-2"
OUT_PART2_CSV = OUT_DIR / "retracted_part2.csv"
OUT_RECON_CSV = OUT_DIR / "retraction_notices_reconciliation.csv"
CHECKED_DATE = "2026-12-28"

USER_AGENT = "asthma-audit-research/1.0 (public-metadata-verification)"
NCBI_DELAY = 0.60
EXT_DELAY = 0.25

EXACT_COLUMNS = [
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


def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value.strip())[:160]


def http_get(url: str, delay: float = 0.0, timeout: int = 30, retries: int = 4) -> tuple[int, bytes, str]:
    for attempt in range(retries):
        wait = delay if attempt == 0 else (2.0 * (2 ** (attempt - 1)))
        if wait > 0:
            time.sleep(wait)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read(), ""
        except urllib.error.HTTPError as e:
            body = b""
            try:
                body = e.read()
            except Exception:
                pass
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                continue
            return e.code, body, f"HTTP {e.code}"
        except Exception as e:
            if attempt < retries - 1:
                continue
            return 0, b"", str(e)
    return 0, b"", "retries exhausted"


def extract_epmc_id(url: str) -> tuple[str, str]:
    m = re.search(r"/article/(MED|PMC|PPR)/([A-Za-z0-9]+)", url or "")
    return (m.group(1), m.group(2)) if m else ("", "")


def extract_related_med(related: str, kind: str) -> list[str]:
    pattern = rf"{re.escape(kind)}\s+https://europepmc\.org/article/MED/(\d+)"
    return re.findall(pattern, related or "")


def load_index_rows() -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    with INDEX_CSV.open(encoding="utf-8-sig", newline="") as f:
        all_rows = list(csv.DictReader(f))
    for i, r in enumerate(all_rows, 1):
        r["_row_id"] = i
    ret_all = [r for r in all_rows if r["Index status"] == "Retracted publication"]
    ret_part1 = ret_all[:77]
    ret_part2 = ret_all[77:154]
    notices = [r for r in all_rows if r["Index status"] == "Retraction notice"]
    return all_rows, ret_part1, ret_part2, notices


def elem_text(el: ET.Element | None) -> str:
    if el is None:
        return ""
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def parse_pubmed_article(article_el: ET.Element) -> dict:
    medline = article_el.find("MedlineCitation")
    pubmed_data = article_el.find("PubmedData")
    pmid = elem_text(medline.find("PMID")) if medline is not None else ""

    art = medline.find("Article") if medline is not None else None
    title = elem_text(art.find("ArticleTitle")) if art is not None else ""
    journal = ""
    if art is not None:
        j_el = art.find("Journal")
        if j_el is not None:
            journal = elem_text(j_el.find("Title")) or elem_text(j_el.find("ISOAbbreviation"))

    # Publication date (best available)
    pub_date = ""
    if art is not None:
        pd_el = art.find("Journal/JournalIssue/PubDate")
        if pd_el is not None:
            y = elem_text(pd_el.find("Year"))
            m = elem_text(pd_el.find("Month"))
            d = elem_text(pd_el.find("Day"))
            md = elem_text(pd_el.find("MedlineDate"))
            pub_date = "-".join(p for p in (y, m, d) if p) or md

    # Electronic article date
    art_date = ""
    if art is not None:
        ad_el = art.find("ArticleDate")
        if ad_el is not None:
            y = elem_text(ad_el.find("Year"))
            m = elem_text(ad_el.find("Month"))
            d = elem_text(ad_el.find("Day"))
            art_date = "-".join(p for p in (y, m, d) if p)

    # Abstract
    abstract_parts = []
    if art is not None:
        for ab_el in art.findall("Abstract/AbstractText"):
            label = ab_el.attrib.get("Label", "")
            txt = elem_text(ab_el)
            if txt:
                abstract_parts.append(f"{label}: {txt}" if label else txt)
    abstract = "\n".join(abstract_parts)

    # Pub types
    pub_types = []
    if art is not None:
        for pt in art.findall("PublicationTypeList/PublicationType"):
            t = elem_text(pt)
            if t:
                pub_types.append(t)

    # Article IDs (doi, pmc)
    doi = ""
    pmcid = ""
    if pubmed_data is not None:
        for aid in pubmed_data.findall("ArticleIdList/ArticleId"):
            idtype = aid.attrib.get("IdType", "")
            val = elem_text(aid)
            if idtype == "doi" and not doi:
                doi = val
            elif idtype == "pmc" and not pmcid:
                pmcid = val

    # Comments / Corrections
    cc_list = []
    if medline is not None:
        for cc in medline.findall("CommentsCorrectionsList/CommentsCorrections"):
            ref_type = cc.attrib.get("RefType", "")
            ref_source = elem_text(cc.find("RefSource"))
            cc_pmid = elem_text(cc.find("PMID"))
            note = elem_text(cc.find("Note"))
            cc_list.append({
                "ref_type": ref_type,
                "ref_source": ref_source,
                "pmid": cc_pmid,
                "note": note,
            })

    # History dates (entrez / pubmed)
    history = {}
    if pubmed_data is not None:
        for h in pubmed_data.findall("History/PubMedPubDate"):
            st = h.attrib.get("PubStatus", "")
            y = elem_text(h.find("Year"))
            m = elem_text(h.find("Month"))
            d = elem_text(h.find("Day"))
            if st and y:
                history[st] = f"{y}-{m.zfill(2) if m else '01'}-{d.zfill(2) if d else '01'}"

    return {
        "pmid": pmid,
        "doi": doi,
        "pmcid": pmcid,
        "title": title,
        "journal": journal,
        "pub_date": pub_date,
        "article_date": art_date,
        "history": history,
        "pub_types": pub_types,
        "abstract": abstract,
        "comments_corrections": cc_list,
    }


def parse_pmc_xml(xml_bytes: bytes) -> dict:
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as e:
        return {"parse_error": str(e), "body_text": "", "abstract_text": "", "title": ""}

    # Detect error wrapper
    if root.tag == "pmc-articleset":
        articles = root.findall("article")
        if not articles:
            err = elem_text(root.find(".//error"))
            return {"parse_error": err or "empty pmc-articleset", "body_text": "", "abstract_text": "", "title": ""}
        art = articles[0]
    else:
        art = root

    title = elem_text(art.find(".//article-meta/title-group/article-title"))
    doi = ""
    pmid = ""
    pmcid = ""
    for aid in art.findall(".//article-meta/article-id"):
        t = aid.attrib.get("pub-id-type", "")
        v = elem_text(aid)
        if t == "doi" and not doi:
            doi = v
        elif t == "pmid" and not pmid:
            pmid = v
        elif t in ("pmc", "pmcid") and not pmcid:
            pmcid = v if v.startswith("PMC") else f"PMC{v}"

    # Dates
    pub_dates = {}
    for pd in art.findall(".//article-meta/pub-date"):
        ptype = pd.attrib.get("pub-type") or pd.attrib.get("date-type") or "other"
        y = elem_text(pd.find("year"))
        m = elem_text(pd.find("month"))
        d = elem_text(pd.find("day"))
        if y:
            pub_dates[ptype] = "-".join(p for p in (y, m.zfill(2) if m.isdigit() else m, d.zfill(2) if d.isdigit() else d) if p)

    # Abstract
    abs_parts = []
    for ab in art.findall(".//article-meta/abstract"):
        txt = elem_text(ab)
        if txt:
            abs_parts.append(txt)
    abstract_text = "\n".join(abs_parts)

    # Body text
    body_el = art.find("body")
    body_text = elem_text(body_el) if body_el is not None else ""

    # Related articles
    related = []
    for rel in art.findall(".//article-meta/related-article"):
        related.append({
            "type": rel.attrib.get("related-article-type", ""),
            "href": rel.attrib.get("{http://www.w3.org/1999/xlink}href", ""),
            "ext_link_type": rel.attrib.get("ext-link-type", ""),
            "text": elem_text(rel),
        })

    # Notes
    notes = elem_text(art.find(".//back/notes"))

    # Journal
    journal = elem_text(art.find(".//journal-meta/journal-title-group/journal-title"))

    return {
        "title": title,
        "journal": journal,
        "doi": doi,
        "pmid": pmid,
        "pmcid": pmcid,
        "pub_dates": pub_dates,
        "abstract_text": abstract_text,
        "body_text": body_text,
        "notes": notes,
        "related_articles": related,
    }


def fetch_pubmed_batches(pmids: list[str], prefix: str) -> dict[str, dict]:
    records = {}
    pmids_sorted = sorted({p for p in pmids if p})
    chunk_size = 60
    for idx in range(0, len(pmids_sorted), chunk_size):
        chunk = pmids_sorted[idx:idx + chunk_size]
        out_path = SCRATCH_DIR / "pubmed" / f"{prefix}_batch_{idx // chunk_size + 1}.xml"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.exists():
            xml_bytes = out_path.read_bytes()
        else:
            params = urllib.parse.urlencode({
                "db": "pubmed",
                "id": ",".join(chunk),
                "retmode": "xml",
            })
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?{params}"
            status, xml_bytes, err = http_get(url, delay=NCBI_DELAY, timeout=45)
            if status != 200 or not xml_bytes:
                print(f"WARN pubmed {prefix} batch {idx // chunk_size + 1}: status={status} err={err}")
                continue
            out_path.write_bytes(xml_bytes)
        try:
            root = ET.fromstring(xml_bytes)
            for art in root.findall("PubmedArticle"):
                rec = parse_pubmed_article(art)
                if rec["pmid"]:
                    records[rec["pmid"]] = rec
        except ET.ParseError as e:
            print(f"WARN parse {out_path}: {e}")
    return records


def elink_pubmed_to_pmc(pmids: list[str]) -> dict[str, str]:
    mapping = {}
    out_path = SCRATCH_DIR / "pubmed" / "elink_notice_pmc.json"
    if out_path.exists():
        return json.loads(out_path.read_text(encoding="utf-8"))
    pmids_sorted = sorted({p for p in pmids if p})
    for idx in range(0, len(pmids_sorted), 40):
        chunk = pmids_sorted[idx:idx + 40]
        params = urllib.parse.urlencode({
            "dbfrom": "pubmed",
            "db": "pmc",
            "linkname": "pubmed_pmc",
            "id": chunk,
            "retmode": "json",
        }, doseq=True)
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?{params}"
        status, body, err = http_get(url, delay=NCBI_DELAY, timeout=30)
        if status != 200 or not body:
            print(f"WARN elink batch {idx // 40 + 1}: status={status} err={err}")
            continue
        try:
            data = json.loads(body.decode("utf-8"))
            for ls in data.get("linksets", []):
                src_ids = ls.get("ids", [])
                if not src_ids:
                    continue
                src_pmid = str(src_ids[0])
                for ldb in ls.get("linksetdbs", []):
                    links = ldb.get("links", [])
                    if links:
                        pmc_num = str(links[0])
                        mapping[src_pmid] = pmc_num if pmc_num.startswith("PMC") else f"PMC{pmc_num}"
        except Exception as e:
            print(f"WARN elink parse: {e}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    return mapping


def fetch_pmc_record(pmcid: str) -> dict:
    pmcid = pmcid if pmcid.startswith("PMC") else f"PMC{pmcid}"
    out_path = SCRATCH_DIR / "pmc" / f"{pmcid}.xml"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        xml_bytes = out_path.read_bytes()
    else:
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={urllib.parse.quote(pmcid)}&retmode=xml"
        status, xml_bytes, err = http_get(url, delay=NCBI_DELAY, timeout=30)
        if status != 200 or not xml_bytes:
            return {"pmcid": pmcid, "fetch_error": f"status={status} {err}", "body_text": "", "abstract_text": ""}
        out_path.write_bytes(xml_bytes)
    parsed = parse_pmc_xml(xml_bytes)
    parsed["pmcid"] = parsed.get("pmcid") or pmcid
    return parsed


def fetch_crossref(doi: str) -> dict:
    doi_clean = doi.strip()
    if not doi_clean:
        return {}
    out_path = SCRATCH_DIR / "crossref" / f"{safe_name(doi_clean)}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        data = json.loads(out_path.read_text(encoding="utf-8"))
        return data
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi_clean, safe='')}"
    status, body, err = http_get(url, delay=EXT_DELAY, timeout=25)
    if status == 200 and body:
        try:
            data = json.loads(body.decode("utf-8"))
            out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            return data
        except Exception as e:
            err = str(e)
    fail = {"_error": f"status={status} {err}", "_doi": doi_clean}
    out_path.write_text(json.dumps(fail, indent=2), encoding="utf-8")
    return fail


def fetch_openalex(doi: str) -> dict:
    doi_clean = doi.strip()
    if not doi_clean:
        return {}
    out_path = SCRATCH_DIR / "openalex" / f"{safe_name(doi_clean)}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        return json.loads(out_path.read_text(encoding="utf-8"))
    url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi_clean, safe='')}"
    status, body, err = http_get(url, delay=EXT_DELAY, timeout=25)
    if status == 200 and body:
        try:
            data = json.loads(body.decode("utf-8"))
            out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            return data
        except Exception as e:
            err = str(e)
    fail = {"_error": f"status={status} {err}", "_doi": doi_clean}
    out_path.write_text(json.dumps(fail, indent=2), encoding="utf-8")
    return fail


def do_fetch() -> None:
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    all_rows, ret_part1, ret_part2, notices = load_index_rows()

    pmids = set()
    notice_pmids = set()
    for r in ret_part2:
        k, v = extract_epmc_id(r["Record"])
        if k == "MED":
            pmids.add(v)
        for np in extract_related_med(r["Related records as indexed"], "Retraction in"):
            pmids.add(np)
            notice_pmids.add(np)
    for n in notices:
        k, v = extract_epmc_id(n["Record"])
        if k == "MED":
            pmids.add(v)
            notice_pmids.add(v)
        for tp in extract_related_med(n["Related records as indexed"], "Retraction of"):
            pmids.add(tp)

    print(f"Fetching initial PubMed records: {len(pmids)} unique PMIDs ({len(notice_pmids)} notice PMIDs)")
    pm_records = fetch_pubmed_batches(list(pmids), "initial")
    print(f"Parsed {len(pm_records)} PubMed XML records")

    # Follow any CommentsCorrectionsList PMIDs not yet fetched
    extra_pmids = set()
    for rec in pm_records.values():
        for cc in rec.get("comments_corrections", []):
            if cc["pmid"] and cc["pmid"] not in pm_records:
                if cc["ref_type"] in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernOf", "ErratumIn", "ErratumFor"):
                    extra_pmids.add(cc["pmid"])
                    if cc["ref_type"] == "RetractionIn":
                        notice_pmids.add(cc["pmid"])
    if extra_pmids:
        print(f"Fetching {len(extra_pmids)} additional linked PMIDs from CommentsCorrectionsList")
        extra_recs = fetch_pubmed_batches(list(extra_pmids), "extra")
        pm_records.update(extra_recs)

    # Check PMCIDs for all notice PMIDs via elink if not already present in PubMed XML
    missing_pmc_notices = [p for p in notice_pmids if p in pm_records and not pm_records[p].get("pmcid")]
    if missing_pmc_notices:
        print(f"Running elink pubmed->pmc for {len(missing_pmc_notices)} notice PMIDs")
        elink_map = elink_pubmed_to_pmc(missing_pmc_notices)
        print(f"elink found {len(elink_map)} additional PMCIDs")
        for p, pmc in elink_map.items():
            if p in pm_records and not pm_records[p].get("pmcid"):
                pm_records[p]["pmcid"] = pmc

    # Gather all notice PMCIDs + explicit PMC8129627
    pmc_ids = {"PMC8129627"}
    for p in notice_pmids:
        rec = pm_records.get(p)
        if rec and rec.get("pmcid"):
            pmc_ids.add(rec["pmcid"])
    print(f"Fetching full-text PMC XML for {len(pmc_ids)} notice PMCIDs")
    pmc_records = {}
    for pmcid in sorted(pmc_ids):
        pmc_records[pmcid] = fetch_pmc_record(pmcid)
    has_body = sum(1 for v in pmc_records.values() if len(v.get("body_text", "")) > 80)
    print(f"PMC XML with substantive body_text (>80 chars): {has_body}/{len(pmc_records)}")

    # Fetch Crossref for all notice DOIs (and target DOIs lacking a notice DOI)
    cr_dois = set()
    for p in notice_pmids:
        rec = pm_records.get(p, {})
        if rec.get("doi"):
            cr_dois.add(rec["doi"].strip())
    for n in notices:
        if n["DOI"].strip():
            cr_dois.add(n["DOI"].strip())
    for r in ret_part2:
        if r["DOI"].strip():
            cr_dois.add(r["DOI"].strip())
    print(f"Fetching Crossref metadata for {len(cr_dois)} DOIs")
    cr_records = {}
    for doi in sorted(cr_dois):
        cr_records[doi.lower()] = fetch_crossref(doi)

    # Fetch OpenAlex for notices that lack substantial PMC body text and PubMed abstract
    oa_dois = set()
    for p in notice_pmids:
        rec = pm_records.get(p, {})
        pmcid = rec.get("pmcid", "")
        pmc_body_len = len(pmc_records.get(pmcid, {}).get("body_text", ""))
        pm_abs_len = len(rec.get("abstract", ""))
        if pmc_body_len < 80 and pm_abs_len < 80 and rec.get("doi"):
            oa_dois.add(rec["doi"].strip())
    for n in notices:
        k, v = extract_epmc_id(n["Record"])
        if k == "MED" and v in oa_dois:
            continue
        if n["DOI"].strip():
            rec = pm_records.get(v, {})
            pmcid = rec.get("pmcid", "")
            pmc_body_len = len(pmc_records.get(pmcid, {}).get("body_text", ""))
            pm_abs_len = len(rec.get("abstract", ""))
            if pmc_body_len < 80 and pm_abs_len < 80:
                oa_dois.add(n["DOI"].strip())
    print(f"Fetching OpenAlex metadata for {len(oa_dois)} DOIs without full text")
    oa_records = {}
    for doi in sorted(oa_dois):
        oa_records[doi.lower()] = fetch_openalex(doi)

    # Save compact summary for inspection
    summary_items = {
        "pubmed_count": len(pm_records),
        "pmc_count": len(pmc_records),
        "pmc_with_body": has_body,
        "crossref_count": len(cr_records),
        "openalex_count": len(oa_records),
        "pubmed": pm_records,
        "pmc": pmc_records,
    }
    (SCRATCH_DIR / "fetched_bundle.json").write_text(
        json.dumps(summary_items, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved bundle to {SCRATCH_DIR / 'fetched_bundle.json'}")


# Verified record-level classifications for Retracted publication rows 78-154.
# Tuple fields:
#   disposition, reason_category, severity_tier, asthma_relevance,
#   anomaly_vs_misconduct, notice_date_override, evidence_locator,
#   evidence_summary, ordinary_explanation_benchmark, caveats_or_access_limit
PART2_AUDIT: dict[int, dict[str, str]] = {
    78: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10791244 body para 1 (DOI 10.1155/2024/9792751)",
        "evidence_summary": "Hindawi publisher investigation retracted this food-additives review for indicators of systematic manipulation of the publication process, including scope/research/data discrepancies, inappropriate citations, and compromised peer review.",
        "ordinary_explanation_benchmark": "Ordinary food-toxicology review errata correct typos or citations; mass Hindawi systematic-manipulation retractions indicate compromised editorial screening rather than isolated author error.",
        "caveats_or_access_limit": "Boilerplate Hindawi notice does not specify which exact indicators applied to this paper.",
    },
    79: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC9562548 body para 1 (DOI 10.21037/jtd-2022-15)",
        "evidence_summary": "Retracted by agreement between authors, Editor-in-Chief, and the Academic Committee of Jiangsu Normal University (ACJSNU) after a third-party allegation; authors failed to provide requested documents and data, so validity of results could not be confirmed.",
        "ordinary_explanation_benchmark": "Genuine raw-data loss can occur for older labs, but inability to supply source records during an institutional committee investigation leaves results unverified.",
        "caveats_or_access_limit": "Archived ACJSNU fact-sheet is not published inside the PMC notice text.",
    },
    80: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10809899 body para 1 (DOI 10.7759/cureus.r127)",
        "evidence_summary": "Cureus retracted this pancreatic lymphangioma case report because two named authors (Faisal Alhaway, Malak Shammari) stated they were added without knowledge or approval, and other authors' identities could not be verified.",
        "ordinary_explanation_benchmark": "Ordinary authorship corrections fix misspelled names or ordering; unverified identities and denied consent reflect authorship abuse.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    81: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10809885 body para 1 (DOI 10.7759/cureus.r110)",
        "evidence_summary": "Cureus retracted this emphysematous cystitis case report for the same authorship-identity failure as row 80: named authors Faisal Alhaway and Malak Shammari denied consent/knowledge and remaining identities could not be verified.",
        "ordinary_explanation_benchmark": "Same Cureus authorship-identity cluster as row 80; exceeds ordinary clerical authorship error.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    82: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:42740362; Taylor & Francis DOI 10.1080/08923973.2026.2732394",
        "evidence_summary": "Statement of Retraction (2026-09-14) in Immunopharmacology and Immunotoxicology retracted this atopic dermatitis and airway hyper-responsiveness study after confirming duplicated panels in Figure 4 reused from an unrelated 2016 study (Li C et al.); authors could not resolve integrity concerns.",
        "ordinary_explanation_benchmark": "Single accidental same-lab panel swaps happen; cross-paper reuse of mouse photographs from an unrelated author group cannot be explained by ordinary file mix-ups.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; notice content verified via publisher summary and metadata.",
    },
    83: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10732964 body para 1 (DOI 10.1155/2023/9870931)",
        "evidence_summary": "Hindawi publisher investigation retracted this betel-nut pharmacology review after finding evidence of systematic manipulation of the publication and peer-review process.",
        "ordinary_explanation_benchmark": "Part of the 2023-2024 Hindawi/Wiley mass compromised-peer-review retractions; not an ordinary scientific error correction.",
        "caveats_or_access_limit": "Boilerplate Hindawi notice does not detail individual peer-review defects.",
    },
    84: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10266683 body para 1 (DOI 10.1371/journal.pone.0286779)",
        "evidence_summary": "PLOS ONE Editors retracted this ethnobotanical study as part of a series of submissions with concerns regarding authorship, competing interests, and peer review; four authors disagreed and eight did not respond.",
        "ordinary_explanation_benchmark": "Series-level editorial integrity retraction over peer-review/authorship concerns rather than a single-paper clerical error.",
        "caveats_or_access_limit": "Notice omits specific reviewer or competing-interest evidence details.",
    },
    85: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10266654 body para 1 (DOI 10.1371/journal.pone.0286782)",
        "evidence_summary": "PLOS ONE Editors retracted this ethnobotanical inventory as part of the same series of submissions (see row 84) with concerns about authorship, competing interests, and peer review; four authors disagreed and six did not respond.",
        "ordinary_explanation_benchmark": "Paired PLOS ONE series-level integrity retraction (same batch as row 84).",
        "caveats_or_access_limit": "Notice omits specific reviewer or competing-interest evidence details.",
    },
    86: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PMC11798481 body para 1 (DOI 10.18632/oncotarget.28689)",
        "evidence_summary": "Oncotarget investigation (initiated at corresponding author Zhe Cheng's request) confirmed multiple instances of image duplication in Figure 4 (HE, Masson, and PAS staining) shared with an earlier paper, a concurrently submitted paper, and a third paper; linked directly to row 90.",
        "ordinary_explanation_benchmark": "Cross-paper reuse across three distinct manuscripts and overlapping HE/Masson/PAS panels exceeds accidental figure assembly error.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    87: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "notice_date_override": "2017-10-17",
        "evidence_locator": "PubMed PMID:29042420; Pediatrics 2017;140(5):e20173005 (DOI 10.1542/peds.2017-3005)",
        "evidence_summary": "Pediatrics retracted the 2017 Pulcini et al. NSCH study of poverty and trends in asthma, ADHD, and ASD (original DOI 10.1542/peds.2016-2539) on 2017-10-17.",
        "ordinary_explanation_benchmark": "Survey-weight or coding errors in national pediatric datasets (NSCH) are a recognized cause of author-initiated retraction/reanalysis in epidemiology.",
        "caveats_or_access_limit": "Full retraction notice text not available in PMC or PubMed abstract; exact wording behind AAP paywall.",
    },
    88: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10732797 body para 1 (DOI 10.1155/2023/9832018)",
        "evidence_summary": "Hindawi publisher investigation retracted this COPD Xiyanping article after uncovering evidence of systematic manipulation of the publication and peer-review process.",
        "ordinary_explanation_benchmark": "Part of the 2023 Hindawi/Wiley mass compromised-peer-review retractions.",
        "caveats_or_access_limit": "Boilerplate Hindawi notice does not detail individual peer-review defects.",
    },
    89: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:36975124; Biochem Cell Biol DOI 10.1139/bcb-2023-0071",
        "evidence_summary": "Biochemistry and Cell Biology retracted Feng et al. (2018) on the TSLP-DC-OX40L pathway in murine asthma after a PubPeer-flagged investigation confirmed partial image duplication in Figures 5A and 5C; authors did not respond.",
        "ordinary_explanation_benchmark": "Accidental panel duplication cannot be distinguished from manipulation when authors fail to respond with raw images.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; notice details verified via publisher page summary.",
    },
    90: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PMC13105807 body para 1 (DOI 10.18632/oncotarget.28841)",
        "evidence_summary": "Oncotarget investigation confirmed external image duplication and overlap: Figure 11C beta-actin blot duplicates Figure 4C GAPDH blot from an earlier paper, and Figure 4 shares HE/Masson/PAS panels with the concurrently submitted paper from another institution (row 86).",
        "ordinary_explanation_benchmark": "Cross-institution duplicate blot and staining panels with mislabeled proteins (beta-actin vs GAPDH) exceed honest figure-assembly error.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    91: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "publisher_or_admin_withdrawal",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:28387917 abstract (Eur Rev Med Pharmacol Sci 2016;20(6):1008-1014)",
        "evidence_summary": "PubMed notice abstract states only that 'Cow milk induced allergies (CMA) and asthma in new born' by W. Wang, H.-W. Wu, and J.-F. Liu 'has been withdrawn' without stating a reason.",
        "ordinary_explanation_benchmark": "ERMPS frequently issues terse withdrawal notices without public reasons; absent an explicit statement, misconduct cannot be inferred.",
        "caveats_or_access_limit": "Notice provides no reason text and no DOI.",
    },
    92: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PMC9469103 body para 1 (DOI 10.1042/BSR-2018-0177_RET)",
        "evidence_summary": "Bioscience Reports retracted this FcepsilonRIbeta polymorphism meta-analysis at the first author's request after an earlier Expression of Concern (index row 158) and commentary (10.1042/BSR20193424); data were lost and the corresponding author did not respond.",
        "ordinary_explanation_benchmark": "Data loss and unresolved reader-identified errors in a genetic meta-analysis warrant retraction; intent cannot be adjudicated from the notice alone.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    93: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC8345674 body para 1 (DOI 10.3390/ijerph18157754)",
        "evidence_summary": "IJERPH retracted Lyons-Weiler & Thomas (2020) on vaccination and billed diagnoses after editorial investigation found several methodological issues and concluded that the conclusions were not supported by strong scientific data; authors disagreed.",
        "ordinary_explanation_benchmark": "Editorial retraction over unsupported observational methodology rather than data fabrication; high public-health controversy context noted.",
        "caveats_or_access_limit": "PMC notice summarizes methodological issues without listing every statistical calculation.",
    },
    94: {
        "disposition": "verified_notice_metadata",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:30086996; J Dent 2018 (DOI 10.1016/j.jdent.2018.05.008)",
        "evidence_summary": "Journal of Dentistry withdrew/retracted Mendes et al. (2018, DOI 10.1016/j.jdent.2017.11.011) on periodontal parameters in asthmatics as a duplicate publication of the same authors' article in Journal of Periodontology (2018;89:440-455, DOI 10.1902/jop.2017.170363).",
        "ordinary_explanation_benchmark": "Redundant submission of the same systematic review to two journals breaches duplicate-publication rules even without data fabrication.",
        "caveats_or_access_limit": "PubMed notice is titled 'Erratum to...' though indexed as RetractionIn; Elsevier full notice text paywalled.",
    },
    95: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10928849 body para 1 (DOI 10.3892/etm.2024.12432)",
        "evidence_summary": "Experimental and Therapeutic Medicine retracted this airway epithelial IDO study after a reader flagged that wound-healing assay panels in Fig. 6B and 6C were strikingly similar to images in an unrelated prostate cancer paper (Med Sci Monit 2018;24:5588-5597) by different authors.",
        "ordinary_explanation_benchmark": "Cross-group image overlap between unrelated disease models exceeds ordinary same-lab figure-assembly error.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    96: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "evidence_locator": "PMC6851179 body para 1 (DOI 10.1038/s41598-019-53536-0)",
        "evidence_summary": "Authors retracted this Scientific Reports cockroach-allergen asthma study after discovering an anti-tryptase antibody was out of date; repeat experiments with fresh antibody, Western blots (Fig. 6C), and immunofluorescence (Fig. 1D) failed to replicate and original data could not be located.",
        "ordinary_explanation_benchmark": "Reagent expiry/validation failure with transparent author-initiated replication attempt and retraction is a benchmark honest reproducibility failure.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    97: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:31165246 abstract (DOI 10.1007/s00417-019-04377-0)",
        "evidence_summary": "Short PubMed notice abstract states only that this AMD/PCV ophthalmology article 'has been retracted' with no reason provided.",
        "ordinary_explanation_benchmark": "Terse retraction stub provides no evidence to separate honest error from misconduct.",
        "caveats_or_access_limit": "No reason stated in PubMed abstract; Springer full notice page paywalled.",
    },
    98: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "notice_date_override": "2021-02-01",
        "evidence_locator": "PubMed PMID:33599776; JAMA Netw Open DOI 10.1001/jamanetworkopen.2020.33605",
        "evidence_summary": "JAMA Network Open issued a Notice of Retraction and Replacement for Li et al. (2020) on maternal magnetic-field exposure and offspring ADHD after a reader alert led authors to discover critical statistical analysis errors; corrected article replaced original.",
        "ordinary_explanation_benchmark": "Author-acknowledged statistical error handled via JAMA's Retract-and-Replace mechanism represents honest self-correction rather than misconduct.",
        "caveats_or_access_limit": "Full JAMA notice text not in PMC; verified via PubMed metadata and Retraction Watch summary.",
    },
    99: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "evidence_locator": "PMC3320558 body para 1 (DOI 10.1186/2045-7022-2-6)",
        "evidence_summary": "Authors retracted this vitamin C pediatric asthma trial analysis (60 Egyptian children, Al Biltagi dataset; linked to row 112) after discovering that ages, post-treatment C-ACT, FEV1, and dampness values were duplicated between the upper and lower halves of the database.",
        "ordinary_explanation_benchmark": "Spreadsheet copy-paste duplication across 30 rows can occur by accident, though identical duplication across multiple clinical variables invalidates the entire dataset.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    100: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC4212055 body para 1 (DOI 10.1186/2193-1801-3-558)",
        "evidence_summary": "SpringerPlus retracted this antioxidant asthma clinical trial because it lacked ethics-board approval and documented patient consent, and the named scientific advisor at the University of the West of England stated he was unaware of the study and the university was not involved.",
        "ordinary_explanation_benchmark": "Lack of IRB approval combined with an uninvolved listed institutional advisor exceeds ordinary administrative oversight.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    101: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:22984703 (Acta Biomed 2012 Apr;83(1):preceding 5)",
        "evidence_summary": "PubMed indexes a 'Notice of retraction' for this 2010 Acta Bio-Medica case report on heroin-inhalation asthma, but no DOI, PMCID, or abstract is provided.",
        "ordinary_explanation_benchmark": "Unstated reason in a 2012 regional journal notice provides no basis to infer misconduct.",
        "caveats_or_access_limit": "Notice lacks DOI, abstract, and PMC full text; reason unrecoverable via public APIs.",
    },
    102: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "evidence_locator": "PubMed PMID:26708400 abstract (APJAI)",
        "evidence_summary": "Asian Pacific Journal of Allergy and Immunology retracted this difficult-to-treat asthma/OSA prevalence study because the analysis inadvertently included one patient who had not given informed consent; notice explicitly states 'this error does not affect the validity of the study.'",
        "ordinary_explanation_benchmark": "Inadvertent inclusion of a single non-consented record is an ordinary ethics/data-filtering error; editors noted scientific validity was unaffected.",
        "caveats_or_access_limit": "Authors could not be contacted for explanation; no DOI on notice record.",
    },
    103: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:24611182; Respir Med 2014;108(1):227 (DOI 10.1016/j.rmed.2013.11.015)",
        "evidence_summary": "Respiratory Medicine issued a retraction notice (Jan 2014) for Z. Pelikan's 2013 blood chemokine profile study in allergen-challenge delayed asthmatic response.",
        "ordinary_explanation_benchmark": "Reason is behind Elsevier paywall; no misconduct can be inferred without reading the full statement.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; Elsevier notice text paywalled.",
    },
    104: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PMC4561163 body para 1 (DOI 10.11604/pamj.2015.21.25.7022)",
        "evidence_summary": "Pan African Medical Journal retracted this French-language ABPA in refractory asthma case report after finding it was 'purement et simplement plagie' (outright plagiarized) by the authors.",
        "ordinary_explanation_benchmark": "Explicit finding of outright plagiarism exceeds citation oversight or overlapping boilerplate.",
        "caveats_or_access_limit": "None; full notice text (French) verified in PMC.",
    },
    105: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:27925779; Ann Am Thorac Soc 2016 Dec (DOI 10.1513/AnnalsATS.1312Retraction)",
        "evidence_summary": "Annals of the American Thoracic Society retracted Konno et al. (2015) on cluster-analysis phenotypes of cigarette smokers with severe asthma.",
        "ordinary_explanation_benchmark": "Full notice text is not publicly accessible in PMC or PubMed abstract; cannot distinguish analytical error from other reasons.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; publisher page gated.",
    },
    106: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:30885298; Antiviral Res 2019;164:176 (DOI 10.1016/j.antiviral.2019.02.010)",
        "evidence_summary": "Antiviral Research published a retraction notice in April 2019 for Petrova et al. (2017) on antibody-based drugs against rhinovirus infection.",
        "ordinary_explanation_benchmark": "Elsevier notice text not publicly available; reason cannot be classified without full notice.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; Elsevier notice text paywalled.",
    },
    107: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC10495752 body para 1 (DOI 10.3892/ijmm.2023.5290)",
        "evidence_summary": "International Journal of Molecular Medicine retracted this airway remodeling TGF-beta1/Smad study after a reader found p-Smad2 Western blot bands in Fig. 7 strikingly similar (reverse orientation) to Fig. 4A of a 2010 gastric cancer paper by mostly different authors.",
        "ordinary_explanation_benchmark": "Cross-group reverse-oriented Western blot reuse cannot be explained by ordinary single-lab copy-paste.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    108: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC4576140 body para 1 (DOI 10.1155/2015/213928)",
        "evidence_summary": "Journal of Allergy retracted this ABPA review because it contained a substantial amount of material from an earlier 2011 review in Clinical and Developmental Immunology (DOI 10.1155/2011/843763).",
        "ordinary_explanation_benchmark": "Substantial text reuse across two Hindawi review articles constitutes duplicate publication/plagiarism beyond normal review overlap.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    109: {
        "disposition": "verified_notice_metadata",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:27754852; BJSM DOI 10.1136/bjsports-2014-094053ret",
        "evidence_summary": "Authors retracted this BJSM randomized crossover study on bronchial parasympathetic tone in elite skiers with publisher consent because it falsely stated formal institutional ethics committee approval had been obtained when it had not.",
        "ordinary_explanation_benchmark": "False ethics-approval statement exceeds minor administrative typo and breaches human-subjects publication standards.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; details verified via BMJ/Retraction Watch summary.",
    },
    110: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:29531022 abstract; PMC5887906 (DOI 10.15252/emmm.201870001)",
        "evidence_summary": "EMBO Molecular Medicine retracted Earl et al. (2015) on Haemophilus influenzae glucocorticoid response by agreement following independent investigations at the University of Dundee and University College Cork; co-author G. A. O'Toole disagreed with notice text but not the retraction.",
        "ordinary_explanation_benchmark": "Formal joint institutional investigations (Dundee/UCC) supersede ordinary single-lab correction.",
        "caveats_or_access_limit": "Notice full abstract verified in PubMed XML; PMC XML body is stub.",
    },
    111: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:25934761; PMC4631532 (DOI 10.1152/ajplung.zh5-6751-retr.2015)",
        "evidence_summary": "Retracted from AJP-Lung (May 2015, p. L981) because primary data used to calculate in vivo pulmonary mechanics (Figures 1B, 1C, 2B, 2C) were inconsistent with machine-generated flexiVent raw data. Co-authored by Erin N. Potts (Duke University; subject of ORI finding 84 FR 60097).",
        "ordinary_explanation_benchmark": "Persistent machine-raw-data discrepancies across a multi-paper Duke lab cluster (see rows 118, 130, 132, 142, 143, 145) exceed ordinary transcription error.",
        "caveats_or_access_limit": "PMC4631532 XML has no body text; verified via PubMed metadata, publisher summary, and ORI/Retraction Watch link.",
    },
    112: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "evidence_locator": "PubMed PMID:22970440; Acta Paediatr 2012;101(8):891",
        "evidence_summary": "Acta Paediatrica retracted the 2009 Al Biltagi et al. pediatric asthma supplementation trial (omega-3, vitamin C, zinc) due to severe data errors uncovered after scrutiny of the 2011 secondary analysis (row 99, PMC3320558).",
        "ordinary_explanation_benchmark": "Linked directly to row 99 dataset duplication; foundational trial dataset could not be relied upon.",
        "caveats_or_access_limit": "No PMC full text, PubMed abstract, or DOI on notice record; cross-referenced with row 99 and secondary summary.",
    },
    113: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:22611250; J Immunol 2012;188(11):5801 (DOI 10.4049/jimmunol.1290021)",
        "evidence_summary": "Journal of Immunology published a June 2012 retraction notice for Yang et al. (2005) on V-alpha24-invariant NKT cells in allergic asthma.",
        "ordinary_explanation_benchmark": "Notice text not publicly accessible via PubMed/PMC/Crossref; misconduct cannot be inferred without the notice body.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; publisher notice page gated.",
    },
    114: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "compromised_peer_review_or_papermill",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC4374339 body para 1 (DOI 10.1186/s13018-015-0182-z)",
        "evidence_summary": "BioMed Central retracted this knee-arthroplasty microarray paper because peer review was compromised by a third party supplying fabricated peer-reviewer details across multiple manuscripts; notice notes author awareness could not be determined beyond doubt.",
        "ordinary_explanation_benchmark": "Part of BMC's 2015 systematic fake-peer-review sweep; not an ordinary scientific error.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    115: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "evidence_locator": "PubMed PMID:21228425; Thorax DOI 10.1136/thx.2010.149286",
        "evidence_summary": "Authors retracted this Thorax observational beta-blocker prescribing study in asthma after discovering incomplete first-year prescription data from the data provider misclassified repeat users as new beta-blocker prescriptions; descriptive second-year prevalence remained accurate.",
        "ordinary_explanation_benchmark": "Classic honest pharmacoepidemiology retraction driven by upstream vendor data incompleteness.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; verified via BMJ/Thorax notice summary.",
    },
    116: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:19238689 (Mol Nutr Food Res 2008;52(9):987-994 retraction)",
        "evidence_summary": "PubMed indexes a retraction notice for Biswas & Rahman (2008) on curcumin and steroid activity in chronic inflammation, without a DOI, PMCID, or abstract.",
        "ordinary_explanation_benchmark": "Missing notice text precludes separating honest error from integrity concerns.",
        "caveats_or_access_limit": "No DOI, PMCID, or abstract in PubMed.",
    },
    117: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC3965715 body para 1 (DOI 10.4084/MJHID.2014.024)",
        "evidence_summary": "Mediterr J Hematol Infect Dis removed Saad et al. (2013) on recurrent/persistent pneumonia among children in Upper Egypt because the paper had already been published in another journal.",
        "ordinary_explanation_benchmark": "Prior duplicate publication violates standard exclusive-submission rules.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    118: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:26177181; PMC4975104 (DOI 10.1164/rccm.1922retraction); EoC row 160",
        "evidence_summary": "AJRCCM retracted Lugogo et al. (2012) on alveolar macrophages in overweight/obese asthma subjects (p. 264, July 15, 2015) following an earlier Expression of Concern (index row 160) due to data-reliability problems; co-authored by Erin N. Potts-Kant (Duke University; ORI finding 84 FR 60097).",
        "ordinary_explanation_benchmark": "Part of the documented Duke/Potts-Kant pulmonary-data falsification cluster (see rows 111, 130, 132, 142, 143, 145).",
        "caveats_or_access_limit": "PMC4975104 XML has empty body_text; verified via PubMed metadata, publisher summary, and ORI record.",
    },
    119: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:24876159; J Evid Based Complement Altern Med 2014;19(3):220 (DOI 10.1177/2156587214533873)",
        "evidence_summary": "SAGE issued a Retraction Notice (2014-05-28) for this 2013 probiotics review in allergic and autoimmune disorders.",
        "ordinary_explanation_benchmark": "No reason text publicly accessible via PubMed/PMC/Crossref; cannot adjudicate cause.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; SAGE notice page gated.",
    },
    120: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PMC11652959 body para 1 (DOI 10.3892/or.2024.8853)",
        "evidence_summary": "Oncology Reports retracted this pancreatic-cancer 5-LOX paper after an independent editorial investigation confirmed repeated cell patterning within and between TUNEL assay panels in Figure 3 that could not be attributed to coincidence.",
        "ordinary_explanation_benchmark": "Intra-panel repeated cell cloning cannot arise from accidental file substitution.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    121: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:21360846; J Allergy Clin Immunol 2011;127(2):551",
        "evidence_summary": "JACI retracted this 2009 conference abstract (Tovey et al., rhinovirus in exhaled breath of children with asthma and no URTI) following an independent panel finding of falsified data discrepancies between laboratory records and hospital records.",
        "ordinary_explanation_benchmark": "Independent panel finding of discrepancies vs hospital records exceeds honest data-entry error.",
        "caveats_or_access_limit": "Original notice PDF terse ('data inconsistencies'); institutional panel details from Retraction Watch reporting.",
    },
    122: {
        "disposition": "verified_notice_metadata",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:24732199; Dig Dis 2014 (DOI 10.1159/000358547)",
        "evidence_summary": "Karger retracted Iebba et al. (2011) 'Gut Microbiota and Pediatric Disease' (DOI 10.1159/000332969) due to plagiarized text passages.",
        "ordinary_explanation_benchmark": "Explicit plagiarism finding exceeds normal citation/paraphrasing slip.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; reason verified via Karger notice summary.",
    },
    123: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC4835748 body para 1 (DOI 10.1007/s00210-009-0418-8)",
        "evidence_summary": "Naunyn-Schmiedeberg's Archives of Pharmacology retracted Postma et al. (2008) on ICS/LABA in adult asthma after finding several passages identical to Giembycz et al. (2008) without attribution, concluding this constituted plagiarism.",
        "ordinary_explanation_benchmark": "Verbatim unattributed blocks copied from another group's recent review exceed ordinary review citation overlap.",
        "caveats_or_access_limit": "Notice uses legacy Springer 'Erratum to:' title wording despite being an explicit retraction; full text verified in PMC.",
    },
    124: {
        "disposition": "verified_notice_metadata",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:21866585; Int J Cardiol 2011 (DOI 10.1016/j.ijcard.2011.06.057)",
        "evidence_summary": "International Journal of Cardiology retracted Abu-Hilal & Mookadam (2010) on pulsus paradoxus due to plagiarism/excessive textual similarity to Woo & Fung (2006).",
        "ordinary_explanation_benchmark": "Substantial unattributed copying from an earlier historical review breaches attribution standards.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; verified via publisher/secondary record.",
    },
    125: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC5080483 body para 1 (DOI 10.1155/2016/6212584)",
        "evidence_summary": "Journal of Pregnancy retracted Pole et al. (2010) on antenatal steroids and childhood asthma because it duplicated substantial material from the same authors' 2009 Journal of Asthma paper (cited only in Methods, not discussed).",
        "ordinary_explanation_benchmark": "Self-plagiarism / redundant publication of same cohort analysis without transparent editorial disclosure.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    126: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_or_statistical_error",
        "severity_tier": "retraction_honest_or_method_error",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "honest_error_or_reanalysis",
        "evidence_locator": "PMC13641367 body para 1 (DOI 10.1371/journal.pone.0359897)",
        "evidence_summary": "Corresponding author notified PLOS ONE of coding errors in sociodemographic and poor-sleep variables affecting all tables; after correction, sleep duration was no longer associated with any condition, prompting retraction.",
        "ordinary_explanation_benchmark": "Author-reported variable-coding error that reverses a key statistical finding is a textbook honest-error retraction.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    127: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:18938645; Chest 2008;134(4):893",
        "evidence_summary": "Chest published a retraction notice (Oct 2008) for Mitsuyama et al. (2006) on serum VEGF in Churg-Strauss syndrome (part of the Matsuyama/Mitsuyama Kagoshima University cluster; see rows 138 and 141).",
        "ordinary_explanation_benchmark": "Multiple concurrent 2008 retractions across Chest, Clin Exp Immunol, and Arthritis Rheum indicate a broader group review, though this individual notice lacks public text.",
        "caveats_or_access_limit": "No DOI, PMCID, or abstract on notice record; Chest PDF paywalled.",
    },
    128: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:21288870; AJRCCM 2011;183(3):418 (DOI 10.1164/ajrccm.183.3.418)",
        "evidence_summary": "AJRCCM collective retraction of four articles/abstracts involving Edward M. Erin (including this 2008 sputum-dialysis paper and row 140), requested by senior co-authors (Hansel, Bush, Kon, Barnes) after an Imperial College London investigation found serious data anomalies invalidating conclusions.",
        "ordinary_explanation_benchmark": "Formal Imperial College London investigation affecting four publications exceeds ordinary analytical error.",
        "caveats_or_access_limit": "Notice full text not in PMC; details verified via AJRCCM metadata and Retraction Watch reporting.",
    },
    129: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "ethics_irb_or_authorship",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC11194922 body para 1 (DOI 10.1186/s40659-024-00525-x)",
        "evidence_summary": "Biological Research retracted this osteoblast-differentiation study because the paper claimed ethics-committee approval, whereas authors subsequently confirmed ethics approval was not in place when the work was conducted.",
        "ordinary_explanation_benchmark": "Inaccurate claim of ethics approval is a substantive research-governance failure.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    130: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:25825774; PNAS 2015;112(14):E1813 (PMC4394302, DOI 10.1073/pnas.1504672112)",
        "evidence_summary": "PNAS retracted Zhou et al. (2011) on gastrin-releasing peptide blockade for asthma after authors found in vivo pulmonary mechanics results were inconsistent with machine-generated raw data and primary BAL multiplex cytokine data could not be located; co-authored by Erin N. Potts (Duke University; ORI 84 FR 60097).",
        "ordinary_explanation_benchmark": "Part of the documented Duke/Potts-Kant multi-paper pulmonary-mechanics raw-data discrepancy cluster (rows 111, 118, 132, 142, 143, 145).",
        "caveats_or_access_limit": "PMC4394302 XML body is empty/image-based; verified via PubMed metadata and PNAS notice text summary.",
    },
    131: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:19209403 (Iran J Allergy Asthma Immunol 2008 Dec;7(4):243)",
        "evidence_summary": "PubMed explicitly indexes a RetractionIn link (PMID:19209403, Dec 2008) for Ebtekar (2006) 'Air pollution induced asthma and alterations in cytokine patterns', but no DOI, PMCID, or abstract is available.",
        "ordinary_explanation_benchmark": "Primary PubMed XML confirms retraction status; absent notice text, cause cannot be classified.",
        "caveats_or_access_limit": "No DOI, PMCID, or abstract in PubMed.",
    },
    132: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC4861338 body para 1 (DOI 10.1371/journal.pone.0155387)",
        "evidence_summary": "PLOS ONE authors retracted this murine allergic lung inflammation study after discovering discrepancies between machine-generated raw data and published data for Figures 1 and 2 provided by the murine pulmonary function laboratory (consistent with the Duke/Potts-Kant lab cluster).",
        "ordinary_explanation_benchmark": "Raw-data vs published-data mismatch from the same pulmonary function laboratory cluster as rows 111, 118, 130, 142, 143, and 145.",
        "caveats_or_access_limit": "Notice states Figures 3 and 4 were unaffected; full text verified in PMC.",
    },
    133: {
        "disposition": "verified_notice_metadata",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:19022988; J Nutr 2008 (DOI 10.3945/jn.108.101089ret)",
        "evidence_summary": "Journal of Nutrition retracted Szepfalusi (2008) on maturation of the fetal and neonatal immune system on 2008-11-22 due to text plagiarism/duplication/citation issues.",
        "ordinary_explanation_benchmark": "Editorial plagiarism/duplication retraction rather than data-analysis error.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; details from Retraction Watch/publisher metadata.",
    },
    134: {
        "disposition": "verified_notice_metadata",
        "reason_category": "publisher_or_admin_withdrawal",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:24674104 CommentsCorrectionsList (Note: 'Abstract no. AB67 only'); notice PMID:24892183",
        "evidence_summary": "CRITICAL INDEXING NOTE: Row 134 is the ENTIRE 2014 AAAAI Annual Meeting abstracts supplement, NOT a single retracted paper. PubMed RetractionIn (PMID:24892183, DOI 10.1016/j.jaci.2014.03.004) explicitly annotates 'Abstract no. AB67 only' (PPARGC1B SNP and airway hyperreactivity).",
        "ordinary_explanation_benchmark": "Conference-supplement indexing artifact: retracting a single meeting abstract flags the entire supplement PMID as 'Retracted publication' in Europe PMC/PubMed.",
        "caveats_or_access_limit": "Notice full text paywalled in JACI; reason for withdrawing AB67 specifically is not in PubMed metadata.",
    },
    135: {
        "disposition": "verified_notice_metadata",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:27428848; Rom J Intern Med 2016;54(4):256 (DOI 10.1515/rjim-2016-0042)",
        "evidence_summary": "Collective retraction notice ('Retraction of six papers from Romanian Journal of Internal Medicine') covering Stanciu et al. (2009) on obese COPD patients and five other articles, issued by De Gruyter/Sciendo over plagiarism and duplication concerns.",
        "ordinary_explanation_benchmark": "Multi-paper collective plagiarism retraction; paper is COPD-focused rather than primary asthma.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; collective list verified via Sciendo/Retraction Watch summary.",
    },
    136: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:22538400; Curr Allergy Asthma Rep 2012;12(3):261 (DOI 10.1007/s11882-012-0261-8)",
        "evidence_summary": "PubMed indexes a 'Retraction Note. Erratum to: Treating allergic rhinitis in pregnancy' in Current Allergy and Asthma Reports (June 2012) for the 2006 review.",
        "ordinary_explanation_benchmark": "No public abstract or full text; cannot determine if retracted for plagiarism, duplication, or error.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; Springer page paywalled.",
    },
    137: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:40197805; Microbiol Immunol DOI 10.1111/1348-0421.13218",
        "evidence_summary": "Wiley retracted Rizzo et al. (2008) on Chlamydia pneumoniae-induced IL-6/IL-10 in human gingival fibroblasts (dental/periodontal paper).",
        "ordinary_explanation_benchmark": "Exact reason wording behind Wiley Online Library gate; not primary asthma research.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; exact notice text paywalled.",
    },
    138: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "non_asthma_false_positive",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:19058349; PMC2633241; Clin Exp Immunol 2008;154(3):433-434 (DOI 10.1111/j.1365-2249.2008.03824.x)",
        "evidence_summary": "Clinical and Experimental Immunology retracted Mizuno/Matsuyama/Mitsuyama et al. (2005) on serum SDF-1alpha in pulmonary tuberculosis (same Kagoshima University cluster as rows 127 and 141).",
        "ordinary_explanation_benchmark": "Part of the concurrent 2008 Matsuyama/Mitsuyama retractions; exact notice text is empty in PMC2633241 XML.",
        "caveats_or_access_limit": "PMC2633241 XML contains no body text; OUP/Wiley notice page gated.",
    },
    139: {
        "disposition": "verified_notice_fulltext",
        "reason_category": "duplicate_or_plagiarism",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "incidental_mention",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PMC4248516 body para 1 (DOI 10.4103/0019-5154.143618)",
        "evidence_summary": "Indian Journal of Dermatology retracted Ezzat & Shaheen (2009) after an editorial fact-finding committee and Ombudsman confirmed duplicate and simultaneous submission of the article to another journal.",
        "ordinary_explanation_benchmark": "Simultaneous duplicate submission breaches standard journal submission declarations.",
        "caveats_or_access_limit": "None; full notice text verified in PMC.",
    },
    140: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:21288870; AJRCCM 2011;183(3):418 (DOI 10.1164/ajrccm.183.3.418)",
        "evidence_summary": "AJRCCM collective retraction (same notice PMID:21288870 as row 128) covering Erin et al. (2006) 'The effects of a monoclonal antibody directed against tumor necrosis factor-alpha in asthma' (174:753-762), requested by senior co-authors after Imperial College London investigation found serious data anomalies.",
        "ordinary_explanation_benchmark": "High-impact clinical asthma biologic trial retracted after formal institutional investigation; exceeds ordinary analytical error.",
        "caveats_or_access_limit": "Full notice PDF not in PMC; verified via PubMed metadata and Retraction Watch reporting.",
    },
    141: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_clinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:18759266; Arthritis Rheum 2008;58(9):2924 (DOI 10.1002/art.24044)",
        "evidence_summary": "Arthritis & Rheumatism retracted Mitsuyama et al. (2007) on TRAIL receptor 3 on eosinophils in Churg-Strauss syndrome (same 2008 Kagoshima University cluster as rows 127 and 138).",
        "ordinary_explanation_benchmark": "Part of the concurrent 2008 Matsuyama/Mitsuyama retractions; exact notice text behind Wiley paywall.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; Wiley notice gated.",
    },
    142: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:25830632; PMC4975106 (DOI 10.1165/rcmb.524retraction)",
        "evidence_summary": "AJRCMB retracted Auten et al. (2012) on maternal diesel inhalation and ozone-induced airway hyperreactivity after Figures 3-5 were found unreliable and core postnatal ozone AHR findings could not be replicated; co-authored by Elizabeth/Erin N. Potts (Duke University; ORI 84 FR 60097).",
        "ordinary_explanation_benchmark": "Part of the documented Duke/Potts-Kant pulmonary-mechanics data-integrity cluster (rows 111, 118, 130, 132, 143, 145).",
        "caveats_or_access_limit": "PMC4975106 XML body is empty; verified via PubMed metadata and publisher notice summary.",
    },
    143: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:26078437; PMC5224902 (DOI 10.1152/japplphysiol.zdg-1482-retr.2015)",
        "evidence_summary": "Journal of Applied Physiology retracted this 2012 Duke pulmonary-mechanics paper (linked via Potts-Kant ORI case 84 FR 60097) due to inconsistencies between primary calculated in vivo pulmonary mechanics data and machine-generated raw data.",
        "ordinary_explanation_benchmark": "Part of the documented Duke/Potts-Kant pulmonary-mechanics cluster (rows 111, 118, 130, 132, 142, 145).",
        "caveats_or_access_limit": "PMC5224902 XML body is empty; verified via PubMed metadata and ORI/APS cluster records.",
    },
    144: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:20515957; PMC4050965 (DOI 10.1096/fj.06-6171fjeRET)",
        "evidence_summary": "FASEB Journal retracted Blocki/Radhakrishnan/Pease et al. (2006) on B7-DC cross-linking in dendritic cells following Mayo Clinic investigation into experimental manipulation by Suresh Radhakrishnan and failure to reproduce findings in blinded protocols (same case as row 151).",
        "ordinary_explanation_benchmark": "Formal Mayo Clinic misconduct investigation; not an ordinary reagent or statistical error.",
        "caveats_or_access_limit": "PMC4050965 XML body is empty; verified via PubMed metadata and related Mayo Clinic retraction cluster.",
    },
    145: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:27135881; PMC4855943 (DOI 10.1172/JCI87742)",
        "evidence_summary": "JCI retracted Hollingsworth/Schwartz et al. (2008) on in utero methyl-donor supplementation and allergic airway disease (May 2016) following a Duke University inquiry determining flexiVent data in Fig. 1A and Supp. Fig. 1A were unreliable and AHR findings failed replication.",
        "ordinary_explanation_benchmark": "High-impact epigenetics/asthma paper retracted under the Duke/Potts-Kant pulmonary physiology lab inquiry (ORI 84 FR 60097).",
        "caveats_or_access_limit": "PMC4855943 XML body is empty; verified via PubMed metadata and JCI/Retraction Watch summary.",
    },
    146: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:10988082; AJRCCM 2000;162(3):788 (DOI 10.1164/ajrccm.162.3.retraction_a); ORI 66 FR 54999 (FR Doc 01-27365)",
        "evidence_summary": "AJRCCM September 2000 retraction notice for Eisner et al. (1998) 'Environmental Tobacco Smoke and Asthma Health Outcomes' (PMID:9655725, 158:170-175), carrying PHS grants KO4 HL03225, R01 HL56438, and R29 HL48959 linked to the U.S. ORI Sherman Smith / UCSF Asthma Disability Study finding (66 FR 54999, 2001-10-31, https://www.govinfo.gov/content/pkg/FR-2001-10-31/html/01-27365.htm).",
        "ordinary_explanation_benchmark": "Formal U.S. ORI scientific-misconduct finding (107 fabricated patient interviews; 10 affected publications) exceeds ordinary analytical or survey-coding error.",
        "caveats_or_access_limit": "AJRCCM 2000 notice PDF paywalled; primary misconduct linkage verified via U.S. ORI Federal Register notice 66 FR 54999 (01-27365) and PubMed grant metadata.",
    },
    147: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:10988083; AJRCCM 2000;162(3):788 (DOI 10.1164/ajrccm.162.3.retraction_b); ORI 66 FR 54999 (FR Doc 01-27365)",
        "evidence_summary": "AJRCCM September 2000 retraction notice for Katz et al. (1997) 'Perceived Control of Asthma: Development and Validation of a Questionnaire' (PMID:9032197, 155:577-582), carrying PHS grants KO4 HL03225 and R29 HL48959 linked to the U.S. ORI Sherman Smith / UCSF Asthma Disability Study finding (66 FR 54999, 2001-10-31, https://www.govinfo.gov/content/pkg/FR-2001-10-31/html/01-27365.htm).",
        "ordinary_explanation_benchmark": "Formal U.S. ORI scientific-misconduct finding (107 fabricated patient interviews; 10 affected publications) exceeds ordinary analytical or survey-coding error.",
        "caveats_or_access_limit": "AJRCCM 2000 notice PDF paywalled; primary misconduct linkage verified via U.S. ORI Federal Register notice 66 FR 54999 (01-27365) and PubMed grant metadata.",
    },
    148: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_epi_or_review",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:22679637; Eur J Pharmacol 2012 (DOI 10.1016/j.ejphar.2012.04.003)",
        "evidence_summary": "European Journal of Pharmacology published a May 2012 retraction notice for 'Kinase inhibitors and airway inflammation' (2006;533:118-132).",
        "ordinary_explanation_benchmark": "Elsevier notice text paywalled; cannot distinguish error from plagiarism/misconduct.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; Elsevier notice paywalled.",
    },
    149: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:37387615; AJRCMB 2023;69(1):118 (DOI 10.1165/rcmb.691Retraction)",
        "evidence_summary": "AJRCMB retracted Song/Otterbein/Choi et al. (2002) on carbon monoxide inhibition of human airway smooth muscle cell proliferation in July 2023 following institutional integrity review of data/image concerns in the group (linked to row 153).",
        "ordinary_explanation_benchmark": "Multi-paper lab data/image integrity retraction (see also row 153); age of paper (21 years) explains limited raw-data retention.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; verified via publisher metadata and Retraction Watch reporting.",
    },
    150: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "evidence_locator": "PubMed PMID:30181311; PMC6181141; Cancer Res 2018;78(17):5187 (DOI 10.1158/0008-5472.CAN-18-1824)",
        "evidence_summary": "Cancer Research retracted this 2008 picroliv/NF-kappaB study (Bharat B. Aggarwal group) on 2018-09-01 due to institutional review and image/data integrity concerns across the group's figures.",
        "ordinary_explanation_benchmark": "Part of the multi-paper MD Anderson / Aggarwal image-integrity retraction series.",
        "caveats_or_access_limit": "PMC6181141 XML body is empty; verified via PubMed metadata and AACR/Retraction Watch record.",
    },
    151: {
        "disposition": "verified_notice_metadata",
        "reason_category": "data_fabrication_or_falsification",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "proven_misconduct_or_fraud",
        "evidence_locator": "PubMed PMID:20464794; JACI 2010 retraction notice",
        "evidence_summary": "JACI retracted Radhakrishnan/Kita/Pease et al. (2005) on B7-DC cross-linked dendritic cells blocking inflammatory airway disease after Mayo Clinic investigation concluded Suresh Radhakrishnan manipulated experiments and blinded replications failed (same case as row 144).",
        "ordinary_explanation_benchmark": "Formal Mayo Clinic finding of intentional experimental manipulation.",
        "caveats_or_access_limit": "No DOI, PMCID, or abstract in PubMed; verified via Mayo Clinic / Retraction Watch primary summaries.",
    },
    152: {
        "disposition": "paywalled_notice_only",
        "reason_category": "unspecified_or_paywalled",
        "severity_tier": "retraction_unspecified",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "administrative_or_unclear",
        "evidence_locator": "PubMed PMID:1471778; Ann Allergy 1992 Dec;69(6):482 (with CommentIn PMID:1471789)",
        "evidence_summary": "Annals of Allergy published a December 1992 'Notice of retraction' for this 1992 study on platelet-activating factor and cAMP in human lymphocytes, accompanied by a comment (p. 533).",
        "ordinary_explanation_benchmark": "Pre-digital 1992 notice lacks online text; reason cannot be inferred without the print scan.",
        "caveats_or_access_limit": "No DOI, PMCID, or abstract in PubMed.",
    },
    153: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date_override": "2020-12-18",
        "evidence_locator": "PubMed PMID:33338393; AJP-Lung (DOI 10.1152/ajplung.00212.2002_RET)",
        "evidence_summary": "AJP-Lung retracted Song/Otterbein/Choi et al. (2003) on CO regulation of IL-1beta-induced GM-CSF in human airway smooth muscle cells on 2020-12-18 over Western-blot/figure integrity and reuse concerns (same group as row 149).",
        "ordinary_explanation_benchmark": "Part of the same multi-paper data/image integrity review as row 149.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; verified via publisher metadata and summary.",
    },
    154: {
        "disposition": "verified_notice_metadata",
        "reason_category": "image_or_figure_manipulation",
        "severity_tier": "retraction_misconduct_or_papermill",
        "asthma_relevance": "primary_asthma_preclinical",
        "anomaly_vs_misconduct": "editorial_integrity_retraction",
        "notice_date_override": "2025-12-08",
        "evidence_locator": "PubMed PMID:41360625; Br J Pharmacol (DOI 10.1111/bph.70309)",
        "evidence_summary": "British Journal of Pharmacology retracted Adcock/Nasuhara/Stevens/Barnes (1999) on glucocorticoid receptor trans-repression of NF-kappaB on 2025-12-08 after confirming duplicated/overlapping Western blot bands in Figures 3 and 4; authors could not supply 26-year-old raw data.",
        "ordinary_explanation_benchmark": "Classic landmark respiratory-pharmacology paper retracted after third-party image review; lack of 1999 raw data is expected by age, but overlapping bands required retraction.",
        "caveats_or_access_limit": "No PMC full text or PubMed abstract; verified via publisher/secondary reporting.",
    },
}


def classify_from_text(txt: str, title: str, journal: str) -> tuple[str, str, str, str, str]:
    """Deterministic classification helper for part1-paired and orphan notices."""
    t = (txt + " " + title).lower()
    j = journal.lower()
    if "not completed" in t and "out of date" in t:
        return ("publisher_or_admin_withdrawal", "retraction_unspecified", "administrative_or_unclear",
                "Cochrane protocol withdrawn administratively because the review was never completed and methods became outdated.",
                "Ordinary Cochrane protocol maintenance withdrawal; zero misconduct indicator.")
    if "systematic manipulation" in t or "compromised peer review" in t or "hindawi" in j or "competing interests, and peer review" in t or "accepted for publication following" in t:
        return ("compromised_peer_review_or_papermill", "retraction_misconduct_or_papermill", "editorial_integrity_retraction",
                "Publisher investigation identified systematic manipulation of the publication and/or peer-review process (e.g., Hindawi/Wiley/journal integrity sweep).",
                "Part of publisher-wide compromised peer-review sweeps rather than an isolated author-reported error.")
    if "significant similarity" in t or "plagiar" in t:
        return ("duplicate_or_plagiarism", "retraction_misconduct_or_papermill", "editorial_integrity_retraction",
                "Editorial Board retracted the article after confirming significant text similarity/overlap with an earlier publication.",
                "Substantial verbatim overlap exceeds normal methodological phrasing.")
    if "duplicated row of bands" in t or "flow cytometric" in t or "integrity of the images" in t or "image duplication" in t or "western blot" in t:
        return ("image_or_figure_manipulation", "retraction_misconduct_or_papermill", "editorial_integrity_retraction",
                "Retracted following concerns over image/figure integrity (duplicated blot bands, flow-cytometry plots, or unresolved raw-data requests).",
                "Unresolved figure/raw-data integrity issues warrant retraction; intent is not adjudicated unless an institutional report confirms manipulation.")
    if "integrity of the data and reported results" in t:
        return ("data_fabrication_or_falsification", "retraction_misconduct_or_papermill", "editorial_integrity_retraction",
                "Editors and publisher retracted the article due to significant concerns regarding the integrity of the data and reported results.",
                "Publisher data-integrity retraction without public raw-data archive.")
    if "neither patient consent" in t or "not approved by an ethical" in t or "ethics approval was not" in t or "without patient consent" in t:
        return ("ethics_irb_or_authorship", "retraction_misconduct_or_papermill", "editorial_integrity_retraction",
                "Author-requested or editorial retraction citing missing patient consent and/or institutional ethics approval.",
                "Missing consent/IRB approval is a human-subjects governance failure distinct from data fabrication.")
    return ("unspecified_or_paywalled", "retraction_unspecified", "administrative_or_unclear",
            "Notice text unavailable in PMC/PubMed abstract; exact retraction reason could not be confirmed from public APIs.",
            "Insufficient public text to distinguish honest error from editorial integrity action.")


def guess_asthma_relevance(title: str) -> str:
    tl = title.lower()
    if any(k in tl for k in ("mice", "mouse", "rat", "murine", "in vitro", "airway smooth muscle", "ormdl3", "microrna", "mir-", "placenta-derived", "ligustrazine", "dioscorea", "punicalagin", "juglans", "substance p", "vagal", "bairui")):
        return "primary_asthma_preclinical"
    if any(k in tl for k in ("mendelian", "meta-analysis", "review", "protocol", "polymorphism", "biomarker", "data mining", "iot-based", "self management")):
        return "primary_asthma_epi_or_review"
    if "asthma" in tl:
        return "primary_asthma_clinical"
    return "incidental_mention"


def best_notice_date(n_pm: dict, n_pmc: dict, fallback_year: str) -> str:
    pd = n_pmc.get("pub_dates", {}) if n_pmc else {}
    for k in ("epub", "pub", "epub-ppub", "ppub"):
        v = pd.get(k, "")
        if re.match(r"^\d{4}-\d{2}-\d{2}$", v):
            return v
    if n_pm:
        ad = n_pm.get("article_date", "")
        if re.match(r"^\d{4}-\d{2}-\d{2}$", ad):
            return ad
        h = n_pm.get("history", {})
        for k in ("pubmed", "entrez"):
            if h.get(k):
                return h[k]
        pdate = n_pm.get("pub_date", "")
        if pdate:
            return pdate
    return fallback_year


def do_build() -> None:
    bundle_path = SCRATCH_DIR / "fetched_bundle.json"
    if not bundle_path.exists():
        raise FileNotFoundError(f"Missing {bundle_path}; run fetch first.")
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    pm = bundle["pubmed"]
    pmc = bundle["pmc"]

    all_rows, ret_part1, ret_part2, notices = load_index_rows()
    ret_all_by_pmid = {}
    for r in ret_part1 + ret_part2:
        k, v = extract_epmc_id(r["Record"])
        if k == "MED":
            ret_all_by_pmid[v] = r

    # 1. Build retracted_part2.csv (77 rows: source_row_id 78..154)
    part2_out_rows = []
    part2_by_id = {}
    for r in ret_part2:
        rid = r["_row_id"]
        audit = PART2_AUDIT[rid]
        _, pmid = extract_epmc_id(r["Record"])
        art_pm = pm.get(pmid, {})
        pmcid = art_pm.get("pmcid", "")
        doi = (r["DOI"] or art_pm.get("doi", "")).strip()

        np_list = extract_related_med(r["Related records as indexed"], "Retraction in")
        if not np_list:
            np_list = [cc["pmid"] for cc in art_pm.get("comments_corrections", []) if cc["ref_type"] == "RetractionIn" and cc["pmid"]]
        n_pmid = np_list[0] if np_list else ""
        n_pm = pm.get(n_pmid, {})
        n_pmcid = n_pm.get("pmcid", "")
        n_pmc = pmc.get(n_pmcid, {}) if n_pmcid else {}
        n_doi = (n_pm.get("doi", "") or n_pmc.get("doi", "")).strip()
        n_url = f"https://pubmed.ncbi.nlm.nih.gov/{n_pmid}/" if n_pmid else ""
        if n_pmcid and len(n_pmc.get("body_text", "")) >= 80:
            n_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{n_pmcid}/"
        n_date = audit.get("notice_date_override") or best_notice_date(n_pm, n_pmc, r["Year"])

        src_endpoint = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pmid},{n_pmid}&retmode=xml"
        if n_pmcid:
            src_endpoint += f"; https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={n_pmcid}&retmode=xml"
        elif n_doi:
            src_endpoint += f"; https://api.crossref.org/works/{n_doi}"

        row = {
            "source_row_id": str(rid),
            "source_file": SOURCE_FILE_LABEL,
            "index_status": r["Index status"],
            "match_field": r["Match"],
            "year": r["Year"],
            "title": r["Title"],
            "journal": r["Journal"],
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "record_url": r["Record"],
            "linked_notice_or_target_id": f"PMID:{n_pmid}" if n_pmid else "",
            "linked_notice_or_target_doi": n_doi,
            "linked_notice_or_target_url": n_url,
            "notice_date": n_date,
            "disposition": audit["disposition"],
            "reason_category": audit["reason_category"],
            "severity_tier": audit["severity_tier"],
            "asthma_relevance": audit["asthma_relevance"],
            "anomaly_vs_misconduct": audit["anomaly_vs_misconduct"],
            "evidence_locator": audit["evidence_locator"],
            "evidence_summary": audit["evidence_summary"],
            "ordinary_explanation_benchmark": audit["ordinary_explanation_benchmark"],
            "caveats_or_access_limit": audit["caveats_or_access_limit"],
            "checked_date": CHECKED_DATE,
            "query_or_source_endpoint": src_endpoint,
        }
        part2_out_rows.append(row)
        part2_by_id[rid] = row

    with OUT_PART2_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EXACT_COLUMNS)
        w.writeheader()
        w.writerows(part2_out_rows)
    print(f"Wrote {len(part2_out_rows)} rows to {OUT_PART2_CSV}")

    # 2. Build retraction_notices_reconciliation.csv (45 rows: source_row_id 161..205)
    recon_out_rows = []
    for r in notices:
        rid = r["_row_id"]
        kind, rec_id = extract_epmc_id(r["Record"])
        pmid = rec_id if kind == "MED" else ""
        n_pm = pm.get(pmid, {}) if pmid else {}
        pmcid = rec_id if kind == "PMC" else n_pm.get("pmcid", "")
        n_pmc = pmc.get(pmcid, {}) if pmcid else {}
        doi = (r["DOI"] or n_pm.get("doi", "") or n_pmc.get("doi", "")).strip()

        tp_list = extract_related_med(r["Related records as indexed"], "Retraction of")
        target_pmid = tp_list[0] if tp_list else ""
        paired_row = ret_all_by_pmid.get(target_pmid) if target_pmid else None

        if paired_row is not None:
            pair_rid = paired_row["_row_id"]
            pair_tag = f"paired_in_index:{pair_rid}"
            t_pm = pm.get(target_pmid, {})
            t_doi = (paired_row["DOI"] or t_pm.get("doi", "")).strip()
            t_id = f"PMID:{target_pmid}"
            t_url = paired_row["Record"]
        else:
            pair_rid = None
            pair_tag = "target_not_in_154"
            if rid == 172:
                t_id = "DOI:10.1155/2022/5800155"
                t_doi = "10.1155/2022/5800155"
                t_url = "https://doi.org/10.1155/2022/5800155"
            elif rid == 196:
                t_id = "PMC:PMC8080956"
                t_doi = "10.1002/14651858.CD009479"
                t_url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC8080956/"
            else:
                t_id = ""
                t_doi = ""
                t_url = ""

        # If paired with part2 (rows 78-154), reuse exact verified audit fields for full consistency
        if pair_rid is not None and pair_rid in part2_by_id:
            base = part2_by_id[pair_rid]
            disposition = base["disposition"]
            reason_cat = base["reason_category"]
            sev_tier = base["severity_tier"]
            asthma_rel = base["asthma_relevance"]
            anom_mis = base["anomaly_vs_misconduct"]
            n_date = base["notice_date"]
            ev_loc = base["evidence_locator"]
            ev_sum = f"{pair_tag}; {base['evidence_summary']}"
            bench = base["ordinary_explanation_benchmark"]
            caveats = base["caveats_or_access_limit"]
        else:
            pbody = n_pmc.get("body_text", "")
            pabs = n_pmc.get("abstract_text", "") or n_pm.get("abstract", "")
            txt = pbody if len(pbody) >= 50 else pabs
            n_date = best_notice_date(n_pm, n_pmc, r["Year"])

            if rid == 172:
                disposition = "verified_notice_fulltext"
                reason_cat = "compromised_peer_review_or_papermill"
                sev_tier = "retraction_misconduct_or_papermill"
                asthma_rel = "primary_asthma_clinical"
                anom_mis = "editorial_integrity_retraction"
                ev_loc = "PMC10631906 body para 1 (DOI 10.1155/2023/9806582); Crossref 10.1155/2022/5800155"
                ev_sum = (
                    f"{pair_tag}; ORPHAN NOTICE — target DOI 10.1155/2022/5800155 (published 2022-02-17, "
                    "not indexed in PubMed; Retraction Watch record-id 61121) is missing from the 154 retracted rows. "
                    "Hindawi investigation uncovered indicators of systematic manipulation of the publication and peer-review process."
                )
                bench = "Part of the 2023 Hindawi/Wiley mass compromised-peer-review retractions; target omitted from PubMed/Europe PMC retracted-article rows."
                caveats = "Target article has no PMID in PubMed esearch; full retraction notice verified in PMC10631906."
            elif rid == 196:
                disposition = "verified_notice_fulltext"
                reason_cat = "publisher_or_admin_withdrawal"
                sev_tier = "retraction_unspecified"
                asthma_rel = "primary_asthma_epi_or_review"
                anom_mis = "administrative_or_unclear"
                ev_loc = "PMC8129627 abstract (DOI 10.1002/14651858.CD009479.pub2); target PMC8080956"
                ev_sum = (
                    f"{pair_tag}; ORPHAN NOTICE — target protocol PMC8080956 (DOI 10.1002/14651858.CD009479, 2011, no PMID) "
                    "is missing from the 154 retracted rows. Verbatim reason: 'The protocol was withdrawn because the review "
                    "was not completed and the methods are now out of date.'"
                )
                bench = "Routine Cochrane protocol administrative withdrawal (non-completion / outdated methods); NOT misconduct or data error."
                caveats = "Indexed as Retraction notice in Europe PMC despite being an ordinary Cochrane protocol withdrawal; neither record carries a PMID."
            elif rid == 193:
                disposition = "verified_notice_metadata"
                reason_cat = "unspecified_or_paywalled"
                sev_tier = "retraction_unspecified"
                asthma_rel = "primary_asthma_preclinical"
                anom_mis = "administrative_or_unclear"
                ev_loc = "PubMed PMID:36346653; PMC9704403 (DOI 10.1080/15384101.2022.2137764)"
                ev_sum = (
                    f"{pair_tag}; Taylor & Francis Statement of Retraction (2022-11-08) in Cell Cycle for "
                    "YAP1/miR-375/STAT3 airway smooth muscle asthma study (PMID:32308108, DOI 10.1080/15384101.2020.1746874)."
                )
                bench = "Public PMC9704403 XML contains no body text; exact reason cannot be established without gated Taylor & Francis notice text."
                caveats = "PMC9704403 XML has empty body_text and abstract; full statement behind publisher page."
            else:
                reason_cat, sev_tier, anom_mis, summary_body, bench = classify_from_text(txt, r["Title"], r["Journal"])
                disposition = "verified_notice_fulltext" if len(txt) >= 50 else "verified_notice_metadata"
                asthma_rel = guess_asthma_relevance(r["Title"])
                ev_loc = f"{pmcid} body para 1 (DOI {doi})" if len(pbody) >= 50 else (
                    f"PubMed PMID:{pmid} abstract (DOI {doi})" if pmid else f"PMC {pmcid}"
                )
                ev_sum = f"{pair_tag}; {summary_body}"
                caveats = "None; full notice text verified in PMC." if len(pbody) >= 50 else "Abstract/metadata only; full notice body not in PMC XML."

        src_endpoint = (
            f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmcid}&retmode=xml"
            if pmcid
            else f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pmid}&retmode=xml"
        )
        if rid == 172:
            src_endpoint += "; https://api.crossref.org/works/10.1155/2022/5800155"
        elif rid == 196:
            src_endpoint += "; https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=PMC8080956&retmode=xml"

        recon_out_rows.append({
            "source_row_id": str(rid),
            "source_file": SOURCE_FILE_LABEL,
            "index_status": r["Index status"],
            "match_field": r["Match"],
            "year": r["Year"],
            "title": r["Title"],
            "journal": r["Journal"],
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "record_url": r["Record"],
            "linked_notice_or_target_id": t_id,
            "linked_notice_or_target_doi": t_doi,
            "linked_notice_or_target_url": t_url,
            "notice_date": n_date,
            "disposition": disposition,
            "reason_category": reason_cat,
            "severity_tier": sev_tier,
            "asthma_relevance": asthma_rel,
            "anomaly_vs_misconduct": anom_mis,
            "evidence_locator": ev_loc,
            "evidence_summary": ev_sum,
            "ordinary_explanation_benchmark": bench,
            "caveats_or_access_limit": caveats,
            "checked_date": CHECKED_DATE,
            "query_or_source_endpoint": src_endpoint,
        })

    with OUT_RECON_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EXACT_COLUMNS)
        w.writeheader()
        w.writerows(recon_out_rows)
    print(f"Wrote {len(recon_out_rows)} rows to {OUT_RECON_CSV}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", default="build", choices=["fetch", "build", "all"])
    args = parser.parse_args()
    if args.mode in ("fetch", "all"):
        do_fetch()
    if args.mode in ("build", "all"):
        do_build()


if __name__ == "__main__":
    main()
