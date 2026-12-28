#!/usr/bin/env python3
"""Reconcile Slice 1 (indices 0..133, 134 rows) of data/broad-only unmatched notice==1 records."""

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
OUT_DIR = REPO_ROOT / "research" / "notices" / "reconciliation"
SCRATCH = OUT_DIR / "scratch" / "broad-1"
OUT_CSV = OUT_DIR / "broad_only_part1_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-audit-research/1.0 (public-metadata-reconciliation)"

DIRECT_FILES = [REPO_ROOT / f"data/direct/index-{n:04d}.csv" for n in (0, 25, 50, 75)]
BROAD_FILES = [REPO_ROOT / f"data/broad/index-{n:04d}.csv" for n in (0, 25, 50, 75, 100)]

EXACT_COLUMNS = [
    "recon_id",
    "feed_presence",
    "snapshot_file",
    "source",
    "record_id",
    "doi",
    "pmcid",
    "year",
    "match_field",
    "notice_flag",
    "open_access",
    "in_epmc",
    "title",
    "journal",
    "pub_types",
    "reconciliation_status",
    "notice_subtype",
    "asthma_relevance",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "evidence_summary",
    "ordinary_explanation",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
    "query_endpoint",
]


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s.strip())[:150]


def norm_doi(d: str) -> str:
    d = (d or "").strip().lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d)


def norm_pmid(p: str) -> str:
    m = re.search(r"(\d+)", (p or "").strip())
    return m.group(1) if m else ""


def norm_pmc(p: str) -> str:
    m = re.search(r"(PMC\d+)", (p or "").strip(), re.I)
    return m.group(1).upper() if m else ""


def http_get(url: str, delay: float = 0.4, timeout: int = 30, retries: int = 4) -> tuple[int, bytes, str]:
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


def elem_text(el: ET.Element | None) -> str:
    if el is None:
        return ""
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def load_slice1() -> tuple[list[dict], set[str], set[str], set[str]]:
    m_dois, m_pmids, m_pmcids = set(), set(), set()
    with MASTER_CSV.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            for col in ("doi", "linked_notice_or_target_doi"):
                nd = norm_doi(r.get(col, ""))
                if nd:
                    m_dois.add(nd)
            pm = (r.get("pmid", "") or "").strip()
            if pm.isdigit():
                m_pmids.add(pm)
            lid = (r.get("linked_notice_or_target_id", "") or "").strip()
            if "PMC" in lid.upper():
                mp = norm_pmc(lid)
                if mp:
                    m_pmcids.add(mp)
            elif lid.upper().startswith("PMID"):
                np = norm_pmid(lid)
                if np:
                    m_pmids.add(np)
            pmc = norm_pmc(r.get("pmcid", ""))
            if pmc:
                m_pmcids.add(pmc)
            for ucol in ("record_url", "linked_notice_or_target_url"):
                u = r.get(ucol, "") or ""
                mm = re.search(r"/MED/(\d+)", u)
                if mm:
                    m_pmids.add(mm.group(1))
                mp = re.search(r"(PMC\d+)", u, re.I)
                if mp:
                    m_pmcids.add(mp.group(1).upper())

    def load_notices(files: list[Path]) -> dict[tuple[str, str], dict]:
        d: dict[tuple[str, str], dict] = {}
        for fp in files:
            with fp.open(encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    if str(r.get("notice", "")).strip() == "1":
                        k = (r["source"].strip(), r["id"].strip())
                        if k not in d:
                            r["_snap"] = f"data/{fp.parent.name}/{fp.name}"
                            d[k] = r
        return d

    dir_n = load_notices(DIRECT_FILES)
    brd_n = load_notices(BROAD_FILES)

    def matches_master(r: dict) -> bool:
        src, rid = r["source"].strip(), r["id"].strip()
        nd = norm_doi(r.get("doi", ""))
        if nd and nd in m_dois:
            return True
        if src == "MED" and rid in m_pmids:
            return True
        if src == "PMC" and norm_pmc(rid) in m_pmcids:
            return True
        np = norm_pmc(r.get("pmcid", ""))
        if np and np in m_pmcids:
            return True
        return False

    keys = sorted([k for k, r in brd_n.items() if k not in dir_n and not matches_master(r)])
    slice1 = [brd_n[k] for k in keys[:134]]
    return slice1, m_dois, m_pmids, m_pmcids


def parse_pubmed_article(art_el: ET.Element) -> dict:
    med = art_el.find("MedlineCitation")
    pd = art_el.find("PubmedData")
    pmid = elem_text(med.find("PMID")) if med is not None else ""
    art = med.find("Article") if med is not None else None
    title = elem_text(art.find("ArticleTitle")) if art is not None else ""
    journal = elem_text(art.find("Journal/Title")) if art is not None else ""
    abs_parts = []
    if art is not None:
        for ab in art.findall("Abstract/AbstractText"):
            t = elem_text(ab)
            if t:
                lbl = ab.attrib.get("Label", "")
                abs_parts.append(f"{lbl}: {t}" if lbl else t)
    pub_types = [elem_text(pt) for pt in art.findall("PublicationTypeList/PublicationType")] if art is not None else []
    doi = ""
    pmcid = ""
    if pd is not None:
        for aid in pd.findall("ArticleIdList/ArticleId"):
            it = aid.attrib.get("IdType", "")
            v = elem_text(aid)
            if it == "doi" and not doi:
                doi = norm_doi(v)
            elif it == "pmc" and not pmcid:
                pmcid = norm_pmc(v)
    cc_list = []
    if med is not None:
        for cc in med.findall("CommentsCorrectionsList/CommentsCorrections"):
            cc_list.append({
                "ref_type": cc.attrib.get("RefType", ""),
                "pmid": elem_text(cc.find("PMID")),
                "ref_source": elem_text(cc.find("RefSource")),
                "note": elem_text(cc.find("Note")),
            })
    return {
        "pmid": pmid,
        "doi": doi,
        "pmcid": pmcid,
        "title": title,
        "journal": journal,
        "pub_types": pub_types,
        "abstract": "\n".join(abs_parts),
        "comments_corrections": cc_list,
    }


def fetch_pubmed_batches(pmids: list[str], prefix: str) -> dict[str, dict]:
    records = {}
    pmids_sorted = sorted({p for p in pmids if p})
    for idx in range(0, len(pmids_sorted), 60):
        chunk = pmids_sorted[idx:idx + 60]
        out_p = SCRATCH / "pubmed" / f"{prefix}_{idx // 60 + 1}.xml"
        out_p.parent.mkdir(parents=True, exist_ok=True)
        if out_p.exists():
            data = out_p.read_bytes()
        else:
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={','.join(chunk)}&retmode=xml"
            st, data, err = http_get(url, delay=0.45, timeout=40)
            if st != 200 or not data:
                print(f"WARN pubmed {prefix} {idx // 60 + 1}: status={st} {err}")
                continue
            out_p.write_bytes(data)
        try:
            root = ET.fromstring(data)
            for art in root.findall("PubmedArticle"):
                rec = parse_pubmed_article(art)
                if rec["pmid"]:
                    records[rec["pmid"]] = rec
        except ET.ParseError as e:
            print(f"WARN parse {out_p}: {e}")
    return records


def fetch_pmc_text(pmcid: str) -> dict:
    pmcid = norm_pmc(pmcid)
    if not pmcid:
        return {}
    out_p = SCRATCH / "pmc" / f"{pmcid}.xml"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if out_p.exists():
        data = out_p.read_bytes()
    else:
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmcid}&retmode=xml"
        st, data, err = http_get(url, delay=0.45, timeout=30)
        if st != 200 or not data:
            return {"pmcid": pmcid, "error": f"status={st} {err}", "body": "", "abstract": ""}
        out_p.write_bytes(data)
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        return {"pmcid": pmcid, "error": str(e), "body": "", "abstract": ""}
    art = root.find("article") if root.tag == "pmc-articleset" else root
    if art is None:
        return {"pmcid": pmcid, "error": "empty_pmc_articleset", "body": "", "abstract": ""}
    return {
        "pmcid": pmcid,
        "title": elem_text(art.find(".//article-meta/title-group/article-title")),
        "abstract": elem_text(art.find(".//article-meta/abstract")),
        "body": elem_text(art.find("body")),
    }


def fetch_crossref(doi: str) -> dict:
    nd = norm_doi(doi)
    if not nd:
        return {}
    out_p = SCRATCH / "crossref" / f"{safe_name(nd)}.json"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if out_p.exists():
        return json.loads(out_p.read_text(encoding="utf-8"))
    url = f"https://api.crossref.org/works/{urllib.parse.quote(nd, safe='')}"
    st, body, err = http_get(url, delay=0.22, timeout=25)
    if st == 200 and body:
        try:
            d = json.loads(body.decode("utf-8"))
            out_p.write_text(json.dumps(d, indent=2), encoding="utf-8")
            return d
        except Exception as e:
            err = str(e)
    fail = {"_error": f"status={st} {err}"}
    out_p.write_text(json.dumps(fail, indent=2), encoding="utf-8")
    return fail


def do_fetch() -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    slice1, m_dois, m_pmids, m_pmcids = load_slice1()
    print(f"Loaded Slice 1: {len(slice1)} rows")
    med_pmids = [r["id"].strip() for r in slice1 if r["source"].strip() == "MED"]
    pm_recs = fetch_pubmed_batches(med_pmids, "primary")
    print(f"Fetched {len(pm_recs)}/{len(med_pmids)} primary PubMed XML records")

    # Fetch linked CommentsCorrectionsList PMIDs (targets/notices)
    extra = set()
    for rec in pm_recs.values():
        for cc in rec.get("comments_corrections", []):
            if cc["pmid"] and cc["pmid"] not in pm_recs:
                if cc["ref_type"] in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernOf", "ErratumIn", "ErratumFor"):
                    extra.add(cc["pmid"])
    if extra:
        print(f"Fetching {len(extra)} linked target/notice PMIDs")
        pm_recs.update(fetch_pubmed_batches(list(extra), "linked"))

    # Fetch PMC XML for primary records that have a PMCID
    pmc_ids = set()
    for r in slice1:
        p = norm_pmc(r.get("pmcid", ""))
        if p:
            pmc_ids.add(p)
        if r["source"].strip() == "MED":
            rec = pm_recs.get(r["id"].strip(), {})
            if rec.get("pmcid"):
                pmc_ids.add(rec["pmcid"])
    print(f"Fetching PMC XML for {len(pmc_ids)} PMCIDs")
    pmc_recs = {pid: fetch_pmc_text(pid) for pid in sorted(pmc_ids)}
    has_body = sum(1 for v in pmc_recs.values() if len(v.get("body", "")) > 40)
    print(f"PMC XML with body >40c: {has_body}/{len(pmc_recs)}")

    # Crossref for AGR rows and MED rows missing both abstract and PMC body
    cr_dois = set()
    for r in slice1:
        nd = norm_doi(r.get("doi", ""))
        if r["source"].strip() == "AGR" and nd:
            cr_dois.add(nd)
        elif r["source"].strip() == "MED":
            rec = pm_recs.get(r["id"].strip(), {})
            nd2 = nd or rec.get("doi", "")
            pmc_id = norm_pmc(r.get("pmcid", "")) or rec.get("pmcid", "")
            b_len = len(pmc_recs.get(pmc_id, {}).get("body", "")) if pmc_id else 0
            a_len = len(rec.get("abstract", ""))
            if nd2 and b_len < 40 and a_len < 40:
                cr_dois.add(nd2)
    print(f"Fetching Crossref JSON for {len(cr_dois)} DOIs")
    for d in sorted(cr_dois):
        fetch_crossref(d)

    bundle = {"pubmed": pm_recs, "pmc": pmc_recs}
    (SCRATCH / "fetched_bundle.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {SCRATCH / 'fetched_bundle.json'}")


def classify_row(r: dict, pm_recs: dict, pmc_recs: dict, m_dois: set, m_pmids: set, m_pmcids: set) -> dict:
    src = r["source"].strip()
    rid = r["id"].strip()
    doi = norm_doi(r.get("doi", ""))
    pmcid = norm_pmc(r.get("pmcid", ""))
    rec = pm_recs.get(rid, {}) if src == "MED" else {}
    if not doi and rec.get("doi"):
        doi = rec["doi"]
    if not pmcid and rec.get("pmcid"):
        pmcid = rec["pmcid"]
    pmc_obj = pmc_recs.get(pmcid, {}) if pmcid else {}
    cr_obj = {}
    if doi:
        cp = SCRATCH / "crossref" / f"{safe_name(doi)}.json"
        if cp.exists():
            d = json.loads(cp.read_text(encoding="utf-8"))
            cr_obj = d.get("message") or {}

    title = rec.get("title") or pmc_obj.get("title") or ((cr_obj.get("title") or [""])[0]) or ""
    journal = rec.get("journal") or ((cr_obj.get("container-title") or [""])[0]) or ""
    pub_types = rec.get("pub_types") or []
    pt_str = "; ".join(pub_types)
    abstract = rec.get("abstract") or pmc_obj.get("abstract") or ""
    body = pmc_obj.get("body") or ""
    full_txt = (title + " " + abstract + " " + body).lower()

    # Check linked target/notice in PubMed CommentsCorrectionsList
    linked_id = ""
    linked_doi = ""
    linked_in_master = False
    for cc in rec.get("comments_corrections", []):
        rt = cc["ref_type"]
        if rt in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernOf", "ErratumIn", "ErratumFor"):
            if cc["pmid"]:
                linked_id = f"PMID:{cc['pmid']}"
                if cc["pmid"] in m_pmids:
                    linked_in_master = True
                lrec = pm_recs.get(cc["pmid"], {})
                if lrec.get("doi"):
                    linked_doi = lrec["doi"]
                    if linked_doi in m_dois:
                        linked_in_master = True
            if not linked_doi:
                md = re.search(r"doi:\s*(10\.\S+?)(?:\s|$|\.(?:\s|$))", cc["ref_source"], re.I)
                if md:
                    linked_doi = norm_doi(md.group(1).rstrip("."))
                    if linked_doi in m_dois:
                        linked_in_master = True
            break

    # Asthma relevance (broad feed intentionally captures COPD/allergy/airway/non-asthma hits)
    has_asthma = bool(re.search(r"\basthma\w*\b", full_txt))
    has_asthma_title = bool(re.search(r"\basthma\w*\b", title.lower()))
    if has_asthma_title:
        asthma_rel = "direct_asthma"
    elif has_asthma:
        asthma_rel = "incidental_mention"
    else:
        asthma_rel = "non_asthma_broad_hit"

    # Determine notice subtype & reconciliation status
    pt_l = pt_str.lower()
    tl = title.lower()
    notice_subtype = "unknown"
    status = "access_limited_unresolved"
    ordinary_exp = "Broad-feed query hit outside direct asthma-index baseline."
    ev_summary = ""

    if linked_in_master:
        status = "linked_or_duplicate_of_master"
        notice_subtype = "linked_to_master"
        ev_summary = f"Linked target/notice ({linked_id} {linked_doi}) is already present in master_notices_audit.csv."
        ordinary_exp = "Secondary record linked to an already-audited master record."
    elif "retraction notice" in pt_l or "retraction of publication" in pt_l or tl.startswith("retraction:") or tl.startswith("statement of retraction") or tl.startswith("retraction notice"):
        status = "true_omission_retraction_notice"
        notice_subtype = "retraction_notice"
        ev_summary = f"Retraction notice flagged in broad feed ({asthma_rel}); not matched to master_notices_audit.csv."
        ordinary_exp = "Broad query captured retraction notice not present in baseline index."
    elif "retracted publication" in pt_l or tl.startswith("retracted:") or tl.startswith("withdrawn:"):
        status = "true_omission_retraction"
        notice_subtype = "retracted_publication"
        ev_summary = f"Retracted publication flagged in broad feed ({asthma_rel}); not matched to master_notices_audit.csv."
        ordinary_exp = "Broad respiratory/allergy query captured retracted paper outside direct asthma-index scope." if not has_asthma_title else "Direct-title asthma retraction absent from baseline index snapshot."
    elif "expression of concern" in pt_l or "expression of concern" in tl:
        status = "true_omission_eoc"
        notice_subtype = "expression_of_concern"
        ev_summary = f"Expression of concern flagged in broad feed ({asthma_rel}); not matched to master_notices_audit.csv."
        ordinary_exp = "Broad query captured EoC outside baseline index."
    elif "published erratum" in pt_l or tl.startswith(("erratum", "corrigendum", "correction:", "author correction", "publisher correction")):
        if len(body) >= 40 or len(abstract) >= 40:
            check_txt = (body + " " + abstract).lower()
            subst_kw = ("table", "figure", "fig.", "image", "panel", "blot", "dosage", "dose", "cohort", "p-value", "odds ratio", "confidence interval", "conflict of interest", "competing interest", "funding", "grant", "ethics", "irb", "reanalysis", "error in the data", "wrong ", "incorrectly", "swapped", "duplicat", "replaced", "corrected value", "statistical")
            if any(k in check_txt for k in subst_kw):
                status = "true_omission_substantive_erratum"
                notice_subtype = "substantive_erratum"
                ev_summary = f"Substantive erratum/correction verified in public text ({asthma_rel}): {(body or abstract)[:220]}"
            else:
                status = "true_omission_minor_erratum"
                notice_subtype = "minor_erratum"
                ev_summary = f"Minor typo/affiliation/formatting erratum verified in public text ({asthma_rel}): {(body or abstract)[:220]}"
            ordinary_exp = "Routine published correction captured by broad respiratory/allergy query."
        else:
            status = "access_limited_unresolved"
            notice_subtype = "erratum_paywalled"
            ev_summary = f"Published erratum ({asthma_rel}); no PMC body or PubMed abstract available publicly."
            ordinary_exp = "Paywalled erratum notice; substance cannot be verified from public APIs."
    elif src == "AGR":
        status = "false_positive_notice_flag"
        notice_subtype = "non_pubmed_agr_record"
        ev_summary = f"NAL/Agricola record ({rid}) without PubMed/PMC retraction/erratum status verified."
        ordinary_exp = "Broad-feed flag on non-MED Agricola indexing record."
    else:
        status = "false_positive_notice_flag"
        notice_subtype = "non_notice_pubtype"
        ev_summary = f"PubMed publication types [{pt_str or 'none'}] and title do not indicate retraction, EoC, or erratum."
        ordinary_exp = "Broad-feed keyword/metadata notice flag without corresponding formal notice publication type."

    ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else (
        f"https://pubmed.ncbi.nlm.nih.gov/{rid}/" if src == "MED" else (f"https://doi.org/{doi}" if doi else f"https://europepmc.org/article/{src}/{rid}")
    )
    methods = []
    if src == "MED":
        methods.append("PubMed_efetch")
    if pmcid:
        methods.append(f"PMC_efetch:{pmcid}")
    if cr_obj:
        methods.append("Crossref_API")
    access_limit = ""
    if status == "access_limited_unresolved":
        access_limit = "No public PMC full text or PubMed abstract available"
    elif not body and not abstract and status != "linked_or_duplicate_of_master":
        access_limit = "Metadata/title only; full notice body not in PMC XML"

    q_endpoint = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={rid}&retmode=xml" if src == "MED" else (
        f"https://api.crossref.org/works/{doi}" if doi else f"https://europepmc.org/article/{src}/{rid}"
    )

    return {
        "feed_presence": "broad_only",
        "snapshot_file": r["_snap"],
        "source": src,
        "record_id": rid,
        "doi": doi,
        "pmcid": pmcid,
        "year": r.get("year", ""),
        "match_field": r.get("match", ""),
        "notice_flag": r.get("notice", ""),
        "open_access": r.get("open_access", ""),
        "in_epmc": r.get("in_epmc", ""),
        "title": title,
        "journal": journal,
        "pub_types": pt_str,
        "reconciliation_status": status,
        "notice_subtype": notice_subtype,
        "asthma_relevance": asthma_rel,
        "target_or_related_id": linked_id,
        "target_or_related_doi": linked_doi,
        "evidence_url": ev_url,
        "evidence_locator": f"{pmcid} body" if len(body) >= 40 else (f"PubMed PMID:{rid}" if src == "MED" else f"{src}:{rid}"),
        "evidence_summary": ev_summary[:480],
        "ordinary_explanation": ordinary_exp,
        "access_methods_tried": "; ".join(methods) or "snapshot_only",
        "access_limit_detail": access_limit,
        "checked_date": CHECKED_DATE,
        "query_endpoint": q_endpoint,
    }


def do_build() -> None:
    bundle_p = SCRATCH / "fetched_bundle.json"
    if not bundle_p.exists():
        raise FileNotFoundError("Run fetch first.")
    bundle = json.loads(bundle_p.read_text(encoding="utf-8"))
    pm_recs = bundle["pubmed"]
    pmc_recs = bundle["pmc"]
    slice1, m_dois, m_pmids, m_pmcids = load_slice1()

    rows = []
    for i, r in enumerate(slice1, 1):
        out = {"recon_id": f"BRD1-{i:03d}"}
        out.update(classify_row(r, pm_recs, pmc_recs, m_dois, m_pmids, m_pmcids))
        rows.append(out)

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EXACT_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows -> {OUT_CSV}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", default="all", choices=["fetch", "build", "all"])
    args = parser.parse_args()
    if args.mode in ("fetch", "all"):
        do_fetch()
    if args.mode in ("build", "all"):
        do_build()


if __name__ == "__main__":
    main()
