#!/usr/bin/env python3
"""INITIAL-RETRIEVAL.

Audit broad-0600 Part 1 (queue_index 0..49, 50 rows, IDs B600-P1-001..050).
"""

import csv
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
BASE_DIR = REPO_ROOT / "research" / "notices" / "broad-0600"
QUEUE_CSV = BASE_DIR / "scratch" / "screen" / "broad_0600_new_queue.csv"
SCRATCH_DIR = BASE_DIR / "scratch" / "p1"
OUT_CSV = BASE_DIR / "broad_0600_part1_audit.csv"
CHECKED_DATE = "2026-12-28"
REQUEST_HEADER = "asthma-literature-audit/1.0"

CSV_COLUMNS = [
    "b600_id",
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
    "primary_publication_status",
    "algorithm_status",
    "asthma_relevance",
    "asthma_in_outcome_definition",
    "error_pertains_to_asthma",
    "erratum_error_category",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
    "ordinary_explanation",
    "access_status_detail",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
]

VERIFIED_OVERRIDES = {
    "B600-P1-006": {
        "disp": "genuine_previously_missed_action",
        "sub": "minor_erratum",
        "prim_status": "published_erratum_verified",
        "algo_status": "flagged_broad_0600_new",
        "err_pertains": "no_non_asthma_error",
        "err_cat": "minor_typo_or_author_metadata",
        "summary": "PubMed title spelling correction ('obstractive' to 'obstructive') in COPD leukotriene receptor antagonist article.",
        "ord_exp": "Editorial title spelling fix in PubMed citation.",
    },
    "B600-P1-008": {
        "disp": "unknown_or_access_limited",
        "sub": "unknown_erratum_or_notice",
        "prim_status": "published_erratum_body_unrecovered",
        "algo_status": "flagged_broad_0600_new",
        "err_pertains": "unknown_unrecovered",
        "err_cat": "not_applicable_retraction_eoc_or_non_notice",
        "acc_status": "xml_body_absent_pdf_unchecked_or_unavailable",
        "acc_limit": "PubMed ErratumIn (Genitourin Med 1992 Dec;68(6):428) has no PMID or text in cache.",
        "summary": "Corrected gonococcal urethritis article; linked erratum notice text unavailable.",
        "ord_exp": "Cannot determine correction content without erratum notice text.",
    },
    "B600-P1-015": {
        "disp": "unknown_or_access_limited",
        "sub": "unknown_erratum_or_notice",
        "prim_status": "corrected_and_republished_diff_unverified",
        "algo_status": "flagged_broad_0600_new",
        "err_pertains": "unknown_unrecovered",
        "err_cat": "not_applicable_retraction_eoc_or_non_notice",
        "acc_limit": "Republished from PMID:16766411; original-vs-republished diff not retrieved.",
        "summary": "Corrected and republished tobacco biomarkers review (from PMID:16766411); exact changes not retrieved.",
        "ord_exp": "Cannot verify scope of republication edits without comparing original and republished text.",
    },
    "B600-P1-017": {
        "disp": "unknown_or_access_limited",
        "sub": "unknown_erratum_or_notice",
        "prim_status": "published_erratum_body_unrecovered",
        "algo_status": "flagged_broad_0600_new",
        "err_pertains": "unknown_unrecovered",
        "err_cat": "not_applicable_retraction_eoc_or_non_notice",
        "acc_limit": "PubMed ErratumIn (Occup Environ Med 2007 Jun;64(6):428) has no PMID or text in cache.",
        "summary": "Corrected office work exposures / respiratory symptoms article; linked erratum notice text unavailable.",
        "ord_exp": "Cannot determine correction content without erratum notice text.",
    },
    "B600-P1-027": {
        "disp": "unknown_or_access_limited",
        "sub": "unknown_erratum_or_notice",
        "prim_status": "published_erratum_body_unrecovered",
        "algo_status": "flagged_broad_0600_new",
        "err_pertains": "unknown_unrecovered",
        "err_cat": "not_applicable_retraction_eoc_or_non_notice",
        "acc_limit": "Title carries [corrected] flag without linked ErratumIn PMID or notice text.",
        "summary": "Cough reflex article marked [corrected] in title; no linked erratum notice text in PubMed/PMC cache.",
        "ord_exp": "Cannot determine correction content without erratum notice text.",
    },
    "B600-P1-032": {
        "disp": "unknown_or_access_limited",
        "sub": "unknown_erratum_or_notice",
        "prim_status": "corrected_and_republished_diff_unverified",
        "algo_status": "flagged_broad_0600_new",
        "err_pertains": "unknown_unrecovered",
        "err_cat": "not_applicable_retraction_eoc_or_non_notice",
        "acc_limit": "Republished from PMID:19674801; original-vs-republished diff not retrieved.",
        "summary": "Corrected and republished drug discovery review (from PMID:19674801); exact changes not retrieved.",
        "ord_exp": "Cannot verify scope of republication edits without comparing original and republished text.",
    },
    "B600-P1-040": {
        "disp": "unknown_or_access_limited",
        "sub": "unknown_erratum_or_notice",
        "prim_status": "published_erratum_body_unrecovered",
        "algo_status": "flagged_broad_0600_new",
        "err_pertains": "unknown_unrecovered",
        "err_cat": "not_applicable_retraction_eoc_or_non_notice",
        "acc_limit": "PubMed ErratumIn (Clin Pract Epidemiol Ment Health 2010;7:106) has no PMID or text in cache.",
        "summary": "Corrected exercise/depression article; linked erratum notice text unavailable.",
        "ord_exp": "Cannot determine correction content without erratum notice text.",
    },
    "B600-P1-043": {
        "disp": "unknown_or_access_limited",
        "sub": "unknown_erratum_or_notice",
        "prim_status": "published_erratum_body_unrecovered",
        "algo_status": "flagged_broad_0600_new",
        "err_pertains": "unknown_unrecovered",
        "err_cat": "not_applicable_retraction_eoc_or_non_notice",
        "acc_limit": "PubMed ErratumIn (Acta Crystallogr Sect E 2010;67(Pt 1):e12) has no PMID or text in cache.",
        "summary": "Corrected crystallography note; linked erratum notice text unavailable.",
        "ord_exp": "Cannot determine correction content without erratum notice text.",
    },
}


def http_get(url: str, timeout: int = 45, retries: int = 5) -> bytes:
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": REQUEST_HEADER})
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
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d).strip()


def norm_pmid(p: str) -> str:
    m = re.search(r"(\d+)", p or "")
    return m.group(1) if m else ""


def norm_pmc(p: str) -> str:
    m = re.search(r"(PMC\d+)", (p or "").upper())
    return m.group(1) if m else ""


def elem_text(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def clamp_160(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "")).strip()
    return s if len(s) <= 160 else s[:157].rsplit(" ", 1)[0].rstrip(" ,;:-") + "..."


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
            out_path.write_bytes(http_get(url, timeout=60, retries=5))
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
            pmid = elem_text(art.find("./MedlineCitation/PMID"))
            if not pmid:
                continue
            ids = {
                aid.attrib.get("IdType", ""): elem_text(aid)
                for aid in art.findall("./PubmedData/ArticleIdList/ArticleId")
                if aid.attrib.get("IdType")
            }
            recs[pmid] = {
                "pmid": pmid,
                "pmcid": norm_pmc(ids.get("pmc", "")),
                "doi": norm_doi(ids.get("doi", "")),
                "title": elem_text(art.find(".//Article/ArticleTitle")),
                "journal": elem_text(art.find(".//Journal/Title")),
                "abstract": " ".join(elem_text(a) for a in art.findall(".//Article/Abstract/AbstractText")).strip(),
                "pub_types": [elem_text(pt) for pt in art.findall(".//PublicationTypeList/PublicationType")],
                "cc_list": [
                    {"reftype": cc.attrib.get("RefType", ""), "pmid": elem_text(cc.find("PMID")), "source": elem_text(cc.find("RefSource"))}
                    for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections")
                    if cc.attrib.get("RefType")
                ],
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
                out_path.write_bytes(http_get(url, timeout=90, retries=5))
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
            for aid in art.findall("./front/article-meta/article-id"):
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
            body_el = art.find("./body")
            body_txt = elem_text(body_el) if body_el is not None else ""
            abs_txt = elem_text(art.find("./front/article-meta/abstract"))
            notes_txt = " ".join(elem_text(n) for n in art.findall(".//notes"))
            data[pmcid] = {
                "pmcid": pmcid,
                "pmid": pmid,
                "doi": doi,
                "art_type": art.attrib.get("article-type", ""),
                "title": elem_text(art.find(".//article-meta/title-group/article-title")),
                "journal": elem_text(art.find(".//journal-meta/journal-title-group/journal-title")),
                "body_text": body_txt,
                "abstract_text": abs_txt,
                "notes_text": notes_txt,
                "full_text": body_txt or abs_txt or notes_txt,
            }
    return data


def classify_asthma_rel(title: str, target_title: str, text: str, target_abs: str) -> str:
    comb = f"{title} {target_title}".lower()
    if re.search(r"\basthm(a|atic|atics)\b", comb):
        return "direct_asthma"
    if re.search(r"\b(copd|airway|bronchial|wheez|allergic rhinitis|atopy|atopic|respiratory|pulmonary|lung|eosinophil|il-?4|il-?5|il-?13|ige|tslp|inhaler|corticosteroid|salbutamol|albuterol|budesonide|fluticasone|dupilumab|mepolizumab|omalizumab|allergy|allergic)\b", comb):
        return "adjacent_respiratory_or_allergy"
    if re.search(r"\basthm(a|atic|atics)\b", f"{text} {target_abs}".lower()):
        return "incidental_mention"
    if not title and not text:
        return "unknown_or_unverified"
    return "non_asthma_broad_hit"


def classify_erratum(title: str, text: str):
    tx = (text or "").lower()
    if re.search(r"\b(dose|dosing|dosage|mg/kg|μg|mcg|ml/kg|iu/kg|daily dose)\b", tx) and re.search(r"\b(incorrect|error|mistake|should be|should read|instead of|corrected|revised|replaced)\b", tx):
        return True, "dose_reporting_error", "Corrects drug dosage, dosing regimen, or unit in published text or table."
    if re.search(r"\b(duplicat|wrong (image|microscopy|micrograph|panel|figure)|accidentally uploaded|re-?used|mislabel|swap(ped)?|figure \d+|fig\.?\s*\d+|table \d+ header|column heading|survival curve|blot|gel)\b", tx):
        return True, "figure_or_display_error", "Corrects figure, panel, image, plot, or table header/display item."
    if re.search(r"\b(p[- ]?value|odds ratio|hazard ratio|relative risk|rate ratio|confidence interval|sample size|reanaly|miscalculat|reversed|transposed|table \d+|incorrect value|incorrect number|data error)\b", tx):
        return True, "secondary_or_other_result_error", "Corrects numerical values, statistical results, or tabular data."
    if re.search(r"\b(funding|grant|financial support|conflict of interest|competing interest|disclosure|ethics|irb|consent|retracted reference|discussion|methods?|protocol|reagent|antibody)\b", tx):
        return True, "narrative_or_methods_or_discussion_error", "Updates methods, discussion, funding, COI, or ethics statement."
    return False, "minor_typo_or_author_metadata", "Routine spelling, wording, author/affiliation, or reference correction."


def main():
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    with open(QUEUE_CSV, newline="", encoding="utf-8") as f:
        queue = list(csv.DictReader(f))
    part_rows = queue[0:50]
    assert len(part_rows) == 50
    print(f"Part 1 loaded: {len(part_rows)} rows (queue_index 0..49)")

    med_pmids = sorted({r["record_id"].strip() for r in part_rows if r["source"].strip() == "MED" and r["record_id"].strip().isdigit()})
    pm_recs = parse_pubmed_xml_files(fetch_pubmed_batches(med_pmids, "pubmed_p1", batch_size=100))
    print(f"Parsed {len(pm_recs)} PubMed records")

    pmcids = {norm_pmc(r.get("pmcid", "")) for r in part_rows} | {pm.get("pmcid", "") for pm in pm_recs.values()}
    pmcids.discard("")
    pmc_recs = parse_pmc_xml_files(fetch_pmc_xml_batches(sorted(pmcids), batch_size=20))
    print(f"Parsed {len(pmc_recs)} PMC XML records")

    cc_priority = {
        "RetractionIn": 0,
        "RetractionOf": 1,
        "ExpressionOfConcernIn": 2,
        "ExpressionOfConcernFor": 3,
        "ErratumIn": 4,
        "ErratumFor": 5,
        "CorrigendumFor": 6,
    }
    target_pmids = set()
    for pm in pm_recs.values():
        for cc in pm.get("cc_list", []):
            if cc["reftype"] in cc_priority and cc["pmid"] and cc["pmid"].isdigit():
                target_pmids.add(cc["pmid"])
    target_pmids -= set(pm_recs.keys())
    t_recs = parse_pubmed_xml_files(fetch_pubmed_batches(sorted(target_pmids), "pubmed_targets", batch_size=100)) if target_pmids else {}
    print(f"Parsed {len(t_recs)} target PubMed records")

    out_rows = []
    disp_c, sub_c, rel_c, cat_c, acc_c = Counter(), Counter(), Counter(), Counter(), Counter()

    for idx, r in enumerate(part_rows, start=1):
        b600_id = f"B600-P1-{idx:03d}"
        src = r["source"].strip()
        rid = r["record_id"].strip()
        pm = pm_recs.get(rid, {})
        doi = norm_doi(r.get("doi", "")) or pm.get("doi", "")
        pmcid = norm_pmc(r.get("pmcid", "")) or pm.get("pmcid", "")
        pmc = pmc_recs.get(pmcid, {}) if pmcid else {}
        if not doi and pmc.get("doi"):
            doi = pmc["doi"]

        methods = [f"broad_0600_queue:{r['snapshot_file']}", f"pubmed_efetch:{rid}"]
        if pmcid:
            methods.append(f"pmc_efetch:{pmcid}")
        pmc_ft = pmc.get("full_text", "") if pmc else ""
        pm_abs = pm.get("abstract", "")
        full_text = pmc_ft or pm_abs
        acc_status = "recovered_pmc_xml" if pmc_ft else ("recovered_pubmed_abstract_or_open_html" if pm_abs else "xml_body_absent_pdf_unchecked_or_unavailable")

        title = (pm.get("title") or pmc.get("title") or "").strip()
        journal = (pm.get("journal") or pmc.get("journal") or "").strip()
        ptypes = pm.get("pub_types", []) or ([pmc["art_type"]] if pmc.get("art_type") else [])
        pt_str = "; ".join(ptypes)

        rel_id, rel_doi, rel_title, rel_abs = "", "", "", ""
        rel_candidates = [cc for cc in pm.get("cc_list", []) if cc["reftype"] in cc_priority and cc["pmid"]]
        rel_candidates.sort(key=lambda cc: cc_priority[cc["reftype"]])
        if rel_candidates:
            tp = rel_candidates[0]["pmid"]
            rel_id = f"MED:{tp}"
            tr = t_recs.get(tp, {})
            rel_doi = tr.get("doi", "")
            rel_title = tr.get("title", "")
            rel_abs = tr.get("abstract", "")

        pt_low = pt_str.lower()
        tl = title.lower()
        is_ret_pub = "retracted publication" in pt_low or tl.startswith("retracted:") or tl.startswith("withdrawn:")
        is_ret_notice = "retraction of publication" in pt_low or "retraction notice" in pt_low or bool(re.search(r"^(retraction note|retraction of|retraction:|notice of retraction)", tl))
        is_eoc = "expression of concern" in pt_low or "expression of concern" in tl
        is_erratum = "published erratum" in pt_low or bool(re.search(r"^(correction|corrigendum|erratum|author correction|publisher correction|addendum)\b", tl)) or (pmc.get("art_type", "").lower() in ("correction", "erratum"))

        asthma_rel = classify_asthma_rel(title, rel_title, full_text, rel_abs)
        asthma_out = "no_non_asthma_outcome" if (full_text or rel_abs) else "unknown_fulltext_unavailable"
        err_pertains = "no_non_asthma_error"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        acc_limit = ""
        ev_loc = f"{pmcid} XML" if pmc_ft else f"MED:{rid}"
        ord_exp = ""

        if is_ret_pub:
            disp, sub, prim_status, algo_status = "genuine_previously_missed_action", "retraction", "retracted_publication", "flagged_broad_0600_new"
            err_pertains = "unknown_unrecovered" if not full_text else "no_non_asthma_error"
            summary = f"Retracted publication in {journal[:50] or 'journal'}" + (f" (linked notice {rel_id})." if rel_id else ".")
            ord_exp = "Broad-query retraction reached in index-0600..0675."
            if not pmc_ft and not pm_abs:
                acc_status = "not_applicable_metadata_sufficient"
        elif is_eoc:
            disp, sub, prim_status, algo_status = "genuine_previously_missed_action", "eoc", "editorial_expression_of_concern", "flagged_broad_0600_new"
            err_pertains = "unknown_unrecovered" if not full_text else "no_non_asthma_error"
            summary = f"Editorial expression of concern in {journal[:50] or 'journal'}."
            ord_exp = "Broad-query EoC reached in index-0600..0675."
        elif is_ret_notice:
            disp, sub, prim_status, algo_status = "genuine_previously_missed_action", "retraction_notice", "retraction_notice", "flagged_broad_0600_new"
            summary = f"Retraction notice in {journal[:50] or 'journal'}" + (f" for {rel_id}." if rel_id else ".")
            ord_exp = "Broad-query retraction notice reached in index-0600..0675."
        elif is_erratum:
            if full_text:
                is_sub, err_cat, summary = classify_erratum(title, full_text)
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum" if is_sub else "minor_erratum"
                prim_status, algo_status = "published_erratum_verified", "flagged_broad_0600_new"
                ord_exp = "Broad-query correction reached in index-0600..0675."
            else:
                disp, sub, prim_status, algo_status = "unknown_or_access_limited", "unknown_erratum_or_notice", "published_erratum_body_unrecovered", "flagged_broad_0600_new"
                err_pertains = "unknown_unrecovered"
                acc_limit = "No PMC body or PubMed abstract available; publisher PDF not checked."
                summary = f"Published erratum in {journal[:45] or 'journal'}; body text unavailable."
                ord_exp = "Cannot determine correction category without full text."
        else:
            disp, sub, prim_status, algo_status = "false_positive_notice_flag", "not_a_notice", "ordinary_non_notice_article", "screen_v1_false_positive"
            err_pertains = "not_applicable_non_notice"
            summary = f"Non-notice article ({pt_str[:45] or 'research'}) matched keyword regex."
            ord_exp = "Lexical or clinical keyword match triggered notice flag."
            if not pmc_ft and not pm_abs:
                acc_status = "not_applicable_metadata_sufficient"

        if b600_id in VERIFIED_OVERRIDES:
            ov = VERIFIED_OVERRIDES[b600_id]
            for k, v in ov.items():
                if k == "disp": disp = v
                elif k == "sub": sub = v
                elif k == "prim_status": prim_status = v
                elif k == "algo_status": algo_status = v
                elif k == "asthma_rel": asthma_rel = v
                elif k == "asthma_out": asthma_out = v
                elif k == "err_pertains": err_pertains = v
                elif k == "err_cat": err_cat = v
                elif k == "summary": summary = v
                elif k == "ord_exp": ord_exp = v
                elif k == "acc_status": acc_status = v
                elif k == "acc_limit": acc_limit = v

        summary = clamp_160(summary)
        ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"

        disp_c[disp] += 1
        sub_c[sub] += 1
        rel_c[asthma_rel] += 1
        cat_c[err_cat] += 1
        acc_c[acc_status] += 1

        out_rows.append(
            {
                "b600_id": b600_id,
                "snapshot_file": r["snapshot_file"],
                "source": src,
                "record_id": rid,
                "doi": doi,
                "pmcid": pmcid,
                "year": r.get("year", ""),
                "match_field": r.get("match_field", ""),
                "open_access": r.get("open_access", ""),
                "in_epmc": r.get("in_epmc", ""),
                "title": title,
                "journal": journal,
                "pub_types": pt_str,
                "disposition_group": disp,
                "notice_subtype": sub,
                "primary_publication_status": prim_status,
                "algorithm_status": algo_status,
                "asthma_relevance": asthma_rel,
                "asthma_in_outcome_definition": asthma_out,
                "error_pertains_to_asthma": err_pertains,
                "erratum_error_category": err_cat,
                "target_or_related_id": rel_id,
                "target_or_related_doi": rel_doi,
                "evidence_url": ev_url,
                "evidence_locator": ev_loc,
                "concise_summary": summary,
                "ordinary_explanation": ord_exp,
                "access_status_detail": acc_status,
                "access_methods_tried": ";".join(methods),
                "access_limit_detail": acc_limit,
                "checked_date": CHECKED_DATE,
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
    print("ERRATUM_CATEGORY:", dict(cat_c))
    print("ACCESS_STATUS:", dict(acc_c))


if __name__ == "__main__":
    main()
