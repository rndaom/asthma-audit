#!/usr/bin/env python3
"""Audit post-retraction downstream citations for the 48 non-seed preclinical retracted asthma papers."""

import csv
import json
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

REPO_ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = REPO_ROOT / "research" / "notices" / "downstream"
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
SCRATCH_DIR = BASE_DIR / "scratch" / "preclinical"
OUT_SEEDS = BASE_DIR / "downstream_preclinical_seeds.csv"
OUT_CITES = BASE_DIR / "downstream_preclinical_citations.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

INV_EXCL = {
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

CITES_COLUMNS = [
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


def http_get(url: str, timeout: int = 35, retries: int = 5) -> bytes:
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            last_err = e
            if isinstance(e, urllib.error.HTTPError) and e.code in (404, 400, 403, 410):
                raise
            if isinstance(e, urllib.error.HTTPError) and e.code == 429:
                wait = min(30.0, 2.5 * (2 ** attempt)) + random.uniform(0.5, 2.0)
            else:
                wait = 1.5 * (attempt + 1) + random.uniform(0.2, 0.8)
            time.sleep(wait)
    raise last_err


def load_seeds():
    with open(MASTER_CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [
        r
        for r in rows
        if r["source_file"] == "asthma-index.csv"
        and r["index_status"] == "Retracted publication"
        and r["asthma_relevance"] == "primary_asthma_preclinical"
        and (r["doi"] or "").strip().lower() not in INV_EXCL
    ]


def norm_doi(doi: str) -> str:
    d = (doi or "").strip()
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d, flags=re.I)
    return d.strip().lower()


def parse_notice_date(s: str):
    s = (s or "").strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return int(m.group(1)), int(m.group(2)), int(m.group(3)), s[:10]
    m = re.match(r"^(\d{4})-(\d{2})", s)
    if m:
        return int(m.group(1)), int(m.group(2)), 1, s[:7]
    m = re.match(r"^(\d{4})", s)
    if m:
        return int(m.group(1)), 1, 1, s[:4]
    return None, None, None, s


def resolve_seed_openalex(seed):
    cache_dir = SCRATCH_DIR / "openalex_seeds"
    cache_dir.mkdir(parents=True, exist_ok=True)
    sid = seed["source_row_id"]
    cache_file = cache_dir / f"{sid}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    doi = norm_doi(seed["doi"])
    pmid = (seed["pmid"] or "").strip()
    candidates = []
    if doi:
        candidates.append(f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi, safe='')}")
    if pmid:
        candidates.append(f"https://api.openalex.org/works/pmid:{pmid}")

    for url in candidates:
        try:
            data = http_get(url, timeout=25, retries=3)
            obj = json.loads(data.decode("utf-8"))
            if obj.get("id"):
                obj["_resolved_url"] = url
                cache_file.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
                time.sleep(0.15)
                return obj
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue
        except Exception:
            continue
    res = {"_missing": True, "_tried": candidates}
    cache_file.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    return res


def fetch_citing_works(sid: str, oa_work_id: str, from_year: int):
    cache_dir = SCRATCH_DIR / "openalex_cites"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{sid}.json"
    short_id = oa_work_id.rsplit("/", 1)[-1]
    base_url = (
        f"https://api.openalex.org/works?"
        f"filter=cites:{short_id},from_publication_date:{from_year}-01-01"
        f"&per-page=200"
        f"&select=id,doi,ids,title,publication_date,publication_year,type,primary_location,open_access,cited_by_count,biblio,abstract_inverted_index"
    )
    if cache_file.exists():
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        return data.get("results", []), data.get("query_url", base_url)

    all_results = []
    page = 1
    while page <= 5:
        url = f"{base_url}&page={page}"
        try:
            raw = http_get(url, timeout=35, retries=4)
            obj = json.loads(raw.decode("utf-8"))
            res = obj.get("results", [])
            all_results.extend(res)
            total = obj.get("meta", {}).get("count", 0)
            if len(all_results) >= total or not res:
                break
            page += 1
            time.sleep(0.2)
        except Exception as e:
            print(f"  WARN citing fetch {sid} page {page}: {e}")
            break
    cache_file.write_text(
        json.dumps({"query_url": base_url, "results": all_results}, ensure_ascii=False),
        encoding="utf-8",
    )
    return all_results, base_url


def fetch_pmc_xml(pmcid: str):
    if not pmcid:
        return ""
    pmcid = pmcid if pmcid.startswith("PMC") else f"PMC{pmcid}"
    cache_dir = SCRATCH_DIR / "pmc_xml"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{pmcid}.xml"
    if cache_file.exists():
        txt = cache_file.read_text(encoding="utf-8", errors="replace")
        return "" if txt.startswith("__ERR__") else txt
    pmc_num = pmcid.replace("PMC", "")
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmc_num}&retmode=xml"
    try:
        raw = http_get(url, timeout=45, retries=4)
        txt = raw.decode("utf-8", errors="replace")
        cache_file.write_text(txt, encoding="utf-8")
        time.sleep(1.0 + random.uniform(0.1, 0.5))
        return txt
    except Exception as e:
        cache_file.write_text(f"__ERR__:{e}", encoding="utf-8")
        return ""


def fetch_crossref_work(doi: str):
    d = norm_doi(doi)
    if not d:
        return None
    cache_dir = SCRATCH_DIR / "crossref"
    cache_dir.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", d)[:140]
    cache_file = cache_dir / f"{safe}.json"
    if cache_file.exists():
        try:
            obj = json.loads(cache_file.read_text(encoding="utf-8"))
            return None if obj.get("_error") else obj
        except Exception:
            return None
    url = f"https://api.crossref.org/works/{urllib.parse.quote(d, safe='')}"
    try:
        raw = http_get(url, timeout=25, retries=3)
        msg = json.loads(raw.decode("utf-8")).get("message", {})
        cache_file.write_text(json.dumps(msg, ensure_ascii=False), encoding="utf-8")
        time.sleep(0.15)
        return msg
    except Exception as e:
        cache_file.write_text(json.dumps({"_error": str(e)}), encoding="utf-8")
        return None


def elem_text(el) -> str:
    if el is None:
        return ""
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def extract_author_last(title_or_seed_info: str, crossref_seed_msg):
    if crossref_seed_msg:
        auths = crossref_seed_msg.get("author", [])
        if auths:
            fam = (auths[0].get("family") or "").strip()
            if len(fam) >= 3:
                return fam
    return ""


def search_pmc_citation_contexts(xml_text: str, seed_doi: str, seed_pmid: str, seed_title: str, first_author: str):
    """Return list of (locator, context_snippet) where seed is cited in PMC XML."""
    if not xml_text or "<article" not in xml_text:
        return [], False
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return [], False
    body = root.find(".//body")
    if body is None:
        return [], False  # front-only XML

    s_doi = norm_doi(seed_doi)
    s_pmid = (seed_pmid or "").strip()
    t_words = [w for w in re.findall(r"[a-z0-9]{4,}", (seed_title or "").lower()) if w not in {"with", "from", "that", "this", "into", "using", "through", "between", "effect", "effects", "asthma", "allergic", "mice", "mouse", "rats", "study", "model", "induced", "ovalbumin", "airway", "inflammation", "patients"}][:5]

    matched_ref_ids = set()
    ref_found = False
    for ref in root.findall(".//ref"):
        rid = ref.attrib.get("id", "")
        rtxt = elem_text(ref).lower()
        r_xml = ET.tostring(ref, encoding="unicode").lower()
        hit = False
        if s_doi and s_doi in r_xml:
            hit = True
        elif s_pmid and re.search(rf"\b{re.escape(s_pmid)}\b", r_xml):
            hit = True
        elif len(t_words) >= 3 and sum(1 for w in t_words if w in rtxt) >= 3:
            if not first_author or first_author.lower() in rtxt:
                hit = True
        if hit:
            ref_found = True
            if rid:
                matched_ref_ids.add(rid)

    contexts = []
    if matched_ref_ids:
        for sec in body.findall(".//sec"):
            sec_title = elem_text(sec.find("title")) or "body"
            for p in sec.findall("p"):
                # check xref rid
                hit_xref = False
                for xr in p.findall(".//xref"):
                    if xr.attrib.get("ref-type") == "bibr" and xr.attrib.get("rid") in matched_ref_ids:
                        hit_xref = True
                        break
                if hit_xref:
                    ptxt = elem_text(p)
                    contexts.append((f"sec:{sec_title[:55]}", ptxt))
        # Also check table cells (for quantitative pooling / meta-analysis / review tables!)
        for tw in body.findall(".//table-wrap"):
            tw_lbl = elem_text(tw.find("label")) or "table"
            tw_cap = elem_text(tw.find("caption"))[:60]
            for tr in tw.findall(".//tr"):
                hit_xref = any(
                    xr.attrib.get("ref-type") == "bibr" and xr.attrib.get("rid") in matched_ref_ids
                    for xr in tr.findall(".//xref")
                )
                if hit_xref:
                    contexts.append((f"{tw_lbl} ({tw_cap})", elem_text(tr)))
        # Top-level paragraphs not inside sec
        for p in body.findall("p"):
            hit_xref = any(
                xr.attrib.get("ref-type") == "bibr" and xr.attrib.get("rid") in matched_ref_ids
                for xr in p.findall(".//xref")
            )
            if hit_xref:
                contexts.append(("body:p", elem_text(p)))
    return contexts, ref_found


def classify_contexts(contexts, is_sr_meta: bool, ref_found_in_pmc: bool, ref_found_in_cr: bool, has_pmc_body: bool):
    if not contexts:
        if ref_found_in_pmc or ref_found_in_cr:
            return "reference_only", "Bibliography/reference list", "Cited in reference list; no in-text citation sentence parsed." if has_pmc_body else "Confirmed in Crossref/publisher reference array; full body text not publicly available."
        return "index_only", "OpenAlex citation edge only", "OpenAlex reports citation edge; reference could not be verified in PMC full text or Crossref reference array."

    joined = " | ".join(c[1] for c in contexts)
    jl = joined.lower()
    loc_summary = "; ".join(dict.fromkeys(c[0] for c in contexts[:3]))

    # Check critical mention first
    if re.search(r"\b(retract(ed|ion)?|withdrawn|expression of concern|removed from|excluded.*retract|flagged.*retract|previously retracted|later retracted|subsequently retracted|data fabrication|misconduct|erratum)\b", jl):
        return "critical_mention", loc_summary, joined[:360]

    # Check quantitative pooling in SR/meta or table
    if is_sr_meta and any(c[0].lower().startswith("table") for c in contexts):
        return "quantitatively_pooled", loc_summary, joined[:360]
    if is_sr_meta and re.search(r"\b(pooled|meta-analys|forest plot|fixed-effect|random-effect|weighted mean|smd|odds ratio|hazard ratio|effect size|included studies|extracted data)\b", jl):
        return "quantitatively_pooled", loc_summary, joined[:360]

    # Check methods only
    if all("method" in c[0].lower() or "material" in c[0].lower() for c in contexts) and not re.search(r"\b(showed|demonstrated|found|reported|alleviat|attenuat|inhibit|reduc|suppressed|promot|improv)\b", jl):
        return "methods_only", loc_summary, joined[:360]

    # Default in-text scientific mention -> supporting_text
    return "supporting_text", loc_summary, joined[:360]


def is_systematic_review_or_meta_title(title: str, wtype: str) -> bool:
    tl = (title or "").lower()
    if re.search(r"\b(meta-analysis|meta analysis|systematic review|network meta|umbrella review|cochrane)\b", tl):
        return True
    return False


def fetch_s2_citations(sid: str, doi: str, pmid: str):
    cache_dir = SCRATCH_DIR / "s2_cites"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{sid}.json"
    if cache_file.exists():
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        return data.get("results", []), data.get("query_url", ""), data.get("total_citations", 0)

    pid = f"DOI:{norm_doi(doi)}" if norm_doi(doi) else (f"PMID:{pmid}" if pmid else "")
    if not pid:
        return [], "", 0
    fields = "citingPaper.paperId,citingPaper.externalIds,citingPaper.title,citingPaper.venue,citingPaper.year,citingPaper.publicationDate,citingPaper.publicationTypes,citingPaper.openAccessPdf"
    base_url = f"https://api.semanticscholar.org/graph/v1/paper/{urllib.parse.quote(pid, safe=':')}/citations?fields={fields}&limit=1000"
    results = []
    offset = 0
    total_all = 0
    while offset < 3000:
        url = f"{base_url}&offset={offset}"
        try:
            raw = http_get(url, timeout=35, retries=4)
            obj = json.loads(raw.decode("utf-8"))
            batch = obj.get("data", [])
            for item in batch:
                cp = item.get("citingPaper") or {}
                ext = cp.get("externalIds") or {}
                c_doi = norm_doi(ext.get("DOI") or "")
                c_pmid = str(ext.get("PubMed") or "").strip()
                c_pmcid = str(ext.get("PubMedCentral") or "").strip()
                if c_pmcid and not c_pmcid.startswith("PMC"):
                    c_pmcid = f"PMC{c_pmcid}"
                oap = cp.get("openAccessPdf") or {}
                ptypes = cp.get("publicationTypes") or []
                results.append(
                    {
                        "id": f"S2:{cp.get('paperId','')}",
                        "doi": f"https://doi.org/{c_doi}" if c_doi else "",
                        "ids": {
                            "doi": f"https://doi.org/{c_doi}" if c_doi else "",
                            "pmid": f"https://pubmed.ncbi.nlm.nih.gov/{c_pmid}" if c_pmid else "",
                            "pmcid": f"https://www.ncbi.nlm.nih.gov/pmc/articles/{c_pmcid}" if c_pmcid else "",
                        },
                        "title": cp.get("title") or "",
                        "publication_date": cp.get("publicationDate") or (str(cp.get("year")) if cp.get("year") else ""),
                        "publication_year": cp.get("year"),
                        "type": ",".join(ptypes) if ptypes else "article",
                        "primary_location": {
                            "source": {"display_name": cp.get("venue") or ""},
                            "landing_page_url": oap.get("url") or "",
                        },
                        "open_access": {
                            "is_oa": bool(oap.get("url") or c_pmcid),
                            "oa_url": oap.get("url") or "",
                        },
                        "_source_api": "semantic_scholar",
                    }
                )
            total_all = len(results)
            if "next" not in obj or not batch:
                break
            offset = obj["next"]
            time.sleep(1.0)
        except Exception as e:
            print(f"  WARN S2 {sid} offset={offset}: {e}")
            break
    cache_file.write_text(
        json.dumps({"query_url": base_url, "total_citations": total_all, "results": results}, ensure_ascii=False),
        encoding="utf-8",
    )
    time.sleep(1.0)
    return results, base_url, total_all


def fetch_pubmed_citedin(sid: str, pmid: str):
    if not pmid:
        return [], ""
    cache_dir = SCRATCH_DIR / "pubmed_citedin"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{sid}.json"
    if cache_file.exists():
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        return data.get("results", []), data.get("query_url", "")

    elink_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&db=pubmed&linkname=pubmed_pubmed_citedin&id={pmid}&retmode=json"
    cited_pmids = []
    try:
        raw = http_get(elink_url, timeout=30, retries=4)
        payload = json.loads(raw.decode("utf-8"))
        for ls in payload.get("linksets", []):
            for lsd in ls.get("linksetdbs", []):
                if lsd.get("linkname") == "pubmed_pubmed_citedin":
                    cited_pmids.extend(str(x) for x in lsd.get("links", []))
        time.sleep(0.6)
    except Exception as e:
        print(f"  WARN elink citedin {sid}: {e}")

    cited_pmids = sorted(set(cited_pmids))
    results = []
    for start in range(0, len(cited_pmids), 100):
        batch = cited_pmids[start : start + 100]
        ef_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={','.join(batch)}&retmode=xml"
        try:
            raw = http_get(ef_url, timeout=60, retries=4)
            root = ET.fromstring(raw)
            for art in root.findall(".//PubmedArticle"):
                cp = elem_text(art.find(".//MedlineCitation/PMID"))
                if not cp:
                    continue
                ids = {}
                for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
                    it = aid.attrib.get("IdType", "")
                    if it:
                        ids[it] = elem_text(aid)
                c_doi = norm_doi(ids.get("doi", ""))
                c_pmcid = ids.get("pmc", "")
                if c_pmcid and not c_pmcid.startswith("PMC"):
                    c_pmcid = f"PMC{c_pmcid}"
                title = elem_text(art.find(".//Article/ArticleTitle"))
                journal = elem_text(art.find(".//Journal/Title"))
                y = elem_text(art.find(".//JournalIssue/PubDate/Year"))
                m = elem_text(art.find(".//JournalIssue/PubDate/Month"))
                d = elem_text(art.find(".//JournalIssue/PubDate/Day"))
                mmap = {"Jan":"01","Feb":"02","Mar":"03","Apr":"04","May":"05","Jun":"06","Jul":"07","Aug":"08","Sep":"09","Oct":"10","Nov":"11","Dec":"12"}
                mn = mmap.get(m[:3], m) if m else ""
                pdate = y
                cyear = int(y) if y.isdigit() else None
                if y and mn.isdigit():
                    pdate = f"{y}-{mn.zfill(2)}"
                    if d.isdigit():
                        pdate = f"{pdate}-{d.zfill(2)}"
                ptypes = [elem_text(pt) for pt in art.findall(".//PublicationTypeList/PublicationType")]
                results.append(
                    {
                        "id": f"PMID:{cp}",
                        "doi": f"https://doi.org/{c_doi}" if c_doi else "",
                        "ids": {
                            "doi": f"https://doi.org/{c_doi}" if c_doi else "",
                            "pmid": f"https://pubmed.ncbi.nlm.nih.gov/{cp}",
                            "pmcid": f"https://www.ncbi.nlm.nih.gov/pmc/articles/{c_pmcid}" if c_pmcid else "",
                        },
                        "title": title,
                        "publication_date": pdate,
                        "publication_year": cyear,
                        "type": ",".join(ptypes) if ptypes else "article",
                        "primary_location": {"source": {"display_name": journal}, "landing_page_url": ""},
                        "open_access": {"is_oa": bool(c_pmcid), "oa_url": ""},
                        "_source_api": "pubmed_citedin",
                    }
                )
            time.sleep(0.8)
        except Exception as e:
            print(f"  WARN efetch citedin {sid} start={start}: {e}")
    cache_file.write_text(
        json.dumps({"query_url": elink_url, "results": results}, ensure_ascii=False),
        encoding="utf-8",
    )
    return results, elink_url


def dedup_citing_works(works):
    seen_doi = set()
    seen_pmid = set()
    seen_title = set()
    out = []
    for w in works:
        ids = w.get("ids") or {}
        d = norm_doi(w.get("doi") or ids.get("doi") or "")
        p = (ids.get("pmid") or "").replace("https://pubmed.ncbi.nlm.nih.gov/", "").strip("/")
        t = re.sub(r"[^a-z0-9]", "", (w.get("title") or "").lower())[:80]
        if d and d in seen_doi:
            continue
        if p and p in seen_pmid:
            continue
        if not d and not p and t and t in seen_title:
            continue
        if d:
            seen_doi.add(d)
        if p:
            seen_pmid.add(p)
        if t:
            seen_title.add(t)
        out.append(w)
    return out


def main():
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    seeds = load_seeds()
    print(f"Loaded {len(seeds)} preclinical retracted seeds")

    FALLBACK_NEEDED = {"IDX-039", "IDX-095", "IDX-144", "IDX-145", "IDX-149", "IDX-150", "IDX-151", "IDX-152", "IDX-153", "IDX-154"}

    # Step 1: Load cached OpenAlex seeds/cites + fetch fallback S2/PubMed citedin ONLY for the 10 seeds needing it
    seed_oa_map = {}
    all_raw_cites = []
    for s in seeds:
        sid = s["source_row_id"]
        ny, nm, nd, ndate = parse_notice_date(s["notice_date"])
        oa_file = SCRATCH_DIR / "openalex_seeds" / f"{sid}.json"
        oa = json.loads(oa_file.read_text(encoding="utf-8")) if oa_file.exists() else {"_missing": True}
        seed_oa_map[sid] = oa

        cites = []
        qurl = ""
        if sid in FALLBACK_NEEDED:
            s2_cites, s2_url, s2_total = fetch_s2_citations(sid, s["doi"], s["pmid"])
            pm_cites, pm_url = fetch_pubmed_citedin(sid, s["pmid"])
            cites = dedup_citing_works(pm_cites + s2_cites)
            qurl = ";".join(u for u in (pm_url, s2_url) if u)
            if oa.get("_missing"):
                oa["cited_by_count"] = max(s2_total, len(cites))
                seed_oa_map[sid] = oa
        else:
            cf = SCRATCH_DIR / "openalex_cites" / f"{sid}.json"
            if cf.exists():
                cdata = json.loads(cf.read_text(encoding="utf-8"))
                cites = cdata.get("results", [])
                qurl = cdata.get("query_url", "")

        # Filter to strict_post_year or same_year_post_notice
        post_cites = []
        for cw in cites:
            cpub = (cw.get("publication_date") or "").strip()
            cyear = cw.get("publication_year")
            if not cyear and cpub[:4].isdigit():
                cyear = int(cpub[:4])
            if not cyear or not ny:
                continue
            if cyear > ny:
                timing = "strict_post_year"
            elif cyear == ny:
                if len(cpub) >= 10 and len(ndate) >= 10:
                    if cpub[:10] > ndate[:10]:
                        timing = "same_year_post_notice"
                    else:
                        continue
                elif len(cpub) >= 7 and len(ndate) >= 7:
                    if cpub[:7] > ndate[:7]:
                        timing = "same_year_post_notice"
                    else:
                        continue
                else:
                    continue
            else:
                continue
            post_cites.append((cw, timing, qurl))
        all_raw_cites.append((s, oa, post_cites, qurl))
        src_lbl = "S2+PubMed" if sid in FALLBACK_NEEDED else "OpenAlex"
        print(f"  {sid} ({s['year']}, notice {ndate}, {src_lbl}): total={oa.get('cited_by_count',0)}, post_retraction={len(post_cites)}")

    total_post = sum(len(x[2]) for x in all_raw_cites)
    print(f"\nTOTAL post-retraction citations across {len(seeds)} seeds: {total_post}")

    # Step 2: Dispose every post-retraction citation (PMC XML -> Crossref ref check)
    # Build citation CSV and seed summary CSV
    seed_rows_out = []
    cite_rows_out = []
    cid_counter = 1

    # Cache seed Crossref metadata for first-author matching
    seed_cr_cache = {}
    for s, oa, post_cites, qurl in all_raw_cites:
        if post_cites and s["doi"]:
            seed_cr_cache[s["source_row_id"]] = fetch_crossref_work(s["doi"])

    # Index counts per seed
    counts_by_seed = {}
    for s, oa, post_cites, qurl in all_raw_cites:
        sid = s["source_row_id"]
        c_counter = Counter()
        first_author = extract_author_last(s["title"], seed_cr_cache.get(sid))
        s_doi = norm_doi(s["doi"])
        s_pmid = (s["pmid"] or "").strip()

        for cw, timing, cqurl in post_cites:
            ids = cw.get("ids") or {}
            c_doi = norm_doi(cw.get("doi") or ids.get("doi") or "")
            c_pmid = (ids.get("pmid") or "").replace("https://pubmed.ncbi.nlm.nih.gov/", "").strip("/")
            c_pmcid = (ids.get("pmcid") or "").replace("https://www.ncbi.nlm.nih.gov/pmc/articles/", "").strip("/")
            if c_pmcid and not c_pmcid.startswith("PMC"):
                m = re.search(r"(PMC\d+)", c_pmcid)
                c_pmcid = m.group(1) if m else ""

            c_title = (cw.get("title") or "").strip()
            pl = cw.get("primary_location") or {}
            src = pl.get("source") or {}
            c_journal = (src.get("display_name") or "").strip()
            c_pub_date = (cw.get("publication_date") or str(cw.get("publication_year") or "")).strip()
            c_type = (cw.get("type") or "").strip()
            is_sr = is_systematic_review_or_meta_title(c_title, c_type)
            oa_info = cw.get("open_access") or {}
            oa_url = (oa_info.get("oa_url") or pl.get("landing_page_url") or "").strip()

            methods_tried = ["openalex_cites"]
            access_limit = ""
            has_pmc_body = False
            contexts = []
            ref_found_pmc = False
            ref_found_cr = False

            if c_pmcid:
                methods_tried.append(f"pmc_xml:{c_pmcid}")
                xml_txt = fetch_pmc_xml(c_pmcid)
                if xml_txt and "<body" in xml_txt:
                    has_pmc_body = True
                    contexts, ref_found_pmc = search_pmc_citation_contexts(
                        xml_txt, s_doi, s_pmid, s["title"], first_author
                    )
                else:
                    access_limit = f"{c_pmcid} has no full <body> in PMC OA XML deposit."

            if not contexts and not ref_found_pmc and c_doi:
                methods_tried.append(f"crossref_ref:{c_doi}")
                cr_msg = fetch_crossref_work(c_doi)
                if cr_msg and cr_msg.get("reference"):
                    for ref in cr_msg["reference"]:
                        r_doi = norm_doi(ref.get("DOI") or "")
                        r_unstr = (ref.get("unstructured") or "").lower()
                        if (s_doi and r_doi == s_doi) or (s_doi and s_doi in r_unstr):
                            ref_found_cr = True
                            break
                        if s_pmid and re.search(rf"\b{re.escape(s_pmid)}\b", r_unstr):
                            ref_found_cr = True
                            break
                elif not has_pmc_body:
                    if not access_limit:
                        access_limit = (
                            "No PMC OA XML; Crossref deposit has no reference array."
                            if oa_info.get("is_oa")
                            else "Paywalled/non-PMC article; Crossref deposit has no reference array."
                        )

            if not contexts and ref_found_pmc and not access_limit:
                access_limit = "Reference confirmed in PMC XML <ref-list>; no inline <xref ref-type='bibr'> matched in <body>."
            elif not contexts and ref_found_cr and not access_limit:
                access_limit = "Confirmed in Crossref reference array; full body text not retrieved from paywalled/non-PMC publisher."
            elif not contexts and not ref_found_pmc and not ref_found_cr and not access_limit:
                access_limit = "No PMC body match and no matching DOI in Crossref reference array."

            cls, ev_loc, ev_quote = classify_contexts(
                contexts, is_sr, ref_found_pmc, ref_found_cr, has_pmc_body
            )
            c_counter[cls] += 1

            ev_url = (
                f"https://pmc.ncbi.nlm.nih.gov/articles/{c_pmcid}/"
                if c_pmcid
                else (f"https://doi.org/{c_doi}" if c_doi else oa_url)
            )
            quant_impact = ""
            if cls == "quantitatively_pooled":
                quant_impact = "Retracted study appears in SR/meta-analysis table or pooled synthesis; verify sensitivity analysis."
            elif cls == "supporting_text" and is_sr:
                quant_impact = "Cited in review text; verify whether included in quantitative synthesis."
            elif cls == "critical_mention":
                quant_impact = "None (explicitly notes retraction/concern)."

            cite_rows_out.append(
                {
                    "citation_id": f"PREC-{cid_counter:04d}",
                    "seed_source_row_id": sid,
                    "seed_doi": s["doi"],
                    "seed_pmid": s["pmid"],
                    "retraction_notice_date": s["notice_date"],
                    "retraction_notice_url": s["linked_notice_or_target_url"],
                    "citing_openalex_id": cw.get("id", ""),
                    "citing_doi": c_doi,
                    "citing_pmid": c_pmid,
                    "citing_pmcid": c_pmcid,
                    "citing_title": c_title,
                    "citing_journal": c_journal,
                    "citing_pub_date": c_pub_date,
                    "citing_type": c_type,
                    "is_systematic_review_or_meta": "yes" if is_sr else "no",
                    "citation_timing": timing,
                    "classification": cls,
                    "evidence_url": ev_url,
                    "evidence_locator": ev_loc,
                    "evidence_quote_or_summary": ev_quote,
                    "quant_pooling_impact": quant_impact,
                    "access_methods_tried": ";".join(methods_tried),
                    "access_limit_detail": access_limit,
                    "checked_date": CHECKED_DATE,
                    "query_url": cqurl,
                }
            )
            cid_counter += 1
        counts_by_seed[sid] = (len(post_cites), c_counter, qurl)

    for s in seeds:
        sid = s["source_row_id"]
        oa = seed_oa_map.get(sid, {})
        found_n, cc, qurl = counts_by_seed.get(sid, (0, Counter(), ""))
        caveat = ""
        if sid in FALLBACK_NEEDED:
            caveat = "2026-12-28 OpenAlex anonymous daily-quota HTTP 429; citing works retrieved via PubMed elink (pubmed_pubmed_citedin) + Semantic Scholar."
            if sid in ("IDX-039", "IDX-144"):
                caveat += " Semantic Scholar offset=0 also returned HTTP 429; PubMed elink coverage only."
        if oa.get("_missing") and sid not in FALLBACK_NEEDED:
            caveat = "Seed DOI/PMID not resolved in OpenAlex."
        if found_n == 0:
            caveat = (caveat + " Zero post-retraction citations found.").strip()
        seed_rows_out.append(
            {
                "seed_source_row_id": sid,
                "seed_doi": s["doi"],
                "seed_pmid": s["pmid"],
                "seed_title": s["title"],
                "seed_journal": s["journal"],
                "seed_year": s["year"],
                "retraction_notice_date": s["notice_date"],
                "retraction_notice_url": s["linked_notice_or_target_url"],
                "asthma_relevance": s["asthma_relevance"],
                "reason_category": s["reason_category"],
                "openalex_work_id": oa.get("id", ""),
                "openalex_query_url": qurl,
                "total_citations_all_time": oa.get("cited_by_count", 0) if not oa.get("_missing") else 0,
                "post_retraction_citations_found": found_n,
                "post_retraction_checked": found_n,
                "quantitatively_pooled_n": cc["quantitatively_pooled"],
                "supporting_text_n": cc["supporting_text"],
                "critical_mention_n": cc["critical_mention"],
                "methods_only_n": cc["methods_only"],
                "reference_only_n": cc["reference_only"],
                "index_only_n": cc["index_only"],
                "link_disputed_n": cc["link_disputed"],
                "caveats_or_limits": caveat,
                "checked_date": CHECKED_DATE,
            }
        )

    with open(OUT_SEEDS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SEEDS_COLUMNS)
        w.writeheader()
        w.writerows(seed_rows_out)

    with open(OUT_CITES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CITES_COLUMNS)
        w.writeheader()
        w.writerows(cite_rows_out)

    total_cls = Counter(r["classification"] for r in cite_rows_out)
    print(f"\nWrote {len(seed_rows_out)} seeds -> {OUT_SEEDS}")
    print(f"Wrote {len(cite_rows_out)} citations -> {OUT_CITES}")
    print("CLASSIFICATION BREAKDOWN:", dict(total_cls))


if __name__ == "__main__":
    main()
