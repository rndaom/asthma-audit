#!/usr/bin/env python3
"""INITIAL-RETRIEVAL: Audit Phase 10 broad-0400 Part 4 (53 rows, indices 162..214).

Reads cached PubMed XML and PMC XML from
research/notices/broad-0400/scratch/p4/ and writes:
  research/notices/broad-0400/broad_0400_part4_audit.csv (53 rows, 31 cols)
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0400"
RAW_DIR = OUT_DIR / "scratch" / "p4"
OUT_CSV = OUT_DIR / "broad_0400_part4_audit.csv"
CHECKED_DATE = "2026-12-28"

CSV_FIELDS = [
    "b400_id",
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


# Verified full-text PMC erratum adjudications (exact XML body inspected)
PMC_FULLTEXT = {
    "PMC3462503": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "direct_asthma", "yes_secondary_or_other_outcome", "yes_asthma_secondary_or_covariate_or_text", "secondary_or_other_result_error",
        "J Asthma 2011 erratum fixes cortisol AUC0-24h arm attribution (MF/F vs FP/S) to match figure; duplicates CT-100.",
        "Treatment-arm attribution error in safety text matching figure (PMC2993043); already audited as CT-100.",
    ),
    "PMC3946762": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "incidental_mention", "yes_subgroup_or_covariate", "yes_asthma_secondary_or_covariate_or_text", "secondary_or_other_result_error",
        "PLoS One 2014 erratum fixes error in Table 1 column 1 under 'Asthma' subgroup in Vitamin D & CAP study (PMC3829945).",
        "Substantive baseline Table 1 subgroup correction in non-asthma CAP cohort.",
    ),
    "PMC3898578": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "secondary_or_other_result_error",
        "BMJ 2013 erratum unswaps COPD pneumonia deaths: fluticasone/salmeterol 97 (3.5%) vs budesonide/formoterol 52 (1.9%).",
        "Substantive reversed-arm error in summary table of BMJ COPD study (PMC3666306).",
    ),
    "PMC2944106": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "direct_asthma", "no_non_asthma_outcome", "yes_asthma_secondary_or_covariate_or_text", "narrative_or_methods_or_discussion_error",
        "EHP 2010 notice removes two authors (Camatini, Bolzacchini) listed without permission on childhood asthma letter.",
        "Authorship permission correction on traffic pollution/asthma correspondence (PMC2920927).",
    ),
    "PMC3398994": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "yes_subgroup_or_covariate", "no_non_asthma_error", "figure_or_display_error",
        "Epigenetics 2012 erratum publishes omitted Table 5 (sensitivity analyses incl. chronic disease/asthma) in NAS study.",
        "Production omission of Table 5 in elderly lung-function cohort (PMC3335949).",
    ),
    "PMC3964030": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "secondary_or_other_result_error",
        "Int J COPD 2014 erratum corrects glycopyrronium SAE frequency from 11% to 10% (vs placebo 13%, tiotropium 15%).",
        "Minor 1-point safety percentage update in COPD review (PMC3484531).",
    ),
    "PMC3937109": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error",
        "Int J COPD 2014 erratum fixes Fig 1 bar graph so zero-exacerbation COPD group shows zero exacerbation cost.",
        "Display/figure correction in COPD cost analysis (PMC3890403).",
    ),
    "PMC4032341": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error",
        "PLoS One 2014 erratum restores missing top row of Table 7 (COPD trial inclusion criteria across 6 studies).",
        "Table display omission in COPD eligibility study (PMC3943905).",
    ),
    "PMC3432347": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error",
        "Clin Dev Immunol 2012 erratum replaces Figure 4 and adds NIH grants AI50024/HL087699 in cockroach allergen review.",
        "Figure replacement and funding acknowledgment update (PMC3261483).",
    ),
    "PMC3563025": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "secondary_or_other_result_error",
        "Asia Pac Allergy 2013 erratum corrects Table 4B venom-IgE CAP Positive value from 67 to 37 (total 63 to 57).",
        "Numerical typo in Table 4B of Hymenoptera venom allergy paper (PMC3406299).",
    ),
    "PMC4117481": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "figure_or_display_error",
        "PLoS One 2014 erratum realigns displaced rows in Table 1 of Finnish statin sequential cohort study (PMC3948677).",
        "Table typesetting/row-alignment fix in non-asthma statin study.",
    ),
    "PMC3110860": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "direct_asthma", "no_non_asthma_outcome", "yes_asthma_secondary_or_covariate_or_text", "minor_typo_or_author_metadata",
        "Korean J Intern Med 2011 erratum fixes 'he existence' -> 'The existence' and reference typos in PGD2 asthma review.",
        "Minor copyediting typos in bronchial asthma review (PMC3056260).",
    ),
    "PMC3696043": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "direct_asthma", "no_non_asthma_outcome", "yes_asthma_secondary_or_covariate_or_text", "minor_typo_or_author_metadata",
        "Prev Chronic Dis 2013 erratum corrects Intro sentence 1 population figure wording in Mi'kmaq asthma education paper.",
        "Minor background sentence typo in asthma education study.",
    ),
    "PMC2877217": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata",
        "J Korean Med Sci 2010 erratum notes refs on pp. 249-250 duplicated pp. 238-239 in household smoking study.",
        "Editorial reference-list duplication error in non-asthma smoking study.",
    ),
    "PMC3269607": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata",
        "Asia Pac Allergy 2012 erratum corrects misspelled author name (Antony Hadjojo) in pediatric rhinitis review.",
        "Minor author-name typo in non-asthma rhinitis review.",
    ),
    "PMC3880385": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata",
        "PLoS One 2014 erratum corrects author affiliation numbers for Lopez-Sanchez and Gonzalez-Costello in COPD study.",
        "Minor author affiliation numbering fix (PMC3694927).",
    ),
    "PMC3755119": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "non_asthma_broad_hit", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata",
        "PLoS One 2013 erratum corrects third author (Zvi G. Loewy) affiliation in tooth loss/respiratory study.",
        "Minor author affiliation fix (PMC3738507).",
    ),
    "PMC4063857": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "incidental_mention", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error",
        "Gut Microbes 2014 erratum adds omitted references and corrects citations in early-life microbiota review (PMC3463493).",
        "Reference completeness correction in microbiota review.",
    ),
}

DIRECT_ASTHMA_FRONT_ONLY = {"PMC1740053", "PMC1884626", "PMC2535748", "PMC2802620", "PMC3814269", "PMC3814270", "PMC4990014"}


def main():
    sl = json.loads((RAW_DIR / "p4_input.json").read_text(encoding="utf-8"))
    assert len(sl) == 53, len(sl)
    med_map = load_med()
    pmc_map = load_pmc()

    out_rows = []
    for idx, r in enumerate(sl, 1):
        src = r["source"]
        rid = r["record_id"]
        doi = norm_doi(r.get("doi", ""))
        pmcid = (r.get("pmcid") or "").strip().upper()
        year = (r.get("year") or "").strip()
        b400_id = f"B400-P4-{idx:03d}"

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
                if cc["type"] in ("RetractionIn", "RetractionOf", "ErratumFor", "ErratumIn", "ExpressionOfConcernIn"):
                    target_id = cc["pmid"]
                    target_doi = extract_doi(cc["ref"])
                    break

            tlow = (title + " " + abst).lower()
            pt_low = pub_types.lower()
            if "retracted publication" in pt_low or title.lower().startswith("retracted article:"):
                disp = "genuine_previously_missed_action"
                sub = "retraction"
                prim_st = "retracted_publication"
                alg_st = "screen_v1_flagged_broad_notice"
                rel = "adjacent_respiratory_or_allergy" if any(k in tlow for k in ("pulmonary", "copd", "respir", "lung")) else "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                pert = "no_non_asthma_error"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "not_applicable_metadata_sufficient"
                summary = trunc160(f"Retracted {journal} ({year}) paper without asthma in title/abstract; matched broad query only.")
                ord_exp = "Non-asthma or adjacent respiratory retraction captured by broad query."
                access_lim = "Retraction notice body not fetched for non-asthma broad-query record."
            else:
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                prim_st = "ordinary_non_notice_article"
                alg_st = "screen_v1_false_positive"
                rel = "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                pert = "not_applicable_non_notice"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "not_applicable_metadata_sufficient"
                summary = "False positive: statistical/imaging/batch-effect use of 'correction' in title, not an editorial notice."
                ord_exp = "Ordinary technical term (batch-effect, beam-hardening, or model-based correction)."
        else:
            inf = pmc_map.get(rid, {})
            title = inf.get("title", "")
            journal = inf.get("journal", "")
            pub_types = inf.get("art_type", "")
            target_id = inf.get("rel_href", "")
            ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{rid}/"
            ev_loc = f"PMC XML {rid}"
            methods = "pmc_efetch_xml"
            alg_st = "screen_v1_flagged_broad_notice"

            if rid in PMC_FULLTEXT:
                disp, sub, prim_st, rel, out_def, pert, cat, summary, ord_exp = PMC_FULLTEXT[rid]
                acc = "recovered_pmc_xml"
            else:
                disp = "unknown_or_access_limited"
                sub = "unknown_erratum_or_notice"
                prim_st = "published_erratum_front_only_xml"
                if rid in DIRECT_ASTHMA_FRONT_ONLY:
                    rel = "direct_asthma"
                    out_def = "unknown_fulltext_unavailable"
                elif rid in ("PMC1747046", "PMC1765871", "PMC2878265", "PMC2931627", "PMC3003127", "PMC3023292", "PMC3131059", "PMC3631067", "PMC5224905", "PMC9487791"):
                    rel = "adjacent_respiratory_or_allergy"
                    out_def = "no_non_asthma_outcome"
                else:
                    rel = "non_asthma_broad_hit"
                    out_def = "no_non_asthma_outcome"
                pert = "unknown_unrecovered"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "xml_body_absent_pdf_unchecked_or_unavailable"
                summary = trunc160(f"{journal} ({year}) front-only PMC notice linked to {target_id or 'prior article'}; body absent in XML.")
                ord_exp = "Erratum/correction whose body text is not embedded in PMC XML; PDF/CDN scan unchecked."
                access_lim = "PMC XML contains front metadata only; PDF/CDN scan unchecked."

        assert disp in ALLOWED_DISP, disp
        assert sub in ALLOWED_SUB, sub
        assert rel in ALLOWED_REL, rel
        assert out_def in ALLOWED_OUT, out_def
        assert pert in ALLOWED_PERT, pert
        assert cat in ALLOWED_CAT, cat
        assert acc in ALLOWED_ACC, acc
        assert len(summary) <= 160, (b400_id, len(summary), summary)

        out_rows.append(
            {
                "b400_id": b400_id,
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
