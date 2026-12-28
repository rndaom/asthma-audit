#!/usr/bin/env python3
"""INITIAL-RETRIEVAL. Audit Phase 9 broad-0300 Part 2 (queue indices 80..158, 79 MED rows)."""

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
QUEUE_CSV = REPO_ROOT / "research" / "notices" / "broad-0300" / "scratch" / "screen" / "broad_0300_new_queue.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0300"
SCRATCH = OUT_DIR / "scratch" / "p2"
OUT_CSV = OUT_DIR / "broad_0300_part2_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

EXACT_COLUMNS = [
    "b300_id",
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


def load_slice() -> list[dict]:
    with QUEUE_CSV.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows[80:159]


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
    slice_rows = load_slice()
    pmids = [r["record_id"].strip() for r in slice_rows]
    pm_recs = fetch_pubmed_batches(pmids, "primary")
    print(f"Fetched {len(pm_recs)}/{len(pmids)} primary PubMed XML records")

    extra = set()
    for rec in pm_recs.values():
        for cc in rec.get("comments_corrections", []):
            if cc["pmid"] and cc["pmid"] not in pm_recs:
                if cc["ref_type"] in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernFor", "ExpressionOfConcernOf", "ErratumIn", "ErratumFor"):
                    extra.add(cc["pmid"])
    if extra:
        print(f"Fetching {len(extra)} linked target/notice PMIDs")
        pm_recs.update(fetch_pubmed_batches(list(extra), "linked"))

    pmc_ids = set()
    for r in slice_rows:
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

    (SCRATCH / "fetched_bundle.json").write_text(json.dumps({"pubmed": pm_recs, "pmc": pmc_recs}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {SCRATCH / 'fetched_bundle.json'}")


def classify_relevance(title: str, abstract: str, body: str, linked_title: str) -> str:
    # Exclude journal names by checking only article title/abstract/body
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


def classify_row(r: dict, pm_recs: dict, pmc_recs: dict) -> dict:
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

    linked_id = ""
    linked_doi = pmc_obj.get("related_doi", "")
    linked_title = ""
    linked_abs = ""
    for cc in rec.get("comments_corrections", []):
        if cc["ref_type"] in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernFor", "ExpressionOfConcernOf", "ErratumIn", "ErratumFor"):
            if cc["pmid"]:
                linked_id = f"PMID:{cc['pmid']}"
                lrec = pm_recs.get(cc["pmid"], {})
                linked_title = lrec.get("title", "")
                linked_abs = lrec.get("abstract", "")
                if lrec.get("doi") and not linked_doi:
                    linked_doi = lrec["doi"]
            if not linked_doi:
                md = re.search(r"doi:\s*(10\.\S+?)(?:\s|$|\.(?:\s|$))", cc["ref_source"], re.I)
                if md:
                    linked_doi = norm_doi(md.group(1).rstrip("."))
            break

    asthma_rel = classify_relevance(title, abstract, body, linked_title)
    notice_txt = f"{body} {abstract}".strip()
    has_notice_text = len(notice_txt) >= 40
    has_asthma_in_body = bool(re.search(r"\basthma\w*\b", f"{title} {abstract} {body}".lower()))
    asthma_out = "unknown_fulltext_unavailable" if not (has_notice_text or len(linked_abs) >= 40) else "no_non_asthma_outcome"
    pertains = "unknown_unrecovered" if not has_notice_text else "no_non_asthma_error"

    if "retraction notice" in pt_l or "retraction of publication" in pt_l or tl.startswith(("retraction:", "statement of retraction", "retraction notice")):
        disp = "genuine_previously_missed_action"
        sub = "retraction_notice"
        prim_st = "published_retraction_notice"
        alg_st = "new_in_broad_0300_screen_v1_flagged"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        pertains = "not_applicable_non_notice"
        summ = f"Retraction notice ({asthma_rel.replace('_', ' ')}) for {linked_id or linked_doi or 'linked article'}."
        ord_exp = "Broad-feed shard captured formal retraction notice outside prior cutoff."
        acc_st = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "retracted publication" in pt_l or tl.startswith(("retracted:", "withdrawn:")):
        disp = "genuine_previously_missed_action"
        sub = "retraction"
        prim_st = "retracted_article"
        alg_st = "new_in_broad_0300_screen_v1_flagged"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        pertains = "not_applicable_non_notice"
        summ = f"Retracted publication ({asthma_rel.replace('_', ' ')}) linked to notice {linked_id or linked_doi or 'none'}."
        ord_exp = "Broad-feed query captured retracted article outside direct asthma-index scope." if asthma_rel != "direct_asthma" else "Direct-asthma retraction from broad-0300 shard."
        acc_st = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "expression of concern" in pt_l or "expression of concern" in tl:
        disp = "genuine_previously_missed_action"
        sub = "eoc"
        prim_st = "published_expression_of_concern"
        alg_st = "new_in_broad_0300_screen_v1_flagged"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        pertains = "not_applicable_non_notice"
        summ = f"Expression of concern ({asthma_rel.replace('_', ' ')}) linked to {linked_id or linked_doi or 'target article'}."
        ord_exp = "Broad-feed shard captured EoC outside prior cutoff."
        acc_st = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "published erratum" in pt_l or tl.startswith(("erratum", "corrigendum", "correction:", "author correction", "publisher correction")):
        if has_notice_text:
            err_cat = classify_erratum_cat(body, abstract)
            is_minor = err_cat == "minor_typo_or_author_metadata"
            disp = "genuine_previously_missed_action"
            sub = "minor_erratum" if is_minor else "substantive_erratum"
            prim_st = "published_minor_erratum" if is_minor else "published_substantive_erratum"
            alg_st = "new_in_broad_0300_screen_v1_flagged"
            pertains = "yes_asthma_secondary_or_covariate_or_text" if (asthma_rel == "direct_asthma" and has_asthma_in_body) else "no_non_asthma_error"
            if is_minor:
                summ = f"Minor correction ({asthma_rel.replace('_', ' ')}) updating author, affiliation, funding, or typo wording."
            else:
                snippet = clip160((body or abstract)[:110])
                summ = f"{err_cat.replace('_', ' ')}: {snippet}"
            ord_exp = "Routine published correction captured in broad-0300 shard."
            acc_st = "recovered_pmc_xml" if len(body) >= 40 else "recovered_pubmed_abstract_or_open_html"
        else:
            disp = "unknown_or_access_limited"
            sub = "unknown_erratum_or_notice"
            prim_st = "published_erratum_text_unrecovered"
            alg_st = "new_in_broad_0300_screen_v1_flagged"
            err_cat = "not_applicable_retraction_eoc_or_non_notice"
            pertains = "unknown_unrecovered"
            summ = f"Published erratum ({asthma_rel.replace('_', ' ')}) for {linked_id or linked_doi or 'linked article'}; XML body absent."
            ord_exp = "Erratum lacks public PMC body/abstract; PDF unchecked so paywall is not assumed."
            acc_st = "xml_body_absent_pdf_unchecked_or_unavailable"
    else:
        disp = "false_positive_notice_flag"
        sub = "not_a_notice"
        prim_st = "ordinary_non_notice_article"
        alg_st = "screen_v1_false_positive"
        err_cat = "not_applicable_retraction_eoc_or_non_notice"
        pertains = "not_applicable_non_notice"
        summ = f"PubMed publication types ({pt_str or 'none'}) and title do not indicate retraction, EoC, or erratum."
        ord_exp = "Broad-feed screening flag triggered without a formal notice publication type."
        acc_st = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")

    ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
    methods = ["PubMed_efetch"]
    if pmcid:
        methods.append(f"PMC_efetch:{pmcid}")
    acc_limit = "XML body and abstract absent; publisher PDF/open HTML unchecked" if acc_st == "xml_body_absent_pdf_unchecked_or_unavailable" else ""

    return {
        "snapshot_file": r["snapshot_file"],
        "source": "MED",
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
        "evidence_locator": f"{pmcid} body" if len(body) >= 40 else f"PubMed PMID:{rid}",
        "concise_summary": clip160(summ),
        "ordinary_explanation": ord_exp,
        "access_status_detail": acc_st,
        "access_methods_tried": "; ".join(methods),
        "access_limit_detail": acc_limit,
        "checked_date": CHECKED_DATE,
    }


# Verified XML-grounded overrides for Part 2 precision review.
VERIFIED_OVERRIDES: dict[str, dict[str, str]] = {
    "B300-P2-002": {  # PMC6056616
        "notice_subtype": "minor_erratum",
        "primary_publication_status": "published_minor_erratum",
        "erratum_error_category": "minor_typo_or_author_metadata",
        "concise_summary": "Affiliation addition only (Manipal Academy of Higher Education).",
    },
    "B300-P2-003": {  # PMC6067335
        "asthma_in_outcome_definition": "yes_subgroup_or_covariate",
        "error_pertains_to_asthma": "yes_asthma_secondary_or_covariate_or_text",
        "erratum_error_category": "secondary_or_other_result_error",
        "concise_summary": "Table 1 and Supp Table 1 decimal discrepancies corrected (Asthma/wheezy bronchitis 4.4%; main results unchanged).",
    },
    "B300-P2-004": {  # PMC6065468
        "concise_summary": "Price et al. 2018: replaces Figure 1 and corrects Results sentence on inhaler overdosing percentages across devices.",
    },
    "B300-P2-019": {  # PMC6506458
        "concise_summary": "Data Availability statement updated to add omitted raw-sequencing accession codes.",
    },
    "B300-P2-021": {  # PMC6528370
        "concise_summary": "Removes erroneous reference to Morisky Medication Adherence Scale in Methods and Table 1 (scale was not used).",
    },
    "B300-P2-025": {  # PMC6546181
        "erratum_error_category": "figure_or_display_error",
        "concise_summary": "Replaces duplicate Table 2B on page 5 in undiagnosed COPD prevalence study.",
    },
    "B300-P2-030": {  # PMC6688791
        "notice_subtype": "minor_erratum",
        "primary_publication_status": "published_minor_erratum",
        "erratum_error_category": "minor_typo_or_author_metadata",
        "concise_summary": "Minor capitalization typo ('C' -> 'c') in Table 1 Number of comorbidities row.",
    },
    "B300-P2-032": {  # PMC6720376
        "error_pertains_to_asthma": "yes_asthma_secondary_or_covariate_or_text",
        "concise_summary": "Replaces wrong Figs 2-3 (Fig 2 covers asthma-associated SNP rs12936231) and removes stray symbol on Fig 4a.",
    },
    "B300-P2-035": {  # PMC6733181
        "erratum_error_category": "narrative_or_methods_or_discussion_error",
        "concise_summary": "Restores supplementary materials (incl. Figure S1) omitted during production on pages 1790 and 1793.",
    },
    "B300-P2-038": {  # PMC6808221
        "concise_summary": "Corrects Table 3 title monitor name from Dynaport MiniMod to Actigraph GT3X (p 1985).",
    },
    "B300-P2-041": {  # PMC6880364
        "concise_summary": "Corrects a Discussion sentence on real-life dry-powder inhaler (DPI) prescribing in Italy (p 6).",
    },
    "B300-P2-065": {  # PMC7493318
        "asthma_in_outcome_definition": "yes_subgroup_or_covariate",
        "error_pertains_to_asthma": "yes_asthma_secondary_or_covariate_or_text",
        "erratum_error_category": "secondary_or_other_result_error",
        "concise_summary": "Missing 8% of primary care contacts updated Figs 1-3 and Tables 1-4 (incl. asthma among acute diagnoses).",
    },
    "B300-P2-071": {  # PMC7703511
        "notice_subtype": "minor_erratum",
        "primary_publication_status": "published_minor_erratum",
        "erratum_error_category": "minor_typo_or_author_metadata",
        "concise_summary": "Restores missing Greek letter chi in Table 1 footnote b and equation.",
    },
}


def do_build() -> None:
    bundle = json.loads((SCRATCH / "fetched_bundle.json").read_text(encoding="utf-8"))
    pm_recs = bundle["pubmed"]
    pmc_recs = bundle["pmc"]
    slice_rows = load_slice()
    rows = []
    for i, r in enumerate(slice_rows, 1):
        bid = f"B300-P2-{i:03d}"
        out = {"b300_id": bid}
        out.update(classify_row(r, pm_recs, pmc_recs))
        ov = VERIFIED_OVERRIDES.get(bid)
        if ov:
            out.update(ov)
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
