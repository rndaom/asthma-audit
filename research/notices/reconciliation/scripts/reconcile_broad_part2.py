#!/usr/bin/env python3
"""Reconcile data/broad-only unmatched notice==1 records (Slice 2 of 2: indices 134..266, 133 rows)."""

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
BASE_DIR = REPO_ROOT / "research" / "notices" / "reconciliation"
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
SCRATCH_DIR = BASE_DIR / "scratch" / "broad-2"
OUT_CSV = BASE_DIR / "broad_only_part2_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

DIRECT_FILES = [f"data/direct/index-{n:04d}.csv" for n in (0, 25, 50, 75)]
BROAD_FILES = [f"data/broad/index-{n:04d}.csv" for n in (0, 25, 50, 75, 100)]

CSV_COLUMNS = [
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


def http_get(url: str, timeout: int = 45, retries: int = 5) -> bytes:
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
                wait = min(25.0, 2.5 * (2 ** attempt)) + random.uniform(0.5, 2.0)
            else:
                wait = 1.5 * (attempt + 1) + random.uniform(0.2, 0.8)
            time.sleep(wait)
    raise last_err


def norm_doi(d: str) -> str:
    d = (d or "").strip().lower()
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d)
    return d.strip()


def norm_pmid(p: str) -> str:
    m = re.search(r"(\d+)", p or "")
    return m.group(1) if m else ""


def norm_pmc(p: str) -> str:
    m = re.search(r"(PMC\d+)", (p or "").upper())
    return m.group(1) if m else ""


def elem_text(el) -> str:
    if el is None:
        return ""
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def load_master_sets():
    m_doi, m_pmid, m_pmc = set(), set(), set()
    with open(MASTER_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for col in ("doi", "linked_notice_or_target_doi"):
                v = norm_doi(r.get(col, ""))
                if v:
                    m_doi.add(v)
            v = norm_pmid(r.get("pmid", ""))
            if v:
                m_pmid.add(v)
            v = norm_pmc(r.get("pmcid", ""))
            if v:
                m_pmc.add(v)
            for col in ("linked_notice_or_target_id", "record_url", "linked_notice_or_target_url"):
                s = r.get(col, "") or ""
                for pm in re.findall(r"(?:MED:|/MED/|pubmed\.ncbi\.nlm\.nih\.gov/)(\d+)", s):
                    m_pmid.add(pm)
                for pc in re.findall(r"(PMC\d+)", s, flags=re.I):
                    m_pmc.add(pc.upper())
    return m_doi, m_pmid, m_pmc


def load_notices(files):
    seen = {}
    for rel in files:
        with open(REPO_ROOT / rel, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if str(row.get("notice", "")).strip() == "1":
                    key = (row.get("source", "").strip(), row.get("id", "").strip())
                    if key not in seen:
                        row["_snapshot_file"] = rel
                        seen[key] = row
    return seen


def is_matched_row(row, m_doi, m_pmid, m_pmc):
    d = norm_doi(row.get("doi", ""))
    if d and d in m_doi:
        return True
    src = row.get("source", "").strip().upper()
    rid = row.get("id", "").strip()
    if src == "MED" and rid in m_pmid:
        return True
    if src == "PMC" and norm_pmc(rid) in m_pmc:
        return True
    pm = norm_pmc(row.get("pmcid", ""))
    if pm and pm in m_pmc:
        return True
    return False


def fetch_pubmed_batches(pmids, prefix: str, batch_size: int = 100):
    paths = []
    for start in range(0, len(pmids), batch_size):
        batch = pmids[start : start + batch_size]
        idx = start // batch_size + 1
        out_path = SCRATCH_DIR / f"{prefix}_batch_{idx}.xml"
        if not out_path.exists():
            params = urllib.parse.urlencode(
                {"db": "pubmed", "id": ",".join(batch), "retmode": "xml", "rettype": "abstract"}
            )
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?{params}"
            raw = http_get(url, timeout=60, retries=5)
            out_path.write_bytes(raw)
            time.sleep(0.8 + random.uniform(0.1, 0.4))
        paths.append(out_path)
    return paths


def parse_pubmed_xml_files(paths):
    recs = {}
    for p in paths:
        if not p.exists():
            continue
        tree = ET.parse(p)
        for art in tree.findall(".//PubmedArticle"):
            pmid = elem_text(art.find(".//MedlineCitation/PMID"))
            if not pmid:
                continue
            ids = {}
            for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
                it = aid.attrib.get("IdType", "")
                if it:
                    ids[it] = elem_text(aid)
            pmcid = norm_pmc(ids.get("pmc", ""))
            doi = norm_doi(ids.get("doi", ""))
            title = elem_text(art.find(".//Article/ArticleTitle"))
            journal = elem_text(art.find(".//Journal/Title"))
            abs_txt = " ".join(elem_text(a) for a in art.findall(".//Article/Abstract/AbstractText")).strip()
            ptypes = [elem_text(pt) for pt in art.findall(".//PublicationTypeList/PublicationType")]
            cc_list = []
            for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections"):
                rt = cc.attrib.get("RefType", "")
                rp = elem_text(cc.find("PMID"))
                rs = elem_text(cc.find("RefSource"))
                if rt:
                    cc_list.append({"reftype": rt, "pmid": rp, "source": rs})
            recs[pmid] = {
                "pmid": pmid,
                "pmcid": pmcid,
                "doi": doi,
                "title": title,
                "journal": journal,
                "abstract": abs_txt,
                "pub_types": ptypes,
                "cc_list": cc_list,
            }
    return recs


def fetch_pmc_xml_batches(pmcids, batch_size: int = 20):
    paths = []
    clean = [p.replace("PMC", "") for p in pmcids if p]
    for start in range(0, len(clean), batch_size):
        batch = clean[start : start + batch_size]
        idx = start // batch_size + 1
        out_path = SCRATCH_DIR / f"pmc_batch_{idx}.xml"
        if not out_path.exists():
            params = urllib.parse.urlencode({"db": "pmc", "id": ",".join(batch), "retmode": "xml"})
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?{params}"
            try:
                raw = http_get(url, timeout=90, retries=5)
                out_path.write_bytes(raw)
                time.sleep(0.9 + random.uniform(0.1, 0.4))
            except Exception as e:
                print(f"  WARN PMC batch {idx}: {e}")
                continue
        paths.append(out_path)
    return paths


def parse_pmc_xml_files(paths):
    data = {}
    for p in paths:
        if not p.exists():
            continue
        try:
            tree = ET.parse(p)
        except ET.ParseError:
            continue
        for art in tree.findall(".//article"):
            pmcid, doi, pmid = "", "", ""
            for aid in art.findall(".//article-meta/article-id"):
                pt = aid.attrib.get("pub-id-type", "")
                val = elem_text(aid)
                if pt in ("pmcid", "pmc"):
                    pmcid = norm_pmc(val)
                elif pt == "doi":
                    doi = norm_doi(val)
                elif pt == "pmid":
                    pmid = norm_pmid(val)
            if not pmcid:
                continue
            art_type = art.attrib.get("article-type", "")
            title = elem_text(art.find(".//article-meta/title-group/article-title"))
            journal = elem_text(art.find(".//journal-meta/journal-title-group/journal-title"))
            body_el = art.find(".//body")
            body_txt = elem_text(body_el) if body_el is not None else ""
            abs_txt = elem_text(art.find(".//article-meta/abstract"))
            notes_txt = " ".join(elem_text(n) for n in art.findall(".//notes"))
            rel_articles = []
            for ra in art.findall(".//related-article"):
                rel_articles.append(
                    {
                        "type": ra.attrib.get("related-article-type", ""),
                        "doi": norm_doi(ra.attrib.get("ext-link-type", "") == "doi" and ra.attrib.get("{http://www.w3.org/1999/xlink}href", "") or ra.attrib.get("{http://www.w3.org/1999/xlink}href", "")),
                    }
                )
            data[pmcid] = {
                "pmcid": pmcid,
                "pmid": pmid,
                "doi": doi,
                "art_type": art_type,
                "title": title,
                "journal": journal,
                "body_text": body_txt,
                "abstract_text": abs_txt,
                "notes_text": notes_txt,
                "full_text": body_txt or abs_txt or notes_txt,
                "rel_articles": rel_articles,
            }
    return data


def fetch_crossref(doi: str):
    d = norm_doi(doi)
    if not d:
        return None
    cdir = SCRATCH_DIR / "crossref"
    cdir.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", d)[:140]
    cf = cdir / f"{safe}.json"
    if cf.exists():
        obj = json.loads(cf.read_text(encoding="utf-8"))
        return None if obj.get("_error") else obj
    url = f"https://api.crossref.org/works/{urllib.parse.quote(d, safe='')}"
    try:
        raw = http_get(url, timeout=25, retries=3)
        msg = json.loads(raw.decode("utf-8")).get("message", {})
        cf.write_text(json.dumps(msg, ensure_ascii=False), encoding="utf-8")
        time.sleep(0.15)
        return msg
    except Exception as e:
        cf.write_text(json.dumps({"_error": str(e)}), encoding="utf-8")
        return None


def classify_asthma_relevance(title: str, target_title: str, text: str) -> str:
    comb = f"{title} {target_title}".lower()
    if re.search(r"\basthm(a|atic|atics)\b", comb):
        return "direct_asthma"
    if re.search(r"\b(copd|airway|bronchial|wheez|allergic rhinitis|atopy|atopic|respiratory|pulmonary|lung|eosinophil|il-?4|il-?5|il-?13|ige|tslp|inhaler|corticosteroid|salbutamol|albuterol|budesonide|fluticasone|dupilumab|mepolizumab|omalizumab)\b", comb):
        return "adjacent_respiratory_or_allergy"
    if re.search(r"\basthm(a|atic|atics)\b", (text or "").lower()):
        return "incidental_mention"
    return "non_asthma_broad_match"


def is_substantive_erratum(title: str, text: str) -> bool:
    comb = f"{title} {text}".lower()
    if re.search(r"\b(funding|grant|conflict of interest|competing interest|disclosure|irb|ethics|dosage|dosing|mg/kg|p[- ]?value|odds ratio|hazard ratio|confidence interval|sample size|reanaly|miscalculat|reversed|transposed|duplicat|wrong image|wrong microscopy|incorrect micrograph|figure \d+|fig\.?\s*\d+|table \d+|statistical|error in (the )?(data|analysis|table|figure))\b", comb):
        if re.search(r"\b(error|incorrect|mistake|corrigendum|erratum|correction|replaced|omitted|should be|should read|revised|updated|removed|duplicat|wrong)\b", comb):
            return True
    return False


def clean_quote(s: str, n: int = 340) -> str:
    s = re.sub(r"\s+", " ", (s or "")).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "..."


def main():
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    m_doi, m_pmid, m_pmc = load_master_sets()
    d_not = load_notices(DIRECT_FILES)
    b_not = load_notices(BROAD_FILES)
    broad_only = {k: v for k, v in b_not.items() if k not in d_not and not is_matched_row(v, m_doi, m_pmid, m_pmc)}
    keys_sorted = sorted(broad_only.keys())
    slice_rows = [broad_only[k] for k in keys_sorted[134:]]
    print(f"Slice 2 loaded: {len(slice_rows)} rows (indices 134..{len(keys_sorted)-1} of {len(keys_sorted)})")

    med_pmids = sorted({r["id"].strip() for r in slice_rows if r["source"].strip() == "MED" and r["id"].strip().isdigit()})
    print(f"Fetching PubMed XML for {len(med_pmids)} MED PMIDs...")
    pm_paths = fetch_pubmed_batches(med_pmids, "pubmed_slice2", batch_size=100)
    pm_recs = parse_pubmed_xml_files(pm_paths)
    print(f"Parsed {len(pm_recs)} PubMed records")

    # Collect all PMCIDs
    pmcids = set()
    for r in slice_rows:
        if r["source"].strip() == "PMC":
            pc = norm_pmc(r["id"])
            if pc:
                pmcids.add(pc)
        pc = norm_pmc(r.get("pmcid", ""))
        if pc:
            pmcids.add(pc)
        if r["source"].strip() == "MED":
            pm = pm_recs.get(r["id"].strip(), {})
            if pm.get("pmcid"):
                pmcids.add(pm["pmcid"])
    print(f"Fetching PMC XML for {len(pmcids)} PMCIDs...")
    pmc_paths = fetch_pmc_xml_batches(sorted(pmcids), batch_size=20)
    pmc_recs = parse_pmc_xml_files(pmc_paths)
    print(f"Parsed {len(pmc_recs)} PMC XML records")

    # Fetch target PMIDs from CommentsCorrectionsList
    target_pmids = set()
    for pmid, pm in pm_recs.items():
        for cc in pm.get("cc_list", []):
            if cc["reftype"] in ("RetractionOf", "ErratumFor", "CorrigendumFor", "ExpressionOfConcernFor", "RetractionIn", "ErratumIn", "ExpressionOfConcernIn"):
                if cc["pmid"] and cc["pmid"].isdigit():
                    target_pmids.add(cc["pmid"])
    target_pmids -= set(pm_recs.keys())
    print(f"Fetching {len(target_pmids)} related target PMIDs...")
    t_paths = fetch_pubmed_batches(sorted(target_pmids), "pubmed_targets", batch_size=100) if target_pmids else []
    t_recs = parse_pubmed_xml_files(t_paths) if t_paths else {}

    out_rows = []
    status_counts = Counter()
    rel_counts = Counter()

    for idx, r in enumerate(slice_rows, start=1):
        src = r["source"].strip()
        rid = r["id"].strip()
        doi = norm_doi(r.get("doi", ""))
        pmcid = norm_pmc(r.get("pmcid", "") or (rid if src == "PMC" else ""))
        pm = pm_recs.get(rid, {}) if src == "MED" else {}
        if not doi and pm.get("doi"):
            doi = pm["doi"]
        if not pmcid and pm.get("pmcid"):
            pmcid = pm["pmcid"]
        pmc = pmc_recs.get(pmcid, {}) if pmcid else {}
        if not doi and pmc.get("doi"):
            doi = pmc["doi"]

        methods = ["frozen_snapshot:data/broad"]
        endpoints = []
        if src == "MED":
            methods.append(f"pubmed_efetch:{rid}")
            endpoints.append(f"pubmed:efetch({rid})")
        if pmcid:
            methods.append(f"pmc_efetch:{pmcid}")
            endpoints.append(f"pmc:efetch({pmcid})")

        cr = None
        full_text = (pmc.get("full_text", "") if pmc else "") or pm.get("abstract", "")
        if not full_text and doi:
            methods.append(f"crossref:{doi}")
            endpoints.append(f"crossref:{doi}")
            cr = fetch_crossref(doi)

        title = (pm.get("title") or pmc.get("title") or (cr.get("title", [""])[0] if cr and cr.get("title") else "") or "").strip()
        journal = (pm.get("journal") or pmc.get("journal") or (cr.get("container-title", [""])[0] if cr and cr.get("container-title") else "") or "").strip()
        ptypes = pm.get("pub_types", [])
        if not ptypes and pmc.get("art_type"):
            ptypes = [pmc["art_type"]]
        if not ptypes and cr and cr.get("type"):
            ptypes = [cr["type"]]
        pt_str = "; ".join(ptypes)

        # Related / target extraction
        rel_id, rel_doi, rel_title = "", "", ""
        linked_master = False
        cc_types = []
        for cc in pm.get("cc_list", []):
            cc_types.append(cc["reftype"])
            if cc["reftype"] in ("RetractionOf", "ErratumFor", "CorrigendumFor", "ExpressionOfConcernFor", "RetractionIn", "ErratumIn", "ExpressionOfConcernIn"):
                tp = cc["pmid"]
                if tp and not rel_id:
                    rel_id = f"MED:{tp}"
                    tr = t_recs.get(tp, {})
                    rel_doi = tr.get("doi", "")
                    rel_title = tr.get("title", "")
                if tp in m_pmid:
                    linked_master = True
                if rel_doi and rel_doi in m_doi:
                    linked_master = True
        for ra in pmc.get("rel_articles", []):
            if ra.get("doi") and not rel_doi:
                rel_doi = ra["doi"]
            if ra.get("doi") and ra["doi"] in m_doi:
                linked_master = True

        # Determine notice subtype and reconciliation_status
        pt_low = pt_str.lower()
        tl = title.lower()
        is_retracted_pub = "retracted publication" in pt_low or tl.startswith("retracted:") or tl.startswith("withdrawn:")
        is_retraction_notice = "retraction of publication" in pt_low or "retraction notice" in pt_low or re.search(r"^(retraction note|retraction of|retraction:|withdrawn:?\s*\[?retraction)", tl)
        is_eoc = "expression of concern" in pt_low or "expression of concern" in tl
        is_erratum = "published erratum" in pt_low or re.search(r"^(correction|corrigendum|erratum|author correction|publisher correction|addendum)\b", tl) or (pmc.get("art_type", "").lower() in ("correction", "erratum"))
        is_preprint = src == "PPR"

        asthma_rel = classify_asthma_relevance(title, rel_title, full_text)
        subtype = "other"
        access_limit = ""
        ev_loc = f"{src}:{rid}"
        ev_sum = ""
        ord_exp = ""

        if linked_master:
            status = "linked_or_duplicate_of_master"
            subtype = "linked_to_master_notice_or_target"
            ev_sum = f"Target/related record ({rel_id or rel_doi}) already present in master_notices_audit.csv."
            ord_exp = "Broad-feed record is the paired side of an already-audited record in Phase 1 master table."
        elif is_preprint:
            if re.search(r"\b(withdrawn|retracted|expression of concern|erratum|correction|corrigendum)\b", f"{tl} {(full_text or '').lower()}"):
                status = "true_omission_preprint_withdrawal_or_notice"
                subtype = "preprint_withdrawal_or_correction"
                ev_sum = f"Preprint notice/withdrawal: \"{clean_quote(title + ' ' + full_text)}\""
                ord_exp = "Preprint withdrawn or corrected by authors/server; not indexed as peer-reviewed journal notice."
            else:
                status = "false_positive_notice_flag"
                subtype = "preprint_unflagged_or_metadata_noise"
                ev_sum = f"Preprint metadata shows no withdrawal/retraction/erratum language. Title: \"{clean_quote(title)}\""
                ord_exp = "Keyword or status flag in broad index without an actual notice/withdrawal."
        elif is_retracted_pub:
            status = "true_omission_retraction"
            subtype = "retracted_publication"
            ev_sum = f"PubMed/PMC flags Retracted Publication. Title: \"{clean_quote(title)}\"" + (f" Excerpt: \"{clean_quote(full_text, 220)}\"" if full_text else "")
            ord_exp = "Broad-query record omitted from direct asthma-index.csv (often non-Title/Abstract asthma term or broad respiratory query)."
        elif is_eoc:
            status = "true_omission_eoc"
            subtype = "expression_of_concern"
            ev_sum = f"Expression of concern record. Title: \"{clean_quote(title)}\"" + (f" Excerpt: \"{clean_quote(full_text, 220)}\"" if full_text else "")
            ord_exp = "Editorial EoC notice captured by broad query."
        elif is_retraction_notice:
            status = "true_omission_retraction_notice"
            subtype = "retraction_notice"
            ev_sum = f"Retraction notice. Title: \"{clean_quote(title)}\"" + (f" Excerpt: \"{clean_quote(full_text, 220)}\"" if full_text else "")
            ord_exp = "Standalone retraction notice captured by broad query."
        elif is_erratum:
            if full_text:
                if is_substantive_erratum(title, full_text):
                    status = "true_omission_substantive_erratum"
                    subtype = "substantive_erratum"
                    ev_loc = f"{pmcid} XML" if pmc.get("full_text") else f"MED:{rid} PubMed abstract"
                    ev_sum = f"Excerpt: \"{clean_quote(full_text)}\""
                    ord_exp = "Substantive correction captured by broad query (e.g., data, figure, table, funding, or methods)."
                else:
                    status = "true_omission_minor_erratum"
                    subtype = "minor_erratum"
                    ev_loc = f"{pmcid} XML" if pmc.get("full_text") else f"MED:{rid} PubMed abstract"
                    ev_sum = f"Excerpt: \"{clean_quote(full_text)}\""
                    ord_exp = "Routine authorship/affiliation or minor typo correction."
            else:
                if re.search(r"\b(figure|table|funding|grant|data|dose|dosage|error)\b", tl):
                    status = "access_limited_unresolved"
                    subtype = "erratum_text_unavailable"
                    access_limit = "No PMC full text body or PubMed/Crossref abstract available."
                    ev_sum = f"Erratum title only (full text unavailable): \"{clean_quote(title)}\""
                    ord_exp = "Cannot verify substantive vs minor severity without publisher body text."
                else:
                    status = "true_omission_minor_erratum"
                    subtype = "erratum_metadata_only"
                    access_limit = "Metadata only; no PMC full text body or PubMed/Crossref abstract."
                    ev_sum = f"Erratum metadata only: \"{clean_quote(title)}\""
                    ord_exp = "Routine correction notice; body text not publicly deposited."
        elif not title and not full_text:
            status = "access_limited_unresolved"
            subtype = "metadata_unavailable"
            access_limit = "Record metadata could not be retrieved from PubMed, PMC, or Crossref."
            ev_sum = "Metadata unavailable after PubMed/PMC/Crossref lookups."
            ord_exp = "Unindexed or non-standard identifier in broad snapshot."
        else:
            status = "false_positive_notice_flag"
            subtype = "non_notice_record"
            ev_sum = f"PubTypes ({pt_str or 'none'}) and title show no retraction/EoC/erratum status. Title: \"{clean_quote(title)}\""
            ord_exp = "Broad-feed notice==1 flag triggered by metadata artifact (e.g., comment/letter/reply or keyword match)."

        ev_url = (
            f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
            if pmcid
            else (f"https://pubmed.ncbi.nlm.nih.gov/{rid}/" if src == "MED" else (f"https://doi.org/{doi}" if doi else ""))
        )

        status_counts[status] += 1
        rel_counts[asthma_rel] += 1

        out_rows.append(
            {
                "recon_id": f"RECON-B2-{idx:03d}",
                "feed_presence": "broad_only",
                "snapshot_file": r["_snapshot_file"],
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
                "notice_subtype": subtype,
                "asthma_relevance": asthma_rel,
                "target_or_related_id": rel_id,
                "target_or_related_doi": rel_doi,
                "evidence_url": ev_url,
                "evidence_locator": ev_loc,
                "evidence_summary": ev_sum,
                "ordinary_explanation": ord_exp,
                "access_methods_tried": ";".join(methods),
                "access_limit_detail": access_limit,
                "checked_date": CHECKED_DATE,
                "query_endpoint": ";".join(endpoints) if endpoints else "frozen_snapshot_only",
            }
        )

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"\nWrote {len(out_rows)} rows -> {OUT_CSV}")
    print("RECONCILIATION STATUS:", dict(status_counts))
    print("ASTHMA RELEVANCE:", dict(rel_counts))


if __name__ == "__main__":
    main()
