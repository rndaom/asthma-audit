#!/usr/bin/env python3
"""INITIAL-RETRIEVAL: Audit broad-0600 Part 2 (queue_index 50..99, 50 rows).

Fetches PubMed XML metadata, PMC full-text XML where available, and linked
target PubMed metadata into research/notices/broad-0600/scratch/p2/, checks
targets against research/clinical/correction-trials/corrections_audit.csv, and
writes research/notices/broad-0600/broad_0600_part2_audit.csv (31 columns).
"""

import csv
import json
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
QUEUE_CSV = REPO_ROOT / "research" / "notices" / "broad-0600" / "scratch" / "screen" / "broad_0600_new_queue.csv"
CT_CSV = REPO_ROOT / "research" / "clinical" / "correction-trials" / "corrections_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0600"
SCRATCH = OUT_DIR / "scratch" / "p2"
OUT_CSV = OUT_DIR / "broad_0600_part2_audit.csv"
OVERRIDES_JSON = SCRATCH / "manual_overrides.json"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-notice-audit/1.0"

CSV_COLUMNS = [
    "b600_id", "snapshot_file", "source", "record_id", "doi", "pmcid", "year",
    "match_field", "open_access", "in_epmc", "title", "journal", "pub_types",
    "disposition_group", "notice_subtype", "primary_publication_status",
    "algorithm_status", "asthma_relevance", "asthma_in_outcome_definition",
    "error_pertains_to_asthma", "erratum_error_category", "target_or_related_id",
    "target_or_related_doi", "evidence_url", "evidence_locator", "concise_summary",
    "ordinary_explanation", "access_status_detail", "access_methods_tried",
    "access_limit_detail", "checked_date",
]


def norm_doi(s):
    if not s:
        return ""
    s = s.strip().lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", s).strip().rstrip(".,;)")


def norm_pmcid(s):
    if not s:
        return ""
    m = re.search(r"PMC(\d+)", str(s).strip().upper())
    return f"PMC{m.group(1)}" if m else ""


def strip_tags(elem):
    if elem is None:
        return ""
    return " ".join("".join(elem.itertext()).split())


def fetch_url(url, delay=0.9, retries=5):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    last_err = None
    for attempt in range(retries):
        try:
            time.sleep(delay)
            with urllib.request.urlopen(req, timeout=45) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code == 429 or exc.code >= 500:
                time.sleep(2.5 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            time.sleep(2.0 * (attempt + 1))
    raise last_err


def load_queue():
    with open(QUEUE_CSV, newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if 50 <= int(r["queue_index"]) <= 99]
    assert len(rows) == 50, f"Expected 50 rows, got {len(rows)}"
    return rows


def load_ct_lookup():
    by_pmid, by_doi = {}, {}
    if not CT_CSV.exists():
        return by_pmid, by_doi
    with open(CT_CSV, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            cid = r.get("candidate_id", "").strip()
            pm = r.get("pmid", "").strip()
            d = norm_doi(r.get("doi", ""))
            if pm:
                by_pmid[pm] = cid
            if d:
                by_doi[d] = cid
    return by_pmid, by_doi


def fetch_pubmed_xml(pmids, cache_name):
    cache_path = SCRATCH / cache_name
    pmids = [p for p in dict.fromkeys(pmids) if p and p.isdigit()]
    if not pmids:
        return {}
    if cache_path.exists() and cache_path.stat().st_size > 100:
        data = cache_path.read_bytes()
    else:
        url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            f"?db=pubmed&retmode=xml&id={','.join(pmids)}"
        )
        data = fetch_url(url, delay=0.9)
        cache_path.write_bytes(data)
    root = ET.fromstring(data)
    out = {}
    for art in root.findall("./PubmedArticle"):
        pmid = (art.findtext(".//MedlineCitation/PMID") or "").strip()
        if not pmid:
            continue
        title = strip_tags(art.find(".//ArticleTitle"))
        abs_txt = " ".join(strip_tags(x) for x in art.findall(".//Abstract/AbstractText") if strip_tags(x))
        journal = (
            art.findtext(".//Journal/Title")
            or art.findtext(".//MedlineJournalInfo/MedlineTA")
            or ""
        ).strip()
        ptypes = [p.text.strip() for p in art.findall(".//PublicationTypeList/PublicationType") if p.text]
        doi, pmcid = "", ""
        for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
            t = aid.attrib.get("IdType", "")
            v = (aid.text or "").strip()
            if t == "doi" and not doi:
                doi = norm_doi(v)
            elif t == "pmc" and not pmcid:
                pmcid = norm_pmcid(v)
        refs = []
        for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections"):
            rt = cc.attrib.get("RefType", "")
            rp = (cc.findtext("PMID") or "").strip()
            rs = (cc.findtext("RefSource") or "").strip()
            if rt in ("ErratumFor", "RetractionOf", "ExpressionOfConcernFor", "PartialRetractionOf", "RepublishedFrom", "ErratumIn", "RetractionIn"):
                refs.append({"type": rt, "pmid": rp, "source": rs})
        out[pmid] = {
            "pmid": pmid, "title": title, "abstract": abs_txt, "journal": journal,
            "pub_types": ptypes, "doi": doi, "pmcid": pmcid, "refs": refs,
        }
    return out


def fetch_pmc_xml(pmcids):
    parsed = {}
    nums = []
    for p in dict.fromkeys(pmcids):
        np = norm_pmcid(p)
        if np:
            nums.append((np, np.replace("PMC", "")))
    for i in range(0, len(nums), 20):
        chunk = nums[i : i + 20]
        cache_path = SCRATCH / f"pmc_chunk_{i // 20:02d}.xml"
        if cache_path.exists() and cache_path.stat().st_size > 100:
            data = cache_path.read_bytes()
        else:
            ids = ",".join(num for _, num in chunk)
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&retmode=xml&id={ids}"
            data = fetch_url(url, delay=1.0)
            cache_path.write_bytes(data)
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            continue
        for art in root.findall(".//article"):
            pmcid = ""
            for aid in art.findall(".//article-meta/article-id"):
                if aid.attrib.get("pub-id-type") in ("pmc", "pmcid"):
                    pmcid = norm_pmcid(aid.text or "")
                    if pmcid:
                        break
            if not pmcid:
                continue
            title = strip_tags(art.find(".//article-meta/title-group/article-title"))
            journal = strip_tags(art.find(".//journal-meta/journal-title-group/journal-title"))
            abs_txt = strip_tags(art.find(".//article-meta/abstract"))
            body_txt = strip_tags(art.find("./body"))
            if not body_txt:
                body_txt = strip_tags(art.find(".//article-meta/notes"))
            rel_dois = []
            for ra in art.findall(".//article-meta/related-article"):
                href = ra.attrib.get("{http://www.w3.org/1999/xlink}href", "")
                if href:
                    rel_dois.append(norm_doi(href))
            parsed[pmcid] = {
                "pmcid": pmcid,
                "title": title,
                "journal": journal,
                "abstract": abs_txt,
                "body": body_txt,
                "has_body": len(body_txt) > 25,
                "rel_dois": rel_dois,
                "art_type": art.attrib.get("article-type", ""),
            }
    return parsed


def fetch_all():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    rows = load_queue()
    med_pmids = [r["record_id"] for r in rows if r["source"] == "MED"]
    pmc_ids = [norm_pmcid(r["record_id"]) for r in rows if r["source"] == "PMC"]

    pm_map = fetch_pubmed_xml(med_pmids, "pubmed_med.xml")
    print(f"[fetch] PubMed MED fetched: {len(pm_map)}/{len(med_pmids)}")

    for pm in pm_map.values():
        if pm.get("pmcid"):
            pmc_ids.append(pm["pmcid"])
    for r in rows:
        if r.get("pmcid"):
            pmc_ids.append(norm_pmcid(r["pmcid"]))
    pmc_map = fetch_pmc_xml(pmc_ids)
    with_body = sum(1 for v in pmc_map.values() if v.get("has_body"))
    print(f"[fetch] PMC XML fetched: {len(pmc_map)} ({with_body} with body)")

    tgt_pmids = []
    for pm in pm_map.values():
        for rf in pm.get("refs", []):
            if rf.get("pmid"):
                tgt_pmids.append(rf["pmid"])
    tgt_map = fetch_pubmed_xml(tgt_pmids, "pubmed_targets.xml")
    print(f"[fetch] PubMed targets fetched: {len(tgt_map)}")

    ct_pmid, ct_doi = load_ct_lookup()
    merged = []
    for i, r in enumerate(rows, 1):
        src = r["source"]
        rid = r["record_id"]
        pm = pm_map.get(rid, {}) if src == "MED" else {}
        pmcid = norm_pmcid(r.get("pmcid") or pm.get("pmcid") or (rid if src == "PMC" else ""))
        pmc = pmc_map.get(pmcid, {}) if pmcid else {}
        doi = norm_doi(r.get("doi") or pm.get("doi") or "")
        tgt_id = ""
        tgt_doi = ""
        tgt_title = ""
        tgt_abs = ""
        for rf in pm.get("refs", []):
            if rf["type"] in ("ErratumFor", "RetractionOf", "ExpressionOfConcernFor", "PartialRetractionOf", "RepublishedFrom") and rf.get("pmid"):
                tgt_id = f"MED:{rf['pmid']}"
                t = tgt_map.get(rf["pmid"], {})
                tgt_doi = t.get("doi", "")
                tgt_title = t.get("title", "")
                tgt_abs = t.get("abstract", "")
                break
        if not tgt_doi and pmc.get("rel_dois"):
            tgt_doi = pmc["rel_dois"][0]

        ct_hit = ""
        for p_chk in (rid if src == "MED" else "", tgt_id.replace("MED:", "") if tgt_id.startswith("MED:") else ""):
            if p_chk and p_chk in ct_pmid:
                ct_hit = ct_pmid[p_chk]
        for d_chk in (doi, tgt_doi):
            if d_chk and d_chk in ct_doi:
                ct_hit = ct_doi[d_chk]

        merged.append({
            "b600_id": f"B600-P2-{i:03d}",
            "row": r,
            "doi": doi,
            "pmcid": pmcid,
            "pubmed": pm,
            "pmc": pmc,
            "target_id": tgt_id,
            "target_doi": tgt_doi,
            "target_title": tgt_title,
            "target_abstract": tgt_abs,
            "ct_hit": ct_hit,
        })

    out_path = SCRATCH / "merged.json"
    out_path.write_text(json.dumps(merged, indent=2), encoding="utf-8")
    print(f"[fetch] Wrote {out_path}")
    ct_hits = [m["b600_id"] for m in merged if m["ct_hit"]]
    print(f"[fetch] CT overlaps found: {ct_hits}")


def concise(text, limit=158):
    t = " ".join((text or "").split())
    if len(t) <= limit:
        return t
    return t[: limit - 3].rsplit(" ", 1)[0].rstrip(".,;:") + "..."


def build_csv():
    merged = json.loads((SCRATCH / "merged.json").read_text(encoding="utf-8"))
    overrides = json.loads(OVERRIDES_JSON.read_text(encoding="utf-8")) if OVERRIDES_JSON.exists() else {}

    out_rows = []
    for m in merged:
        bid = m["b600_id"]
        r = m["row"]
        pm = m["pubmed"]
        pmc = m["pmc"]
        src = r["source"]
        rid = r["record_id"]
        doi = m["doi"]
        pmcid = m["pmcid"]
        title = (pm.get("title") or pmc.get("title") or "").strip()
        journal = (pm.get("journal") or pmc.get("journal") or "").strip()
        ptypes_list = pm.get("pub_types") or ([pmc.get("art_type")] if pmc.get("art_type") else [])
        pub_types = "; ".join(x for x in ptypes_list if x)
        body = (pmc.get("body") or "").strip()
        pm_abs = (pm.get("abstract") or "").strip()
        text = body or pm_abs
        t_low = title.lower()
        pt_low = pub_types.lower()
        comb_low = (title + " " + text).lower()

        if bid in overrides:
            ov = overrides[bid]
            out_rows.append({
                "b600_id": bid,
                "snapshot_file": r["snapshot_file"],
                "source": src,
                "record_id": rid,
                "doi": doi,
                "pmcid": pmcid,
                "year": r["year"],
                "match_field": r["match_field"],
                "open_access": r["open_access"],
                "in_epmc": r["in_epmc"],
                "title": title[:220],
                "journal": journal[:120],
                "pub_types": pub_types[:120],
                "disposition_group": ov["disposition_group"],
                "notice_subtype": ov["notice_subtype"],
                "primary_publication_status": ov["primary_publication_status"],
                "algorithm_status": ov.get("algorithm_status", "broad_notice_flag_1"),
                "asthma_relevance": ov["asthma_relevance"],
                "asthma_in_outcome_definition": ov.get("asthma_in_outcome_definition", "unknown_fulltext_unavailable"),
                "error_pertains_to_asthma": ov.get("error_pertains_to_asthma", "unknown_unrecovered"),
                "erratum_error_category": ov.get("erratum_error_category", "not_applicable_retraction_eoc_or_non_notice"),
                "target_or_related_id": ov.get("target_or_related_id", m["target_id"]),
                "target_or_related_doi": ov.get("target_or_related_doi", m["target_doi"]),
                "evidence_url": ov.get("evidence_url", f"https://europepmc.org/article/{src}/{rid}"),
                "evidence_locator": ov.get("evidence_locator", f"{src}:{rid}"),
                "concise_summary": concise(ov["concise_summary"], 160),
                "ordinary_explanation": ov.get("ordinary_explanation", ""),
                "access_status_detail": ov.get("access_status_detail", ""),
                "access_methods_tried": ov.get("access_methods_tried", "PubMed XML; PMC XML"),
                "access_limit_detail": ov.get("access_limit_detail", ""),
                "checked_date": CHECKED_DATE,
            })
            continue

        # Default deterministic classification from primary XML
        if m["ct_hit"]:
            disp_group = "linked_or_duplicate_of_covered"
            subtype = "minor_erratum"
            pps = f"linked_to_clinical_correction_trials_{m['ct_hit']}"
        elif any(k in pt_low for k in ("retraction of publication", "retraction notice")) or re.search(r"\bretraction\b", t_low):
            disp_group = "genuine_previously_missed_action"
            subtype = "retraction_notice"
            pps = "verified_retraction_notice"
        elif "retracted publication" in pt_low:
            disp_group = "genuine_previously_missed_action"
            subtype = "retraction"
            pps = "verified_retracted_publication"
        elif "expression of concern" in pt_low or "expression of concern" in t_low:
            disp_group = "genuine_previously_missed_action"
            subtype = "eoc"
            pps = "verified_expression_of_concern"
        elif not text:
            disp_group = "unknown_or_access_limited"
            subtype = "unknown_erratum_or_notice"
            pps = "xml_body_absent_pdf_unchecked_or_unavailable" if pmcid else "metadata_only_no_abstract_or_pmc_body"
        else:
            disp_group = "genuine_previously_missed_action"
            if any(k in comb_low for k in ("figure ", "fig.", "fig ", "table ", "p-value", "p value", "95% ci", "confidence interval", "odds ratio", "sample size", "dosage", "dose ", "unit ", "percent", "reversed", "duplicated", "swapped", "reanalysis", "miscalculat")):
                subtype = "substantive_erratum"
                pps = "verified_substantive_erratum_fulltext"
            else:
                subtype = "minor_erratum"
                pps = "verified_minor_erratum_fulltext"

        # Asthma relevance (exclude journal name)
        t_abs = (title + " " + m["target_title"] + " " + m["target_abstract"]).lower()
        if "asthma" in (title + " " + m["target_title"]).lower():
            asthma_rel = "direct_asthma"
        elif "asthma" in t_abs:
            asthma_rel = "incidental_mention"
        elif any(k in t_abs for k in ("allergy", "allergic", "airway", "bronch", "respiratory", "copd", "lung", "wheez", "eosinophil", "ige")):
            asthma_rel = "adjacent_respiratory_or_allergy"
        elif text:
            asthma_rel = "non_asthma_broad_hit"
        else:
            asthma_rel = "unknown_or_unverified"

        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        if subtype == "substantive_erratum":
            err_cat = "secondary_or_other_result_error"
        elif subtype == "minor_erratum":
            err_cat = "minor_typo_or_author_metadata"

        if disp_group == "false_positive_notice_flag":
            asthma_out = "no_non_asthma_outcome"
            err_asthma = "not_applicable_non_notice"
        elif disp_group == "unknown_or_access_limited":
            asthma_out = "unknown_fulltext_unavailable"
            err_asthma = "unknown_unrecovered"
        elif subtype in ("retraction", "retraction_notice", "eoc"):
            asthma_out = "yes_secondary_or_other_outcome" if asthma_rel == "direct_asthma" else "no_non_asthma_outcome"
            err_asthma = "yes_asthma_secondary_or_covariate_or_text" if asthma_rel == "direct_asthma" else "no_non_asthma_error"
        else:
            asthma_out = "yes_secondary_or_other_outcome" if asthma_rel == "direct_asthma" else "no_non_asthma_outcome"
            err_asthma = "yes_asthma_secondary_or_covariate_or_text" if asthma_rel == "direct_asthma" else "no_non_asthma_error"

        ret_in_id = ""
        for rf in pm.get("refs", []):
            if rf["type"] in ("RetractionIn", "RetractionOf") and rf.get("pmid"):
                ret_in_id = f"MED:{rf['pmid']}"
                break

        if subtype == "retraction":
            acc_status = "recovered_pmc_xml" if body else ("recovered_pubmed_abstract_or_open_html" if pm_abs else "not_applicable_metadata_sufficient")
            acc_limit = "None; retraction status verified via PubMed metadata."
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
            ev_loc = f"MED:{rid} PubMed Retracted Publication" + (f"; {ret_in_id}" if ret_in_id else "")
            j_lbl = journal or "journal"
            csum = concise(f"Retracted publication in {j_lbl}" + (f" (linked notice {ret_in_id})." if ret_in_id else "."), 158)
        elif body:
            acc_status = "recovered_pmc_xml"
            acc_limit = "None; full notice body retrieved from PMC XML."
            ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
            ev_loc = f"{pmcid} XML body"
            csum = concise(f"{journal}: {body}", 158)
        elif pm_abs:
            acc_status = "recovered_pubmed_abstract_or_open_html"
            acc_limit = "No PMC body XML; notice text read from PubMed abstract."
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
            ev_loc = f"MED:{rid} PubMed abstract"
            csum = concise(f"{journal}: {pm_abs}", 158)
        elif pmcid:
            acc_status = "xml_body_absent_pdf_unchecked_or_unavailable"
            acc_limit = "xml_body_absent_pdf_unchecked_or_unavailable"
            ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
            ev_loc = f"{pmcid} front-only XML"
            csum = concise(f"Front-only XML for {title or pmcid}; body text not in OA XML feed.", 158)
        else:
            acc_status = "xml_body_absent_pdf_unchecked_or_unavailable"
            acc_limit = "No PubMed abstract or PMC XML; publisher full text not checked."
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/" if src == "MED" else f"https://europepmc.org/article/{src}/{rid}"
            ev_loc = f"{src}:{rid} metadata"
            csum = concise(f"Metadata only for {title or rid}; notice text not available in XML.", 158)

        out_rows.append({
            "b600_id": bid,
            "snapshot_file": r["snapshot_file"],
            "source": src,
            "record_id": rid,
            "doi": doi,
            "pmcid": pmcid,
            "year": r["year"],
            "match_field": r["match_field"],
            "open_access": r["open_access"],
            "in_epmc": r["in_epmc"],
            "title": title[:220],
            "journal": journal[:120],
            "pub_types": pub_types[:120],
            "disposition_group": disp_group,
            "notice_subtype": subtype,
            "primary_publication_status": pps,
            "algorithm_status": "broad_notice_flag_1",
            "asthma_relevance": asthma_rel,
            "asthma_in_outcome_definition": asthma_out,
            "error_pertains_to_asthma": err_asthma,
            "erratum_error_category": err_cat,
            "target_or_related_id": m["target_id"],
            "target_or_related_doi": m["target_doi"],
            "evidence_url": ev_url,
            "evidence_locator": ev_loc,
            "concise_summary": csum,
            "ordinary_explanation": "Standard editorial notice or metadata-only record." if disp_group != "unknown_or_access_limited" else "Notice body absent from XML feed.",
            "access_status_detail": acc_status,
            "access_methods_tried": "PubMed E-utilities XML; PMC E-utilities XML",
            "access_limit_detail": acc_limit,
            "checked_date": CHECKED_DATE,
        })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"[build] Wrote {len(out_rows)} rows to {OUT_CSV}")
    print("[build] disposition_group:", dict(Counter(x["disposition_group"] for x in out_rows)))
    print("[build] notice_subtype:", dict(Counter(x["notice_subtype"] for x in out_rows)))
    print("[build] asthma_relevance:", dict(Counter(x["asthma_relevance"] for x in out_rows)))


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch_all()
    elif "--build" in sys.argv:
        build_csv()
    else:
        fetch_all()
        build_csv()
