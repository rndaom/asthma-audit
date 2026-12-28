#!/usr/bin/env python3
"""Audit downstream post-retraction citations for external asthma retractions.

Reads cached public API responses (OpenAlex seed metadata, Semantic Scholar,
OpenCitations, PubMed elink/efetch XML, PMC full-text XML, and Crossref JSON)
from research/notices/downstream/scratch/external/ and writes:
  - research/notices/downstream/downstream_external_seeds.csv
  - research/notices/downstream/downstream_external_citations.csv
"""

import csv
import json
import os
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
INVENTORY_CSV = REPO_ROOT / "research" / "citations" / "inventory.csv"
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
DOWNSTREAM_DIR = REPO_ROOT / "research" / "notices" / "downstream"
RAW_DIR = DOWNSTREAM_DIR / "scratch" / "external"
CITES_DIR = RAW_DIR / "cites_alt"
PMC_DIR = RAW_DIR / "pmc_citing"
CR_DIR = RAW_DIR / "crossref_citing"

OUT_SEEDS = DOWNSTREAM_DIR / "downstream_external_seeds.csv"
OUT_CITES = DOWNSTREAM_DIR / "downstream_external_citations.csv"
CHECKED_DATE = "2026-12-28"

SEED_FIELDS = [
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

CITE_FIELDS = [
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

CRITICAL_PAT = re.compile(
    r"\b(retract(?:ed|ion|s)?|withdrawn|erratum|misconduct|fabricat(?:ed|ion)|"
    r"falsif(?:ied|ication)|expression of concern|retracted and replaced|"
    r"replaced by|notice of retraction|excluded due to retraction)\b",
    re.I,
)
POOLING_PAT = re.compile(
    r"\b(meta-?analy|pooled|forest plot|random-?effects|fixed-?effects|"
    r"odds ratio|hazard ratio|relative risk|risk ratio|standardized mean difference|"
    r"included in (?:the )?(?:meta|quantitative|synthesis)|table \d)\b",
    re.I,
)
METHODS_PAT = re.compile(r"\b(method|material|experimental|protocol|procedure|statistical)\b", re.I)
SR_TITLE_PAT = re.compile(
    r"\b(systematic review|meta-?analysis|scoping review|network meta|umbrella review|cochrane)\b",
    re.I,
)


def norm_doi(val):
    if not val:
        return ""
    s = str(val).strip().lower()
    for pfx in (
        "doi:",
        "https://doi.org/",
        "http://doi.org/",
        "https://dx.doi.org/",
        "http://dx.doi.org/",
    ):
        if s.startswith(pfx):
            s = s[len(pfx):]
    return s.strip().rstrip(".")


def clean_ws(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


def local_name(tag):
    return tag.split("}", 1)[-1] if "}" in tag else tag


def load_crossref_cache():
    cache = {}
    if not CR_DIR.exists():
        return cache
    for p in CR_DIR.glob("*.json"):
        try:
            msg = json.loads(p.read_text(encoding="utf-8")).get("message", {})
            d = norm_doi(msg.get("DOI", ""))
            if d:
                cache[d] = msg
        except Exception:
            continue
    return cache


def cr_pub_date(msg):
    for key in ("published-online", "published-print", "issued", "created"):
        dp = (msg.get(key) or {}).get("date-parts")
        if dp and dp[0]:
            return "-".join(str(x).zfill(2) for x in dp[0])
    return ""


def parse_oc_id(citing_str, prefix):
    m = re.search(rf"{prefix}:([^\s;]+)", citing_str or "", re.I)
    if not m:
        return ""
    val = m.group(1).strip()
    return norm_doi(val) if prefix == "doi" else val


def extract_pmc_citation_context(xml_path, seed_doi, seed_pmid, seed_title, seed_year):
    """Parse PMC JATS XML and locate ref-list entry + body citation sentences."""
    if not xml_path.exists():
        return {"status": "no_file"}
    try:
        raw = xml_path.read_bytes()
        root = ET.fromstring(raw)
    except Exception:
        return {"status": "parse_error"}

    # Check whether XML actually contains body text or only <front>
    has_body = any(local_name(el.tag) == "body" for el in root.iter())
    title_words = [
        w for w in re.findall(r"[a-z0-9]{4,}", (seed_title or "").lower())
        if w not in ("with", "from", "that", "this", "patients", "using", "study", "analysis", "asthma", "retracted", "article", "effect", "effects", "based", "induced", "airway", "mice", "lung")
    ][:6]

    matched_rids = []
    matched_ref_text = ""
    for el in root.iter():
        if local_name(el.tag) != "ref":
            continue
        rid = el.attrib.get("id", "")
        rtxt = clean_ws("".join(el.itertext()))
        rlow = rtxt.lower()
        doi_hit = bool(seed_doi and seed_doi in rlow)
        pmid_hit = bool(seed_pmid and re.search(rf"\b{re.escape(seed_pmid)}\b", rtxt))
        if not doi_hit and not pmid_hit:
            # Fallback: require year match + at least 3 distinctive title tokens
            yr_hit = bool(seed_year and seed_year in rtxt)
            tok_hits = sum(1 for w in title_words if w in rlow)
            if not (yr_hit and tok_hits >= 3):
                continue
        if rid:
            matched_rids.append(rid)
            if not matched_ref_text:
                matched_ref_text = rtxt[:300]

    if not matched_rids:
        return {"status": "body_present_ref_not_found" if has_body else "front_only_xml"}

    if not has_body:
        return {
            "status": "ref_only_front_xml",
            "rids": matched_rids,
            "ref_text": matched_ref_text,
            "contexts": [],
        }

    # Walk sections and collect paragraphs / table rows containing xref to matched_rids
    rid_set = set(matched_rids)
    contexts = []
    seen_snippets = set()

    def walk_node(node, section_path):
        tag = local_name(node.tag)
        cur_path = section_path
        if tag == "sec":
            sec_title = ""
            for ch in node:
                if local_name(ch.tag) == "title":
                    sec_title = clean_ws("".join(ch.itertext()))
                    break
            if sec_title:
                cur_path = f"{section_path} > {sec_title}" if section_path else sec_title
        elif tag in ("p", "caption", "tr"):
            hit_rids = [
                x.attrib.get("rid", "")
                for x in node.iter()
                if local_name(x.tag) == "xref"
                and x.attrib.get("ref-type") == "bibr"
                and any(r in rid_set for r in x.attrib.get("rid", "").split())
            ]
            if hit_rids:
                txt = clean_ws("".join(node.itertext()))
                if txt and txt[:120] not in seen_snippets:
                    seen_snippets.add(txt[:120])
                    loc = cur_path or ("Table" if tag == "tr" else "Body")
                    contexts.append({"locator": loc, "text": txt[:600], "tag": tag})
                return
        for ch in node:
            walk_node(ch, cur_path)

    for el in root.iter():
        if local_name(el.tag) == "body":
            walk_node(el, "")

    return {
        "status": "matched_with_contexts" if contexts else "matched_ref_only",
        "rids": matched_rids,
        "ref_text": matched_ref_text,
        "contexts": contexts,
    }


def check_crossref_references(cr_msg, seed_doi, seed_title, seed_year):
    refs = cr_msg.get("reference") or []
    if not refs:
        return False, ""
    title_words = [
        w for w in re.findall(r"[a-z0-9]{4,}", (seed_title or "").lower())
        if w not in ("with", "from", "that", "this", "patients", "using", "study", "analysis", "asthma", "retracted", "article", "effect", "effects")
    ][:5]
    for r in refs:
        rdoi = norm_doi(r.get("DOI", ""))
        unstr = clean_ws(r.get("unstructured", ""))
        atitle = clean_ws(r.get("article-title", ""))
        blob = (unstr + " " + atitle + " " + (r.get("year") or "")).lower()
        if seed_doi and rdoi == seed_doi:
            return True, f"Crossref ref key={r.get('key','')} DOI={rdoi}"
        if seed_doi and seed_doi in blob:
            return True, f"Crossref ref key={r.get('key','')} unstructured DOI match"
        if seed_year and seed_year in blob and sum(1 for w in title_words if w in blob) >= 3:
            return True, f"Crossref ref key={r.get('key','')} title+year match: {(unstr or atitle)[:120]}"
    return False, ""


def classify_contexts(contexts, is_sr_meta):
    """Classify citation based on extracted PMC full-text contexts."""
    all_text = " ".join(c["text"] for c in contexts)
    all_locs = " ".join(c["locator"] for c in contexts)
    best_ctx = contexts[0]

    # Prefer critical mention, then table/meta-analysis pooling, then Results/Discussion
    for c in contexts:
        if CRITICAL_PAT.search(c["text"]):
            return "critical_mention", c, "no"

    if is_sr_meta:
        for c in contexts:
            if c["tag"] == "tr" or POOLING_PAT.search(c["text"]) or re.search(r"results|synthesis|table|meta", c["locator"], re.I):
                return "supporting_text", c, "review_required_check_pooling"

    # Check if every occurrence is strictly inside Methods
    if all(METHODS_PAT.search(c["locator"]) for c in contexts):
        return "methods_only", best_ctx, "no"

    # Prefer non-methods context for quote
    for c in contexts:
        if not METHODS_PAT.search(c["locator"]):
            best_ctx = c
            break
    return "supporting_text", best_ctx, "no"


def main():
    # Load original inventory DOIs to exclude
    inv_dois = set()
    with open(INVENTORY_CSV, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            for k in row:
                if "doi" in k.lower() and row[k]:
                    inv_dois.add(norm_doi(row[k]))

    # Load all 47 target external seeds from master_notices_audit.csv
    seeds = []
    with open(MASTER_CSV, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if (
                row["source_file"] != "asthma-index.csv"
                and row["disposition"] in (
                    "external_verified_retraction",
                    "external_regulatory_ori_linked_retraction",
                    "external_verified_retraction_and_replacement",
                )
                and row["asthma_relevance"] in (
                    "direct_asthma",
                    "direct_or_adjacent_asthma",
                    "airway_hyperreactivity_or_pulmonary_model",
                )
                and norm_doi(row.get("doi", "")) not in inv_dois
            ):
                seeds.append(row)

    oa_resolved = json.loads((RAW_DIR / "seeds_openalex_resolved.json").read_text(encoding="utf-8"))
    notice_dates = json.loads((RAW_DIR / "notice_dates_resolved.json").read_text(encoding="utf-8"))
    pm_meta = json.loads((RAW_DIR / "citing_pubmed_meta.json").read_text(encoding="utf-8"))
    pm_by_doi = {norm_doi(v["doi"]): v for v in pm_meta.values() if v.get("doi")}
    cr_cache = load_crossref_cache()

    seed_rows_out = []
    cite_rows_out = []
    cite_seq = 0

    for s in seeds:
        sid = s["source_row_id"]
        sdoi = norm_doi(s.get("doi", ""))
        spmid = (s.get("pmid") or "").strip()
        stitle = clean_ws(s.get("title", ""))
        sjournal = clean_ws(s.get("journal", ""))
        syear = (s.get("year") or "").strip()

        oa_info = oa_resolved.get(sid, {})
        oa_wid = oa_info.get("oa_short", "")
        oa_id = oa_info.get("oa_id", "")
        all_time_oa = oa_info.get("cited_by_count", 0)

        nd, nurl = notice_dates.get(sid, (s.get("notice_date", ""), s.get("linked_notice_or_target_url", "") or s.get("record_url", "")))
        if not nurl:
            nurl = s.get("linked_notice_or_target_url", "") or s.get("record_url", "")
        ryear = int(nd[:4]) if nd and len(nd) >= 4 and nd[:4].isdigit() else None

        cites_path = CITES_DIR / f"{sid}.json"
        entries = {}
        query_urls = []
        if cites_path.exists():
            rec = json.loads(cites_path.read_text(encoding="utf-8"))
            for ukey in ("s2_url", "oc_url", "pm_url"):
                if rec.get(ukey):
                    query_urls.append(rec[ukey])

            def get_entry(doi, pmid):
                k = f"doi:{doi}" if doi else f"pmid:{pmid}"
                if k not in entries:
                    entries[k] = {
                        "doi": doi,
                        "pmid": pmid,
                        "pmcid": "",
                        "title": "",
                        "journal": "",
                        "pub_date": "",
                        "pub_year": "",
                        "types": [],
                        "sources": set(),
                        "oa_pdf": "",
                    }
                return entries[k]

            for item in rec.get("s2", []):
                cp = item.get("citingPaper") or {}
                eids = cp.get("externalIds") or {}
                doi = norm_doi(eids.get("DOI", ""))
                pmid = str(eids.get("PubMed") or "").strip()
                if not doi and not pmid:
                    continue
                e = get_entry(doi, pmid)
                e["sources"].add("semantic_scholar")
                if cp.get("title"):
                    e["title"] = clean_ws(cp["title"])
                if cp.get("venue"):
                    e["journal"] = clean_ws(cp["venue"])
                if cp.get("publicationDate"):
                    e["pub_date"] = cp["publicationDate"]
                if cp.get("year"):
                    e["pub_year"] = str(cp["year"])
                if cp.get("publicationTypes"):
                    e["types"] = cp["publicationTypes"]
                if (cp.get("openAccessPdf") or {}).get("url"):
                    e["oa_pdf"] = cp["openAccessPdf"]["url"]

            for item in rec.get("oc", []):
                doi = parse_oc_id(item.get("citing", ""), "doi")
                pmid = parse_oc_id(item.get("citing", ""), "pmid")
                if not doi and not pmid:
                    continue
                e = get_entry(doi, pmid)
                e["sources"].add("opencitations")
                if item.get("creation") and not e["pub_date"]:
                    e["pub_date"] = item["creation"]
                    e["pub_year"] = item["creation"][:4]

            for pmid in rec.get("pm_citedin", []):
                pmid = str(pmid).strip()
                if not pmid:
                    continue
                matched = None
                for e in entries.values():
                    if e["pmid"] == pmid:
                        matched = e
                        break
                if not matched:
                    matched = get_entry("", pmid)
                matched["sources"].add("pubmed_elink")

        # Enrich with PubMed & Crossref metadata before post-retraction filtering
        merged_entries = {}
        for e in entries.values():
            pm = pm_meta.get(e["pmid"]) or (pm_by_doi.get(e["doi"]) if e["doi"] else None)
            if pm:
                if not e["pmid"]:
                    e["pmid"] = pm["pmid"]
                if not e["doi"] and pm.get("doi"):
                    e["doi"] = norm_doi(pm["doi"])
                if pm.get("pmcid"):
                    e["pmcid"] = pm["pmcid"]
                if pm.get("title"):
                    e["title"] = clean_ws(pm["title"])
                if pm.get("journal"):
                    e["journal"] = clean_ws(pm["journal"])
                if pm.get("pub_date"):
                    e["pub_date"] = pm["pub_date"]
                if pm.get("pub_year"):
                    e["pub_year"] = pm["pub_year"]
                if pm.get("ptypes"):
                    e["types"] = pm["ptypes"]
            cr = cr_cache.get(e["doi"]) if e["doi"] else None
            if cr:
                if not e["title"] and cr.get("title"):
                    e["title"] = clean_ws(cr["title"][0])
                if not e["journal"] and cr.get("container-title"):
                    e["journal"] = clean_ws(cr["container-title"][0])
                cd = cr_pub_date(cr)
                if cd and (not e["pub_date"] or len(cd) > len(e["pub_date"])):
                    e["pub_date"] = cd
                    e["pub_year"] = cd[:4]
                if not e["types"] and cr.get("type"):
                    e["types"] = [cr["type"]]
            # Re-key after enrichment to eliminate any residual DOI/PMID duplicate
            key = f"doi:{e['doi']}" if e["doi"] else f"pmid:{e['pmid']}"
            if key in merged_entries:
                merged_entries[key]["sources"] |= e["sources"]
            else:
                merged_entries[key] = e

        cls_counts = Counter()
        post_found = 0
        for e in sorted(merged_entries.values(), key=lambda x: (x["pub_date"] or x["pub_year"] or "", x["doi"] or x["pmid"]), reverse=True):
            pd = e["pub_date"] or e["pub_year"] or ""
            py = int(pd[:4]) if len(pd) >= 4 and pd[:4].isdigit() else None
            timing = ""
            if not nd:
                timing = "unknown_notice_date"
            elif py is not None and py > ryear:
                timing = "strict_post_year"
            elif py is not None and py == ryear:
                if len(pd) >= 10 and len(nd) >= 10:
                    if pd >= nd:
                        timing = "same_year_post_notice"
                    else:
                        continue
                elif len(pd) >= 7 and len(nd) >= 7:
                    if pd[:7] >= nd[:7]:
                        timing = "same_year_post_notice"
                    else:
                        continue
                else:
                    timing = "same_year_date_uncertain"
            else:
                continue

            post_found += 1
            cite_seq += 1
            cid = f"EXC-{cite_seq:03d}"

            citing_types = "; ".join(e["types"]) if e["types"] else ""
            is_sr = (
                "yes"
                if (
                    SR_TITLE_PAT.search(e["title"])
                    or any(t.lower() in ("systematic review", "meta-analysis", "review") for t in e["types"])
                )
                else "no"
            )
            is_strict_sr_meta = bool(SR_TITLE_PAT.search(e["title"]) or any("meta-analysis" in t.lower() or "systematic review" in t.lower() for t in e["types"]))

            methods_tried = list(sorted(e["sources"]))
            ev_url = ""
            ev_loc = ""
            ev_quote = ""
            q_impact = "no"
            access_limit = ""
            classification = "index_only"

            pmcid = e["pmcid"]
            cr = cr_cache.get(e["doi"]) if e["doi"] else None

            if pmcid and (PMC_DIR / f"{pmcid}.xml").exists():
                methods_tried.append(f"pmc_xml:{pmcid}")
                res = extract_pmc_citation_context(PMC_DIR / f"{pmcid}.xml", sdoi, spmid, stitle, syear)
                st = res["status"]
                ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
                if st == "matched_with_contexts":
                    classification, ctx, q_impact = classify_contexts(res["contexts"], is_strict_sr_meta)
                    ev_loc = f"{pmcid} | {ctx['locator']}"
                    ev_quote = ctx["text"]
                    access_limit = ""
                elif st in ("matched_ref_only", "ref_only_front_xml"):
                    classification = "reference_only"
                    ev_loc = f"{pmcid} | ref-list ({','.join(res['rids'])})"
                    ev_quote = res.get("ref_text", "")
                    access_limit = "PMC XML contains front/metadata or reference list without body xref match."
                else:
                    # Fallback to Crossref reference check
                    if cr:
                        methods_tried.append("crossref_reference_array")
                        ok, loc = check_crossref_references(cr, sdoi, stitle, syear)
                        if ok:
                            classification = "reference_only"
                            ev_loc = f"Crossref DOI {e['doi']} | {loc}"
                            ev_quote = "Verified in Crossref reference array; no matching body xref found in PMC XML."
                            access_limit = "PMC XML body did not match seed DOI/PMID/title."
                        else:
                            classification = "index_only"
                            ev_loc = f"{pmcid} | no matching ref found"
                            ev_quote = "Citation link reported by bibliographic index; seed not matched in PMC XML ref-list or Crossref references."
                            access_limit = "PMC XML inspected; seed reference not matched."
                    else:
                        classification = "index_only"
                        ev_loc = f"{pmcid} | no matching ref found"
                        ev_quote = "Citation link reported by bibliographic index; seed not matched in PMC XML."
                        access_limit = "PMC XML inspected; no Crossref record available."
            else:
                if cr:
                    methods_tried.append("crossref_reference_array")
                    ok, loc = check_crossref_references(cr, sdoi, stitle, syear)
                    ev_url = f"https://doi.org/{e['doi']}"
                    if ok:
                        classification = "reference_only"
                        ev_loc = f"Crossref DOI {e['doi']} | {loc}"
                        ev_quote = "Verified in Crossref reference array (full text not available via PMC OA XML)."
                        access_limit = "No PMC OA XML available; paywalled or non-PMC publisher."
                    else:
                        classification = "index_only"
                        ev_loc = f"Crossref DOI {e['doi']} | no ref array match"
                        ev_quote = "Citation link reported by Semantic Scholar/OpenCitations/PubMed elink; Crossref reference array empty or not matched."
                        access_limit = "No PMC OA XML and Crossref reference list absent or restricted."
                else:
                    classification = "index_only"
                    ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{e['pmid']}/" if e["pmid"] else (f"https://doi.org/{e['doi']}" if e["doi"] else "")
                    ev_loc = "Bibliographic index only"
                    ev_quote = "Citation link reported by bibliographic index without PMC OA XML or Crossref record."
                    access_limit = "No PMC OA XML and no Crossref JSON returned."

            cls_counts[classification] += 1
            cite_rows_out.append(
                {
                    "citation_id": cid,
                    "seed_source_row_id": sid,
                    "seed_doi": sdoi,
                    "seed_pmid": spmid,
                    "retraction_notice_date": nd,
                    "retraction_notice_url": nurl,
                    "citing_openalex_id": "",
                    "citing_doi": e["doi"],
                    "citing_pmid": e["pmid"],
                    "citing_pmcid": pmcid,
                    "citing_title": e["title"],
                    "citing_journal": e["journal"],
                    "citing_pub_date": pd,
                    "citing_type": citing_types,
                    "is_systematic_review_or_meta": is_sr,
                    "citation_timing": timing,
                    "classification": classification,
                    "evidence_url": ev_url,
                    "evidence_locator": ev_loc,
                    "evidence_quote_or_summary": ev_quote,
                    "quant_pooling_impact": q_impact,
                    "access_methods_tried": "; ".join(methods_tried),
                    "access_limit_detail": access_limit,
                    "checked_date": CHECKED_DATE,
                    "query_url": "; ".join(query_urls) if query_urls else (f"https://api.openalex.org/works/{oa_wid}" if oa_wid else ""),
                }
            )

        caveats = [
            "OpenAlex anonymous daily quota hit HTTP 429 (Retry-After: 80341) on 2026-12-28; citing works collected via Semantic Scholar + OpenCitations + PubMed elink fallback union."
        ]
        if not oa_wid:
            caveats.append("Seed DOI not indexed in OpenAlex.")
        if not nd:
            caveats.append("Exact retraction notice date unknown; all citing works included as unknown_notice_date.")
        if s["disposition"] == "external_regulatory_ori_linked_retraction" and nd < "2019-11-07":
            caveats.append(f"Earliest journal retraction date ({nd}) used instead of later ORI Federal Register notice (2019-11-07).")

        seed_rows_out.append(
            {
                "seed_source_row_id": sid,
                "seed_doi": sdoi,
                "seed_pmid": spmid,
                "seed_title": stitle,
                "seed_journal": sjournal,
                "seed_year": syear,
                "retraction_notice_date": nd,
                "retraction_notice_url": nurl,
                "asthma_relevance": s.get("asthma_relevance", ""),
                "reason_category": s.get("reason_category", ""),
                "openalex_work_id": oa_id,
                "openalex_query_url": "; ".join(query_urls) if query_urls else (f"https://api.openalex.org/works/{oa_wid}" if oa_wid else ""),
                "total_citations_all_time": all_time_oa,
                "post_retraction_citations_found": post_found,
                "post_retraction_checked": post_found,
                "quantitatively_pooled_n": cls_counts["quantitatively_pooled"],
                "supporting_text_n": cls_counts["supporting_text"],
                "critical_mention_n": cls_counts["critical_mention"],
                "methods_only_n": cls_counts["methods_only"],
                "reference_only_n": cls_counts["reference_only"],
                "index_only_n": cls_counts["index_only"],
                "link_disputed_n": cls_counts["link_disputed"],
                "caveats_or_limits": " ".join(caveats),
                "checked_date": CHECKED_DATE,
            }
        )

    with open(OUT_SEEDS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SEED_FIELDS)
        w.writeheader()
        w.writerows(seed_rows_out)

    with open(OUT_CITES, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CITE_FIELDS)
        w.writeheader()
        w.writerows(cite_rows_out)

    print(f"Wrote {len(seed_rows_out)} seeds -> {OUT_SEEDS.relative_to(REPO_ROOT)}")
    print(f"Wrote {len(cite_rows_out)} post-retraction citations -> {OUT_CITES.relative_to(REPO_ROOT)}")
    print("Classification counts:", dict(Counter(r["classification"] for r in cite_rows_out)))
    print("Timing counts:", dict(Counter(r["citation_timing"] for r in cite_rows_out)))
    print("Quant pooling review flags:", sum(1 for r in cite_rows_out if r["quant_pooling_impact"] != "no"))


if __name__ == "__main__":
    main()
