#!/usr/bin/env python3
"""Audit Phase 4 extension data/broad-only (0125..0175) notice==1 Slice 2 of 3 (indices 67..133, 67 rows)."""

import csv
import json
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
BASE_DIR = REPO_ROOT / "research" / "notices" / "extension"
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
SCRATCH_DIR = BASE_DIR / "scratch" / "broad-2"
OUT_CSV = BASE_DIR / "ext_broad_part2_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

BASE_DIRECT_FILES = [f"data/direct/index-{n:04d}.csv" for n in (0, 25, 50, 75)]
BASE_BROAD_FILES = [f"data/broad/index-{n:04d}.csv" for n in (0, 25, 50, 75, 100)]
NEW_DIRECT_FILES = [f"data/direct/index-{n:04d}.csv" for n in (100, 125, 150)]
NEW_BROAD_FILES = [f"data/broad/index-{n:04d}.csv" for n in (125, 150, 175)]

CSV_COLUMNS = [
    "ext_id",
    "feed_presence",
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
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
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


def clamp_160(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "")).strip()
    if len(s) <= 160:
        return s
    cut = s[:157].rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:-") + "..."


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


def is_in_master(row, m_doi, m_pmid, m_pmc):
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
                href = ra.attrib.get("{http://www.w3.org/1999/xlink}href", "")
                rel_articles.append({"type": ra.attrib.get("related-article-type", ""), "doi": norm_doi(href)})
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
    if re.search(r"\b(copd|airway|bronchial|wheez|allergic rhinitis|atopy|atopic|respiratory|pulmonary|lung|eosinophil|il-?4|il-?5|il-?13|ige|tslp|inhaler|corticosteroid|salbutamol|albuterol|budesonide|fluticasone|dupilumab|mepolizumab|omalizumab|allergy|allergic)\b", comb):
        return "adjacent_respiratory_or_allergy"
    if re.search(r"\basthm(a|atic|atics)\b", (text or "").lower()):
        return "incidental_mention"
    if not title and not text:
        return "unknown_or_unverified"
    return "non_asthma_broad_hit"


def erratum_substance_summary(title: str, text: str):
    """Return (is_substantive, short_non_verbatim_summary)."""
    tx = (text or "").lower()
    tl = (title or "").lower()
    comb = f"{tl} {tx}"
    if re.search(r"\b(duplicat|wrong (image|microscopy|micrograph|panel)|accidentally uploaded|re-?used)\b", tx):
        return True, "Corrects duplicated, swapped, or misplaced figure/table panel."
    if re.search(r"\b(p[- ]?value|odds ratio|hazard ratio|confidence interval|sample size|reanaly|miscalculat|reversed|transposed|statistical|incorrect value|incorrect number|data error)\b", tx):
        return True, "Corrects numerical values, statistical results, or tabular data."
    if re.search(r"\b(conflict of interest|competing interest|disclosure)\b", tx):
        return True, "Updates conflict-of-interest or competing-interest disclosure statement."
    if re.search(r"\b(funding|grant|financial support|funder)\b", tx):
        return True, "Corrects or adds funding/grant attribution statement."
    if re.search(r"\b(ethics|ethical|irb|consent)\b", tx):
        return True, "Updates ethics approval, IRB identifier, or consent statement."
    if re.search(r"\b(dosage|dosing|mg/kg|concentration|reagent|antibody|primer|protocol|method)\b", tx):
        return True, "Corrects dosing, reagent, protocol, or methods detail."
    if re.search(r"\b(figure \d+|fig\.?\s*\d+|table \d+|supplementary fig|supplementary table)\b", comb):
        return True, "Corrects figure, table, legend, or supplementary display item."
    if re.search(r"\b(author|affiliation|surname|name|orcid|corresponding|acknowledg|spelling|department|university|institute)\b", comb):
        return False, "Corrects author name, spelling, order, or affiliation metadata."
    return False, "Routine editorial, typographical, or formatting correction."


def main():
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    m_doi, m_pmid, m_pmc = load_master_sets()
    base_d = load_notices(BASE_DIRECT_FILES)
    base_b = load_notices(BASE_BROAD_FILES)
    base_keys = set(base_d.keys()) | set(base_b.keys())

    new_d = load_notices(NEW_DIRECT_FILES)
    new_b = load_notices(NEW_BROAD_FILES)

    broad_only_new = {
        k: v
        for k, v in new_b.items()
        if k not in new_d and k not in base_keys and not is_in_master(v, m_doi, m_pmid, m_pmc)
    }
    keys_sorted = sorted(broad_only_new.keys())
    print(f"Total broad_only new (0125..0175): {len(keys_sorted)}")
    slice_rows = [broad_only_new[k] for k in keys_sorted[67:134]]
    print(f"Slice 2 loaded: {len(slice_rows)} rows (indices 67..133)")

    med_pmids = sorted({r["id"].strip() for r in slice_rows if r["source"].strip() == "MED" and r["id"].strip().isdigit()})
    pm_paths = fetch_pubmed_batches(med_pmids, "pubmed_ext_b2", batch_size=100) if med_pmids else []
    pm_recs = parse_pubmed_xml_files(pm_paths)
    print(f"Parsed {len(pm_recs)} PubMed records")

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
    pmc_paths = fetch_pmc_xml_batches(sorted(pmcids), batch_size=20) if pmcids else []
    pmc_recs = parse_pmc_xml_files(pmc_paths)
    print(f"Parsed {len(pmc_recs)} PMC XML records")

    target_pmids = set()
    for pmid, pm in pm_recs.items():
        for cc in pm.get("cc_list", []):
            if cc["reftype"] in ("RetractionOf", "ErratumFor", "CorrigendumFor", "ExpressionOfConcernFor", "RetractionIn", "ErratumIn", "ExpressionOfConcernIn"):
                if cc["pmid"] and cc["pmid"].isdigit():
                    target_pmids.add(cc["pmid"])
    target_pmids -= set(pm_recs.keys())
    t_paths = fetch_pubmed_batches(sorted(target_pmids), "pubmed_targets", batch_size=100) if target_pmids else []
    t_recs = parse_pubmed_xml_files(t_paths) if t_paths else {}

    out_rows = []
    disp_c = Counter()
    sub_c = Counter()
    rel_c = Counter()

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

        methods = ["extension_snapshot:data/broad(0125..0175)"]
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

        rel_id, rel_doi, rel_title = "", "", ""
        linked_covered = False
        for cc in pm.get("cc_list", []):
            if cc["reftype"] in ("RetractionOf", "ErratumFor", "CorrigendumFor", "ExpressionOfConcernFor", "RetractionIn", "ErratumIn", "ExpressionOfConcernIn"):
                tp = cc["pmid"]
                if tp and not rel_id:
                    rel_id = f"MED:{tp}"
                    tr = t_recs.get(tp, {})
                    rel_doi = tr.get("doi", "")
                    rel_title = tr.get("title", "")
                if tp in m_pmid or ("MED", tp) in base_keys:
                    linked_covered = True
                if rel_doi and rel_doi in m_doi:
                    linked_covered = True
        for ra in pmc.get("rel_articles", []):
            if ra.get("doi") and not rel_doi:
                rel_doi = ra["doi"]
            if ra.get("doi") and ra["doi"] in m_doi:
                linked_covered = True

        pt_low = pt_str.lower()
        tl = title.lower()
        is_ret_pub = "retracted publication" in pt_low or tl.startswith("retracted:") or tl.startswith("withdrawn:")
        is_ret_notice = "retraction of publication" in pt_low or "retraction notice" in pt_low or bool(re.search(r"^(retraction note|retraction of|retraction:|notice of retraction|withdrawn:?\s*\[?retraction)", tl))
        is_eoc = "expression of concern" in pt_low or "expression of concern" in tl
        is_erratum = "published erratum" in pt_low or bool(re.search(r"^(correction|corrigendum|erratum|author correction|publisher correction|addendum)\b", tl)) or (pmc.get("art_type", "").lower() in ("correction", "erratum"))
        is_preprint = src == "PPR"
        is_patent = src == "PAT"

        asthma_rel = classify_asthma_relevance(title, rel_title, full_text)
        ev_loc = f"{src}:{rid}"
        access_limit = ""
        ord_exp = ""

        if linked_covered:
            disp = "linked_or_duplicate_of_covered"
            sub = "retraction_notice" if is_ret_notice else ("retraction" if is_ret_pub else ("eoc" if is_eoc else "minor_erratum"))
            summary = f"Paired notice or target ({rel_id or rel_doi}) already covered in baseline master or earlier snapshots."
            ord_exp = "New shard captured the linked side of a record already covered."
        elif is_patent:
            disp = "false_positive_notice_flag"
            sub = "patent_or_non_notice"
            summary = "Patent record matched notice keyword filter; not a journal retraction or erratum."
            ord_exp = "Patent metadata/title triggered regex screening."
        elif is_preprint:
            if re.search(r"\b(withdrawn|retracted|expression of concern|erratum|correction|corrigendum)\b", f"{tl} {(full_text or '').lower()}"):
                disp = "genuine_previously_missed_action"
                sub = "preprint_withdrawal_or_notice"
                summary = "Preprint withdrawn or carrying formal withdrawal/correction notice on server."
                ord_exp = "Preprint withdrawal outside journal PubMed notice feeds."
            else:
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                summary = "Preprint record shows no withdrawal, retraction, or correction status."
                ord_exp = "Keyword match in preprint metadata triggered notice flag."
        elif is_ret_pub:
            disp = "genuine_previously_missed_action"
            sub = "retraction"
            summary = f"Retracted publication indexed in PubMed/PMC ({journal[:40] or 'journal'})."
            ord_exp = "Broad-query retraction reached in newer extension shards."
        elif is_eoc:
            disp = "genuine_previously_missed_action"
            sub = "eoc"
            summary = f"Editorial expression of concern indexed in PubMed/PMC ({journal[:40] or 'journal'})."
            ord_exp = "Broad-query expression of concern reached in newer extension shards."
        elif is_ret_notice:
            disp = "genuine_previously_missed_action"
            sub = "retraction_notice"
            summary = f"Standalone retraction notice indexed in PubMed/PMC ({journal[:40] or 'journal'})."
            ord_exp = "Broad-query retraction notice reached in newer extension shards."
        elif is_erratum:
            if full_text:
                is_sub, s_txt = erratum_substance_summary(title, full_text)
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum" if is_sub else "minor_erratum"
                ev_loc = f"{pmcid} XML" if pmc.get("full_text") else f"MED:{rid} PubMed abstract"
                summary = s_txt
                ord_exp = "Broad-query correction reached in newer extension shards."
            else:
                disp = "unknown_or_access_limited"
                sub = "unknown_erratum_or_notice"
                access_limit = "No PMC full-text body or PubMed/Crossref abstract available."
                summary = "Published erratum confirmed by metadata/title; correction body unavailable."
                ord_exp = "Cannot determine substantive vs minor correction without full text."
        elif not title and not full_text:
            disp = "unknown_or_access_limited"
            sub = "unknown_erratum_or_notice"
            access_limit = "Metadata unavailable from PubMed, PMC, and Crossref."
            summary = "Record metadata could not be retrieved from public endpoints."
            ord_exp = "Unresolved identifier in extension shard."
        else:
            disp = "false_positive_notice_flag"
            sub = "not_a_notice"
            summary = f"Non-notice article ({pt_str[:45] or 'research'}) matched keyword regex without retraction/erratum status."
            ord_exp = "Physiological or lexical keyword match triggered notice flag."

        summary = clamp_160(summary)
        assert len(summary) <= 160
        ev_url = (
            f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
            if pmcid
            else (f"https://pubmed.ncbi.nlm.nih.gov/{rid}/" if src == "MED" else (f"https://doi.org/{doi}" if doi else ""))
        )

        disp_c[disp] += 1
        sub_c[sub] += 1
        rel_c[asthma_rel] += 1

        out_rows.append(
            {
                "ext_id": f"EXTB2-{idx:03d}",
                "feed_presence": "broad_only_new",
                "snapshot_file": r["_snapshot_file"],
                "source": src,
                "record_id": rid,
                "doi": doi,
                "pmcid": pmcid,
                "year": r.get("year", ""),
                "match_field": r.get("match", ""),
                "open_access": r.get("open_access", ""),
                "in_epmc": r.get("in_epmc", ""),
                "title": title,
                "journal": journal,
                "pub_types": pt_str,
                "disposition_group": disp,
                "notice_subtype": sub,
                "asthma_relevance": asthma_rel,
                "target_or_related_id": rel_id,
                "target_or_related_doi": rel_doi,
                "evidence_url": ev_url,
                "evidence_locator": ev_loc,
                "concise_summary": summary,
                "ordinary_explanation": ord_exp,
                "access_methods_tried": ";".join(methods),
                "access_limit_detail": access_limit,
                "checked_date": CHECKED_DATE,
                "query_endpoint": ";".join(endpoints) if endpoints else "extension_snapshot_only",
            }
        )

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"\nWrote {len(out_rows)} rows -> {OUT_CSV}")
    print("DISPOSITION:", dict(disp_c))
    print("SUBTYPE:", dict(sub_c))
    print("ASTHMA_RELEVANCE:", dict(rel_c))


if __name__ == "__main__":
    main()
