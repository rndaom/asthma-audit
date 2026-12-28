#!/usr/bin/env python3
"""INITIAL-RETRIEVAL: Audit broad-0500 Part 4 (40 rows, indices 123..162).

Reads cached PMC XML from research/notices/broad-0500/scratch/p4/ and writes:
  research/notices/broad-0500/broad_0500_part4_audit.csv (40 rows, 31 cols)
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "broad-0500"
RAW_DIR = OUT_DIR / "scratch" / "p4"
OUT_CSV = OUT_DIR / "broad_0500_part4_audit.csv"
CHECKED_DATE = "2026-12-28"

CSV_FIELDS = [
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


def trunc160(text):
    t = cws(text)
    return t if len(t) <= 160 else t[:157].rstrip(" ,;:") + "..."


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


PMC_FULLTEXT = {
    "PMC1867972": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "direct_asthma", "yes_secondary_or_other_outcome", "yes_asthma_secondary_or_covariate_or_text", "figure_or_display_error",
        "EHP 2007 erratum changes Fig 1 legend and p.232 Results from 16 to 12 gene variants (4,096 profiles) for asthma model.",
        "Correction of gene-variant count in asthma genetic susceptibility model (PMC1817705).",
    ),
    "PMC4464111": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "yes_subgroup_or_covariate", "no_non_asthma_error", "secondary_or_other_result_error",
        "BMC Infect Dis 2014 erratum recodes Table 1 recruits; asthma row shown in reproduced table but error involves recruits.",
        "Database coding error in recruit category (PMC4006965); overall group patterns unchanged.",
    ),
    "PMC4643545": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "non_asthma_broad_hit", "yes_subgroup_or_covariate", "no_non_asthma_error", "minor_typo_or_author_metadata",
        "J Neurol 2014 erratum corrects footnotes in Tables 1-3 of MS mortality cohort; COPD/asthma is a comorbidity row.",
        "Routine footnote correction in non-asthma multiple sclerosis study (PMC4119255).",
    ),
    "PMC1257675": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "direct_asthma", "no_non_asthma_outcome", "yes_asthma_secondary_or_covariate_or_text", "minor_typo_or_author_metadata",
        "EHP 2005 erratum corrects Karenia brevis photo credit on algal-toxin asthma news item (PMC1257583).",
        "Minor photograph attribution correction in news brief.",
    ),
    "PMC4832399": (
        "genuine_previously_missed_action", "substantive_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error",
        "ERJ 2012 erratum adds missing Bayer HealthCare editorial-support and sponsor-analysis disclosure (PMC3393767).",
        "Incomplete funding/editorial-support acknowledgment in COPD exacerbation trial.",
    ),
    "PMC3425328": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata",
        "Clin Med Insights 2012 correction updates citation details for Roflumilast COPD review (PMC3212861).",
        "Minor citation-metadata update for COPD review.",
    ),
    "PMC3462961": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "adjacent_respiratory_or_allergy", "no_non_asthma_outcome", "no_non_asthma_error", "narrative_or_methods_or_discussion_error",
        "Qual Life Res 2012 erratum supplies missing electronic supplementary material for COPD care study (PMC3220822).",
        "Production omission of supplementary file.",
    ),
    "PMC4161412": (
        "genuine_previously_missed_action", "minor_erratum", "published_erratum_verified_fulltext",
        "incidental_mention", "no_non_asthma_outcome", "no_non_asthma_error", "minor_typo_or_author_metadata",
        "Pharm Pract 2014 corrected review on transitions of care (PMC4100955); asthma cited only as chronic-illness example.",
        "Non-asthma pharmacy review mentioning asthma incidentally.",
    ),
}

DIRECT_ASTHMA_FRONT_ONLY = {"PMC152678", "PMC2080746", "PMC2791656", "PMC479331"}
ADJ_RESP_FRONT_ONLY = {
    "PMC1087155", "PMC139496", "PMC1740207", "PMC1745691", "PMC1745699", "PMC1745926",
    "PMC1746379", "PMC1746948", "PMC1747466", "PMC1758775", "PMC1909547", "PMC2080729",
    "PMC6549806", "PMC6549807", "PMC6634221",
}


def main():
    sl = json.loads((RAW_DIR / "p4_input.json").read_text(encoding="utf-8"))
    assert len(sl) == 40, len(sl)
    pmc_map = load_pmc()

    out_rows = []
    for idx, r in enumerate(sl, 1):
        src = r["source"]
        rid = r["record_id"]
        doi = norm_doi(r.get("doi", ""))
        pmcid = (r.get("pmcid") or "").strip().upper()
        year = (r.get("year") or "").strip()
        b500_id = f"B500-P4-{idx:03d}"

        if src == "PAT":
            title = f"Patent {rid}"
            journal = "Patent"
            pub_types = "patent"
            target_id = ""
            target_doi = ""
            ev_url = f"https://europepmc.org/article/PAT/{rid}"
            ev_loc = f"PAT:{rid}"
            methods = "epmc_index_metadata"
            disp = "false_positive_notice_flag"
            sub = "not_a_notice"
            prim_st = "patent_non_notice"
            alg_st = "screen_v1_false_positive"
            rel = "non_asthma_broad_hit"
            out_def = "no_non_asthma_outcome"
            pert = "not_applicable_non_notice"
            cat = "not_applicable_retraction_eoc_or_non_notice"
            acc = "not_applicable_metadata_sufficient"
            summary = "Patent document matched notice keyword; not a scholarly publication notice."
            ord_exp = "Patent record outside journal erratum/retraction scope."
            access_lim = ""
        else:
            inf = pmc_map.get(rid, {})
            title = inf.get("title", "")
            journal = inf.get("journal", "")
            pub_types = inf.get("art_type", "")
            target_id = inf.get("rel_href", "")
            target_doi = ""
            ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{rid}/"
            ev_loc = f"PMC XML {rid}"
            methods = "pmc_efetch_xml"

            if rid == "PMC1720280":
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                prim_st = "ordinary_non_notice_article"
                alg_st = "screen_v1_false_positive"
                rel = "non_asthma_broad_hit"
                out_def = "no_non_asthma_outcome"
                pert = "not_applicable_non_notice"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "not_applicable_metadata_sufficient"
                summary = "False positive: 'Retractile testes' matched unbounded 'retract' pattern in title."
                ord_exp = "Anatomical adjective 'retractile' triggered prefix match on 'retract'."
                access_lim = ""
            elif rid in PMC_FULLTEXT:
                disp, sub, prim_st, rel, out_def, pert, cat, summary, ord_exp = PMC_FULLTEXT[rid]
                alg_st = "screen_v1_flagged_broad_notice"
                acc = "recovered_pmc_xml"
                access_lim = ""
            else:
                disp = "unknown_or_access_limited"
                sub = "unknown_erratum_or_notice"
                prim_st = "published_erratum_front_only_xml"
                alg_st = "screen_v1_flagged_broad_notice"
                if rid in DIRECT_ASTHMA_FRONT_ONLY:
                    rel = "direct_asthma"
                    out_def = "unknown_fulltext_unavailable"
                elif rid in ADJ_RESP_FRONT_ONLY:
                    rel = "adjacent_respiratory_or_allergy"
                    out_def = "no_non_asthma_outcome"
                else:
                    rel = "non_asthma_broad_hit"
                    out_def = "no_non_asthma_outcome"
                pert = "unknown_unrecovered"
                cat = "not_applicable_retraction_eoc_or_non_notice"
                acc = "xml_body_absent_pdf_unchecked_or_unavailable"
                summary = trunc160(f"{journal} ({year}) front-only PMC notice linked to {target_id or 'prior item'}; XML body absent.")
                ord_exp = "Erratum notice whose body text is absent from PMC XML; PDF/CDN scan unchecked."
                access_lim = "PMC XML contains front metadata only; PDF/CDN scan unchecked."

        assert disp in ALLOWED_DISP, disp
        assert sub in ALLOWED_SUB, sub
        assert rel in ALLOWED_REL, rel
        assert out_def in ALLOWED_OUT, out_def
        assert pert in ALLOWED_PERT, pert
        assert cat in ALLOWED_CAT, cat
        assert acc in ALLOWED_ACC, acc
        assert len(summary) <= 160, (b500_id, len(summary), summary)

        out_rows.append(
            {
                "b500_id": b500_id,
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
