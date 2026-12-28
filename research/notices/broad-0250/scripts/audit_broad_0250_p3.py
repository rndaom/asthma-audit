#!/usr/bin/env python3
"""Audit Phase 7 broad-0250 Slice 3 (indices 104..155, 52 MED rows)."""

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
QUEUE_CSV = REPO_ROOT / "research" / "notices" / "broad-0250" / "scratch" / "screen" / "broad_0250_new_queue.csv"
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0250"
SCRATCH = OUT_DIR / "scratch" / "part3"
OUT_CSV = OUT_DIR / "broad_0250_part3_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

EXACT_COLUMNS = [
    "b250_id",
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
    "asthma_in_outcome_definition",
    "consequential_health_outcome_error",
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
    "query_endpoint",
]


def norm_doi(d: str) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (d or "").strip().lower())


def norm_pmc(p: str) -> str:
    m = re.search(r"(PMC\d+)", (p or "").strip(), re.I)
    return m.group(1).upper() if m else ""


def elem_text(el: ET.Element | None) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def clip160(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "")).strip()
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


def load_slice() -> tuple[list[dict], set[str], set[str]]:
    with QUEUE_CSV.open(encoding="utf-8", newline="") as f:
        qrows = list(csv.DictReader(f))
    m_dois, m_pmids = set(), set()
    with MASTER_CSV.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            for col in ("doi", "linked_notice_or_target_doi"):
                nd = norm_doi(r.get(col, ""))
                if nd:
                    m_dois.add(nd)
            pm = (r.get("pmid", "") or "").strip()
            if pm.isdigit():
                m_pmids.add(pm)
    return qrows[104:156], m_dois, m_pmids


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


def do_fetch() -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    slice_rows, _, _ = load_slice()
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


def classify_relevance(text: str, title: str) -> str:
    tl = (title or "").lower()
    fl = (text or "").lower()
    if re.search(r"\basthma\w*\b", tl):
        return "direct_asthma"
    if re.search(r"\b(copd|chronic obstructive|allergic rhinitis|atopic dermatitis|eczema|anaphylax|airway|bronchial|wheez|eosinophil\w*|allergy|allergic)\b", tl):
        return "adjacent_respiratory_or_allergy"
    if re.search(r"\basthma\w*\b", fl):
        return "incidental_mention"
    return "non_asthma_broad_hit"


def classify_asthma_outcome(full_txt: str, title: str, has_text: bool) -> str:
    if not has_text:
        return "unknown_fulltext_unavailable"
    tl = (title or "").lower()
    fl = (full_txt or "").lower()
    if re.search(r"\basthma\w*\b", tl):
        return "yes_primary_or_secondary_outcome"
    if re.search(r"\b(asthma[^.]{0,60}(outcome|endpoint|prevalence|incidence|exacerbation|risk|odds ratio|hazard ratio|mortality|hospitalization|admission)|(?:outcome|endpoint|prevalence|incidence|exacerbation|risk|odds ratio|hazard ratio)[^.]{0,60}asthma)\b", fl):
        return "yes_primary_or_secondary_outcome"
    if re.search(r"\b(asthma[^.]{0,60}(comorbidit|covariate|subgroup|adjust|underlying condition)|(?:comorbidit|covariate|subgroup|adjust|underlying condition)[^.]{0,60}asthma)\b", fl):
        return "yes_subgroup_or_covariate"
    return "no_non_asthma_outcome"


def classify_health_outcome(sub: str, body: str, abstract: str) -> str:
    if sub not in ("substantive_erratum", "minor_erratum"):
        return "not_applicable_or_unknown"
    t = (body + " " + abstract).lower()
    if not t.strip():
        return "not_applicable_or_unknown"
    dose_hit = bool(re.search(r"\b(dosage|dose|doses|mg/ml|ug/ml|μg/ml|mcg|mg/kg|unit error)\b", t))
    outcome_hit = bool(re.search(r"\b(primary outcome|primary endpoint|odds ratio|hazard ratio|relative risk|p[- ]value|effect size|confidence interval|fev1|feno|exacerbation rate|mortality)\b", t))
    if dose_hit and outcome_hit:
        return "both_dose_and_outcome_error"
    if dose_hit:
        return "dose_reporting_error"
    if outcome_hit:
        return "primary_outcome_error"
    if sub == "substantive_erratum":
        return "other_substantive_health_outcome_or_figure"
    return "none_or_minor"


def classify_row(r: dict, pm_recs: dict, pmc_recs: dict, m_dois: set, m_pmids: set) -> dict:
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
    linked_doi = ""
    linked_in_master = False
    linked_abs = ""
    linked_title = ""
    for cc in rec.get("comments_corrections", []):
        if cc["ref_type"] in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernFor", "ExpressionOfConcernOf", "ErratumIn", "ErratumFor"):
            if cc["pmid"]:
                linked_id = f"PMID:{cc['pmid']}"
                if cc["pmid"] in m_pmids:
                    linked_in_master = True
                lrec = pm_recs.get(cc["pmid"], {})
                linked_abs = lrec.get("abstract", "")
                linked_title = lrec.get("title", "")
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

    combined_txt = f"{title} {abstract} {body} {linked_title} {linked_abs}"
    has_text = bool(len(body) >= 40 or len(abstract) >= 40 or len(linked_abs) >= 40)
    asthma_rel = classify_relevance(combined_txt, title)
    asthma_out = classify_asthma_outcome(combined_txt, title + " " + linked_title, has_text)

    if linked_in_master:
        disp = "linked_or_duplicate_of_covered"
        sub = "not_a_notice"
        summ = f"Linked target/notice ({linked_id or linked_doi}) already covered in baseline master dataset."
        ord_exp = "Cross-linked secondary record of an already-audited item."
        acc_status = "not_applicable_metadata_sufficient"
    elif "retraction notice" in pt_l or "retraction of publication" in pt_l or tl.startswith(("retraction:", "statement of retraction", "retraction notice")):
        disp = "genuine_previously_missed_action"
        sub = "retraction_notice"
        summ = f"Formal retraction notice ({asthma_rel.replace('_', ' ')}) for {linked_id or linked_doi or 'linked article'}."
        ord_exp = "Broad-feed shard captured retraction notice outside prior cutoff."
        acc_status = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "retracted publication" in pt_l or tl.startswith(("retracted:", "withdrawn:")):
        disp = "genuine_previously_missed_action"
        sub = "retraction"
        summ = f"Retracted publication ({asthma_rel.replace('_', ' ')}) absent from prior baseline and extension shards."
        ord_exp = "Broad-feed query captured retracted article outside direct asthma-index scope." if asthma_rel != "direct_asthma" else "Direct-asthma retraction from broad-0250 shard."
        acc_status = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "expression of concern" in pt_l or "expression of concern" in tl:
        disp = "genuine_previously_missed_action"
        sub = "eoc"
        summ = f"Expression of concern ({asthma_rel.replace('_', ' ')}) linked to {linked_id or linked_doi or 'target article'}."
        ord_exp = "Broad-feed shard captured EoC outside prior cutoff."
        acc_status = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")
    elif "published erratum" in pt_l or tl.startswith(("erratum", "corrigendum", "correction:", "author correction", "publisher correction")):
        if len(body) >= 40 or len(abstract) >= 40:
            check = (body + " " + abstract).lower()
            subst_kw = ("table", "figure", "fig.", "image", "panel", "blot", "dosage", "dose", "cohort", "p-value", "odds ratio", "confidence interval", "conflict of interest", "competing interest", "funding", "grant", "ethics", "irb", "reanalysis", "incorrectly", "swapped", "duplicat", "replaced", "statistical", "error in", "mg/ml", "mcg", "μg/ml")
            if any(k in check for k in subst_kw):
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum"
                summ = f"Substantive published correction ({asthma_rel.replace('_', ' ')}) affecting data, dose, figure, methods, COI, or funding."
            else:
                disp = "genuine_previously_missed_action"
                sub = "minor_erratum"
                summ = f"Minor published erratum ({asthma_rel.replace('_', ' ')}) addressing typo, formatting, or affiliation details."
            ord_exp = "Routine published correction captured in broad-0250 shard."
            acc_status = "recovered_pmc_xml" if len(body) >= 40 else "recovered_pubmed_abstract_or_open_html"
        else:
            disp = "unknown_or_access_limited"
            sub = "unknown_erratum_or_notice"
            summ = f"Published erratum ({asthma_rel.replace('_', ' ')}); XML body absent, publisher PDF unchecked."
            ord_exp = "Erratum lacks public PMC body/abstract; do not assume paywall without checking PDF."
            acc_status = "xml_body_absent_pdf_unchecked_or_unavailable"
    else:
        disp = "false_positive_notice_flag"
        sub = "not_a_notice"
        summ = f"PubMed publication types ({pt_str or 'none'}) and title do not indicate retraction, EoC, or erratum."
        ord_exp = "Broad-feed screening flag triggered without a formal notice publication type."
        acc_status = "recovered_pmc_xml" if len(body) >= 40 else ("recovered_pubmed_abstract_or_open_html" if len(abstract) >= 40 else "not_applicable_metadata_sufficient")

    health_err = classify_health_outcome(sub, body, abstract)
    # Verified full-text overrides
    if rid == "35803667":
        health_err = "other_substantive_health_outcome_or_figure"
        summ = "Vaccine survey reanalysis removed five duplicate preassessments. Two effects lost significance in Figure 3 and Table 3. Main conclusions were unchanged."
    elif rid in ("35096757", "35620509", "35837218"):
        asthma_out = "no_non_asthma_outcome"
    ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
    methods = ["PubMed_efetch"]
    if pmcid:
        methods.append(f"PMC_efetch:{pmcid}")
    acc_limit = "XML body and abstract absent; publisher PDF/open HTML unchecked" if acc_status == "xml_body_absent_pdf_unchecked_or_unavailable" else ""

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
        "asthma_relevance": asthma_rel,
        "asthma_in_outcome_definition": asthma_out,
        "consequential_health_outcome_error": health_err,
        "target_or_related_id": linked_id,
        "target_or_related_doi": linked_doi,
        "evidence_url": ev_url,
        "evidence_locator": f"{pmcid} body" if len(body) >= 40 else f"PubMed PMID:{rid}",
        "concise_summary": clip160(summ),
        "ordinary_explanation": ord_exp,
        "access_status_detail": acc_status,
        "access_methods_tried": "; ".join(methods),
        "access_limit_detail": acc_limit,
        "checked_date": CHECKED_DATE,
        "query_endpoint": f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={rid}&retmode=xml",
    }


def do_build() -> None:
    bundle = json.loads((SCRATCH / "fetched_bundle.json").read_text(encoding="utf-8"))
    pm_recs = bundle["pubmed"]
    pmc_recs = bundle["pmc"]
    slice_rows, m_dois, m_pmids = load_slice()
    rows = []
    for i, r in enumerate(slice_rows, 1):
        out = {"b250_id": f"B250-P3-{i:03d}"}
        out.update(classify_row(r, pm_recs, pmc_recs, m_dois, m_pmids))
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
