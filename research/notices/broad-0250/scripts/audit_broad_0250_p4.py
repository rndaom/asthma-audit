#!/usr/bin/env python3
"""Audit Phase 7 broad-0250 Part 4 (52 rows, indices 156..207).

Reads cached PubMed XML, PMC XMLs, target XML, and Crossref JSON from
research/notices/broad-0250/scratch/part4/ and writes:
  research/notices/broad-0250/broad_0250_part4_audit.csv (52 rows, 29 cols)
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0250"
RAW_DIR = OUT_DIR / "scratch" / "part4"
OUT_CSV = OUT_DIR / "broad_0250_part4_audit.csv"
CHECKED_DATE = "2026-12-28"

CSV_FIELDS = [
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

ALLOWED_DISP = {
    "genuine_previously_missed_action",
    "false_positive_notice_flag",
    "linked_or_duplicate_of_covered",
    "unknown_or_access_limited",
}
ALLOWED_SUB = {
    "retraction",
    "eoc",
    "retraction_notice",
    "substantive_erratum",
    "minor_erratum",
    "preprint_withdrawal_or_notice",
    "patent_or_non_notice",
    "not_a_notice",
    "unknown_erratum_or_notice",
}
ALLOWED_REL = {
    "direct_asthma",
    "adjacent_respiratory_or_allergy",
    "incidental_mention",
    "non_asthma_broad_hit",
    "unknown_or_unverified",
}
ALLOWED_OUTCOME = {
    "yes_primary_or_secondary_outcome",
    "yes_subgroup_or_covariate",
    "no_non_asthma_outcome",
    "unknown_fulltext_unavailable",
}
ALLOWED_ERR = {
    "dose_reporting_error",
    "primary_outcome_error",
    "both_dose_and_outcome_error",
    "other_substantive_health_outcome_or_figure",
    "none_or_minor",
    "not_applicable_or_unknown",
}
ALLOWED_ACC = {
    "recovered_pmc_xml",
    "recovered_pmc_cdn_or_pdf",
    "recovered_pubmed_abstract_or_open_html",
    "xml_body_absent_pdf_unchecked_or_unavailable",
    "verified_paywall_subscription_required",
    "not_applicable_metadata_sufficient",
}

FP_TERMS_RE = re.compile(
    r"(boswellia\s+serrata|albumin[- ]corrected|rapid\s+correction|paco2\s+correction|"
    r"uncorrected\s+tetralogy|regulator\s+correction)",
    re.I,
)


def cws(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


def norm_doi(val):
    if not val:
        return ""
    s = val.strip().lower()
    for pfx in ("https://doi.org/", "http://doi.org/", "doi:"):
        if s.startswith(pfx):
            s = s[len(pfx):]
    return s.strip().rstrip(".")


def extract_doi(text):
    m = re.search(r"10\.\d{4,9}/[^\s,;)\]]+", text or "")
    return norm_doi(m.group(0)) if m else ""


def trunc160(text):
    t = cws(text)
    return t if len(t) <= 160 else t[:157].rstrip(" ,;:") + "..."


def load_med():
    out = {}
    for art in ET.parse(RAW_DIR / "med_efetch.xml").getroot().findall(".//PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID", "")
        t_el = art.find(".//ArticleTitle")
        title = cws("".join(t_el.itertext())) if t_el is not None else ""
        journal = art.findtext(".//Journal/ISOAbbreviation") or art.findtext(".//Journal/Title") or ""
        ab = cws("".join(art.find(".//Abstract").itertext())) if art.find(".//Abstract") is not None else ""
        pts = [pt.text for pt in art.findall(".//PublicationTypeList/PublicationType") if pt.text]
        ccs = [
            {"type": c.get("RefType", ""), "pmid": c.findtext("PMID", ""), "ref": c.findtext("RefSource", "")}
            for c in art.findall(".//CommentsCorrectionsList/CommentsCorrections")
        ]
        out[pmid] = {"title": title, "journal": journal, "abst": ab, "ptypes": pts, "ccs": ccs}
    return out


def load_pmc():
    out = {}
    for art in ET.parse(RAW_DIR / "pmc_efetch.xml").getroot().findall(".//article"):
        ids = {a.attrib.get("pub-id-type"): (a.text or "").strip() for a in art.findall(".//front/article-meta/article-id")}
        pmc = ids.get("pmc") or ids.get("pmcid") or ""
        if pmc and not pmc.startswith("PMC"):
            pmc = f"PMC{pmc}"
        if not pmc:
            continue
        t_el = art.find(".//front/article-meta/title-group/article-title")
        title = cws("".join(t_el.itertext())) if t_el is not None else ""
        journal = (
            art.findtext(".//front/journal-meta/journal-title-group/journal-title")
            or art.findtext(".//front/journal-meta/journal-id")
            or ""
        )
        rel_href = ""
        for el in art.findall(".//related-article"):
            rel_href = el.attrib.get("{http://www.w3.org/1999/xlink}href") or el.attrib.get("xlink:href") or ""
            if rel_href:
                break
        out[pmc] = {"title": title, "journal": journal, "art_type": art.attrib.get("article-type", ""), "rel_href": rel_href}
    return out


def main():
    sl = json.loads((RAW_DIR / "part4_input.json").read_text(encoding="utf-8"))
    assert len(sl) == 52, len(sl)
    med_map = load_med()
    pmc_map = load_pmc()

    out_rows = []
    for idx, r in enumerate(sl, 1):
        src = r["source"]
        rid = r["record_id"]
        doi = norm_doi(r.get("doi", ""))
        pmcid = (r.get("pmcid") or "").strip().upper()
        year = (r.get("year") or "").strip()
        b250_id = f"B250-P4-{idx:02d}"

        title = journal = pub_types = target_id = target_doi = ev_url = ev_loc = summary = ord_exp = access_lim = q_end = methods = ""
        disp = sub = rel = out_def = err = acc = ""

        if src == "MED":
            inf = med_map.get(rid, {})
            title = inf.get("title", "")
            journal = inf.get("journal", "")
            ptypes = inf.get("ptypes", [])
            pub_types = "; ".join(ptypes)
            abst = inf.get("abst", "")
            ccs = inf.get("ccs", [])
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
            ev_loc = f"PubMed XML PMID {rid}"
            methods = "pubmed_efetch_xml"
            q_end = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id={rid}"

            for cc in ccs:
                if cc["type"] in ("RetractionIn", "RetractionOf", "ErratumFor", "ErratumIn", "ExpressionOfConcernIn"):
                    target_id = cc["pmid"]
                    target_doi = extract_doi(cc["ref"])
                    break

            tlow = (title + " " + abst).lower()
            pt_low = pub_types.lower()

            if rid == "36382154":
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum"
                rel = "incidental_mention"
                out_def = "yes_subgroup_or_covariate"
                err = "other_substantive_health_outcome_or_figure"
                acc = "recovered_pmc_xml"
                methods = "pubmed_efetch_xml;pmc_efetch_xml:PMC9635325"
                ev_url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC9635325/"
                ev_loc = "PMC9635325 | Correction items 1-7 & Table 2b"
                summary = "Global Heart COVID-19 erratum updates Table 2b (incl. asthma n=219, 4.1%) and removes 'or MACE outcomes' wording."
                ord_exp = "Honest multi-site cohort erratum amending tables, wording, and collaborator list."
            elif rid == "37387729":
                disp = "genuine_previously_missed_action"
                sub = "unknown_erratum_or_notice"
                rel = "incidental_mention"
                out_def = "yes_primary_or_secondary_outcome"
                err = "not_applicable_or_unknown"
                acc = "xml_body_absent_pdf_unchecked_or_unavailable"
                methods = "pubmed_efetch_xml;pmc_efetch_xml_front_only:PMC10302119;target_pubmed:35855927"
                ev_url = "https://pubmed.ncbi.nlm.nih.gov/37387729/"
                ev_loc = "PMC10302119 front-only XML; target PMID 35855927 abstract"
                summary = "Prev Med Rep corrigendum for BRFSS SGM study (target abstract includes asthma); corrigendum body absent from PMC XML."
                ord_exp = "Publisher corrigendum whose full text is not embedded in PMC XML; PDF not yet checked."
                access_lim = "PMC10302119 XML has empty body; target PMID 35855927 confirms asthma outcome."
            elif rid == "36345030":
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum"
                rel = "adjacent_respiratory_or_allergy"
                out_def = "no_non_asthma_outcome"
                err = "other_substantive_health_outcome_or_figure"
                acc = "recovered_pmc_xml"
                methods = "pubmed_efetch_xml;pmc_efetch_xml:PMC9641768"
                ev_url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC9641768/"
                ev_loc = "PMC9641768 | Correction text (Tables 1-4 & Methods)"
                summary = "Respir Res COPD bronchodilator timing erratum corrects Table 1 baseline data, Cox covariates, and table footnotes."
                ord_exp = "Substantive statistical/methods description erratum in COPD cohort study."
            elif FP_TERMS_RE.search(title) and "retracted publication" not in pt_low:
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                rel = "adjacent_respiratory_or_allergy" if "paco2" in tlow else "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                err = "not_applicable_or_unknown"
                acc = "not_applicable_metadata_sufficient"
                if "boswellia serrata" in title.lower():
                    summary = "Regex false positive: 'errat(?:um|a)\\b' matched 'serrata' in botanical name Boswellia serrata."
                    ord_exp = "Missing leading word boundary in scripts/screen.py errat regex."
                else:
                    summary = "False positive: clinical/physiological use of 'correction' or 'corrected' in title, not a publication notice."
                    ord_exp = "Ordinary clinical term (e.g., albumin-corrected anion gap, PaCO2 correction, tetralogy)."
            elif "retracted publication" in pt_low:
                disp = "genuine_previously_missed_action"
                sub = "retraction"
                if any(k in tlow for k in ("copd", "allergy", "pulmonary", "lung", "respiratory", "pollen", "bronchodilator", "beta2-agonist")):
                    rel = "adjacent_respiratory_or_allergy"
                else:
                    rel = "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                err = "not_applicable_or_unknown"
                acc = "not_applicable_metadata_sufficient"
                summary = trunc160(f"Retracted {journal} ({year}) paper without asthma in title/abstract; matched broad query only.")
                ord_exp = "Bulk or individual non-asthma retraction captured by broad query."
                access_lim = "Retraction notice body not fetched for non-asthma broad-query record."
            else:
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                rel = "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                err = "not_applicable_or_unknown"
                acc = "not_applicable_metadata_sufficient"
                summary = trunc160(f"Non-notice PubMed record ({pub_types}) triggered broad notice keyword match.")
                ord_exp = "Ordinary title keyword collision."

        elif src == "PMC":
            inf = pmc_map.get(rid, {})
            title = inf.get("title", "")
            journal = inf.get("journal", "")
            art_type = inf.get("art_type", "")
            pub_types = art_type
            target_id = inf.get("rel_href", "")
            ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{rid}/"
            ev_loc = f"PMC XML {rid}"
            methods = "pmc_efetch_xml"
            q_end = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&retmode=xml&id={rid}"
            if rid == "PMC1746076":
                disp = "genuine_previously_missed_action"
                sub = "unknown_erratum_or_notice"
                rel = "adjacent_respiratory_or_allergy"
                out_def = "no_non_asthma_outcome"
                err = "not_applicable_or_unknown"
                acc = "xml_body_absent_pdf_unchecked_or_unavailable"
                summary = "Thorax 2001 correction notice for TB article (PMC1758771); front-only PMC XML without body text."
                ord_exp = "Historical respiratory correction notice; PDF/CDN scan not checked in this pass."
                access_lim = "PMC XML body absent; PDF/CDN scan unchecked."
            else:
                disp = "genuine_previously_missed_action"
                sub = "unknown_erratum_or_notice"
                rel = "non_asthma_broad_hit"
                out_def = "unknown_fulltext_unavailable"
                err = "not_applicable_or_unknown"
                acc = "xml_body_absent_pdf_unchecked_or_unavailable"
                summary = "Ann Emerg Med 2021 withdrawn conference abstract '33 Withdrawn'; body absent from PMC XML."
                ord_exp = "Conference abstract withdrawal with no text in PMC XML."
                access_lim = "PMC XML body absent."

        else:
            crp = list((RAW_DIR / "crossref").glob("*.json"))
            msg = json.loads(crp[0].read_text(encoding="utf-8")).get("message", {}) if crp else {}
            title = cws((msg.get("title") or [""])[0])
            journal = "bioRxiv"
            pub_types = msg.get("type", "posted-content")
            ev_url = f"https://doi.org/{doi}"
            ev_loc = f"Crossref DOI {doi}"
            methods = "crossref_api"
            q_end = f"https://api.crossref.org/works/{doi}"
            disp = "genuine_previously_missed_action"
            sub = "preprint_withdrawal_or_notice"
            rel = "adjacent_respiratory_or_allergy"
            out_def = "no_non_asthma_outcome"
            err = "other_substantive_health_outcome_or_figure"
            acc = "recovered_pubmed_abstract_or_open_html"
            summary = "bioRxiv IL-17C tonsillitis preprint withdrawn due to error discovered in selection and analysis of blot data."
            ord_exp = "Author-initiated preprint withdrawal after detecting blot-analysis error."

        assert disp in ALLOWED_DISP, disp
        assert sub in ALLOWED_SUB, sub
        assert rel in ALLOWED_REL, rel
        assert out_def in ALLOWED_OUTCOME, out_def
        assert err in ALLOWED_ERR, err
        assert acc in ALLOWED_ACC, acc
        assert len(summary) <= 160, (b250_id, len(summary), summary)

        out_rows.append(
            {
                "b250_id": b250_id,
                "snapshot_file": r["snapshot_file"],
                "source": src,
                "record_id": rid,
                "doi": doi,
                "pmcid": pmcid,
                "year": year,
                "match_field": r["match_field"],
                "open_access": r["open_access"],
                "in_epmc": r["in_epmc"],
                "title": title,
                "journal": journal,
                "pub_types": pub_types,
                "disposition_group": disp,
                "notice_subtype": sub,
                "asthma_relevance": rel,
                "asthma_in_outcome_definition": out_def,
                "consequential_health_outcome_error": err,
                "target_or_related_id": target_id,
                "target_or_related_doi": target_doi,
                "evidence_url": ev_url,
                "evidence_locator": ev_loc,
                "concise_summary": summary,
                "ordinary_explanation": ord_exp,
                "access_status_detail": acc,
                "access_methods_tried": methods,
                "access_limit_detail": access_lim,
                "checked_date": CHECKED_DATE,
                "query_endpoint": q_end,
            }
        )

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows -> {OUT_CSV.relative_to(REPO_ROOT)}")
    print("disposition_group:", dict(Counter(r["disposition_group"] for r in out_rows)))
    print("notice_subtype:", dict(Counter(r["notice_subtype"] for r in out_rows)))
    print("asthma_in_outcome_definition:", dict(Counter(r["asthma_in_outcome_definition"] for r in out_rows)))
    print("consequential_health_outcome_error:", dict(Counter(r["consequential_health_outcome_error"] for r in out_rows)))
    print("access_status_detail:", dict(Counter(r["access_status_detail"] for r in out_rows)))
    print("Max summary len:", max(len(r["concise_summary"]) for r in out_rows))


if __name__ == "__main__":
    main()
