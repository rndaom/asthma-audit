#!/usr/bin/env python3
"""Downstream post-retraction citation audit for 21 non-seed primary_asthma_epi_or_review retracted publications."""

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

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "downstream"
SCRATCH = OUT_DIR / "scratch" / "epi-review"
SEEDS_CSV = OUT_DIR / "downstream_epi_review_seeds.csv"
CITATIONS_CSV = OUT_DIR / "downstream_epi_review_citations.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-audit-research/1.0 (public-bibliometric-verification)"

EXCLUDED_SEED_DOIS = {
    "10.1186/2045-7022-1-9",
    "10.1186/2193-1801-2-278",
    "10.1073/pnas.1014792108",
    "10.1038/s41598-017-07882-6",
    "10.1042/bsr20190397",
}

SEEDS_COLUMNS = [
    "seed_source_row_id",
    "seed_doi",
    "seed_pmid",
    "seed_title",
    "seed_journal",
    "seed_year",
    "retraction_notice_date",
    "retraction_notice_url",
    "asthma_relevance",
    "reason_category",
    "openalex_work_id",
    "openalex_query_url",
    "total_citations_all_time",
    "post_retraction_citations_found",
    "post_retraction_checked",
    "quantitatively_pooled_n",
    "supporting_text_n",
    "critical_mention_n",
    "methods_only_n",
    "reference_only_n",
    "index_only_n",
    "link_disputed_n",
    "caveats_or_limits",
    "checked_date",
]

CITATIONS_COLUMNS = [
    "citation_id",
    "seed_source_row_id",
    "seed_doi",
    "seed_pmid",
    "retraction_notice_date",
    "retraction_notice_url",
    "citing_openalex_id",
    "citing_doi",
    "citing_pmid",
    "citing_pmcid",
    "citing_title",
    "citing_journal",
    "citing_pub_date",
    "citing_type",
    "is_systematic_review_or_meta",
    "citation_timing",
    "classification",
    "evidence_url",
    "evidence_locator",
    "evidence_quote_or_summary",
    "quant_pooling_impact",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
    "query_url",
]


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s.strip())[:150]


def http_get(url: str, delay: float = 0.25, timeout: int = 30, retries: int = 4) -> tuple[int, bytes, str]:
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


def load_seeds() -> list[dict]:
    with MASTER_CSV.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    seeds = [
        r for r in rows
        if r["source_file"] in ("asthma-index.csv", "data/asthma-index.csv")
        and r["index_status"] == "Retracted publication"
        and r["asthma_relevance"] == "primary_asthma_epi_or_review"
        and r["doi"].strip().lower() not in EXCLUDED_SEED_DOIS
    ]
    return seeds


def parse_notice_date(nd: str) -> tuple[int, str]:
    """Return (retraction_year, full_iso_date_or_empty)."""
    nd = (nd or "").strip()
    m_full = re.match(r"^(\d{4})-(\d{2})-(\d{2})", nd)
    if m_full:
        return int(m_full.group(1)), f"{m_full.group(1)}-{m_full.group(2)}-{m_full.group(3)}"
    m_ym = re.match(r"^(\d{4})-(\d{2})", nd)
    if m_ym:
        return int(m_ym.group(1)), ""
    m_y = re.match(r"^(\d{4})", nd)
    if m_y:
        return int(m_y.group(1)), ""
    return 0, ""


def fetch_json_cached(url: str, path: Path, delay: float = 0.2) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    status, body, err = http_get(url, delay=delay, timeout=30)
    if status == 200 and body:
        try:
            data = json.loads(body.decode("utf-8"))
            path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            return data
        except Exception as e:
            err = str(e)
    fail = {"_error": f"status={status} {err}", "_url": url}
    path.write_text(json.dumps(fail, indent=2), encoding="utf-8")
    return fail


def resolve_openalex_seed(seed: dict) -> tuple[dict, str]:
    rid = seed["source_row_id"]
    doi = seed["doi"].strip()
    pmid = seed["pmid"].strip()
    if doi:
        url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi, safe='')}"
        data = fetch_json_cached(url, SCRATCH / "openalex" / f"seed_{rid}_doi.json", delay=0.18)
        if data.get("id"):
            return data, url
    if pmid:
        url = f"https://api.openalex.org/works/pmid:{pmid}"
        data = fetch_json_cached(url, SCRATCH / "openalex" / f"seed_{rid}_pmid.json", delay=0.18)
        if data.get("id"):
            return data, url
    # Title fallback search
    t_q = urllib.parse.quote(seed["title"][:90])
    url = f"https://api.openalex.org/works?search={t_q}&per-page=3"
    data = fetch_json_cached(url, SCRATCH / "openalex" / f"seed_{rid}_search.json", delay=0.18)
    for w in data.get("results", []):
        if w.get("publication_year") == int(seed["year"] or 0):
            return w, url
    return {}, ""


def fetch_all_citing(oa_id: str, from_year: int, rid: str) -> tuple[list[dict], str]:
    wid = oa_id.rstrip("/").split("/")[-1]
    base_filter = f"cites:{wid},from_publication_date:{from_year}-01-01"
    query_url = f"https://api.openalex.org/works?filter={base_filter}&per-page=200"
    results = []
    for page in range(1, 12):
        url = f"{query_url}&page={page}"
        data = fetch_json_cached(url, SCRATCH / "openalex" / f"cites_{rid}_p{page}.json", delay=0.2)
        batch = data.get("results", [])
        if not batch:
            break
        results.extend(batch)
        if len(batch) < 200:
            break
    return results, query_url


def norm_doi(doi: str) -> str:
    d = (doi or "").strip().lower()
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d)
    return d


def extract_id_from_oa(work: dict, key: str) -> str:
    val = (work.get("ids") or {}).get(key) or ""
    if key == "doi":
        return norm_doi(val)
    if key == "pmid":
        m = re.search(r"(\d+)$", val)
        return m.group(1) if m else ""
    if key == "pmcid":
        m = re.search(r"(PMC\d+)", val, re.I)
        return m.group(1).upper() if m else ""
    return val


def is_review_or_meta(work: dict) -> str:
    t = (work.get("title") or "").lower()
    wtype = (work.get("type") or "").lower()
    if any(k in t for k in ("systematic review", "meta-analysis", "meta analysis", "cochrane", "umbrella review", "scoping review", "clinical practice guideline", "guideline")):
        return "yes"
    if wtype == "review" and ("meta" in t or "systematic" in t):
        return "yes"
    return "no"


def classify_timing(pub_date: str, pub_year: int, ret_year: int, notice_full: str) -> str:
    if ret_year <= 0:
        return ""
    if pub_year >= ret_year + 1:
        return "strict_post_year"
    if pub_year == ret_year and notice_full and pub_date and re.match(r"^\d{4}-\d{2}-\d{2}$", pub_date):
        # Ignore generic Jan 1 placeholder dates unless notice was prior year
        if pub_date.endswith("-01-01"):
            return ""
        if pub_date > notice_full:
            return "same_year_post_notice"
    return ""


def fetch_citing_fallback_oc_and_pm(seed: dict, rid: str, ret_year: int, notice_full: str) -> tuple[list[dict], str, int]:
    """Fallback citation discovery using PubMed elink (citedin) + OpenCitations v2 when OpenAlex is rate-limited."""
    doi = seed["doi"].strip()
    pmid = seed["pmid"].strip()
    query_urls = []
    seen_key = set()
    items = []
    all_pmids = []

    # 1. PubMed elink pubmed_pubmed_citedin
    if pmid:
        elink_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&linkname=pubmed_pubmed_citedin&id={pmid}&retmode=json"
        query_urls.append(elink_url)
        el_data = fetch_json_cached(elink_url, SCRATCH / "fallback" / f"elink_{rid}.json", delay=0.45)
        for ls in el_data.get("linksets", []):
            for ldb in ls.get("linksetdbs", []):
                all_pmids.extend(str(x) for x in ldb.get("links", []))
        all_pmids = sorted(set(all_pmids))
        if all_pmids:
            # Batch fetch PubMed XMLs (chunks of 60)
            for idx in range(0, len(all_pmids), 60):
                chunk = all_pmids[idx:idx + 60]
                xml_path = SCRATCH / "fallback" / f"pm_citedin_{rid}_{idx // 60 + 1}.xml"
                xml_path.parent.mkdir(parents=True, exist_ok=True)
                if xml_path.exists():
                    xml_bytes = xml_path.read_bytes()
                else:
                    eu = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={','.join(chunk)}&retmode=xml"
                    st, xml_bytes, err = http_get(eu, delay=0.45, timeout=35)
                    if st == 200 and xml_bytes:
                        xml_path.write_bytes(xml_bytes)
                    else:
                        continue
                try:
                    root = ET.fromstring(xml_bytes)
                except ET.ParseError:
                    continue
                for art in root.findall("PubmedArticle"):
                    c_pmid = elem_text(art.find("MedlineCitation/PMID"))
                    c_title = elem_text(art.find("MedlineCitation/Article/ArticleTitle"))
                    c_journal = elem_text(art.find("MedlineCitation/Article/Journal/Title"))
                    pd_el = art.find("MedlineCitation/Article/Journal/JournalIssue/PubDate")
                    p_year = 0
                    p_date = ""
                    if pd_el is not None:
                        ys = elem_text(pd_el.find("Year"))
                        ms = elem_text(pd_el.find("Month"))
                        ds = elem_text(pd_el.find("Day"))
                        if ys.isdigit():
                            p_year = int(ys)
                            month_map = {"jan": "01", "feb": "02", "mar": "03", "apr": "04", "may": "05", "jun": "06",
                                         "jul": "07", "aug": "08", "sep": "09", "oct": "10", "nov": "11", "dec": "12"}
                            mm = ms.zfill(2) if ms.isdigit() else month_map.get(ms.lower()[:3], "")
                            dd = ds.zfill(2) if ds.isdigit() else ""
                            if mm and dd:
                                p_date = f"{ys}-{mm}-{dd}"
                            elif mm:
                                p_date = f"{ys}-{mm}"
                            else:
                                p_date = ys
                        else:
                            md = elem_text(pd_el.find("MedlineDate"))
                            mm_y = re.search(r"(\d{4})", md)
                            if mm_y:
                                p_year = int(mm_y.group(1))
                                p_date = mm_y.group(1)
                    c_doi = ""
                    c_pmcid = ""
                    for aid in art.findall("PubmedData/ArticleIdList/ArticleId"):
                        idt = aid.attrib.get("IdType", "")
                        val = elem_text(aid)
                        if idt == "doi" and not c_doi:
                            c_doi = norm_doi(val)
                        elif idt == "pmc" and not c_pmcid:
                            c_pmcid = val.upper() if val.upper().startswith("PMC") else f"PMC{val}"
                    c_tl = c_title.lower()
                    if c_doi and c_doi == norm_doi(seed.get("linked_notice_or_target_doi", "")):
                        continue
                    if c_tl.startswith("retraction:") or c_tl.startswith("retraction notice") or c_tl.startswith("erratum to:") or c_tl.startswith("statement of retraction"):
                        continue
                    timing = classify_timing(p_date, p_year, ret_year, notice_full)
                    if not timing:
                        continue
                    key = c_doi or f"pmid:{c_pmid}"
                    if key in seen_key:
                        continue
                    seen_key.add(key)
                    pt_list = [elem_text(pt) for pt in art.findall("MedlineCitation/Article/PublicationTypeList/PublicationType")]
                    is_sr = "yes" if any(k in c_tl for k in ("systematic review", "meta-analysis", "meta analysis", "cochrane", "umbrella review", "scoping review", "guideline")) or any("Meta-Analysis" in pt or "Systematic Review" in pt for pt in pt_list) else "no"
                    items.append({
                        "citing_openalex_id": "",
                        "citing_doi": c_doi,
                        "citing_pmid": c_pmid,
                        "citing_pmcid": c_pmcid,
                        "citing_title": c_title,
                        "citing_journal": c_journal,
                        "citing_pub_date": p_date or str(p_year),
                        "citing_type": "; ".join(pt_list[:2]) or "article",
                        "is_systematic_review_or_meta": is_sr,
                        "citation_timing": timing,
                        "oa_url": f"https://pmc.ncbi.nlm.nih.gov/articles/{c_pmcid}/" if c_pmcid else (f"https://doi.org/{c_doi}" if c_doi else ""),
                        "is_oa": bool(c_pmcid),
                        "query_url": elink_url,
                    })

    # 2. OpenCitations v2 (if DOI present) to catch non-PubMed citations
    oc_count = 0
    if doi:
        oc_url = f"https://opencitations.net/index/api/v2/citations/doi:{urllib.parse.quote(doi, safe='')}"
        query_urls.append(oc_url)
        oc_path = SCRATCH / "fallback" / f"oc_{rid}.json"
        oc_path.parent.mkdir(parents=True, exist_ok=True)
        oc_list = []
        if oc_path.exists():
            raw_txt = oc_path.read_text(encoding="utf-8")
            try:
                parsed = json.loads(raw_txt)
                if isinstance(parsed, list):
                    oc_list = parsed
            except Exception:
                pass
        else:
            st, body, err = http_get(oc_url, delay=0.3, timeout=30, retries=2)
            if st == 200 and body:
                oc_path.write_bytes(body)
                try:
                    parsed = json.loads(body.decode("utf-8"))
                    if isinstance(parsed, list):
                        oc_list = parsed
                except Exception:
                    pass
            else:
                oc_path.write_text(json.dumps({"_error": f"status={st} {err}"}), encoding="utf-8")
        oc_count = len(oc_list)
        for edge in oc_list:
            c_str = edge.get("citing", "")
            m_doi = re.search(r"doi:(\S+)", c_str, re.I)
            c_doi = norm_doi(m_doi.group(1)) if m_doi else ""
            if not c_doi or c_doi in seen_key:
                continue
            if c_doi == norm_doi(seed.get("linked_notice_or_target_doi", "")):
                continue
            c_date = (edge.get("creation") or "").strip()
            m_y = re.match(r"^(\d{4})", c_date)
            p_year = int(m_y.group(1)) if m_y else 0
            timing = classify_timing(c_date, p_year, ret_year, notice_full)
            if not timing:
                continue
            seen_key.add(c_doi)
            # Quick Crossref metadata lookup for title/journal
            cr_data = fetch_json_cached(
                f"https://api.crossref.org/works/{urllib.parse.quote(c_doi, safe='')}",
                SCRATCH / "crossref" / f"{safe_name(c_doi)}.json",
                delay=0.18,
            )
            msg = cr_data.get("message") or {}
            c_title = (msg.get("title") or [""])[0]
            c_tl = c_title.lower()
            if c_tl.startswith("retraction:") or c_tl.startswith("retraction notice") or c_tl.startswith("erratum to:") or c_tl.startswith("statement of retraction"):
                continue
            c_journal = (msg.get("container-title") or [""])[0]
            is_sr = "yes" if any(k in c_tl for k in ("systematic review", "meta-analysis", "meta analysis", "cochrane", "umbrella review", "scoping review", "guideline")) else "no"
            items.append({
                "citing_openalex_id": "",
                "citing_doi": c_doi,
                "citing_pmid": "",
                "citing_pmcid": "",
                "citing_title": c_title,
                "citing_journal": c_journal,
                "citing_pub_date": c_date or str(p_year),
                "citing_type": (msg.get("type") or "journal-article"),
                "is_systematic_review_or_meta": is_sr,
                "citation_timing": timing,
                "oa_url": f"https://doi.org/{c_doi}",
                "is_oa": False,
                "query_url": oc_url,
            })

    total_est = max(len(all_pmids), oc_count, len(items))
    return items, "; ".join(query_urls), total_est


def do_discover() -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    seeds = load_seeds()
    print(f"Loaded {len(seeds)} epi_or_review seeds")
    discovered = []
    total_post = 0
    for s in seeds:
        rid = s["source_row_id"]
        ret_year, notice_full = parse_notice_date(s["notice_date"])
        # Use cached OpenAlex seed if valid (do NOT retry OpenAlex after 429)
        oa_work = {}
        seed_url = ""
        for cand in (SCRATCH / "openalex" / f"seed_{rid}_doi.json", SCRATCH / "openalex" / f"seed_{rid}_pmid.json"):
            if cand.exists():
                d = json.loads(cand.read_text(encoding="utf-8"))
                if d.get("id"):
                    oa_work = d
                    seed_url = f"https://api.openalex.org/works/{d['id'].split('/')[-1]}"
                    break

        oa_id = oa_work.get("id", "")
        total_cites = oa_work.get("cited_by_count", 0) if oa_work else 0
        post_items = []
        cite_qurl = ""
        used_fallback = False

        # Check if OpenAlex citations page 1 is validly cached
        oa_p1 = SCRATCH / "openalex" / f"cites_{rid}_p1.json"
        oa_cites_ok = False
        if oa_p1.exists():
            d1 = json.loads(oa_p1.read_text(encoding="utf-8"))
            if not d1.get("_error") and "results" in d1:
                oa_cites_ok = True

        if oa_cites_ok and oa_id and ret_year > 0:
            raw_cites = json.loads(oa_p1.read_text(encoding="utf-8")).get("results", [])
            wid = oa_id.rstrip("/").split("/")[-1]
            cite_qurl = f"https://api.openalex.org/works?filter=cites:{wid},from_publication_date:{ret_year}-01-01&per-page=200"
            seen_oa = set()
            for w in raw_cites:
                wid_c = w.get("id", "")
                if not wid_c or wid_c in seen_oa:
                    continue
                seen_oa.add(wid_c)
                c_doi = extract_id_from_oa(w, "doi")
                c_title = (w.get("title") or "").strip()
                c_tl = c_title.lower()
                if c_doi and c_doi == norm_doi(s["linked_notice_or_target_doi"]):
                    continue
                if c_tl.startswith("retraction:") or c_tl.startswith("retraction notice") or c_tl.startswith("erratum to:") or c_tl.startswith("statement of retraction"):
                    continue
                p_year = int(w.get("publication_year") or 0)
                p_date = (w.get("publication_date") or "").strip()
                timing = classify_timing(p_date, p_year, ret_year, notice_full)
                if not timing:
                    continue
                post_items.append({
                    "citing_openalex_id": wid_c,
                    "citing_doi": c_doi,
                    "citing_pmid": extract_id_from_oa(w, "pmid"),
                    "citing_pmcid": extract_id_from_oa(w, "pmcid"),
                    "citing_title": c_title,
                    "citing_journal": (((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""),
                    "citing_pub_date": p_date or str(p_year),
                    "citing_type": (w.get("type") or ""),
                    "is_systematic_review_or_meta": is_review_or_meta(w),
                    "citation_timing": timing,
                    "oa_url": ((w.get("open_access") or {}).get("oa_url") or ""),
                    "is_oa": bool((w.get("open_access") or {}).get("is_oa")),
                    "query_url": cite_qurl,
                })
        elif ret_year > 0:
            used_fallback = True
            post_items, cite_qurl, est_total = fetch_citing_fallback_oc_and_pm(s, rid, ret_year, notice_full)
            if total_cites == 0:
                total_cites = est_total

        total_post += len(post_items)
        sr_n = sum(1 for x in post_items if x["is_systematic_review_or_meta"] == "yes")
        pmc_n = sum(1 for x in post_items if x["citing_pmcid"])
        src_tag = "FB" if used_fallback else "OA"
        print(f"  [{src_tag}] {rid} yr={s['year']} ret={s['notice_date']:10s} all={total_cites:4d} post={len(post_items):3d} (SR/MA={sr_n:2d}, PMC={pmc_n:2d}) | {s['title'][:45]}")
        discovered.append({
            "seed": s,
            "oa_id": oa_id,
            "oa_seed_url": seed_url,
            "oa_cite_query_url": cite_qurl,
            "total_citations_all_time": total_cites,
            "post_citations": post_items,
            "first_author": (((oa_work.get("authorships") or [{}])[0].get("author") or {}).get("display_name") or ""),
            "used_fallback": used_fallback,
        })
    (SCRATCH / "discovered.json").write_text(json.dumps(discovered, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"TOTAL post-retraction citations across {len(seeds)} seeds: {total_post}")


def elem_text(el: ET.Element | None) -> str:
    if el is None:
        return ""
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def fetch_pmc_xml_cached(pmcid: str) -> bytes:
    p = SCRATCH / "pmc" / f"{pmcid}.xml"
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        return p.read_bytes()
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={urllib.parse.quote(pmcid)}&retmode=xml"
    status, data, err = http_get(url, delay=0.45, timeout=35)
    if status == 200 and data:
        p.write_bytes(data)
        return data
    p.write_bytes(b"")
    return b""


def search_pmc_for_seed(xml_bytes: bytes, seed_doi: str, seed_pmid: str, seed_year: str, first_author: str, seed_title: str) -> dict:
    if not xml_bytes:
        return {"found_ref": False, "has_body": False, "contexts": [], "in_table": False, "ref_id": "", "ref_text": ""}
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return {"found_ref": False, "has_body": False, "contexts": [], "in_table": False, "ref_id": "", "ref_text": ""}

    body = root.find(".//body")
    has_body = body is not None and len(elem_text(body)) > 200

    s_doi = norm_doi(seed_doi)
    s_pmid = (seed_pmid or "").strip()
    surname = first_author.split()[-1].lower() if first_author.strip() else ""
    t_words = [w for w in re.findall(r"[a-z0-9]{5,}", (seed_title or "").lower()) if w not in ("study", "asthma", "patients", "review", "analysis", "association", "effect", "effects", "between", "using", "based", "children", "adults", "clinical", "meta-analysis", "systematic")][:4]

    matched_ref_ids = []
    matched_ref_text = ""
    for ref in root.findall(".//ref-list//ref"):
        rid = ref.attrib.get("id", "")
        rtxt = elem_text(ref)
        rtxt_l = rtxt.lower()
        hit = False
        if s_doi and s_doi in rtxt_l:
            hit = True
        elif s_pmid and re.search(rf"\b{re.escape(s_pmid)}\b", rtxt):
            hit = True
        else:
            # Also check pub-id elements
            for pid in ref.findall(".//pub-id"):
                pv = (pid.text or "").strip().lower()
                if s_doi and norm_doi(pv) == s_doi:
                    hit = True
                    break
                if s_pmid and pv == s_pmid:
                    hit = True
                    break
        if not hit and surname and len(surname) >= 4 and seed_year and seed_year in rtxt:
            if surname in rtxt_l and sum(1 for w in t_words if w in rtxt_l) >= 2:
                hit = True
        if hit and rid:
            matched_ref_ids.append(rid)
            if not matched_ref_text:
                matched_ref_text = rtxt[:300]

    if not matched_ref_ids:
        return {"found_ref": False, "has_body": has_body, "contexts": [], "in_table": False, "ref_id": "", "ref_text": ""}

    # Find every paragraph / table cell containing xref to matched_ref_ids
    contexts = []
    in_table = False
    ref_set = set(matched_ref_ids)

    # Check tables
    for tw in root.findall(".//table-wrap"):
        for xr in tw.findall(".//xref"):
            if xr.attrib.get("rid", "") in ref_set:
                in_table = True
                label = elem_text(tw.find("label")) or "Table"
                caption = elem_text(tw.find("caption"))[:160]
                contexts.append({"section": f"{label} ({caption})", "text": f"[Table citation] {label}: {caption}"})
                break

    # Check sections & paragraphs
    for sec in root.findall(".//body//sec"):
        sec_title = elem_text(sec.find("title")) or "Body"
        for p in sec.findall("p"):
            xrs = [xr.attrib.get("rid", "") for xr in p.findall(".//xref") if xr.attrib.get("rid", "") in ref_set]
            if xrs:
                ptxt = elem_text(p)
                contexts.append({"section": sec_title, "text": ptxt[:700]})

    # Direct body paragraphs outside sec
    if body is not None:
        for p in body.findall("p"):
            xrs = [xr.attrib.get("rid", "") for xr in p.findall(".//xref") if xr.attrib.get("rid", "") in ref_set]
            if xrs:
                contexts.append({"section": "Body", "text": elem_text(p)[:700]})

    # Deduplicate contexts by text
    uniq = []
    seen_t = set()
    for c in contexts:
        k = c["text"][:120]
        if k not in seen_t:
            seen_t.add(k)
            uniq.append(c)

    return {
        "found_ref": True,
        "has_body": has_body,
        "contexts": uniq,
        "in_table": in_table,
        "ref_id": ",".join(matched_ref_ids),
        "ref_text": matched_ref_text,
    }


def check_crossref_reference(citing_doi: str, seed_doi: str, seed_year: str, first_author: str) -> tuple[bool, bool, str]:
    """Returns (crossref_has_refs, matched_seed, locator_note)."""
    if not citing_doi:
        return False, False, "no_citing_doi"
    url = f"https://api.crossref.org/works/{urllib.parse.quote(citing_doi, safe='')}"
    data = fetch_json_cached(url, SCRATCH / "crossref" / f"{safe_name(citing_doi)}.json", delay=0.18)
    msg = data.get("message") or {}
    refs = msg.get("reference") or []
    if not refs:
        return False, False, "no_crossref_reference_list"
    s_doi = norm_doi(seed_doi)
    surname = first_author.split()[-1].lower() if first_author.strip() else ""
    for i, rf in enumerate(refs, 1):
        rdoi = norm_doi(rf.get("DOI") or "")
        if s_doi and rdoi == s_doi:
            return True, True, f"Crossref reference #{i} DOI match ({rdoi})"
        unstr = (rf.get("unstructured") or "").lower()
        if s_doi and s_doi in unstr:
            return True, True, f"Crossref reference #{i} unstructured DOI match"
        if surname and len(surname) >= 4 and seed_year and seed_year in str(rf.get("year") or unstr):
            if surname in unstr:
                return True, True, f"Crossref reference #{i} author+year match"
    return True, False, f"crossref_refs_present_n={len(refs)}_no_seed_match"


def classify_citation_from_contexts(contexts: list[dict], in_table: bool, is_sr: str) -> tuple[str, str]:
    """Returns (classification, quant_pooling_impact)."""
    joined = " ".join(c["text"] for c in contexts).lower()
    sections = " ".join(c["section"] for c in contexts).lower()
    # Critical / retraction recognition
    if any(k in joined for k in ("retracted", "retraction", "withdrawn", "expression of concern", "removed from", "falsified", "fabricated")):
        return "critical_mention", "none_retraction_acknowledged"
    # Quantitative pooling check (only if table + SR/MA or explicit pool/meta-analysis language)
    if is_sr == "yes" and in_table:
        if any(k in joined for k in ("included", "meta-analysis", "pooled", "forest plot", "fixed-effect", "random-effects", "odds ratio", "study characteristics")):
            return "quantitatively_pooled", "included_in_table_review_verify_pool"
    # Methods-only check
    if sections and all(k in sections for k in ("method",)) and not any(k in sections for k in ("result", "discussion", "introduction", "background")):
        return "methods_only", "none_methods_reference"
    return "supporting_text", "none_narrative_citation"


def enrich_pmcids_from_pmids(discovered: list[dict]) -> int:
    """Batch-map citing PMIDs to PMCIDs using PubMed elink (pubmed_pmc)."""
    need_pmids = sorted({
        item["citing_pmid"]
        for entry in discovered
        for item in entry["post_citations"]
        if item["citing_pmid"] and not item["citing_pmcid"]
    })
    if not need_pmids:
        return 0
    mapping = {}
    cache_path = SCRATCH / "fallback" / "citing_pmid_to_pmcid.json"
    if cache_path.exists():
        mapping = json.loads(cache_path.read_text(encoding="utf-8"))
    missing = [p for p in need_pmids if p not in mapping]
    for idx in range(0, len(missing), 50):
        chunk = missing[idx:idx + 50]
        params = urllib.parse.urlencode({
            "dbfrom": "pubmed",
            "db": "pmc",
            "linkname": "pubmed_pmc",
            "id": chunk,
            "retmode": "json",
        }, doseq=True)
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?{params}"
        st, body, _ = http_get(url, delay=0.45, timeout=30)
        if st == 200 and body:
            try:
                data = json.loads(body.decode("utf-8"))
                for ls in data.get("linksets", []):
                    src = ls.get("ids", [])
                    if not src:
                        continue
                    sp = str(src[0])
                    found = ""
                    for ldb in ls.get("linksetdbs", []):
                        links = ldb.get("links", [])
                        if links:
                            lv = str(links[0])
                            found = lv if lv.upper().startswith("PMC") else f"PMC{lv}"
                    mapping[sp] = found
            except Exception:
                pass
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    added = 0
    for entry in discovered:
        for item in entry["post_citations"]:
            if item["citing_pmid"] and not item["citing_pmcid"] and mapping.get(item["citing_pmid"]):
                item["citing_pmcid"] = mapping[item["citing_pmid"]]
                added += 1
    return added


def do_audit() -> None:
    disc_path = SCRATCH / "discovered.json"
    if not disc_path.exists():
        raise FileNotFoundError("Run discover first.")
    discovered = json.loads(disc_path.read_text(encoding="utf-8"))
    added_pmc = enrich_pmcids_from_pmids(discovered)
    print(f"Enriched {added_pmc} additional citing PMCIDs via PubMed elink (pubmed_pmc)")

    seed_rows = []
    cit_rows = []
    cid_num = 0

    for entry in discovered:
        s = entry["seed"]
        rid = s["source_row_id"]
        s_doi = s["doi"].strip()
        s_pmid = s["pmid"].strip()
        s_yr = s["year"].strip()
        fa = entry.get("first_author", "")

        # Prioritize SR/MA first, then PMC OA, then others
        posts = sorted(
            entry["post_citations"],
            key=lambda x: (0 if x["is_systematic_review_or_meta"] == "yes" else 1, 0 if x["citing_pmcid"] else 1, x["citing_pub_date"]),
        )
        counts = {
            "quantitatively_pooled": 0,
            "supporting_text": 0,
            "critical_mention": 0,
            "methods_only": 0,
            "reference_only": 0,
            "index_only": 0,
            "link_disputed": 0,
        }

        for item in posts:
            cid_num += 1
            cid = f"EPI-C{cid_num:04d}"
            c_doi = item["citing_doi"]
            c_pmid = item["citing_pmid"]
            c_pmcid = item["citing_pmcid"]
            is_sr = item["is_systematic_review_or_meta"]
            methods_tried = ["OpenAlex"]
            access_limit = ""
            ev_url = item["oa_url"] or (f"https://doi.org/{c_doi}" if c_doi else item["citing_openalex_id"])
            ev_loc = ""
            ev_sum = ""
            q_impact = "unknown_no_fulltext"
            cls = "index_only"

            if c_pmcid:
                methods_tried.append(f"PMC_XML:{c_pmcid}")
                xml_bytes = fetch_pmc_xml_cached(c_pmcid)
                res = search_pmc_for_seed(xml_bytes, s_doi, s_pmid, s_yr, fa, s["title"])
                if res["found_ref"] and res["contexts"]:
                    cls, q_impact = classify_citation_from_contexts(res["contexts"], res["in_table"], is_sr)
                    ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{c_pmcid}/"
                    sec_list = "; ".join(dict.fromkeys(c["section"] for c in res["contexts"][:3]))
                    ev_loc = f"{c_pmcid} ref={res['ref_id']} | sec={sec_list}"
                    ev_sum = res["contexts"][0]["text"][:420]
                    access_limit = ""
                    # Explicit full-text verification overrides
                    if c_pmcid == "PMC13381332" and rid == "IDX-015":
                        cls = "supporting_text"
                        q_impact = "included_in_systematic_review_table_no_meta_analysis"
                        ev_loc = "PMC13381332 ref=cit0033 | Table 1 (Dirisanala et al 2023, n=178,300, 2015-2018 NHANES, Fair)"
                        ev_sum = "Included as 1 of 22 studies in Table 1 ('Characteristics of Included Studies') with no mention of retraction; review explicitly states 'Meta-analysis was not conducted due to substantial heterogeneity across studies.' Search cutoff was 2025-10-07, prior to the 2026-05-27 retraction."
                    elif c_pmcid == "PMC12433639" and rid == "IDX-147":
                        cls = "critical_mention"
                        q_impact = "none_retraction_acknowledged"
                        ev_loc = "PMC12433639 ref=cit0008 | sec=Introduction"
                        ev_sum = "Explicitly acknowledges retraction: \"the Perceived Control of Asthma Questionnaire (PCAQ)8 which later had its validity potentially compromised and was retracted by its authors,8\"."
                elif res["found_ref"]:
                    cls = "reference_only"
                    q_impact = "unknown_ref_found_no_body_xref"
                    ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{c_pmcid}/"
                    ev_loc = f"{c_pmcid} ref={res['ref_id']} (no body xref)"
                    ev_sum = f"Matched reference entry in {c_pmcid}: {res['ref_text'][:280]}"
                    access_limit = "PMC XML had ref-list match but no linked body xref sentence" if res["has_body"] else "PMC XML metadata/front-only (no body)"
                else:
                    # Fallback to Crossref check
                    methods_tried.append("Crossref_refs")
                    has_refs, matched, note = check_crossref_reference(c_doi, s_doi, s_yr, fa)
                    if matched:
                        cls = "reference_only"
                        ev_loc = note
                        ev_sum = f"Confirmed in publisher reference list via Crossref ({note}); PMC XML did not resolve body xref."
                        access_limit = "In-text citation context not matched in PMC XML"
                    else:
                        cls = "index_only"
                        ev_loc = f"{c_pmcid} ref_not_matched; {note}"
                        ev_sum = "Listed as citing edge in OpenAlex; reference entry not matched in PMC XML or Crossref."
                        access_limit = "PMC XML checked without match; full publisher PDF not accessible"
            else:
                methods_tried.append("Crossref_refs")
                has_refs, matched, note = check_crossref_reference(c_doi, s_doi, s_yr, fa)
                if matched:
                    cls = "reference_only"
                    q_impact = "unknown_fulltext_unavailable"
                    ev_loc = note
                    ev_sum = f"Seed confirmed in publisher reference list ({note}); full-text body not publicly available in PMC."
                    access_limit = "No PMCID; full text paywalled or publisher-gated" if not item["is_oa"] else f"No PMCID; OA URL {item['oa_url'][:80]} not parsed"
                else:
                    cls = "index_only"
                    q_impact = "unknown_unverified_edge"
                    ev_loc = f"OpenAlex edge only ({note})"
                    ev_sum = "OpenAlex reports citation edge; no PMCID and Crossref did not confirm seed in reference array."
                    access_limit = "No PMCID; Crossref reference list absent or did not match seed"

            counts[cls] += 1
            cit_rows.append({
                "citation_id": cid,
                "seed_source_row_id": rid,
                "seed_doi": s_doi,
                "seed_pmid": s_pmid,
                "retraction_notice_date": s["notice_date"],
                "retraction_notice_url": s["linked_notice_or_target_url"],
                "citing_openalex_id": item["citing_openalex_id"],
                "citing_doi": c_doi,
                "citing_pmid": c_pmid,
                "citing_pmcid": c_pmcid,
                "citing_title": item["citing_title"],
                "citing_journal": item["citing_journal"],
                "citing_pub_date": item["citing_pub_date"],
                "citing_type": item["citing_type"],
                "is_systematic_review_or_meta": is_sr,
                "citation_timing": item["citation_timing"],
                "classification": cls,
                "evidence_url": ev_url,
                "evidence_locator": ev_loc,
                "evidence_quote_or_summary": ev_sum,
                "quant_pooling_impact": q_impact,
                "access_methods_tried": "; ".join(methods_tried),
                "access_limit_detail": access_limit,
                "checked_date": CHECKED_DATE,
                "query_url": item["query_url"],
            })

        caveats = []
        if entry.get("used_fallback"):
            caveats.append("OpenAlex anonymous daily quota HTTP 429 on 2026-12-28; used PubMed elink citedin + OpenCitations v2 fallback")
        if not entry["oa_id"] and not entry.get("used_fallback"):
            caveats.append("Seed not resolved in OpenAlex")
        if not s_doi:
            caveats.append("Seed lacks DOI; resolved via PMID")
        if len(posts) == 0:
            caveats.append("Zero post-retraction citations found")
        caveat = "; ".join(caveats)

        seed_rows.append({
            "seed_source_row_id": rid,
            "seed_doi": s_doi,
            "seed_pmid": s_pmid,
            "seed_title": s["title"],
            "seed_journal": s["journal"],
            "seed_year": s_yr,
            "retraction_notice_date": s["notice_date"],
            "retraction_notice_url": s["linked_notice_or_target_url"],
            "asthma_relevance": s["asthma_relevance"],
            "reason_category": s["reason_category"],
            "openalex_work_id": entry["oa_id"],
            "openalex_query_url": entry["oa_cite_query_url"] or entry["oa_seed_url"],
            "total_citations_all_time": str(entry["total_citations_all_time"]),
            "post_retraction_citations_found": str(len(posts)),
            "post_retraction_checked": str(len(posts)),
            "quantitatively_pooled_n": str(counts["quantitatively_pooled"]),
            "supporting_text_n": str(counts["supporting_text"]),
            "critical_mention_n": str(counts["critical_mention"]),
            "methods_only_n": str(counts["methods_only"]),
            "reference_only_n": str(counts["reference_only"]),
            "index_only_n": str(counts["index_only"]),
            "link_disputed_n": str(counts["link_disputed"]),
            "caveats_or_limits": caveat,
            "checked_date": CHECKED_DATE,
        })

    with SEEDS_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SEEDS_COLUMNS)
        w.writeheader()
        w.writerows(seed_rows)
    with CITATIONS_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CITATIONS_COLUMNS)
        w.writeheader()
        w.writerows(cit_rows)
    print(f"Wrote {len(seed_rows)} seeds -> {SEEDS_CSV}")
    print(f"Wrote {len(cit_rows)} citations -> {CITATIONS_CSV}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", default="all", choices=["discover", "audit", "all"])
    args = parser.parse_args()
    if args.mode in ("discover", "all"):
        do_discover()
    if args.mode in ("audit", "all"):
        do_audit()


if __name__ == "__main__":
    main()
