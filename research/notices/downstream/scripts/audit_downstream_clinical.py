#!/usr/bin/env python3
"""Downstream citation audit for the 37 non-seed primary_asthma_clinical retracted papers."""

import argparse
import csv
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
SCRATCH = OUT_DIR / "scratch" / "clinical"
SEEDS_CSV = OUT_DIR / "downstream_clinical_seeds.csv"
CITES_CSV = OUT_DIR / "downstream_clinical_citations.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

EXCLUDED_SEED_DOIS = {
    "10.1186/2045-7022-1-9",
    "10.1186/2193-1801-2-278",
    "10.1073/pnas.1014792108",
    "10.1038/s41598-017-07882-6",
    "10.1042/bsr20190397",
}

SEED_COLS = [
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

CITE_COLS = [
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


def http_get(url: str, timeout: int = 30) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, f"ERROR: {e}"


def load_seeds() -> list[dict]:
    with MASTER_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [
        r for r in rows
        if r["source_file"].endswith("asthma-index.csv")
        and r["index_status"] == "Retracted publication"
        and r["asthma_relevance"] == "primary_asthma_clinical"
        and r["doi"].strip().lower() not in EXCLUDED_SEED_DOIS
    ]


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", s)


def resolve_openalex_seed(seed: dict) -> tuple[dict, str]:
    rid = seed["source_row_id"]
    cache = SCRATCH / f"oa_seed_{rid}.json"
    if cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        return d.get("work", {}), d.get("query_url", "")

    doi = seed["doi"].strip()
    pmid = seed["pmid"].strip()
    candidates = []
    if doi:
        candidates.append(f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi, safe='')}")
    if pmid:
        candidates.append(f"https://api.openalex.org/works/pmid:{pmid}")

    work = {}
    used_url = candidates[0] if candidates else ""
    for url in candidates:
        used_url = url
        code, body = http_get(url)
        if code == 200:
            try:
                work = json.loads(body)
                break
            except Exception:
                pass
        time.sleep(0.12)

    cache.write_text(json.dumps({"query_url": used_url, "work": work}, ensure_ascii=False), encoding="utf-8")
    return work, used_url


def fetch_citing_works_opencitations(rid: str, doi: str, from_year: int) -> tuple[list[dict], str]:
    """Fallback citation discovery using OpenCitations v2 + Crossref metadata + PubMed ID lookup."""
    cache = SCRATCH / f"cites_{rid}.json"
    oc_url = f"https://api.opencitations.net/index/v2/citations/doi:{urllib.parse.quote(doi.strip(), safe='')}"
    code, body = http_get(oc_url, timeout=40)
    if code != 200:
        print(f"  [oc_v2 {rid}] HTTP {code}", flush=True)
        return [], oc_url
    try:
        items = json.loads(body)
    except Exception:
        return [], oc_url

    # Filter post-retraction by creation year >= from_year
    citing_dois = []
    seen = set()
    for it in items:
        creation = str(it.get("creation") or "").strip()
        cy = extract_year(creation)
        if cy is None or cy < from_year:
            continue
        raw_citing = str(it.get("citing") or "")
        m_doi = re.search(r"doi:(\S+)", raw_citing, re.I)
        if not m_doi:
            continue
        cdoi = m_doi.group(1).lower().strip()
        if cdoi in seen:
            continue
        seen.add(cdoi)
        citing_dois.append((cdoi, creation))

    print(f"  [oc_v2 {rid}] {len(items)} total -> {len(citing_dois)} citing DOIs >= {from_year}", flush=True)
    # Also resolve metadata via PubMed esearch?term=<doi>[doi] or Crossref
    results = []
    for cdoi, creation in citing_dois:
        cr_url = f"https://api.crossref.org/works/{urllib.parse.quote(cdoi, safe='')}"
        title, journal, pub_date, ptype = "", "", creation, "article"
        cr_code, cr_body = http_get(cr_url, timeout=20)
        if cr_code == 200:
            try:
                msg = json.loads(cr_body).get("message", {})
                title = (msg.get("title") or [""])[0]
                journal = (msg.get("container-title") or [""])[0]
                ptype = msg.get("type") or "article"
                dp = (msg.get("published") or msg.get("issued") or msg.get("created") or {}).get("date-parts", [[]])[0]
                if len(dp) >= 3:
                    pub_date = f"{dp[0]}-{int(dp[1]):02d}-{int(dp[2]):02d}"
                elif len(dp) == 2:
                    pub_date = f"{dp[0]}-{int(dp[1]):02d}"
                elif len(dp) == 1:
                    pub_date = str(dp[0])
                # Cache Crossref reference list immediately so --inspect skips re-fetching!
                refs = msg.get("reference") or []
                (SCRATCH / f"cr_{safe_name(cdoi)}.json").write_text(json.dumps(refs, ensure_ascii=False), encoding="utf-8")
            except Exception:
                pass
        # Fast PMID/PMCID lookup via PubMed esearch/esummary? Skip per-DOI to save calls; do batch later.
        results.append({
            "id": f"https://doi.org/{cdoi}",
            "doi": f"https://doi.org/{cdoi}",
            "ids": {"pmid": "", "pmcid": ""},
            "title": title,
            "primary_location": {"source": {"display_name": journal}},
            "publication_date": pub_date,
            "publication_year": extract_year(pub_date),
            "type": ptype,
            "open_access": {"oa_url": ""},
        })
        time.sleep(0.08)

    # Merge any already-cached PubMed elink results for the same seed (preferring richer PMID/PMCID)
    if cache.exists():
        old = json.loads(cache.read_text(encoding="utf-8")).get("results", [])
        by_doi = {strip_doi(r.get("doi", "")): r for r in results if strip_doi(r.get("doi", ""))}
        for r in old:
            d = strip_doi(r.get("doi", ""))
            if d and d in by_doi:
                if not (by_doi[d].get("ids") or {}).get("pmid"):
                    by_doi[d]["ids"]["pmid"] = (r.get("ids") or {}).get("pmid", "")
                if not (by_doi[d].get("ids") or {}).get("pmcid"):
                    by_doi[d]["ids"]["pmcid"] = (r.get("ids") or {}).get("pmcid", "")
            elif d:
                by_doi[d] = r
        results = list(by_doi.values())

    cache.write_text(
        json.dumps({"query_url": oc_url, "source": "opencitations_v2+pubmed_elink", "results": results}, ensure_ascii=False),
        encoding="utf-8",
    )
    return results, oc_url


def fetch_citing_works_pubmed_elink(rid: str, pmid: str, from_year: int) -> tuple[list[dict], str]:
    """Fallback citation discovery using PubMed elink (pubmed_pubmed_citedin) + efetch metadata."""
    cache = SCRATCH / f"cites_{rid}.json"
    if cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        return d.get("results", []), d.get("query_url", "")

    elink_url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi"
        f"?dbfrom=pubmed&linkname=pubmed_pubmed_citedin&id={pmid}&retmode=json"
    )
    code, body = http_get(elink_url, timeout=30)
    if code != 200:
        print(f"  [elink {rid}] HTTP {code}", flush=True)
        return [], elink_url
    try:
        data = json.loads(body)
        linksets = data.get("linksets", [])
        cited_pmids = []
        for ls in linksets:
            for ldb in ls.get("linksetdbs", []):
                if ldb.get("linkname") == "pubmed_pubmed_citedin":
                    cited_pmids.extend(str(x) for x in ldb.get("links", []))
    except Exception:
        return [], elink_url

    cited_pmids = sorted(set(cited_pmids))
    print(f"  [elink {rid}] found {len(cited_pmids)} all-time citing PMIDs", flush=True)
    time.sleep(0.35)

    results = []
    for i in range(0, len(cited_pmids), 100):
        chunk = cited_pmids[i : i + 100]
        ef_url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            f"?db=pubmed&retmode=xml&id={','.join(chunk)}"
        )
        ec, ebody = http_get(ef_url, timeout=45)
        if ec == 200 and ebody.strip().startswith("<"):
            try:
                root = ET.fromstring(ebody)
                for art in root.findall(".//PubmedArticle"):
                    cp_el = art.find("./MedlineCitation/PMID")
                    if cp_el is None or not cp_el.text:
                        continue
                    cp = cp_el.text.strip()
                    doi, pmcid = "", ""
                    for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
                        t = aid.attrib.get("IdType", "")
                        if t == "doi" and not doi and aid.text:
                            doi = aid.text.strip()
                        elif t == "pmc" and not pmcid and aid.text:
                            pmcid = normalize_pmcid(aid.text)
                    title = text_of(art.find("./MedlineCitation/Article/ArticleTitle"))
                    journal = text_of(art.find("./MedlineCitation/Article/Journal/Title"))
                    pub_date = ""
                    ad = art.find("./MedlineCitation/Article/ArticleDate[@DateType='Electronic']")
                    if ad is not None:
                        y, m, d = text_of(ad.find("Year")), text_of(ad.find("Month")), text_of(ad.find("Day"))
                        if y:
                            pub_date = f"{y}-{int(m):02d}-{int(d):02d}" if (m and d) else y
                    if not pub_date:
                        pd = art.find("./MedlineCitation/Article/Journal/JournalIssue/PubDate")
                        if pd is not None:
                            y = text_of(pd.find("Year"))
                            ml = text_of(pd.find("MedlineDate"))
                            pub_date = y or ml[:4]
                    pub_y = extract_year(pub_date)
                    if pub_y is None or pub_y < from_year:
                        continue
                    ptypes = [text_of(pt) for pt in art.findall("./MedlineCitation/Article/PublicationTypeList/PublicationType")]
                    results.append({
                        "id": f"https://pubmed.ncbi.nlm.nih.gov/{cp}",
                        "doi": f"https://doi.org/{doi}" if doi else "",
                        "ids": {
                            "pmid": f"https://pubmed.ncbi.nlm.nih.gov/{cp}",
                            "pmcid": f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}/" if pmcid else "",
                        },
                        "title": title,
                        "primary_location": {"source": {"display_name": journal}},
                        "publication_date": pub_date,
                        "publication_year": pub_y,
                        "type": "; ".join(ptypes[:2]) if ptypes else "article",
                        "open_access": {"oa_url": f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else ""},
                    })
            except Exception as e:
                print(f"  [elink parse {rid}] err: {e}", flush=True)
        time.sleep(0.4)

    cache.write_text(json.dumps({"query_url": elink_url, "source": "pubmed_elink", "results": results}, ensure_ascii=False), encoding="utf-8")
    return results, elink_url


def fetch_citing_works(rid: str, oa_short_id: str, from_date: str, pmid: str = "") -> tuple[list[dict], str]:
    cache = SCRATCH / f"cites_{rid}.json"
    if cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        return d.get("results", []), d.get("query_url", "")

    # Skip OpenAlex when rate-limited and use PubMed elink directly
    from_year = extract_year(from_date) or 2000
    if pmid:
        return fetch_citing_works_pubmed_elink(rid, pmid, from_year)

    base_q = f"https://api.openalex.org/works?filter=cites:{oa_short_id},from_publication_date:{from_date}&per-page=200"
    results = []
    page = 1
    ok = True
    while page <= 10:
        url = f"{base_q}&page={page}"
        code, body = http_get(url, timeout=40)
        if code != 200:
            print(f"  [cites {rid} p{page}] HTTP {code}", flush=True)
            ok = False
            break
        data = json.loads(body)
        batch = data.get("results", [])
        results.extend(batch)
        total = data.get("meta", {}).get("count", 0)
        if len(results) >= total or not batch:
            break
        page += 1
        time.sleep(0.5)

    if ok:
        cache.write_text(json.dumps({"query_url": base_q, "results": results}, ensure_ascii=False), encoding="utf-8")
    return results, base_q


def extract_year(date_str: str) -> int | None:
    m = re.match(r"^(\d{4})", (date_str or "").strip())
    return int(m.group(1)) if m else None


def is_post_retraction(pub_date: str, notice_date: str) -> tuple[bool, str]:
    """Return (keep, timing_label). Strict post-year or same-year strictly after exact notice date."""
    pub_y = extract_year(pub_date)
    not_y = extract_year(notice_date)
    if pub_y is None or not_y is None:
        return False, ""
    if pub_y > not_y:
        return True, "strict_post_year"
    if pub_y == not_y and re.match(r"^\d{4}-\d{2}-\d{2}$", notice_date.strip()) and re.match(r"^\d{4}-\d{2}-\d{2}$", (pub_date or "").strip()):
        if pub_date.strip() > notice_date.strip():
            return True, "same_year_post_notice"
    if pub_y == not_y and re.match(r"^\d{4}-\d{2}$", notice_date.strip()) and re.match(r"^\d{4}-\d{2}-\d{2}$", (pub_date or "").strip()):
        if pub_date.strip()[:7] > notice_date.strip():
            return True, "same_year_post_notice"
    return False, ""


def cmd_discover():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    seeds = load_seeds()
    print(f"Loaded {len(seeds)} non-seed clinical retracted papers.", flush=True)

    discovered = []
    total_post = 0
    for s in seeds:
        rid = s["source_row_id"]
        work, qurl = resolve_openalex_seed(s)
        oa_id = work.get("id", "")
        oa_short = oa_id.rsplit("/", 1)[-1] if oa_id else ""
        cited_by_count = work.get("cited_by_count", 0)
        ndate = s["notice_date"].strip()
        nyear = extract_year(ndate)

        post_items = []
        cites_qurl = ""
        if oa_short and nyear:
            from_date = f"{nyear}-01-01"
            raw_cites, cites_qurl = fetch_citing_works(rid, oa_short, from_date, pmid=s["pmid"].strip())
            for c in raw_cites:
                cdate = c.get("publication_date") or str(c.get("publication_year") or "")
                keep, timing = is_post_retraction(cdate, ndate)
                if keep:
                    post_items.append({
                        "oa_id": c.get("id", ""),
                        "doi": (c.get("doi") or "").replace("https://doi.org/", "").strip(),
                        "pmid": ((c.get("ids") or {}).get("pmid") or "").replace("https://pubmed.ncbi.nlm.nih.gov/", "").strip(),
                        "pmcid": ((c.get("ids") or {}).get("pmcid") or "").replace("https://www.ncbi.nlm.nih.gov/pmc/articles/", "").strip("/"),
                        "title": c.get("title") or "",
                        "journal": (((c.get("primary_location") or {}).get("source") or {}).get("display_name")) or "",
                        "pub_date": cdate,
                        "type": c.get("type") or "",
                        "oa_url": (c.get("open_access") or {}).get("oa_url") or "",
                        "timing": timing,
                    })
        total_post += len(post_items)
        # Extract first author surname for citation matching later
        authorships = work.get("authorships") or []
        first_author = ""
        if authorships:
            disp = (authorships[0].get("author") or {}).get("display_name") or ""
            first_author = disp.split()[-1] if disp else ""

        print(f"  {rid} | {s['year']}->{ndate} | OA={oa_short or 'MISSING'} | all={cited_by_count} | post={len(post_items)}", flush=True)
        discovered.append({
            "seed": s,
            "oa_id": oa_id,
            "oa_short": oa_short,
            "oa_query_url": qurl,
            "cites_query_url": cites_qurl,
            "first_author_surname": first_author,
            "total_citations_all_time": cited_by_count,
            "post_retraction_citations": post_items,
        })

    (SCRATCH / "discovered.json").write_text(json.dumps(discovered, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DISCOVER DONE. Seeds={len(discovered)}, total post-retraction citations={total_post}")


def strip_doi(d: str) -> str:
    return (d or "").lower().replace("https://doi.org/", "").replace("http://doi.org/", "").strip()


def normalize_pmcid(val: str) -> str:
    if not val:
        return ""
    m = re.search(r"(PMC\d+)", val, re.I)
    return m.group(1).upper() if m else ""


def text_of(elem) -> str:
    return " ".join("".join(elem.itertext()).split()) if elem is not None else ""


def resolve_missing_pmcids(pmids: list[str]) -> dict[str, str]:
    cache = SCRATCH / "pmid_to_pmcid.json"
    mapping = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    todo = sorted(set(p for p in pmids if p and p not in mapping))
    for i in range(0, len(todo), 100):
        chunk = todo[i : i + 100]
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(chunk)}"
        code, body = http_get(url, timeout=45)
        if code == 200 and body.strip().startswith("<"):
            try:
                root = ET.fromstring(body)
                for art in root.findall(".//PubmedArticle"):
                    pmid_el = art.find("./MedlineCitation/PMID")
                    if pmid_el is None or not pmid_el.text:
                        continue
                    pmid = pmid_el.text.strip()
                    pmcid = ""
                    for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
                        if aid.attrib.get("IdType") == "pmc" and aid.text:
                            pmcid = normalize_pmcid(aid.text)
                            break
                    mapping[pmid] = pmcid
            except Exception:
                pass
        for p in chunk:
            mapping.setdefault(p, "")
        print(f"  [pmid->pmcid {i}:{i+len(chunk)}] HTTP {code}", flush=True)
        time.sleep(0.4)
    cache.write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    return mapping


def fetch_pmc_xml(pmcid: str) -> str:
    pmcid = normalize_pmcid(pmcid)
    if not pmcid:
        return ""
    p = SCRATCH / f"pmc_{pmcid}.xml"
    if p.exists():
        return p.read_text(encoding="utf-8", errors="replace")
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&retmode=xml&id={pmcid}"
    code, body = http_get(url, timeout=35)
    if code == 200 and body.strip().startswith("<"):
        p.write_text(body, encoding="utf-8")
    elif code == 429:
        time.sleep(1.5)
        code, body = http_get(url, timeout=35)
        if code == 200 and body.strip().startswith("<"):
            p.write_text(body, encoding="utf-8")
    time.sleep(0.45)
    return body if (code == 200 and body.strip().startswith("<")) else ""


def fetch_crossref_refs(doi: str) -> list[dict]:
    doi = strip_doi(doi)
    if not doi:
        return []
    p = SCRATCH / f"cr_{safe_name(doi)}.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return []
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}"
    code, body = http_get(url, timeout=25)
    refs = []
    if code == 200:
        try:
            msg = json.loads(body).get("message", {})
            refs = msg.get("reference") or []
        except Exception:
            refs = []
    elif code != 404:
        # Leave uncached only on transient errors? Cache empty list on 404/200.
        if code == 429:
            time.sleep(1.0)
            return []
    p.write_text(json.dumps(refs, ensure_ascii=False), encoding="utf-8")
    time.sleep(0.15)
    return refs


def find_seed_in_pmc(xml_text: str, seed_doi: str, seed_pmid: str, first_surname: str, seed_year: str, seed_title: str) -> dict:
    """Inspect PMC XML for reference ID matching seed and extract all in-text citing paragraphs."""
    if not xml_text or "does not allow downloading of the full text in XML" in xml_text:
        return {"status": "restricted_stub", "ref_ids": [], "contexts": [], "ref_text": ""}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return {"status": "xml_parse_error", "ref_ids": [], "contexts": [], "ref_text": ""}

    body_el = root.find(".//body")
    if body_el is None:
        return {"status": "no_body_element", "ref_ids": [], "contexts": [], "ref_text": ""}

    s_doi = strip_doi(seed_doi)
    s_pmid = (seed_pmid or "").strip()
    s_surname = (first_surname or "").strip().lower()
    s_title_words = [w for w in re.findall(r"[a-z0-9]{5,}", (seed_title or "").lower())][:4]

    matched_ref_ids = []
    matched_ref_text = ""
    for ref in root.findall(".//ref"):
        ref_id = ref.attrib.get("id", "")
        rtxt = text_of(ref)
        rlow = rtxt.lower()
        hit = False
        if s_doi and s_doi in rlow:
            hit = True
        elif s_pmid and re.search(rf"\b{re.escape(s_pmid)}\b", rlow):
            hit = True
        elif s_surname and len(s_surname) >= 3 and s_surname in rlow and seed_year and seed_year in rlow:
            # Verify at least 2 significant title words match to avoid false surname+year hits
            tw_hits = sum(1 for w in s_title_words if w in rlow)
            if tw_hits >= 2:
                hit = True
        if hit:
            matched_ref_ids.append(ref_id)
            if not matched_ref_text:
                matched_ref_text = rtxt[:400]

    contexts = []
    if matched_ref_ids:
        ref_set = set(matched_ref_ids)
        for sec in root.findall(".//body//sec"):
            sec_title = text_of(sec.find("./title")) or "body"
            for p in sec.findall("./p"):
                # Check if any xref[@rid] in this paragraph matches
                rids = {xr.attrib.get("rid", "") for xr in p.findall(".//xref[@ref-type='bibr']")}
                if not (rids & ref_set):
                    # Also handle space-separated rids
                    expanded = set()
                    for xr in p.findall(".//xref"):
                        for tok in (xr.attrib.get("rid") or "").split():
                            expanded.add(tok)
                    if not (expanded & ref_set):
                        continue
                ptxt = text_of(p)
                contexts.append({"section": sec_title[:100], "text": ptxt[:900]})
        # Also check tables
        for tbl in root.findall(".//table-wrap"):
            tlabel = text_of(tbl.find("./label")) or "table"
            tcap = text_of(tbl.find("./caption"))
            t_rids = set()
            for xr in tbl.findall(".//xref"):
                for tok in (xr.attrib.get("rid") or "").split():
                    t_rids.add(tok)
            if t_rids & ref_set:
                contexts.append({"section": f"TABLE:{tlabel}", "text": (tcap + " " + text_of(tbl))[:900]})

    return {
        "status": "fulltext_ok",
        "ref_ids": matched_ref_ids,
        "ref_text": matched_ref_text,
        "contexts": contexts[:6],
    }


def classify_citation(pmc_hit: dict, cr_hit: bool, is_sr: bool) -> tuple[str, str, str, str]:
    """Return (classification, evidence_locator, evidence_quote_or_summary, quant_pooling_impact)."""
    st = pmc_hit.get("status", "")
    ctxs = pmc_hit.get("contexts") or []
    ref_ids = pmc_hit.get("ref_ids") or []

    if st == "fulltext_ok" and ref_ids:
        if ctxs:
            joined = " || ".join(f"[{c['section']}] {c['text']}" for c in ctxs)
            low = joined.lower()
            crit_terms = ("retract", "withdrawn", "expression of concern", "invalid", "fraud", "fabricat", "misconduct", "not included", "excluded due to retraction", "unreliable")
            if any(t in low for t in crit_terms):
                return ("critical_mention", f"PMC ref {','.join(ref_ids)} / {ctxs[0]['section']}", joined[:700], "none_noted_critical_or_retracted_mention")
            pool_terms = ("table:", "meta-analysis", "pooled", "forest plot", "odds ratio", "hazard ratio", "mean difference", "standardized mean", "included studies", "included trials", "subgroup analysis")
            if is_sr and any(t in low for t in pool_terms):
                # Check if inside table or explicitly describing included study
                if any(c["section"].startswith("TABLE:") for c in ctxs) or any(k in low for k in ("included", "pooled", "random-effects", "fixed-effects", "mean difference", "odds ratio", "weighted")):
                    return ("quantitatively_pooled", f"PMC ref {','.join(ref_ids)} / {ctxs[0]['section']}", joined[:700], "possible_or_confirmed_pooling_review_needed")
            if any(c["section"].lower().startswith("method") for c in ctxs) and len(ctxs) == 1:
                return ("methods_only", f"PMC ref {','.join(ref_ids)} / {ctxs[0]['section']}", joined[:700], "none")
            return ("supporting_text", f"PMC ref {','.join(ref_ids)} / {ctxs[0]['section']}", joined[:700], "none")
        # Found in ref list, but no body xref matched (common for plain-text citations)
        return ("reference_only", f"PMC reference list ({','.join(ref_ids)})", pmc_hit.get("ref_text", "Matched in PMC reference list; no direct xref tag in body."), "none")

    if st == "fulltext_ok" and not ref_ids:
        return ("link_disputed", "PMC full text reference list searched", "Seed DOI/PMID/author+year not found in citing article PMC reference list despite OpenAlex citation edge.", "none")

    if cr_hit:
        return ("reference_only", "Crossref reference array", "Seed DOI/citation confirmed in citing paper Crossref reference list; full text not available via PMC XML.", "unknown_paywalled_fulltext")

    return ("index_only", "OpenAlex cites graph only", "OpenAlex links citing work to retracted seed; neither open PMC XML full text nor Crossref reference match was available to verify context.", "unknown_no_public_fulltext")


def is_sr_meta(title: str, pub_type: str) -> bool:
    t = (title or "").lower()
    if any(k in t for k in ("meta-analysis", "meta analysis", "systematic review", "scoping review", "umbrella review", "cochrane", "guideline", "consensus", "network meta")):
        return True
    return False


def resolve_missing_ids_from_dois(dois: list[str]) -> dict[str, dict]:
    """Batch-resolve DOI -> {pmid, pmcid} via NCBI PMC ID Converter (200 DOIs/call)."""
    cache = SCRATCH / "doi_to_ncbi.json"
    mapping = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    todo = sorted(set(strip_doi(d) for d in dois if strip_doi(d) and strip_doi(d) not in mapping))
    for i in range(0, len(todo), 100):
        chunk = todo[i : i + 100]
        url = (
            "https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/"
            f"?format=json&ids={urllib.parse.quote(','.join(chunk), safe=',')}"
        )
        code, body = http_get(url, timeout=30)
        if code == 200:
            try:
                for rec in json.loads(body).get("records", []):
                    rd = strip_doi(rec.get("doi", ""))
                    if rd:
                        mapping[rd] = {
                            "pmid": str(rec.get("pmid") or ""),
                            "pmcid": normalize_pmcid(rec.get("pmcid") or ""),
                        }
            except Exception:
                pass
        for d in chunk:
            mapping.setdefault(d, {"pmid": "", "pmcid": ""})
        print(f"  [idconv {i}:{i+len(chunk)}] HTTP {code}", flush=True)
        time.sleep(0.35)
    cache.write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    return mapping


def cmd_inspect():
    discovered = json.loads((SCRATCH / "discovered.json").read_text(encoding="utf-8"))
    # Batch-resolve DOI -> PMID/PMCID for OpenCitations entries lacking PMID/PMCID
    need_doi_conv = [
        c["doi"] for d in discovered for c in d["post_retraction_citations"]
        if c["doi"] and not c["pmcid"]
    ]
    print(f"Resolving DOI->PMCID via NCBI idconv for {len(set(need_doi_conv))} citing DOIs...", flush=True)
    doi_map = resolve_missing_ids_from_dois(need_doi_conv)

    # Collect remaining citing PMIDs lacking PMCID
    need_pmcid = []
    for d in discovered:
        for c in d["post_retraction_citations"]:
            dm = doi_map.get(strip_doi(c["doi"]), {})
            pmid = c["pmid"] or dm.get("pmid", "")
            pmcid = normalize_pmcid(c["pmcid"]) or dm.get("pmcid", "")
            if pmid and not pmcid:
                need_pmcid.append(pmid)
    print(f"Resolving PMCIDs for {len(set(need_pmcid))} citing PMIDs...", flush=True)
    pm_map = resolve_missing_pmcids(need_pmcid)

    inspected = []
    for d in discovered:
        s = d["seed"]
        rid = s["source_row_id"]
        c_results = []
        for idx, c in enumerate(d["post_retraction_citations"], start=1):
            dm = doi_map.get(strip_doi(c["doi"]), {})
            if not c["pmid"] and dm.get("pmid"):
                c["pmid"] = dm["pmid"]
            pmcid = normalize_pmcid(c["pmcid"]) or dm.get("pmcid", "") or pm_map.get(c["pmid"], "")
            methods = ["openalex_cites"]
            limit_detail = ""
            pmc_hit = {"status": "no_pmcid", "ref_ids": [], "contexts": [], "ref_text": ""}
            cr_hit = False

            if pmcid:
                methods.append("pmc_xml")
                xml_text = fetch_pmc_xml(pmcid)
                if xml_text:
                    pmc_hit = find_seed_in_pmc(
                        xml_text,
                        s["doi"],
                        s["pmid"],
                        d["first_author_surname"],
                        s["year"],
                        s["title"],
                    )
                    if pmc_hit["status"] != "fulltext_ok":
                        limit_detail = f"PMC {pmcid}: {pmc_hit['status']}"
                else:
                    limit_detail = f"PMC {pmcid} XML fetch failed/unavailable"

            if pmc_hit["status"] != "fulltext_ok" and c["doi"]:
                methods.append("crossref_refs")
                refs = fetch_crossref_refs(c["doi"])
                s_doi = strip_doi(s["doi"])
                s_sur = (d["first_author_surname"] or "").lower()
                s_yr = s["year"].strip()
                for ref in refs:
                    rdoi = strip_doi(ref.get("DOI", ""))
                    runstr = (ref.get("unstructured") or "").lower()
                    rauthor = (ref.get("author") or "").lower()
                    ryr = str(ref.get("year") or "")
                    if (s_doi and rdoi == s_doi) or (s_doi and s_doi in runstr):
                        cr_hit = True
                        break
                    if s_sur and len(s_sur) >= 3 and (s_sur in rauthor or s_sur in runstr) and (s_yr == ryr or s_yr in runstr):
                        # Require title substring if available
                        stw = [w for w in re.findall(r"[a-z]{5,}", s["title"].lower())][:3]
                        rtitle = (ref.get("article-title") or "").lower()
                        if sum(1 for w in stw if w in rtitle or w in runstr) >= 1:
                            cr_hit = True
                            break
                if not limit_detail and not cr_hit:
                    limit_detail = "No PMC full text; Crossref reference list did not contain matching seed DOI/citation."

            sr = is_sr_meta(c["title"], c["type"])
            cls, loc, summary, quant = classify_citation(pmc_hit, cr_hit, sr)
            ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else (f"https://doi.org/{c['doi']}" if c["doi"] else c["oa_id"])

            c_results.append({
                "citation_id": f"{rid}-C{idx:03d}",
                "citing": c,
                "pmcid": pmcid,
                "is_sr_meta": sr,
                "classification": cls,
                "evidence_url": ev_url,
                "evidence_locator": loc,
                "evidence_quote_or_summary": summary,
                "quant_pooling_impact": quant,
                "access_methods_tried": "; ".join(methods),
                "access_limit_detail": limit_detail,
                "pmc_status": pmc_hit["status"],
                "contexts": pmc_hit.get("contexts", []),
            })
        print(f"  inspected {rid}: {len(c_results)} post-retraction citations", flush=True)
        inspected.append({"seed_entry": d, "citations": c_results})

    (SCRATCH / "inspected.json").write_text(json.dumps(inspected, indent=2, ensure_ascii=False), encoding="utf-8")
    from collections import Counter
    cnt = Counter(x["classification"] for entry in inspected for x in entry["citations"])
    print("INSPECT DONE. Classifications:", dict(cnt))


MANUAL_OVERRIDES = {
    "IDX-102-C007": {
        "classification": "quantitatively_pooled",
        "evidence_locator": "PMC11999425 ref R22 [22], Table 1 & Results",
        "evidence_quote_or_summary": (
            "Included as 1 of 12 quantitatively pooled prevalence studies (Table 1: Guven 2014, Turkey, n=47, "
            "OSA prevalence 74.5%) in Medicine 2025 meta-analysis, 9.3 years after 2015-12-29 retraction. "
            "Results quote: 'varies from 0.75 to 74.5%... prevalence of OSA in patients with asthma was "
            "35.25 [19.92, 50.57] %'. No mention of retraction."
        ),
        "quant_pooling_impact": "confirmed_pooled_1_of_12_studies_sets_upper_range_74.5pct",
    },
    "IDX-105-C006": {
        "classification": "supporting_text",
        "evidence_locator": "PMC8066118 ref B44, Section 3.2 & Table A1",
        "evidence_quote_or_summary": (
            "Included as 1 of 68 data-driven asthma phenotype studies in a narrative systematic review "
            "(Diagnostics 2021; Table A1 variable representation matrix) with no meta-analysis pooling and "
            "no mention of retraction."
        ),
        "quant_pooling_impact": "none_narrative_systematic_review_only",
    },
    "IDX-112-C010": {
        "classification": "supporting_text",
        "evidence_locator": "PMC4556859 ref B27 [26], Section 4 Discussion",
        "evidence_quote_or_summary": (
            "Explicitly excluded from quantitative meta-analysis pooling due to co-supplementation "
            "('one study used omega-3 FA with vitamin C and Zn for supplementation [26], so pooling the "
            "results was not logical in this case either. Thus, we excluded all these from meta-analysis.'), "
            "not due to retraction; discussed positively as supporting text."
        ),
        "quant_pooling_impact": "none_excluded_for_co_supplementation_not_retraction",
    },
}

OPENALEX_FALLBACK_IDS = {"IDX-115", "IDX-118", "IDX-121", "IDX-127", "IDX-128", "IDX-134", "IDX-140", "IDX-141"}


def cmd_build():
    inspected = json.loads((SCRATCH / "inspected.json").read_text(encoding="utf-8"))
    seed_rows = []
    cite_rows = []

    for entry in inspected:
        d = entry["seed_entry"]
        s = d["seed"]
        rid = s["source_row_id"]
        cites = entry["citations"]
        counts = {
            "quantitatively_pooled": 0,
            "supporting_text": 0,
            "critical_mention": 0,
            "methods_only": 0,
            "reference_only": 0,
            "index_only": 0,
            "link_disputed": 0,
        }
        for c_entry in cites:
            cid = c_entry["citation_id"]
            if cid in MANUAL_OVERRIDES:
                ov = MANUAL_OVERRIDES[cid]
                c_entry = dict(c_entry)
                c_entry.update(ov)
            cls = c_entry["classification"]
            counts[cls] += 1
            c = c_entry["citing"]
            cite_rows.append({
                "citation_id": c_entry["citation_id"],
                "seed_source_row_id": s["source_row_id"],
                "seed_doi": s["doi"],
                "seed_pmid": s["pmid"],
                "retraction_notice_date": s["notice_date"],
                "retraction_notice_url": s["linked_notice_or_target_url"],
                "citing_openalex_id": c["oa_id"],
                "citing_doi": c["doi"],
                "citing_pmid": c["pmid"],
                "citing_pmcid": c_entry["pmcid"],
                "citing_title": c["title"],
                "citing_journal": c["journal"],
                "citing_pub_date": c["pub_date"],
                "citing_type": c["type"],
                "is_systematic_review_or_meta": "true" if c_entry["is_sr_meta"] else "false",
                "citation_timing": c["timing"],
                "classification": cls,
                "evidence_url": c_entry["evidence_url"],
                "evidence_locator": c_entry["evidence_locator"],
                "evidence_quote_or_summary": c_entry["evidence_quote_or_summary"],
                "quant_pooling_impact": c_entry["quant_pooling_impact"],
                "access_methods_tried": c_entry["access_methods_tried"],
                "access_limit_detail": c_entry["access_limit_detail"],
                "checked_date": CHECKED_DATE,
                "query_url": d["cites_query_url"] or d["oa_query_url"],
            })

        caveat = ""
        if not d["oa_id"]:
            caveat = "Seed not resolved in OpenAlex."
        elif counts["index_only"] > 0 or counts["reference_only"] > 0:
            caveat = f"{counts['index_only']} index_only and {counts['reference_only']} reference_only citations lacked open PMC full text."
        else:
            caveat = "None; all post-retraction citations checked in PMC full text." if cites else "Zero post-retraction citations found."
        if rid in OPENALEX_FALLBACK_IDS:
            caveat += " Discovery fallback: OpenCitations v2 + PubMed elink (OpenAlex anonymous daily quota returned HTTP 429 on 2026-12-28)."

        seed_rows.append({
            "seed_source_row_id": s["source_row_id"],
            "seed_doi": s["doi"],
            "seed_pmid": s["pmid"],
            "seed_title": s["title"],
            "seed_journal": s["journal"],
            "seed_year": s["year"],
            "retraction_notice_date": s["notice_date"],
            "retraction_notice_url": s["linked_notice_or_target_url"],
            "asthma_relevance": s["asthma_relevance"],
            "reason_category": s["reason_category"],
            "openalex_work_id": d["oa_id"],
            "openalex_query_url": d["cites_query_url"] or d["oa_query_url"],
            "total_citations_all_time": str(d["total_citations_all_time"]),
            "post_retraction_citations_found": str(len(cites)),
            "post_retraction_checked": str(len(cites)),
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

    with SEEDS_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SEED_COLS)
        w.writeheader()
        w.writerows(seed_rows)

    with CITES_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CITE_COLS)
        w.writeheader()
        w.writerows(cite_rows)

    print(f"Wrote {len(seed_rows)} seeds to {SEEDS_CSV}")
    print(f"Wrote {len(cite_rows)} citations to {CITES_CSV}")


def cmd_oc_fallback():
    """Enrich the 8 seeds that hit OpenAlex HTTP 429 using OpenCitations v2 + Crossref metadata."""
    fallback_ids = ["IDX-115", "IDX-118", "IDX-121", "IDX-127", "IDX-128", "IDX-134", "IDX-140", "IDX-141"]
    seeds = {s["source_row_id"]: s for s in load_seeds()}
    for rid in fallback_ids:
        s = seeds[rid]
        nyear = extract_year(s["notice_date"])
        if not nyear or not s["doi"].strip():
            continue
        fetch_citing_works_opencitations(rid, s["doi"].strip(), nyear)
    # Re-run cmd_discover to rebuild discovered.json from all cached files
    cmd_discover()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--discover", action="store_true")
    parser.add_argument("--oc-fallback", action="store_true")
    parser.add_argument("--inspect", action="store_true")
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    if args.discover:
        cmd_discover()
    elif args.oc_fallback:
        cmd_oc_fallback()
    elif args.inspect:
        cmd_inspect()
    elif args.build:
        cmd_build()
    else:
        print("Pass --discover, --oc-fallback, --inspect, or --build.")


if __name__ == "__main__":
    main()
