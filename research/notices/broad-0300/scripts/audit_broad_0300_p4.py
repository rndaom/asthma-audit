#!/usr/bin/env python3
"""INITIAL-RETRIEVAL: Audit Phase 9 broad-0300 Part 4 (79 rows, indices 238..316).

Reads cached PubMed XML, PMC XML, and Crossref JSON from
research/notices/broad-0300/scratch/p4/ and writes:
  research/notices/broad-0300/broad_0300_part4_audit.csv (79 rows, 31 cols)
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0300"
RAW_DIR = OUT_DIR / "scratch" / "p4"
OUT_CSV = OUT_DIR / "broad_0300_part4_audit.csv"
CHECKED_DATE = "2026-12-28"

CSV_FIELDS = [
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

ALLOWED_DISP = {"genuine_previously_missed_action", "false_positive_notice_flag", "unknown_or_access_limited"}
ALLOWED_SUB = {
    "retraction", "eoc", "retraction_notice", "substantive_erratum", "minor_erratum",
    "preprint_withdrawal_or_notice", "not_a_notice", "unknown_erratum_or_notice",
}
ALLOWED_REL = {
    "direct_asthma", "adjacent_respiratory_or_allergy", "incidental_mention",
    "non_asthma_broad_hit", "unknown_or_unverified",
}
ALLOWED_OUT = {
    "yes_explicit_primary_endpoint", "yes_secondary_or_other_outcome",
    "yes_subgroup_or_covariate", "no_non_asthma_outcome", "unknown_fulltext_unavailable",
}
ALLOWED_PERT = {
    "yes_asthma_primary_or_dose", "yes_asthma_secondary_or_covariate_or_text",
    "no_non_asthma_error", "unknown_unrecovered", "not_applicable_non_notice",
}
ALLOWED_CAT = {
    "explicit_primary_endpoint_error", "dose_reporting_error", "secondary_or_other_result_error",
    "figure_or_display_error", "narrative_or_methods_or_discussion_error",
    "minor_typo_or_author_metadata", "not_applicable_retraction_eoc_or_non_notice",
}
ALLOWED_ACC = {
    "recovered_pmc_xml", "recovered_pubmed_abstract_or_open_html",
    "xml_body_absent_pdf_unchecked_or_unavailable", "verified_paywall_subscription_required",
    "not_applicable_metadata_sufficient",
}

FP_CLIN_RE = re.compile(
    r"(corrected\s+flow\s+time|albumin[- ]corrected|air\s+fraction\s+correction|"
    r"simultaneous\s+volume|bia\s+equations)",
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
        body = cws("".join(art.find(".//body").itertext())) if art.find(".//body") is not None else ""
        rel_href = ""
        for el in art.findall(".//related-article"):
            rel_href = el.attrib.get("{http://www.w3.org/1999/xlink}href") or el.attrib.get("xlink:href") or ""
            if rel_href:
                break
        out[pmc] = {
            "title": title,
            "journal": journal,
            "art_type": art.attrib.get("article-type", ""),
            "body": body,
            "rel_href": rel_href,
        }
    return out


def main():
    sl = json.loads((RAW_DIR / "p4_input.json").read_text(encoding="utf-8"))
    assert len(sl) == 79, len(sl)
    med_map = load_med()
    pmc_map = load_pmc()

    out_rows = []
    for idx, r in enumerate(sl, 1):
        src = r["source"]
        rid = r["record_id"]
        doi = norm_doi(r.get("doi", ""))
        pmcid = (r.get("pmcid") or "").strip().upper()
        year = (r.get("year") or "").strip()
        b300_id = f"B300-P4-{idx:03d}"

        title = journal = pub_types = target_id = target_doi = ev_url = ev_loc = summary = ord_exp = access_lim = methods = ""
        disp = sub = prim_st = alg_st = rel = out_def = pert = cat = acc = ""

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

            for cc in ccs:
                if cc["type"] in ("RetractionIn", "RetractionOf", "ErratumFor", "ErratumIn", "RepublishedFrom", "ExpressionOfConcernIn"):
                    target_id = cc["pmid"]
                    target_doi = extract_doi(cc["ref"])
                    break

            tlow = (title + " " + abst).lower()
            pt_low = pub_types.lower()

            if rid == "36921274":
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum"
                prim_st = "corrected_and_republished_article"
                alg_st = "screen_v1_flagged_broad_notice"
                rel = "adjacent_respiratory_or_allergy"
                out_def = "no_non_asthma_outcome"
                pert = "no_non_asthma_error"
                cat = "narrative_or_methods_or_discussion_error"
                acc = "not_applicable_metadata_sufficient"
                summary = "MMWR 2023 corrected and republished COVID-19 bivalent mRNA VE report (from PMID:36927730); non-asthma outcome."
                ord_exp = "Routine CDC MMWR republication after correction."
            elif rid == "37863179":
                disp = "unknown_or_access_limited"
                sub = "unknown_erratum_or_notice"
                prim_st = "published_erratum_body_unchecked"
                alg_st = "screen_v1_flagged_broad_notice"
                rel = "adjacent_respiratory_or_allergy"
                out_def = "no_non_asthma_outcome"
                pert = "unknown_unrecovered"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "xml_body_absent_pdf_unchecked_or_unavailable"
                summary = "J Thorac Cardiovasc Surg 2024 erratum for lung cancer screening disparities (PMID:38056766); body absent in XML."
                ord_exp = "Non-asthma thoracic erratum; publisher text unchecked."
                access_lim = "PubMed XML holds no erratum body text."
            elif "retracted publication" in pt_low or title.lower().startswith(("retracted:", "retracted article:")):
                disp = "genuine_previously_missed_action"
                sub = "retraction"
                prim_st = "retracted_publication"
                alg_st = "screen_v1_flagged_broad_notice"
                if any(k in tlow for k in ("copd", "allergic rhinitis", "pollen", "pulmonary", "lung", "respirat", "smoking", "cigarettes", "pneumonia", "inhaled", "bronch")):
                    rel = "adjacent_respiratory_or_allergy"
                else:
                    rel = "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                pert = "no_non_asthma_error"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "not_applicable_metadata_sufficient"
                summary = trunc160(f"Retracted {journal} ({year}) publication without asthma in title/abstract; matched broad query only.")
                ord_exp = "Non-asthma or adjacent respiratory retraction captured by broad query."
                access_lim = "Retraction notice body not fetched for non-asthma broad-query record."
            else:
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                prim_st = "ordinary_non_notice_article"
                alg_st = "screen_v1_false_positive"
                rel = "adjacent_respiratory_or_allergy" if any(k in tlow for k in ("lung", "emphysema", "copd")) else "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                pert = "not_applicable_non_notice"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "not_applicable_metadata_sufficient"
                summary = "False positive: clinical/imaging/statistical use of 'corrected' or 'correction' in title, not an editorial notice."
                ord_exp = "Ordinary clinical term (e.g., albumin-corrected calcium/anion gap, air fraction or flow-time correction)."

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
            alg_st = "screen_v1_flagged_broad_notice"

            if rid == "PMC9944861":
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum"
                prim_st = "published_erratum_verified_fulltext"
                rel = "direct_asthma"
                out_def = "yes_secondary_or_other_outcome"
                pert = "yes_asthma_secondary_or_covariate_or_text"
                cat = "narrative_or_methods_or_discussion_error"
                acc = "recovered_pmc_xml"
                summary = "JACI 2013 erratum corrects TCRI cohort description (673 term infants >=37 wk, >=2275 g) in maternal asthma ARI study."
                ord_exp = "Substantive study-design cohort wording correction in JACI asthma paper (PMC3340428)."
            elif rid == "PMC1746412":
                disp = "unknown_or_access_limited"
                sub = "unknown_erratum_or_notice"
                prim_st = "published_erratum_front_only_xml"
                rel = "direct_asthma"
                out_def = "unknown_fulltext_unavailable"
                pert = "unknown_unrecovered"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "xml_body_absent_pdf_unchecked_or_unavailable"
                summary = "Thorax 2002 correction for outdoor particulates/acid species in asthmatic subjects (PMC1746353); body absent in XML."
                ord_exp = "Historical Thorax correction; PDF/CDN scan not checked in this pass."
                access_lim = "PMC XML contains front metadata and related-article link without body text."
            elif rid == "PMC4399747":
                disp = "genuine_previously_missed_action"
                sub = "retraction_notice"
                prim_st = "retraction_notice_verified_fulltext"
                rel = "adjacent_respiratory_or_allergy"
                out_def = "no_non_asthma_outcome"
                pert = "no_non_asthma_error"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "recovered_pmc_xml"
                summary = "AACI 2015 retraction notice for duplicate CSACI pollen-counting abstract (PMC4304121), previously in JACI."
                ord_exp = "Inadvertent duplicate meeting-abstract submission retracted by authors."
            elif rid == "PMC3579092":
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum"
                prim_st = "published_erratum_verified_fulltext"
                rel = "adjacent_respiratory_or_allergy"
                out_def = "no_non_asthma_outcome"
                pert = "no_non_asthma_error"
                cat = "figure_or_display_error"
                acc = "recovered_pmc_xml"
                summary = "AAIR 2013 erratum replaces erroneous Table 3 in atopic dermatitis HNMT polymorphism study (PMC3242058)."
                ord_exp = "Table display error in non-asthma atopic dermatitis genetics paper."
            elif rid == "PMC3894499":
                disp = "genuine_previously_missed_action"
                sub = "minor_erratum"
                prim_st = "published_erratum_verified_fulltext"
                rel = "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                pert = "no_non_asthma_error"
                cat = "narrative_or_methods_or_discussion_error"
                acc = "recovered_pmc_xml"
                summary = "Blood 2014 erratum adds omitted Asthma & Allergy Foundation of America grant acknowledgment (UNC119 paper)."
                ord_exp = "Funding acknowledgment omission; matched 'asthma' solely via foundation name."
            elif rid == "PMC4145462":
                disp = "genuine_previously_missed_action"
                sub = "minor_erratum"
                prim_st = "published_erratum_verified_fulltext"
                rel = "adjacent_respiratory_or_allergy"
                out_def = "no_non_asthma_outcome"
                pert = "no_non_asthma_error"
                cat = "minor_typo_or_author_metadata"
                acc = "recovered_pmc_xml"
                summary = "Thorax 2014 erratum adds PROactive consortium collaborator list to COPD physical activity review (PMC4112490)."
                ord_exp = "Routine collaborator-list addition in COPD systematic review."
            elif rid == "PMC12877619":
                disp = "genuine_previously_missed_action"
                sub = "minor_erratum"
                prim_st = "published_erratum_verified_fulltext"
                rel = "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                pert = "no_non_asthma_error"
                cat = "minor_typo_or_author_metadata"
                acc = "recovered_pmc_xml"
                summary = "J Nutr Health Aging 2016 erratum corrects author name spelling from M. Khaitov to M. Kaitov (PMC12879209)."
                ord_exp = "Minor author-name spelling typo."
            else:
                disp = "unknown_or_access_limited"
                sub = "unknown_erratum_or_notice"
                prim_st = "published_erratum_front_only_xml"
                rel = "adjacent_respiratory_or_allergy" if rid in ("PMC1745139", "PMC1746307", "PMC1746586", "PMC1747279", "PMC4405598", "PMC4405602") else "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                pert = "unknown_unrecovered"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "xml_body_absent_pdf_unchecked_or_unavailable"
                summary = trunc160(f"{journal} ({year}) correction notice linked to {target_id or 'prior article'}; body absent in PMC XML.")
                ord_exp = "Non-asthma or adjacent respiratory correction; body not embedded in PMC XML."
                access_lim = "PMC XML body absent; PDF/CDN scan unchecked."
        else:
            crp = list((RAW_DIR / "crossref").glob("*.json"))
            msg = json.loads(crp[0].read_text(encoding="utf-8")).get("message", {}) if crp else {}
            title = cws((msg.get("title") or [""])[0])
            journal = "medRxiv"
            pub_types = msg.get("type", "posted-content")
            ev_url = f"https://doi.org/{doi}"
            ev_loc = f"Crossref DOI {doi}"
            methods = "crossref_api"
            disp = "genuine_previously_missed_action"
            sub = "preprint_withdrawal_or_notice"
            prim_st = "withdrawn_preprint"
            alg_st = "screen_v1_flagged_broad_notice"
            rel = "adjacent_respiratory_or_allergy"
            out_def = "no_non_asthma_outcome"
            pert = "no_non_asthma_error"
            cat = "not_applicable_retraction_eoc_or_non_notice"
            acc = "recovered_pubmed_abstract_or_open_html"
            summary = "medRxiv ETS Mendelian randomization preprint withdrawn due to an issue with the paternal smoking GWAS."
            ord_exp = "Voluntary author withdrawal of un-peer-reviewed preprint pending updated GWAS."

        assert disp in ALLOWED_DISP, disp
        assert sub in ALLOWED_SUB, sub
        assert rel in ALLOWED_REL, rel
        assert out_def in ALLOWED_OUT, out_def
        assert pert in ALLOWED_PERT, pert
        assert cat in ALLOWED_CAT, cat
        assert acc in ALLOWED_ACC, acc
        assert len(summary) <= 160, (b300_id, len(summary), summary)

        out_rows.append(
            {
                "b300_id": b300_id,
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
                "primary_publication_status": prim_st,
                "algorithm_status": alg_st,
                "asthma_relevance": rel,
                "asthma_in_outcome_definition": out_def,
                "error_pertains_to_asthma": pert,
                "erratum_error_category": cat,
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
            }
        )

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows -> {OUT_CSV.relative_to(REPO_ROOT)}")
    print("disposition_group:", dict(Counter(r["disposition_group"] for r in out_rows)))
    print("notice_subtype:", dict(Counter(r["notice_subtype"] for r in out_rows)))
    print("asthma_relevance:", dict(Counter(r["asthma_relevance"] for r in out_rows)))
    print("erratum_error_category:", dict(Counter(r["erratum_error_category"] for r in out_rows)))
    print("Max summary len:", max(len(r["concise_summary"]) for r in out_rows))


if __name__ == "__main__":
    main()
