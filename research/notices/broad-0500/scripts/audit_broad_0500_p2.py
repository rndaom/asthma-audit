#!/usr/bin/env python3
"""INITIAL-RETRIEVAL. Audit broad-0500 Part 2 (queue indices 41..81, 41 MED rows)."""

import argparse
import csv
import json
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
QUEUE_CSV = REPO_ROOT / "research" / "notices" / "broad-0500" / "scratch" / "screen" / "broad_0500_new_queue.csv"
CT_CSV = REPO_ROOT / "research" / "clinical" / "correction-trials" / "corrections_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0500"
SCRATCH = OUT_DIR / "scratch" / "p2"
OUT_CSV = OUT_DIR / "broad_0500_part2_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

EXACT_COLUMNS = [
    "b500_id",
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

VERIFIED_OVERRIDES: dict[str, dict[str, str]] = {
    "B500-P2-014": {
        "notice_subtype": "retraction",
        "primary_publication_status": "retracted_article",
        "concise_summary": "Retracted article (sepsis acute lung injury gene expression); linked retraction notice PMID:25967107.",
    },
    "B500-P2-015": {
        "disposition_group": "false_positive_notice_flag",
        "notice_subtype": "not_a_notice",
        "primary_publication_status": "ordinary_research_or_commentary",
        "algorithm_status": "broad_screen_false_positive",
        "error_pertains_to_asthma": "not_applicable_non_notice",
        "erratum_error_category": "not_applicable_retraction_eoc_or_non_notice",
        "ordinary_explanation": "Title phrase 'Correction factor' (PM2.5 instrument calibration) matched notice heuristic.",
        "concise_summary": "Non-notice exposure-monitoring paper deriving a PM2.5 correction factor for wood smoke.",
    },
    "B500-P2-036": {
        "disposition_group": "genuine_previously_missed_action",
        "notice_subtype": "retraction",
        "primary_publication_status": "retracted_article",
        "algorithm_status": "new_in_broad_0500_screen_v1_flagged",
        "error_pertains_to_asthma": "not_applicable_non_notice",
        "erratum_error_category": "not_applicable_retraction_eoc_or_non_notice",
        "ordinary_explanation": "Broad-feed batch captured withdrawn Cochrane systematic review (child oral health).",
        "concise_summary": "Withdrawn systematic review (child oral health); non-asthma withdrawn record.",
    },
}


def norm_doi(d: str) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (d or "").strip().lower())


def norm_pmc(p: str) -> str:
    m = re.search(r"(PMC\d+)", (p or "").strip(), re.I)
    return m.group(1).upper() if m else ""


def elem_text(el: ET.Element | None) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def clip160(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", (s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= 160 else s[:157].rstrip() + "..."


def http_get(url: str, delay: float = 0.42, timeout: int = 30, retries: int = 4) -> tuple[int, bytes, str]:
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


def load_queue() -> list[dict]:
    with QUEUE_CSV.open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if 41 <= int(r["queue_index"]) <= 81]
    assert len(rows) == 41, f"Expected 41 rows, got {len(rows)}"
    return rows


def parse_pubmed_article(art_el: ET.Element) -> dict:
    med = art_el.find("MedlineCitation")
    pd = art_el.find("PubmedData")
    pmid = elem_text(med.find("PMID")) if med is not None else ""
    art = med.find("Article") if med is not None else None
    title = elem_text(art.find("ArticleTitle")) if art is not None else ""
    journal = elem_text(art.find("Journal/Title")) if art is not None else ""
    abs_parts = [elem_text(ab) for ab in art.findall("Abstract/AbstractText")] if art is not None else []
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
            })
    return {
        "pmid": pmid,
        "doi": doi,
        "pmcid": pmcid,
        "title": title,
        "journal": journal,
        "pub_types": pub_types,
        "abstract": " ".join(p for p in abs_parts if p),
        "comments_corrections": cc_list,
    }


def fetch_pubmed_batches(pmids: list[str], prefix: str) -> dict[str, dict]:
    records = {}
    pmids_sorted = sorted({p for p in pmids if p})
    for idx in range(0, len(pmids_sorted), 50):
        chunk = pmids_sorted[idx:idx + 50]
        out_p = SCRATCH / "pubmed" / f"{prefix}_{idx // 50 + 1}.xml"
        out_p.parent.mkdir(parents=True, exist_ok=True)
        if out_p.exists():
            data = out_p.read_bytes()
        else:
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={','.join(chunk)}&retmode=xml"
            st, data, err = http_get(url, delay=0.45, timeout=40)
            if st != 200 or not data:
                print(f"WARN pubmed {prefix} {idx // 50 + 1}: status={st} {err}")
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
            return {"pmcid": pmcid, "error": f"status={st} {err}", "body": "", "abstract": "", "related_doi": ""}
        out_p.write_bytes(data)
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        return {"pmcid": pmcid, "error": str(e), "body": "", "abstract": "", "related_doi": ""}
    art = root.find("article") if root.tag == "pmc-articleset" else root
    if art is None:
        return {"pmcid": pmcid, "error": "empty_pmc_articleset", "body": "", "abstract": "", "related_doi": ""}
    rel_doi = ""
    for rel in art.findall(".//article-meta/related-article"):
        href = rel.attrib.get("{http://www.w3.org/1999/xlink}href", "")
        if rel.attrib.get("ext-link-type") == "doi" or href.startswith("10."):
            rel_doi = norm_doi(href)
            break
    return {
        "pmcid": pmcid,
        "title": elem_text(art.find(".//article-meta/title-group/article-title")),
        "abstract": elem_text(art.find(".//article-meta/abstract")),
        "body": elem_text(art.find("body")),
        "related_doi": rel_doi,
    }


def do_fetch() -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    queue_rows = load_queue()
    pmids = [r["record_id"].strip() for r in queue_rows]
    pm_recs = fetch_pubmed_batches(pmids, "primary")
    print(f"Fetched {len(pm_recs)}/{len(pmids)} primary PubMed XML records")

    extra = set()
    for rec in pm_recs.values():
        for cc in rec.get("comments_corrections", []):
            if cc["pmid"] and cc["pmid"] not in pm_recs:
                if cc["ref_type"] in (
                    "RetractionIn", "RetractionOf",
                    "ExpressionOfConcernIn", "ExpressionOfConcernFor", "ExpressionOfConcernOf",
                    "ErratumIn", "ErratumFor",
                ):
                    extra.add(cc["pmid"])
    if extra:
        print(f"Fetching {len(extra)} linked target/notice PMIDs")
        pm_recs.update(fetch_pubmed_batches(list(extra), "linked"))

    pmc_ids = set()
    for r in queue_rows:
        p = norm_pmc(r.get("pmcid", ""))
        if p:
            pmc_ids.add(p)
        rec = pm_recs.get(r["record_id"].strip(), {})
        if rec.get("pmcid"):
            pmc_ids.add(rec["pmcid"])
    print(f"Fetching PMC XML for {len(pmc_ids)} PMCIDs")
    pmc_recs = {pid: fetch_pmc_text(pid) for pid in sorted(pmc_ids)}
    has_body = sum(1 for v in pmc_recs.values() if len(v.get("body", "")) > 40)
    print(f"PMC XML with body >40c: {has_body}/{len(pmc_recs)}")

    (SCRATCH / "fetched_bundle.json").write_text(
        json.dumps({"pubmed": pm_recs, "pmc": pmc_recs}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved {SCRATCH / 'fetched_bundle.json'}")


def classify_relevance(title: str, abstract: str, body: str, linked_title: str) -> str:
    t_all = f"{title} {linked_title}".lower()
    if re.search(r"\basthma\w*\b", t_all):
        return "direct_asthma"
    if re.search(r"\b(copd|chronic obstructive|allergic rhinitis|atopic dermatitis|eczema|anaphylax|airway|bronchial|wheez|eosinophil\w*|allergy|allergic)\b", t_all):
        return "adjacent_respiratory_or_allergy"
    if re.search(r"\basthma\w*\b", f"{abstract} {body}".lower()):
        return "incidental_mention"
    return "non_asthma_broad_hit"


def classify_erratum_cat(body: str, abstract: str) -> str:
    t = f"{body} {abstract}".lower()
    if re.search(r"\b(dosage|dose error|dosing error|wrong dose|mg/ml|μg/ml|mcg/kg|mg/kg)\b", t):
        return "dose_reporting_error"
    if re.search(r"\b(figure\s*\d|fig\.\s*\d|panel|blot|gel|image|survival curve|forest plot|chart\s*\d|bar chart|table header|mislabel|x-axis|y-axis|legend)\b", t):
        return "figure_or_display_error"
    if re.search(r"\b(table\s*\d|corrected value|odds ratio|hazard ratio|relative risk|p[- ]value|confidence interval|percentage|cohort size|sample size|incorrect number|data error|statistical)\b", t):
        return "secondary_or_other_result_error"
    if re.search(r"\b(conflict of interest|competing interest|funding|grant|ethics|irb|consent|retracted reference|methods|discussion|acknowledg|protocol|statement should read)\b", t):
        return "narrative_or_methods_or_discussion_error"
    return "minor_typo_or_author_metadata"


def pick_linked(cc_list: list[dict], pm_recs: dict, fallback_doi: str) -> tuple[str, str, str, str]:
    priority = (
        "RetractionIn", "RetractionOf",
        "ExpressionOfConcernIn", "ExpressionOfConcernFor", "ExpressionOfConcernOf",
        "ErratumIn", "ErratumFor",
    )
    for rt in priority:
        for cc in cc_list:
            if cc["ref_type"] == rt:
                lid = f"PMID:{cc['pmid']}" if cc["pmid"] else ""
                lrec = pm_recs.get(cc["pmid"], {}) if cc["pmid"] else {}
                ltitle = lrec.get("title", "")
                labs = lrec.get("abstract", "")
                ldoi = lrec.get("doi", "") or fallback_doi
                if not ldoi:
                    md = re.search(r"doi:\s*(10\.\S+?)(?:\s|$|\.(?:\s|$))", cc["ref_source"], re.I)
                    if md:
                        ldoi = norm_doi(md.group(1).rstrip("."))
                return lid, ldoi, ltitle, labs
    return "", fallback_doi, "", ""


def classify_row(idx: int, r: dict, pm_recs: dict, pmc_recs: dict) -> dict:
    b500_id = f"B500-P2-{idx:03d}"
    rid = r["record_id"].strip()
    rec = pm_recs.get(rid, {})
    doi = norm_doi(r.get("doi", "")) or rec.get("doi", "")
    pmcid = norm_pmc(r.get("pmcid", "")) or rec.get("pmcid", "")
    pmc_obj = pmc_recs.get(pmcid, {}) if pmcid else {}
    title = rec.get("title") or pmc_obj.get("title") or ""
    journal = rec.get("journal") or ""
    pub_types = rec.get("pub_types") or []
    pt_str = "; ".join(pub_types)
    pt_l = pt_str.lower()
    tl = title.lower()
    abstract = rec.get("abstract") or pmc_obj.get("abstract") or ""
    body = pmc_obj.get("body") or ""

    linked_id, linked_doi, linked_title, linked_abs = pick_linked(
        rec.get("comments_corrections", []), pm_recs, pmc_obj.get("related_doi", "")
    )
    asthma_rel = classify_relevance(title, abstract, body, linked_title)
    notice_txt = f"{body} {abstract}".strip()
    has_notice_text = len(notice_txt) >= 40
    has_asthma_word = bool(re.search(r"\basthma\w*\b", f"{title} {abstract} {body}".lower()))
    asthma_out = "no_non_asthma_outcome" if (has_notice_text or len(linked_abs) >= 40) else "unknown_fulltext_unavailable"
    pertains = "no_non_asthma_error" if has_notice_text else "unknown_unrecovered"

    acc_methods = "pubmed_efetch" + (";pmc_efetch" if pmcid else "")
    acc_limit = "none"

    if "retracted publication" in pt_l and "retraction of publication" not in pt_l and "retraction notice" not in pt_l:
        disp = "genuine_previously_missed_action"
        sub = "retraction"
        prim_st = "retracted_article"
        alg_st = "new_in_broad_0500_screen_v1_flagged"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        pertains = "not_applicable_non_notice"
        summ = f"Retracted article ({asthma_rel.replace('_', ' ')}); notice {linked_id or linked_doi or 'in PubMed'}."
        ord_exp = "Broad-feed batch captured retracted article outside prior cutoff."
        acc_st = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "retraction notice" in pt_l or "retraction of publication" in pt_l or tl.startswith(("retraction:", "statement of retraction", "retraction notice", "retracted:")):
        disp = "genuine_previously_missed_action"
        sub = "retraction_notice"
        prim_st = "published_retraction_notice"
        alg_st = "new_in_broad_0500_screen_v1_flagged"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        pertains = "not_applicable_non_notice"
        summ = f"Retraction notice ({asthma_rel.replace('_', ' ')}) for {linked_id or linked_doi or 'linked article'}."
        ord_exp = "Broad-feed batch captured formal retraction notice outside prior cutoff."
        acc_st = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "expression of concern" in pt_l or "expression of concern" in tl:
        disp = "genuine_previously_missed_action"
        sub = "eoc"
        prim_st = "expression_of_concern"
        alg_st = "new_in_broad_0500_screen_v1_flagged"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        pertains = "not_applicable_non_notice"
        summ = f"Expression of concern ({asthma_rel.replace('_', ' ')}) linked to {linked_id or linked_doi or 'target'}."
        ord_exp = "Broad-feed batch captured formal expression of concern."
        acc_st = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "published erratum" in pt_l or re.match(r"^(erratum|corrigendum|correction|author correction|publisher correction|addendum)\b", tl):
        if not has_notice_text:
            disp = "unknown_or_access_limited"
            sub = "unknown_erratum_or_notice"
            prim_st = "published_erratum_text_unrecovered"
            alg_st = "new_in_broad_0500_screen_v1_flagged"
            err_cat = "not_applicable_retraction_eoc_or_non_notice"
            pertains = "unknown_unrecovered"
            asthma_out = "unknown_fulltext_unavailable"
            summ = f"Published erratum ({asthma_rel.replace('_', ' ')}); notice body absent from PubMed/PMC XML."
            ord_exp = "Erratum metadata indexed without full XML notice body."
            acc_st = "xml_body_absent_pdf_unchecked_or_unavailable"
            acc_limit = "PMC XML body absent; PDF unchecked."
        else:
            ecat = classify_erratum_cat(body, abstract)
            disp = "genuine_previously_missed_action"
            sub = "minor_erratum" if ecat == "minor_typo_or_author_metadata" else "substantive_erratum"
            prim_st = "published_erratum"
            alg_st = "new_in_broad_0500_screen_v1_flagged"
            err_cat = ecat
            pertains = "yes_asthma_secondary_or_covariate_or_text" if (has_asthma_word and ecat != "minor_typo_or_author_metadata") else "no_non_asthma_error"
            snippet = re.sub(r"\s+", " ", (body or abstract)).strip()
            snippet = snippet[:95] + ("..." if len(snippet) > 95 else "")
            summ = f"{sub.replace('_', ' ').title()} ({ecat.replace('_', ' ')}): {snippet}"
            ord_exp = "Broad-feed batch captured published erratum or corrigendum."
            acc_st = "recovered_pmc_xml" if len(body) >= 40 else "recovered_pubmed_abstract_or_open_html"
    else:
        disp = "false_positive_notice_flag"
        sub = "not_a_notice"
        prim_st = "ordinary_research_or_commentary"
        alg_st = "broad_screen_false_positive"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        pertains = "not_applicable_non_notice"
        summ = f"Non-notice record ({pt_str or 'article'}); keyword match in {r.get('match_field', 'text')}."
        ord_exp = "Title/keyword heuristic matched ordinary article, editorial, or commentary."
        acc_st = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")

    ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
    ev_loc = f"PMC XML body ({pmcid})" if len(body) >= 40 else f"PubMed metadata/abstract (PMID:{rid})"

    out = {
        "b500_id": b500_id,
        "snapshot_file": r.get("snapshot_file", ""),
        "source": r.get("source", "MED"),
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
        "primary_publication_status": prim_st,
        "algorithm_status": alg_st,
        "asthma_relevance": asthma_rel,
        "asthma_in_outcome_definition": asthma_out,
        "error_pertains_to_asthma": pertains,
        "erratum_error_category": err_cat,
        "target_or_related_id": linked_id,
        "target_or_related_doi": linked_doi,
        "evidence_url": ev_url,
        "evidence_locator": ev_loc,
        "concise_summary": clip160(summ),
        "ordinary_explanation": clip160(ord_exp),
        "access_status_detail": acc_st,
        "access_methods_tried": acc_methods,
        "access_limit_detail": acc_limit,
        "checked_date": CHECKED_DATE,
    }
    if b500_id in VERIFIED_OVERRIDES:
        for k, v in VERIFIED_OVERRIDES[b500_id].items():
            out[k] = clip160(v) if k in ("concise_summary", "ordinary_explanation") else v
    return out


def do_build() -> None:
    bundle = json.loads((SCRATCH / "fetched_bundle.json").read_text(encoding="utf-8"))
    pm_recs = bundle["pubmed"]
    pmc_recs = bundle["pmc"]
    queue_rows = load_queue()
    out_rows = [classify_row(i, r, pm_recs, pmc_recs) for i, r in enumerate(queue_rows, 1)]

    # Cross-check against clinical/correction-trials by PMID/DOI/target
    if CT_CSV.exists():
        ct_keys = {}
        with CT_CSV.open(encoding="utf-8", newline="") as f:
            for cr in csv.DictReader(f):
                cid = cr.get("trial_id") or cr.get("ct_id") or cr.get("id") or ""
                for col in ("record", "pmid", "pmcid", "doi", "erratum_pmid_or_doi"):
                    val = (cr.get(col) or "").strip().lower()
                    if val:
                        ct_keys[val] = cid
        hits = []
        for r in out_rows:
            for fld in ("record_id", "pmcid", "doi", "target_or_related_id", "target_or_related_doi"):
                val = (r[fld] or "").replace("PMID:", "").strip().lower()
                if val and val in ct_keys:
                    hits.append((r["b500_id"], fld, val, ct_keys[val]))
        if hits:
            print("CT OVERLAPS:", hits)

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EXACT_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {OUT_CSV} ({len(out_rows)} rows, {len(EXACT_COLUMNS)} cols)")
    for col in ("disposition_group", "notice_subtype", "erratum_error_category", "asthma_relevance", "error_pertains_to_asthma", "asthma_in_outcome_definition", "access_status_detail"):
        print(f"  {col}: {dict(Counter(r[col] for r in out_rows))}")
    print("  max concise_summary len:", max(len(r["concise_summary"]) for r in out_rows))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--build", action="store_true")
    args = ap.parse_args()
    if args.fetch:
        do_fetch()
    if args.build or not args.fetch:
        do_build()


if __name__ == "__main__":
    main()
