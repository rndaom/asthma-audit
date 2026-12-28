#!/usr/bin/env python3
"""Audit the 79 truly new notice==1 records in data/direct/index-{0100,0125,0150}.csv."""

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
BASE_DIRECT = [REPO_ROOT / "data" / "direct" / f"index-{n}.csv" for n in ("0000", "0025", "0050", "0075")]
BASE_BROAD = [REPO_ROOT / "data" / "broad" / f"index-{n}.csv" for n in ("0000", "0025", "0050", "0075", "0100")]
EXT_DIRECT = [REPO_ROOT / "data" / "direct" / f"index-{n}.csv" for n in ("0100", "0125", "0150")]
EXT_BROAD = [REPO_ROOT / "data" / "broad" / f"index-{n}.csv" for n in ("0125", "0150", "0175")]
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "extension"
SCRATCH = OUT_DIR / "scratch" / "direct"
OUT_CSV = OUT_DIR / "ext_direct_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

CSV_COLS = [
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


def http_get(url: str, timeout: int = 35) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, f"ERROR: {e}"


def ndoi(d: str) -> str:
    return (d or "").strip().lower().replace("https://doi.org/", "").replace("http://doi.org/", "")


def npmid(p: str) -> str:
    m = re.search(r"(\d+)", str(p or ""))
    return m.group(1) if m else ""


def npmcid(p: str) -> str:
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
                if ndoi(r.get(col)):
                    m_dois.add(ndoi(r.get(col)))
            if npmid(r.get("pmid")):
                m_pmids.add(npmid(r.get("pmid")))
            if npmcid(r.get("pmcid")):
                m_pmcids.add(npmcid(r.get("pmcid")))
            lid = r.get("linked_notice_or_target_id", "")
            if lid.startswith("MED:"):
                m_pmids.add(npmid(lid))
            elif lid.startswith("PMC:"):
                m_pmcids.add(npmcid(lid))
            for col in ("record_url", "linked_notice_or_target_url"):
                u = r.get(col, "")
                mm = re.search(r"/MED/(\d+)", u)
                if mm:
                    m_pmids.add(mm.group(1))
                mc = re.search(r"/PMC/(PMC\d+)", u, re.I)
                if mc:
                    m_pmcids.add(mc.group(1).upper())
    return m_dois, m_pmids, m_pmcids


def select_new_direct() -> list[dict]:
    m_dois, m_pmids, m_pmcids = load_master_sets()
    base_keys = set()
    for fp in BASE_DIRECT + BASE_BROAD:
        with fp.open(newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if str(r.get("notice", "")).strip() == "1":
                    base_keys.add((r["source"].strip(), r["id"].strip()))

    ext_b_keys = set()
    for fp in EXT_BROAD:
        if not fp.exists():
            continue
        with fp.open(newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if str(r.get("notice", "")).strip() == "1":
                    ext_b_keys.add((r["source"].strip(), r["id"].strip()))

    found = {}
    for fp in EXT_DIRECT:
        with fp.open(newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if str(r.get("notice", "")).strip() == "1":
                    key = (r["source"].strip(), r["id"].strip())
                    if key in base_keys:
                        continue
                    doi = ndoi(r.get("doi"))
                    pmid = key[1] if key[0] == "MED" else ""
                    pmcid = npmcid(r.get("pmcid")) or (npmcid(key[1]) if key[0] == "PMC" else "")
                    if (doi and doi in m_dois) or (pmid and pmid in m_pmids) or (pmcid and pmcid in m_pmcids):
                        continue
                    if key not in found:
                        found[key] = {
                            "feed_presence": "direct_and_broad" if key in ext_b_keys else "direct_only",
                            "snapshot_file": str(fp.relative_to(REPO_ROOT)),
                            "source": key[0],
                            "record_id": key[1],
                            "doi": r.get("doi", "").strip(),
                            "pmcid": pmcid,
                            "year": r.get("year", "").strip(),
                            "match_field": r.get("match", "").strip(),
                            "open_access": r.get("open_access", "").strip(),
                            "in_epmc": r.get("in_epmc", "").strip(),
                        }

    return [found[k] for k in sorted(found.keys())]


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
        "abstract": abs_txt[:800],
        "body": body_txt[:1500],
        "related": related,
    }


def cmd_fetch():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    items = select_new_direct()
    print(f"Selected {len(items)} truly new extension direct notice==1 records.", flush=True)

    # Batch PubMed efetch for all MED IDs
    med_ids = [x["record_id"] for x in items if x["source"] == "MED"]
    pm_cache = SCRATCH / "pubmed_med44.xml"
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

    # Fetch PMC XML for all PMC source records + MED records with PMCID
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

    # Save enriched records + dump
    enriched = []
    dump = []
    for i, x in enumerate(items, start=1):
        src, rid = x["source"], x["record_id"]
        pm = pm_data.get(rid, {}) if src == "MED" else {}
        pmcid = x["pmcid"] or pm.get("pmcid", "") or (rid if src == "PMC" else "")
        pmc = pmc_parsed.get(pmcid, {}) if pmcid else {}
        doi = x["doi"] or pm.get("doi", "") or pmc.get("doi", "")
        title = pm.get("title") or pmc.get("title") or ""
        journal = pm.get("journal") or pmc.get("journal") or ""
        ptypes = pm.get("pub_types") or ([pmc.get("article_type")] if pmc.get("article_type") else [])
        body = (pmc.get("body") or "") or (pm.get("abstract") or "") or (pmc.get("abstract") or "")
        comments = pm.get("comments", [])
        related = pmc.get("related", [])

        rec = dict(x)
        rec["ext_id"] = f"EXTD-{i:03d}"
        rec["doi_resolved"] = doi
        rec["pmcid_resolved"] = pmcid
        rec["title"] = title
        rec["journal"] = journal
        rec["pub_types"] = "; ".join(p for p in ptypes if p)
        rec["pmc_status"] = pmc.get("status", "none")
        rec["comments"] = comments
        rec["related"] = related
        rec["body_snippet"] = body[:1000]
        enriched.append(rec)

        dump.append(
            f"=== {rec['ext_id']} | {src}:{rid} | {rec['feed_presence']} | yr={x['year']} | pmc={rec['pmc_status']} ===\n"
            f"TITLE: {title}\n"
            f"JOURNAL: {journal} | DOI: {doi} | PMCID: {pmcid} | TYPES: {rec['pub_types']}\n"
            f"COMMENTS: {comments}\n"
            f"RELATED: {[(r['type'], r['href']) for r in related]}\n"
            f"TEXT: {body[:320]}\n"
        )

    (SCRATCH / "enriched_79.json").write_text(json.dumps(enriched, indent=2, ensure_ascii=False), encoding="utf-8")
    (SCRATCH / "dump_79.txt").write_text("\n".join(dump), encoding="utf-8")
    print(f"FETCH DONE. Enriched={len(enriched)} records, wrote dump_79.txt")


def classify_ext(rec: dict) -> dict:
    """Return exact allowed disposition_group, notice_subtype, asthma_relevance, summary (<=160 chars)."""
    eid = rec["ext_id"]
    src = rec["source"]
    rid = rec["record_id"]
    title = (rec.get("title") or "").strip()
    tlow = title.lower()
    comments = rec.get("comments") or []
    related = rec.get("related") or []

    target_id = ""
    target_doi = ""
    for cc in comments:
        if cc.get("ref_type") in ("RetractionOf", "ErratumFor", "ErratumIn", "UpdateOf"):
            if cc.get("pmid"):
                target_id = f"MED:{cc['pmid']}"
            md = re.search(r"doi:\s*(\S+)", cc.get("ref_source") or "", re.I)
            if md:
                target_doi = md.group(1).rstrip(".")
            break
    if not target_id and related:
        href = related[0].get("href") or ""
        if href.startswith("PMC"):
            target_id = f"PMC:{href}"

    # 1. Patent records (not notices)
    if src == "PAT":
        return {
            "disposition_group": "false_positive_notice_flag",
            "notice_subtype": "patent_or_non_notice",
            "asthma_relevance": "unknown_or_unverified",
            "target_or_related_id": "",
            "target_or_related_doi": "",
            "evidence_locator": f"Europe PMC PAT:{rid} record metadata",
            "concise_summary": f"Patent filing ({rid}), not a scholarly retraction, EoC, or erratum notice.",
            "ordinary_explanation": "Patent document matched notice keyword screening in Europe PMC.",
            "access_limit_detail": "Full patent text not fetched via PubMed/PMC APIs.",
        }

    # 2. Retraction notices (3 historical asthma retractions!)
    ret_notices = {
        "EXTD-026": ("MED:17237576", "", "direct_asthma", "Retraction notice (Iran J Allergy Asthma Immunol 2008) for 2006 air pollution and asthma cytokine study."),
        "EXTD-028": ("", "10.1177/1753465809339327", "direct_asthma", "Retraction notice (Ther Adv Respir Dis 2009) for hyaluronic acid bronchoconstriction study in asthma."),
        "EXTD-034": ("MED:19215781", "10.1016/j.jaci.2008.11.012", "direct_asthma", "Retraction notice (JACI 2011) for 2009 meeting abstract on exhaled-breath rhinovirus in asthmatic children."),
    }
    if eid in ret_notices:
        tid, tdoi, rel, summ = ret_notices[eid]
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": "retraction_notice",
            "asthma_relevance": rel,
            "target_or_related_id": tid,
            "target_or_related_doi": tdoi,
            "evidence_locator": f"PubMed PMID:{rid} Retraction Notice / RetractionOf",
            "concise_summary": summ,
            "ordinary_explanation": "Historical 2008-2011 retraction notice outside the earlier baseline index export.",
            "access_limit_detail": "Full notice reason text unavailable via PubMed/PMC API.",
        }

    # 3. Cochrane WITHDRAWN reviews (2)
    if eid == "EXTD-021":
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": "retraction",
            "asthma_relevance": "adjacent_respiratory_or_allergy",
            "target_or_related_id": "MED:12137717",
            "target_or_related_doi": "10.1002/14651858.CD003795",
            "evidence_locator": "PubMed PMID:17636737 title & UpdateOf",
            "concise_summary": "Cochrane 2007 withdrawn review on cow's milk avoidance and childhood wheeze (routine Cochrane version retirement).",
            "ordinary_explanation": "Standard Cochrane review withdrawal/version lifecycle; not misconduct.",
            "access_limit_detail": "PMC10680424 XML restricted stub.",
        }
    if eid == "EXTD-033":
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": "retraction",
            "asthma_relevance": "non_asthma_broad_hit",
            "target_or_related_id": "MED:17443554",
            "target_or_related_doi": "10.1002/14651858.CD004724.pub2",
            "evidence_locator": "PubMed PMID:20927739 title & UpdateOf",
            "concise_summary": "Cochrane 2010 withdrawn review on childhood epilepsy self-management (non-asthma hit).",
            "ordinary_explanation": "Routine Cochrane withdrawal unrelated to asthma.",
            "access_limit_detail": "Full withdrawal rationale absent from PubMed abstract.",
        }

    # 4. Full-text confirmed substantive errata (6)
    substantive = {
        "EXTD-037": ("direct_asthma", "PubMed PMID:27385580 abstract", "Unit error corrected (mg/ml to ug/ml) for anti-asthmatic thiosulfinates in text and Table 1."),
        "EXTD-058": ("direct_asthma", "PMC2713211 full text", "Diagnostic FeNO cutoff correction evaluating <=16 ppb versus <=12 ppb in general practice asthma."),
        "EXTD-059": ("direct_asthma", "PMC2738648 full text", "Figure 3 replaced as incorrect in ACSL3 methylation and childhood asthma study (PLoS One 2009)."),
        "EXTD-069": ("direct_asthma", "PMC3388664 full text", "Multiple incorrect data values corrected in Table 2 of N=218 acute dyspnea/asthma cohort (Crit Care 2011)."),
        "EXTD-071": ("direct_asthma", "PMC3677271 full text", "Table values corrected in budesonide/formoterol pMDI worsening-asthma study (Drugs R&D 2012)."),
        "EXTD-072": ("direct_asthma", "PMC3944982 full text", "Results risks and 95% CIs converted from percentages to relative risks (Bronx asthma study, EHP 2011)."),
    }
    if eid in substantive:
        rel, loc, summ = substantive[eid]
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": "substantive_erratum",
            "asthma_relevance": rel,
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": loc,
            "concise_summary": summ,
            "ordinary_explanation": "Historical 1999-2012 substantive erratum outside the baseline index window.",
            "access_limit_detail": "",
        }

    # 5. Full-text confirmed minor errata (3)
    minor = {
        "EXTD-061": ("direct_asthma", "PMC2791685 full text", "Author name spelling corrected (Willis-Owen) in Mexican childhood asthma GWAS (PLoS Genet 2009)."),
        "EXTD-068": ("direct_asthma", "PMC3321056 full text", "Missing ERC grant funding acknowledgement added (PLoS Pathog 2012)."),
        "EXTD-070": ("direct_asthma", "PMC3390119 full text", "Author name spelling corrected (Devala to Deval) in Delhi indoor fungi asthma study."),
    }
    if eid in minor:
        rel, loc, summ = minor[eid]
        return {
            "disposition_group": "genuine_previously_missed_action",
            "notice_subtype": "minor_erratum",
            "asthma_relevance": rel,
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": loc,
            "concise_summary": summ,
            "ordinary_explanation": "Routine historical clerical/funding erratum omitted from baseline index.",
            "access_limit_detail": "",
        }

    # 6. False-positive notice flags (substring hits on correction/corrected/errat)
    fp_ids = {
        "EXTD-005", "EXTD-007", "EXTD-008", "EXTD-009", "EXTD-010", "EXTD-014", "EXTD-018",
        "EXTD-020", "EXTD-022", "EXTD-024", "EXTD-025", "EXTD-030", "EXTD-031", "EXTD-032",
        "EXTD-035", "EXTD-040", "EXTD-041", "EXTD-042", "EXTD-043", "EXTD-044",
    }
    if eid in fp_ids:
        if "serrat" in tlow:
            why = "Substring hit on 'errat' inside Boswellia serrata / Clerodendron serratum."
        else:
            why = "Substring hit on 'correct'/'corrected'/'correction' in ordinary clinical or statistical title."
        rel = "non_asthma_broad_hit" if eid in ("EXTD-025", "EXTD-030", "EXTD-040") else (
            "direct_asthma" if "asthma" in tlow or "bronchoconstriction" in tlow or "airflow" in tlow else "adjacent_respiratory_or_allergy"
        )
        return {
            "disposition_group": "false_positive_notice_flag",
            "notice_subtype": "not_a_notice",
            "asthma_relevance": rel,
            "target_or_related_id": target_id,
            "target_or_related_doi": target_doi,
            "evidence_locator": f"PubMed PMID:{rid} title/pub_type",
            "concise_summary": f"Ordinary article, not a notice. {why}",
            "ordinary_explanation": "Unbounded substring matching in screening script triggered notice=1.",
            "access_limit_detail": "",
        }

    # 7. Remaining historical 1997-2012 errata/corrigenda / [corrected] articles without open body text
    rel = "non_asthma_broad_hit" if eid == "EXTD-036" else (
        "adjacent_respiratory_or_allergy" if eid in ("EXTD-012", "EXTD-016", "EXTD-027", "EXTD-064", "EXTD-067") else "direct_asthma"
    )
    return {
        "disposition_group": "unknown_or_access_limited",
        "notice_subtype": "unknown_erratum_or_notice",
        "asthma_relevance": rel,
        "target_or_related_id": target_id,
        "target_or_related_doi": target_doi,
        "evidence_locator": f"{src}:{rid} metadata ({rec.get('pmc_status','none')})",
        "concise_summary": "Confirmed historical erratum/correction notice or [corrected] article; body text unavailable to grade severity.",
        "ordinary_explanation": "Older journal erratum (1997-2012) paywalled or restricted XML stub in PMC.",
        "access_limit_detail": f"PMC status={rec.get('pmc_status','none')}; no open full text or PubMed abstract.",
    }


def cmd_build():
    enriched = json.loads((SCRATCH / "enriched_79.json").read_text(encoding="utf-8"))
    rows = []
    for rec in enriched:
        info = classify_ext(rec)
        assert len(info["concise_summary"]) <= 160, f"Summary too long for {rec['ext_id']}: {len(info['concise_summary'])}"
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
            ev_url = f"https://europepmc.org/article/PAT/{rid}"
            methods = "epmc_index_metadata_only"
            endpoint = "data/direct snapshot metadata"

        rows.append({
            "ext_id": rec["ext_id"],
            "feed_presence": rec["feed_presence"],
            "snapshot_file": rec["snapshot_file"],
            "source": src,
            "record_id": rid,
            "doi": rec["doi_resolved"],
            "pmcid": rec["pmcid_resolved"],
            "year": rec["year"],
            "match_field": rec["match_field"],
            "open_access": rec["open_access"],
            "in_epmc": rec["in_epmc"],
            "title": rec["title"],
            "journal": rec["journal"],
            "pub_types": rec["pub_types"],
            "disposition_group": info["disposition_group"],
            "notice_subtype": info["notice_subtype"],
            "asthma_relevance": info["asthma_relevance"],
            "target_or_related_id": info["target_or_related_id"],
            "target_or_related_doi": info["target_or_related_doi"],
            "evidence_url": ev_url,
            "evidence_locator": info["evidence_locator"],
            "concise_summary": info["concise_summary"],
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
