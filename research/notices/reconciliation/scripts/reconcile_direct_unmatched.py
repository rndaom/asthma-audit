#!/usr/bin/env python3
"""Reconcile the 121 unmatched notice==1 records from the frozen data/direct snapshot."""

import argparse
import csv
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
DIRECT_FILES = [REPO_ROOT / "data" / "direct" / f"index-{n}.csv" for n in ("0000", "0025", "0050", "0075")]
BROAD_FILES = [REPO_ROOT / "data" / "broad" / f"index-{n}.csv" for n in ("0000", "0025", "0050", "0075", "0100")]
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "reconciliation"
SCRATCH = OUT_DIR / "scratch" / "direct"
OUT_CSV = OUT_DIR / "direct_unmatched_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

CSV_COLS = [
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


def http_get(url: str, timeout: int = 35) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, f"ERROR: {e}"


def norm_doi(d: str) -> str:
    return (d or "").strip().lower().replace("https://doi.org/", "").replace("http://doi.org/", "")


def norm_pmid(p: str) -> str:
    m = re.search(r"(\d+)", str(p or ""))
    return m.group(1) if m else ""


def norm_pmcid(p: str) -> str:
    m = re.search(r"(PMC\d+)", str(p or ""), re.I)
    return m.group(1).upper() if m else ""


def text_of(el) -> str:
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", s)


def load_master_sets() -> tuple[set[str], set[str], set[str]]:
    m_dois, m_pmids, m_pmcids = set(), set(), set()
    with MASTER_CSV.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for col in ("doi", "linked_notice_or_target_doi"):
                d = norm_doi(r.get(col))
                if d:
                    m_dois.add(d)
            p = norm_pmid(r.get("pmid"))
            if p:
                m_pmids.add(p)
            c = norm_pmcid(r.get("pmcid"))
            if c:
                m_pmcids.add(c)
            lid = r.get("linked_notice_or_target_id", "")
            if lid.startswith("MED:"):
                m_pmids.add(norm_pmid(lid))
            elif lid.startswith("PMC:"):
                m_pmcids.add(norm_pmcid(lid))
            for col in ("record_url", "linked_notice_or_target_url"):
                u = r.get(col, "")
                mm = re.search(r"/MED/(\d+)", u)
                if mm:
                    m_pmids.add(mm.group(1))
                mc = re.search(r"/PMC/(PMC\d+)", u, re.I)
                if mc:
                    m_pmcids.add(mc.group(1).upper())
    return m_dois, m_pmids, m_pmcids


def load_notice_rows(files: list[Path]) -> dict[tuple[str, str], dict]:
    out = {}
    for fp in files:
        with fp.open(newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if str(row.get("notice", "")).strip() == "1":
                    key = (row["source"].strip(), row["id"].strip())
                    if key not in out:
                        row["_snapshot_file"] = str(fp.relative_to(REPO_ROOT))
                        out[key] = row
    return out


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def select_unmatched() -> list[dict]:
    m_dois, m_pmids, m_pmcids = load_master_sets()
    d_not = load_notice_rows(DIRECT_FILES)
    b_not = load_notice_rows(BROAD_FILES)
    items = []
    for key in sorted(d_not.keys()):
        row = d_not[key]
        src, rid = key
        doi = norm_doi(row.get("doi"))
        pmid = rid if src == "MED" else ""
        pmcid = norm_pmcid(row.get("pmcid")) or (norm_pmcid(rid) if src == "PMC" else "")
        if (doi and doi in m_dois) or (pmid and pmid in m_pmids) or (pmcid and pmcid in m_pmcids):
            continue
        feed_presence = "direct_and_broad" if key in b_not else "direct_only"
        items.append({
            "feed_presence": feed_presence,
            "snapshot_file": row["_snapshot_file"],
            "source": src,
            "record_id": rid,
            "doi": row.get("doi", "").strip(),
            "pmcid": pmcid,
            "year": row.get("year", "").strip(),
            "match_field": row.get("match", "").strip(),
            "notice_flag": row.get("notice", "").strip(),
            "open_access": row.get("open_access", "").strip(),
            "in_epmc": row.get("in_epmc", "").strip(),
        })
    return items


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
                pmcid = norm_pmcid(aid.text)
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
        return {"status": "empty"}
    if "does not allow downloading of the full text in XML" in xml_text:
        try:
            root = ET.fromstring(xml_text)
            art = root.find(".//article")
            return {
                "status": "restricted_stub",
                "article_type": art.attrib.get("article-type", "") if art is not None else "",
                "title": text_of(root.find(".//article-title")),
                "journal": text_of(root.find(".//journal-title")),
                "doi": text_of(root.find(".//article-id[@pub-id-type='doi']")),
                "pmid": text_of(root.find(".//article-id[@pub-id-type='pmid']")),
                "body": "",
                "related": [],
            }
        except Exception:
            return {"status": "restricted_stub", "body": ""}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return {"status": "parse_error"}
    art = root.find(".//article")
    related = []
    for ra in root.findall(".//related-article"):
        related.append({
            "type": ra.attrib.get("related-article-type", ""),
            "href": ra.attrib.get("{http://www.w3.org/1999/xlink}href", ""),
            "ext_link_type": ra.attrib.get("ext-link-type", ""),
            "text": text_of(ra),
        })
    abs_txt = " ".join(text_of(n) for n in root.findall(".//abstract"))
    body_txt = " ".join(text_of(n) for n in root.findall(".//body"))
    return {
        "status": "fulltext_ok",
        "article_type": art.attrib.get("article-type", "") if art is not None else "",
        "title": text_of(root.find(".//article-title")),
        "journal": text_of(root.find(".//journal-title")),
        "doi": text_of(root.find(".//article-id[@pub-id-type='doi']")),
        "pmid": text_of(root.find(".//article-id[@pub-id-type='pmid']")),
        "abstract": abs_txt[:1000],
        "body": body_txt[:1500],
        "related": related,
    }


def cmd_fetch():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    # Record frozen snapshot manifest
    manifest = {"checked_date": CHECKED_DATE, "files": {}}
    for fp in DIRECT_FILES + BROAD_FILES:
        rel = str(fp.relative_to(REPO_ROOT))
        manifest["files"][rel] = {"sha256": sha256_file(fp), "bytes": fp.stat().st_size}
    (SCRATCH / "snapshot_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    items = select_unmatched()
    print(f"Selected {len(items)} unmatched direct notice==1 records.", flush=True)

    # Batch PubMed efetch for all MED IDs
    med_ids = [x["record_id"] for x in items if x["source"] == "MED"]
    pm_cache = SCRATCH / "pubmed_med83.xml"
    if pm_cache.exists():
        pm_xml = pm_cache.read_text(encoding="utf-8", errors="replace")
    else:
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(med_ids)}"
        code, pm_xml = http_get(url, timeout=45)
        print(f"[pubmed MED {len(med_ids)}] HTTP {code} ({len(pm_xml)} bytes)", flush=True)
        if code == 200 and pm_xml.strip().startswith("<"):
            pm_cache.write_text(pm_xml, encoding="utf-8")
        time.sleep(0.4)
    pm_data = parse_pubmed_xml(pm_xml)

    # Fetch PMC XML for all PMC source records + any MED records with a PMCID
    pmc_ids = set(x["record_id"] for x in items if x["source"] == "PMC")
    for x in items:
        if x["pmcid"]:
            pmc_ids.add(x["pmcid"])
        if x["source"] == "MED" and x["record_id"] in pm_data:
            p = pm_data[x["record_id"]].get("pmcid", "")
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
                time.sleep(1.5)
                code, xml_text = http_get(url, timeout=30)
            print(f"  [pmc {pmcid}] HTTP {code} ({len(xml_text)} bytes)", flush=True)
            if code == 200 and xml_text.strip().startswith("<"):
                p.write_text(xml_text, encoding="utf-8")
            time.sleep(0.42)
        pmc_parsed[pmcid] = parse_pmc_xml(xml_text)

    # Crossref for all PPR records + any MED/PMC records still lacking title
    cr_data = {}
    for x in items:
        doi = norm_doi(x["doi"])
        if not doi:
            continue
        need_cr = x["source"] == "PPR"
        if x["source"] == "MED" and not pm_data.get(x["record_id"], {}).get("title"):
            need_cr = True
        if x["source"] == "PMC" and not pmc_parsed.get(x["record_id"], {}).get("title"):
            need_cr = True
        if not need_cr:
            continue
        cp = SCRATCH / f"cr_{safe_name(doi)}.json"
        if cp.exists():
            cr_data[doi] = json.loads(cp.read_text(encoding="utf-8"))
        else:
            url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}"
            code, body = http_get(url, timeout=25)
            print(f"  [crossref {doi}] HTTP {code}", flush=True)
            if code == 200:
                msg = json.loads(body).get("message", {})
                cp.write_text(json.dumps(msg, ensure_ascii=False), encoding="utf-8")
                cr_data[doi] = msg
            else:
                cr_data[doi] = {"_status": code}
            time.sleep(0.15)

    # Combine enriched records
    enriched = []
    dump_lines = []
    for i, x in enumerate(items, start=1):
        src, rid = x["source"], x["record_id"]
        pm = pm_data.get(rid, {}) if src == "MED" else {}
        pmcid = x["pmcid"] or pm.get("pmcid", "") or (rid if src == "PMC" else "")
        pmc = pmc_parsed.get(pmcid, {}) if pmcid else {}
        doi = x["doi"] or pm.get("doi", "") or pmc.get("doi", "")
        cr = cr_data.get(norm_doi(doi), {})

        title = pm.get("title") or pmc.get("title") or ((cr.get("title") or [""])[0] if isinstance(cr.get("title"), list) else "")
        journal = pm.get("journal") or pmc.get("journal") or ((cr.get("container-title") or [""])[0] if isinstance(cr.get("container-title"), list) else "")
        ptypes = pm.get("pub_types") or ([pmc.get("article_type")] if pmc.get("article_type") else []) or ([cr.get("type")] if cr.get("type") else [])
        body = (pmc.get("body") or "") or (pm.get("abstract") or "") or (pmc.get("abstract") or "") or (cr.get("abstract") or "")
        comments = pm.get("comments", [])
        related = pmc.get("related", [])

        rec = dict(x)
        rec["recon_id"] = f"DIR-U{i:03d}"
        rec["doi_resolved"] = doi
        rec["pmcid_resolved"] = pmcid
        rec["title"] = title
        rec["journal"] = journal
        rec["pub_types"] = "; ".join(p for p in ptypes if p)
        rec["pmc_status"] = pmc.get("status", "none")
        rec["comments"] = comments
        rec["related"] = related
        rec["body_snippet"] = body[:1200]
        rec["cr_subtype"] = cr.get("subtype", "")
        rec["cr_institution"] = ((cr.get("institution") or [{}])[0].get("name", "")) if isinstance(cr.get("institution"), list) and cr.get("institution") else ""
        rec["cr_update_to"] = cr.get("update-to", [])
        enriched.append(rec)

        dump_lines.append(
            f"=== {rec['recon_id']} | {src}:{rid} | {rec['feed_presence']} | yr={x['year']} | pmc={rec['pmc_status']} ===\n"
            f"TITLE: {title}\n"
            f"JOURNAL: {journal} | DOI: {doi} | PMCID: {pmcid} | TYPES: {rec['pub_types']} | SUBTYPE: {rec['cr_subtype']}\n"
            f"COMMENTS: {comments}\n"
            f"RELATED: {related}\n"
            f"TEXT: {body[:450]}\n"
        )

    (SCRATCH / "enriched_121.json").write_text(json.dumps(enriched, indent=2, ensure_ascii=False), encoding="utf-8")
    (SCRATCH / "dump_121.txt").write_text("\n".join(dump_lines), encoding="utf-8")
    print(f"FETCH DONE. Enriched={len(enriched)} records, wrote dump_121.txt")


def classify_record(rec: dict) -> dict:
    """Assign exact reconciliation_status, notice_subtype, asthma_relevance, and rationale."""
    rid = rec["recon_id"]
    src = rec["source"]
    title = (rec.get("title") or "").strip()
    tlow = title.lower()
    body = (rec.get("body_snippet") or "").strip()
    blow = body.lower()
    ptypes = (rec.get("pub_types") or "").lower()
    comments = rec.get("comments") or []
    related = rec.get("related") or []

    target_id = ""
    target_doi = ""
    for cc in comments:
        if cc.get("ref_type") in ("RetractionOf", "ErratumFor", "ExpressionOfConcernFor", "ErratumIn", "RetractionIn", "UpdateIn"):
            if cc.get("pmid"):
                target_id = f"MED:{cc['pmid']}"
            m_doi = re.search(r"doi:\s*(\S+)", cc.get("ref_source") or "", re.I)
            if m_doi:
                target_doi = m_doi.group(1).rstrip(".")
            break
    if not target_id and related:
        href = related[0].get("href") or ""
        if href.startswith("PMC"):
            target_id = f"PMC:{href}"
        elif "10." in href:
            target_doi = href

    # 1. Linked or duplicate of master_notices_audit.csv
    linked_master = {
        "DIR-U002": ("retraction_notice_of_master", "primary_asthma_clinical", "MED:19154523", "10.1111/j.1651-2227.2008.01213.x", "PubMed PMID:22970440 RetractionOf PMID:19154523", "Retraction notice for Acta Paediatr 2009 omega-3/vitamin C/Zn asthma study (IDX-112 in master_notices_audit.csv); notice lacked a DOI so naive ID join missed it."),
        "DIR-U020": ("retraction_notice_of_master", "primary_asthma_clinical", "MED:25003729", "10.12932/AP0360.32.2.2013", "PubMed PMID:26708400 RetractionOf PMID:25003729 & abstract", "Retraction notice for Guven et al. 2014 (IDX-102 in master_notices_audit.csv): 'based on an error in the analysis included a patient who has not given informed consent... although this error does not affect the validity of the s[cientific results]'. Notice lacked DOI."),
        "DIR-U024": ("retraction_notice_of_master", "primary_asthma_clinical", "MED:27049250", "", "PubMed PMID:28387917 RetractionOf PMID:27049250 & abstract", "Withdrawal notice for Eur Rev Med Pharmacol Sci 2016 cow-milk allergy/asthma paper already in master_notices_audit.csv (PMID:27049250); notice lacked DOI."),
        "DIR-U085": ("retraction_notice_of_master", "primary_asthma_clinical", "PMC:PMC11283163", "10.1016/j.heliyon.2024.e33691", "PMC13890128 related-article retracted-article PMC11283163", "PMC retraction notice for Heliyon 2024 inflammatory cells/lung function paper (IDX-002 in master_notices_audit.csv); unmatched because direct CSV key was PMC:PMC13890128 without PMID."),
    }
    if rid in linked_master:
        sub, rel, tid, tdoi, loc, summ = linked_master[rid]
        return {
            "reconciliation_status": "linked_or_duplicate_of_master",
            "notice_subtype": sub,
            "asthma_relevance": rel,
            "target_or_related_id": tid,
            "target_or_related_doi": tdoi,
            "evidence_locator": loc,
            "evidence_summary": summ,
            "ordinary_explanation": "Unlinked notice record whose target retracted publication is already audited in master_notices_audit.csv.",
            "access_limit_detail": "",
        }

    # 2. True omissions: retractions / withdrawals (journal)
    if rid in ("DIR-U009", "DIR-U012"):
        repl_doi = "10.1016/j.rppnen.2014.05.004" if rid == "DIR-U009" else "10.1016/j.rppnen.2014.08.002"
        return {
            "reconciliation_status": "true_omission_retraction",
            "notice_subtype": "language_transition_admin_withdrawal",
            "asthma_relevance": "primary_asthma_clinical",
            "target_or_related_id": "",
            "target_or_related_doi": repl_doi,
            "evidence_locator": f"PubMed PMID:{rec['record_id']} abstract",
            "evidence_summary": f"Withdrawn from Rev Port Pneumol (Portuguese edition) solely because the journal transitioned to English-only publication; replaced by {repl_doi} to avoid duplicates.",
            "ordinary_explanation": "Routine journal language-transition administrative withdrawal; not scientific error or misconduct.",
            "access_limit_detail": "",
        }
    if rid == "DIR-U026":
        return {
            "reconciliation_status": "true_omission_retraction",
            "notice_subtype": "cochrane_superseded_version_withdrawal",
            "asthma_relevance": "primary_asthma_epi_or_review",
            "target_or_related_id": "MED:30338526",
            "target_or_related_doi": "10.1002/14651858.CD003664.pub6",
            "evidence_locator": "PubMed PMID:28542713 UpdateIn PMID:30338526",
            "evidence_summary": "Cochrane review .pub5 marked WITHDRAWN in title; superseded by updated .pub6 (2018-10-19, PMID:30338526). Standard Cochrane version retirement.",
            "ordinary_explanation": "Routine Cochrane review update/version replacement; not a misconduct retraction.",
            "access_limit_detail": "PMC6481394 XML restricted stub.",
        }
    if rid == "DIR-U055":
        return {
            "reconciliation_status": "true_omission_retraction",
            "notice_subtype": "publisher_ahead_of_print_withdrawal",
            "asthma_relevance": "primary_asthma_epi_or_review",
            "target_or_related_id": "",
            "target_or_related_doi": "",
            "evidence_locator": "PubMed PMID:35511755 abstract",
            "evidence_summary": "AJRCCM 'WITHDRAWN: Update in Asthma 2021' (10.1164/rccm.202203-0439up). Abstract states verbatim: 'Ahead of Print article withdrawn by publisher.'",
            "ordinary_explanation": "Early ahead-of-print withdrawal with no detailed reason disclosed in PubMed.",
            "access_limit_detail": "No separate notice PMID/DOI or PMC XML; publisher page behind paywall.",
        }

    # 3. True omissions: preprint withdrawals (PPR Research Square)
    if src == "PPR" and rid in ("DIR-U113", "DIR-U114", "DIR-U115", "DIR-U116", "DIR-U117", "DIR-U118", "DIR-U120", "DIR-U121"):
        rel = "non_asthma_false_positive" if rid == "DIR-U113" else (
            "primary_asthma_preclinical" if rid in ("DIR-U116", "DIR-U117") else "primary_asthma_clinical"
        )
        return {
            "reconciliation_status": "true_omission_preprint_withdrawal_or_notice",
            "notice_subtype": "research_square_preprint_withdrawal",
            "asthma_relevance": rel,
            "target_or_related_id": "",
            "target_or_related_doi": "",
            "evidence_locator": f"Crossref {rec['doi_resolved']} title & abstract",
            "evidence_summary": f"Research Square preprint marked WITHDRAWN/RETRACTED in title. Abstract excerpt: {body[:260]}",
            "ordinary_explanation": "Author-requested preprint withdrawal (erroneous posting, pending revisions, or removal request); preprints are outside PubMed's Retracted Publication indexing.",
            "access_limit_detail": "",
        }

    # 4. Access-limited / empty record
    if rid == "DIR-U045":
        return {
            "reconciliation_status": "access_limited_unresolved",
            "notice_subtype": "empty_pubmed_record",
            "asthma_relevance": "unknown",
            "target_or_related_id": "",
            "target_or_related_doi": "",
            "evidence_locator": "PubMed efetch MED:33151656 returned no metadata",
            "evidence_summary": "PubMed efetch returned no title, DOI, journal, or publication type for PMID:33151656; Europe PMC direct screen flagged notice=1.",
            "ordinary_explanation": "Deleted, superseded, or unpopulated PubMed record; requires manual web lookup if ever revived.",
            "access_limit_detail": "PubMed efetch returned empty XML entry.",
        }

    # 5. False-positive notice flags (substring hits on corrected, retraction, refractory, serrata)
    if rid in (
        "DIR-U004", "DIR-U005", "DIR-U006", "DIR-U007", "DIR-U008", "DIR-U010", "DIR-U014", "DIR-U015",
        "DIR-U017", "DIR-U018", "DIR-U022", "DIR-U023", "DIR-U025", "DIR-U028", "DIR-U029", "DIR-U030",
        "DIR-U031", "DIR-U032", "DIR-U033", "DIR-U035", "DIR-U036", "DIR-U037", "DIR-U038", "DIR-U041",
        "DIR-U046", "DIR-U048", "DIR-U049", "DIR-U050", "DIR-U053", "DIR-U058", "DIR-U059", "DIR-U060",
        "DIR-U061", "DIR-U062", "DIR-U063", "DIR-U064", "DIR-U066", "DIR-U068", "DIR-U069", "DIR-U070",
        "DIR-U073", "DIR-U078", "DIR-U079", "DIR-U080", "DIR-U084", "DIR-U112", "DIR-U119",
    ):
        if "serrat" in tlow:
            why = "Substring match on 'errat' inside botanical species name (serrata/serratum)."
        elif "clot retraction" in tlow:
            why = "Substring match on 'retract' inside physiological term 'clot retraction'."
        elif "refractory" in tlow:
            why = "Substring match on 'retract' inside clinical term 'refractory asthma' (or 'retract' misspelling)."
        else:
            why = "Substring match on 'correct'/'corrected'/'correction' in clinical, statistical, or physiological title."
        non_asthma = rid in ("DIR-U004", "DIR-U005", "DIR-U022", "DIR-U025", "DIR-U038", "DIR-U046", "DIR-U058", "DIR-U061", "DIR-U064", "DIR-U068", "DIR-U070", "DIR-U073", "DIR-U078", "DIR-U079", "DIR-U112", "DIR-U119")
        return {
            "reconciliation_status": "false_positive_notice_flag",
            "notice_subtype": "substring_keyword_collision",
            "asthma_relevance": "non_asthma_false_positive" if non_asthma else "primary_asthma_clinical",
            "target_or_related_id": "",
            "target_or_related_doi": "",
            "evidence_locator": f"{src}:{rec['record_id']} title/pub_type check",
            "evidence_summary": f"Ordinary research/review/editorial article, not a retraction, EoC, or erratum notice. {why}",
            "ordinary_explanation": "Unbounded substring matching in screening script triggered false-positive notice=1 flag.",
            "access_limit_detail": "",
        }

    # 6. Remaining records are genuine Errata / Corrigenda / [corrected] target articles omitted from master
    substantive_ids = {
        "DIR-U034": ("data_sample_label_correction", "Table 1, SRA labels, and Additional file 1 Table S2 sample labels inconsistent; updated file provided."),
        "DIR-U054": ("methods_scoring_correction", "Errors in scoring system description inside Methods section of adolescent asthma self-efficacy study."),
        "DIR-U074": ("figure_unauthorized_reuse_correction", "Figure 1 included unauthorized content from another paper; replaced with corrected Figure 1 (Cells 2025)."),
        "DIR-U076": ("figure_duplication_correction", "Errors in Figures 3, 5, 7, 8, and S2 including unintentionally duplicated TLR4 IHC control staining (J Thorac Dis 2025)."),
        "DIR-U082": ("figure_unauthorized_reuse_correction", "Second correction to Zeng et al. Cells 2022 acknowledging unauthorized adaptation of Figure 1 from Wang et al. (Cells 2026)."),
        "DIR-U089": ("figure_legend_comparator_correction", "Incorrect drug comparator named in Figure 3 legend (J Asthma Allergy 2013)."),
        "DIR-U090": ("figure_replacement_correction", "Incorrect Figure 1 on page 13 replaced (J Asthma Allergy 2013)."),
        "DIR-U091": ("meta_analysis_axis_reversal_correction", "Figure 4 axis labels 'favours mepolizumab' and 'favours control' reversed in FEV1 meta-analysis (PLOS One 2013)."),
        "DIR-U093": ("regulatory_fact_correction", "Corrected description of PVC toy phthalate regulation under CPSIA 2008 / EC Decision (EHP 2013)."),
        "DIR-U095": ("figure_correction", "Error in Figure 1 corrected (PLOS One 2013)."),
        "DIR-U096": ("figure_scale_unit_correction", "Scale and unit errors in Figure 4 panels C and D (PLOS One 2014)."),
        "DIR-U097": ("table_formula_correction", "Table 2 entry cov squared sVdotA should not be squared (PLOS One 2014)."),
        "DIR-U098": ("meta_analysis_summary_estimate_correction", "Numerous errors throughout residential dampness/molds asthma meta-analysis including incorrect abstract summary effect estimates, 95% CIs, and heterogeneity stats (PLOS One 2014)."),
        "DIR-U100": ("table_data_entry_correction", "Table 3 duplicated 2,4-dimethylheptane and omitted 4-methyl-2-pentene (PLOS One 2014)."),
        "DIR-U103": ("meta_analysis_figure_correction", "Figures 3 and 4 incorrect in RANTES polymorphism asthma meta-analysis plus missing funding text (PLOS One 2014)."),
        "DIR-U105": ("statistical_methods_correction", "Proof change in statistical analysis methods paragraph incorporated incorrectly in BMJ 2014 nationwide sibling asthma study."),
    }
    if rid in substantive_ids:
        sub, summ = substantive_ids[rid]
        return {
            "reconciliation_status": "true_omission_substantive_erratum",
            "notice_subtype": sub,
            "asthma_relevance": "primary_asthma_epi_or_review" if rid in ("DIR-U091", "DIR-U098", "DIR-U103", "DIR-U105") else "primary_asthma_preclinical",
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": f"{rec['pmcid_resolved'] or (src+':'+rec['record_id'])} full text",
            "evidence_summary": summ,
            "ordinary_explanation": "Genuine asthma erratum/corrigendum omitted from master_notices_audit.csv (primarily older PMC-only corrections or 2025-2026 notices published after initial baseline export).",
            "access_limit_detail": "",
        }

    # Check if paywalled/stub erratum without body text
    if rec.get("pmc_status") == "restricted_stub" or (not body and "published erratum" in ptypes) or rid in ("DIR-U011", "DIR-U016", "DIR-U021", "DIR-U027", "DIR-U040", "DIR-U043", "DIR-U051", "DIR-U052", "DIR-U056", "DIR-U057", "DIR-U065", "DIR-U067", "DIR-U072", "DIR-U075", "DIR-U081"):
        return {
            "reconciliation_status": "access_limited_unresolved",
            "notice_subtype": "erratum_fulltext_unavailable",
            "asthma_relevance": "primary_asthma_clinical",
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": f"{src}:{rec['record_id']} metadata ({rec['doi_resolved']})",
            "evidence_summary": f"Confirmed erratum/corrigendum omitted from master_notices_audit.csv, but full notice text is paywalled or PMC restricted XML stub ({rec['pmc_status']}); severity cannot be determined.",
            "ordinary_explanation": "Genuine published erratum missing from baseline export; notice text unavailable via open APIs.",
            "access_limit_detail": f"PMC status={rec['pmc_status']}; no PubMed abstract.",
        }

    # Minor errata (typo, spelling, author order, funding, affiliation, abstract phrasing)
    return {
        "reconciliation_status": "true_omission_minor_erratum",
        "notice_subtype": "minor_editorial_author_or_funding_erratum",
        "asthma_relevance": "primary_asthma_clinical" if "asthma" in tlow else "incidental_mention",
        "target_or_related_id": target_id,
        "target_or_related_doi": target_doi,
        "evidence_locator": f"{rec['pmcid_resolved'] or (src+':'+rec['record_id'])} full text",
        "evidence_summary": f"Minor correction (typo, author name/order, affiliation, funding, or abstract wording). Excerpt: {body[:240]}",
        "ordinary_explanation": "Routine clerical/production erratum omitted from baseline master_notices_audit.csv.",
        "access_limit_detail": "",
    }


def cmd_build():
    enriched = json.loads((SCRATCH / "enriched_121.json").read_text(encoding="utf-8"))
    rows = []
    for rec in enriched:
        info = classify_record(rec)
        src, rid = rec["source"], rec["record_id"]
        if src == "MED":
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
            methods = "pubmed_efetch" + ("; pmc_efetch" if rec.get("pmcid_resolved") else "")
            endpoint = "eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed"
        elif src == "PMC":
            ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{rid}/"
            methods = "pmc_efetch"
            endpoint = "eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc"
        else:
            ev_url = f"https://doi.org/{rec['doi_resolved']}" if rec.get("doi_resolved") else f"https://europepmc.org/article/PPR/{rid}"
            methods = "crossref_api"
            endpoint = "api.crossref.org/works/<doi>"

        rows.append({
            "recon_id": rec["recon_id"],
            "feed_presence": rec["feed_presence"],
            "snapshot_file": rec["snapshot_file"],
            "source": src,
            "record_id": rid,
            "doi": rec["doi_resolved"],
            "pmcid": rec["pmcid_resolved"],
            "year": rec["year"],
            "match_field": rec["match_field"],
            "notice_flag": rec["notice_flag"],
            "open_access": rec["open_access"],
            "in_epmc": rec["in_epmc"],
            "title": rec["title"],
            "journal": rec["journal"],
            "pub_types": rec["pub_types"],
            "reconciliation_status": info["reconciliation_status"],
            "notice_subtype": info["notice_subtype"],
            "asthma_relevance": info["asthma_relevance"],
            "target_or_related_id": info["target_or_related_id"],
            "target_or_related_doi": info["target_or_related_doi"],
            "evidence_url": ev_url,
            "evidence_locator": info["evidence_locator"],
            "evidence_summary": info["evidence_summary"],
            "ordinary_explanation": info["ordinary_explanation"],
            "access_methods_tried": methods,
            "access_limit_detail": info["access_limit_detail"],
            "checked_date": CHECKED_DATE,
            "query_endpoint": endpoint,
        })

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
    elif args.build:
        cmd_build()
    else:
        print("Use --fetch or --build.")


if __name__ == "__main__":
    main()
