#!/usr/bin/env python3
"""Audit Phase 4 Slice 3 (66 broad-only new notice==1 records, indices 134..199).

Reads cached PubMed XML, PMC XML, and Crossref JSON from
research/notices/extension/scratch/broad-3/ and writes:
  research/notices/extension/ext_broad_part3_audit.csv (66 rows, 27 cols)
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
EXT_DIR = REPO_ROOT / "research" / "notices" / "extension"
RAW_DIR = EXT_DIR / "scratch" / "broad-3"
OUT_CSV = EXT_DIR / "ext_broad_part3_audit.csv"
CHECKED_DATE = "2026-12-28"

CSV_FIELDS = [
    "ext_id",
    "feed_presence",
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
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
    "ordinary_explanation",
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

BOSWELLIA_RE = re.compile(r"boswellia\s+serrata", re.I)
FALSE_POS_CORR_RE = re.compile(
    r"(albumin[- ]corrected|corrected\s+(?:serum\s+)?calcium|corrected\s+flow|"
    r"brinda[- ]corrected|positron\s+range\s+correction|beam[- ]hardening\s+correction|"
    r"artefact\s+correction|correction\s+scale\s+insulin|misinformation\s+correction|"
    r"high\s+tibial\s+osteotomy|correction\s+by\s+|look[- ]up\s+table\s+correction|"
    r"mcqg[- ]srefine|iterative\s+.*correction)",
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
    if len(t) <= 160:
        return t
    return t[:157].rstrip(" ,;:") + "..."


def load_med_xml():
    out = {}
    p = RAW_DIR / "med_efetch.xml"
    if not p.exists():
        return out
    for art in ET.parse(p).getroot().findall(".//PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID", "")
        t_el = art.find(".//ArticleTitle")
        title = cws("".join(t_el.itertext())) if t_el is not None else ""
        journal = art.findtext(".//Journal/ISOAbbreviation") or art.findtext(".//Journal/Title") or ""
        abst = cws("".join(art.find(".//Abstract").itertext())) if art.find(".//Abstract") is not None else ""
        ptypes = [pt.text for pt in art.findall(".//PublicationTypeList/PublicationType") if pt.text]
        ccs = [
            {
                "type": c.get("RefType", ""),
                "pmid": c.findtext("PMID", ""),
                "ref": c.findtext("RefSource", ""),
            }
            for c in art.findall(".//CommentsCorrectionsList/CommentsCorrections")
        ]
        out[pmid] = {
            "title": title,
            "journal": journal,
            "abst": abst,
            "ptypes": ptypes,
            "ccs": ccs,
        }
    return out


def load_pmc_xml():
    out = {}
    p = RAW_DIR / "pmc_efetch.xml"
    if not p.exists():
        return out
    for art in ET.parse(p).getroot().findall(".//article"):
        pmcid = ""
        for aid in art.findall(".//front/article-meta/article-id"):
            if aid.attrib.get("pub-id-type") in ("pmc", "pmcid"):
                v = (aid.text or "").strip()
                pmcid = v if v.startswith("PMC") else f"PMC{v}"
                break
        if not pmcid:
            continue
        t_el = art.find(".//front/article-meta/title-group/article-title")
        title = cws("".join(t_el.itertext())) if t_el is not None else ""
        journal = (
            art.findtext(".//front/journal-meta/journal-title-group/journal-title")
            or art.findtext(".//front/journal-meta/journal-id")
            or ""
        )
        body = cws("".join(art.find(".//body").itertext())) if art.find(".//body") is not None else ""
        rels = []
        for el in art.findall(".//related-article"):
            href = el.attrib.get("{http://www.w3.org/1999/xlink}href") or el.attrib.get("xlink:href") or ""
            rels.append((el.attrib.get("related-article-type", ""), href, cws("".join(el.itertext()))))
        out[pmcid] = {
            "title": title,
            "journal": journal,
            "art_type": art.attrib.get("article-type", ""),
            "body": body,
            "rels": rels,
        }
    return out


def load_ppr_crossref():
    out = {}
    for p in (RAW_DIR / "crossref").glob("*.json"):
        msg = json.loads(p.read_text(encoding="utf-8")).get("message", {})
        doi = norm_doi(msg.get("DOI", ""))
        title = cws((msg.get("title") or [""])[0])
        inst = msg.get("institution")
        journal = ""
        if msg.get("container-title"):
            journal = cws(msg["container-title"][0])
        elif isinstance(inst, list) and inst and isinstance(inst[0], dict):
            journal = cws(inst[0].get("name", ""))
        out[doi] = {
            "title": title,
            "journal": journal or "Preprint",
            "type": msg.get("type", "posted-content"),
            "abstract": cws(re.sub(r"<[^>]+>", " ", msg.get("abstract", ""))),
        }
    return out


def main():
    items = json.loads((RAW_DIR / "slice3_input.json").read_text(encoding="utf-8"))
    assert len(items) == 66, f"Expected 66 items, got {len(items)}"
    med_map = load_med_xml()
    pmc_map = load_pmc_xml()
    ppr_map = load_ppr_crossref()

    out_rows = []
    for idx, x in enumerate(items, 1):
        src = x["source"]
        rid = x["id"]
        row = x["row"]
        doi = norm_doi(row.get("doi", ""))
        pmcid = (row.get("pmcid") or "").strip().upper()
        year = (row.get("year") or "").strip()
        snap = x["snapshot_file"]
        ext_id = f"EXB3-{idx:03d}"

        title = ""
        journal = ""
        pub_types = ""
        disp = ""
        sub = ""
        rel = "non_asthma_broad_hit"
        target_id = ""
        target_doi = ""
        ev_url = ""
        ev_loc = ""
        summary = ""
        ord_exp = ""
        methods = ""
        access_lim = ""
        q_end = ""

        if src == "MED":
            info = med_map.get(rid, {})
            title = info.get("title", "")
            journal = info.get("journal", "")
            ptypes = info.get("ptypes", [])
            pub_types = "; ".join(ptypes)
            abst = info.get("abst", "")
            ccs = info.get("ccs", [])
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
            ev_loc = f"PubMed XML PMID {rid}"
            methods = "pubmed_efetch_xml"
            q_end = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id={rid}"

            for cc in ccs:
                if cc["type"] in ("RetractionIn", "RetractionOf", "ErratumFor", "ErratumIn", "ExpressionOfConcernIn", "ExpressionOfConcernOf"):
                    target_id = cc["pmid"]
                    target_doi = extract_doi(cc["ref"])
                    break

            tlow = (title + " " + abst).lower()
            pt_low = pub_types.lower()
            is_ret = "retracted publication" in pt_low or "retraction" in tlow[:20] or "retracted" in tlow[:20]
            is_eoc = "expression of concern" in pt_low or "expression of concern" in title.lower()
            is_err = "published erratum" in pt_low or title.lower().startswith(("correction:", "erratum:", "correction to"))

            if BOSWELLIA_RE.search(title):
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                rel = "non_asthma_broad_hit"
                summary = trunc160(f"Regex false positive: 'errat(?:um|a)\\b' matched the botanical species name 'Boswellia serrata' in title.")
                ord_exp = "Missing leading word boundary in scripts/screen.py errat regex matches end of 'serrata'."
            elif FALSE_POS_CORR_RE.search(title) and not is_ret and not is_err:
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                rel = "direct_asthma" if rid == "9038914" else "non_asthma_broad_hit"
                if rid == "9038914":
                    summary = "False positive: 'correction' refers to restoring Cu,Zn-SOD activity in asthmatic epithelium, not a journal erratum."
                    ord_exp = "Biomedical meaning of 'correction' (restoration/adjustment) triggered screen.py regex."
                else:
                    summary = "False positive: clinical/technical use of 'corrected' or 'correction' in title, not a publication notice."
                    ord_exp = "Ordinary clinical/statistical term (e.g., albumin-corrected anion gap, beam-hardening correction)."
            elif is_ret:
                disp = "genuine_previously_missed_action"
                sub = "retraction_notice" if "retraction notice" in pt_low else "retraction"
                if any(k in tlow for k in ("copd", "chronic obstructive", "pneumonia", "eosinophilic pneumonia", "pulmonary", "hypoxemia", "sleep", "cpap")):
                    rel = "adjacent_respiratory_or_allergy"
                else:
                    rel = "non_asthma_broad_hit"
                summary = trunc160(f"Retracted publication ({journal}, {year}) matched only via broad query; no asthma focus verified in title/abstract.")
                ord_exp = "Non-asthma or adjacent respiratory retraction pulled into broad snapshot."
                access_lim = "Full retraction notice text not downloaded for non-asthma broad-hit item."
            elif is_eoc:
                disp = "genuine_previously_missed_action"
                sub = "eoc"
                rel = "non_asthma_broad_hit"
                summary = trunc160(f"Expression of concern ({journal}, {year}) outside asthma scope.")
                ord_exp = "Non-asthma broad query match."
            elif is_err:
                disp = "genuine_previously_missed_action"
                sub = "unknown_erratum_or_notice"
                if any(k in tlow for k in ("copd", "pulmonary function", "fluticasone", "inhaler", "respir", "atopic dermatitis", "pneumonia", "icu")):
                    rel = "adjacent_respiratory_or_allergy"
                else:
                    rel = "non_asthma_broad_hit"
                summary = trunc160(f"Published erratum/correction ({journal}, {year}) outside direct asthma scope; full text not checked.")
                ord_exp = "Routine correction in non-asthma or adjacent respiratory topic."
                access_lim = "Erratum body not fetched; low priority outside direct asthma scope."
            else:
                disp = "false_positive_notice_flag"
                sub = "not_a_notice"
                rel = "non_asthma_broad_hit"
                summary = trunc160(f"Non-notice PubMed article ({pub_types}) triggered broad notice keyword match.")
                ord_exp = "Ordinary article title keyword collision."

        elif src == "PMC":
            info = pmc_map.get(rid, {})
            title = info.get("title", "")
            journal = info.get("journal", "")
            art_type = info.get("art_type", "")
            pub_types = art_type
            rels = info.get("rels", [])
            ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{rid}/"
            ev_loc = f"PMC XML {rid}"
            methods = "pmc_efetch_xml"
            q_end = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&retmode=xml&id={rid}"

            if rid == "PMC8593551":
                disp = "genuine_previously_missed_action"
                sub = "unknown_erratum_or_notice"
                rel = "direct_asthma"
                target_id = "PMC8573635"
                target_doi = "10.1016/s0140-6736(21)01450-1"
                summary = "Lancet Department of Error for Global Asthma Network Phase I study (PMID:34755626) on childhood asthma symptom burden."
                ord_exp = "Flagship Lancet asthma erratum; body not in PMC XML (correction text behind journal link)."
                access_lim = "PMC XML contains front metadata and related-article link without erratum body text."
            elif rid == "PMC9749646":
                disp = "genuine_previously_missed_action"
                sub = "eoc"
                rel = "adjacent_respiratory_or_allergy"
                target_id = "37057320"
                summary = "Research article with linked Expression of Concern (PMID:37057320); asthma mentioned in body text alongside pneumonia."
                ord_exp = "Flagged by title word 'Correction', which actually uncovered a genuine linked EoC relation."
            elif rid == "PMC8078559":
                disp = "genuine_previously_missed_action"
                sub = "retraction_notice"
                rel = "adjacent_respiratory_or_allergy"
                target_doi = "10.1002/14651858.cd010865"
                summary = "Cochrane withdrawal/retraction record for preschool acute wheeze systemic steroids protocol (CD010865)."
                ord_exp = "Routine Cochrane editorial withdrawal of outdated/incomplete review protocol, not misconduct."
            elif rid == "PMC9487790":
                disp = "genuine_previously_missed_action"
                sub = "unknown_erratum_or_notice"
                rel = "adjacent_respiratory_or_allergy"
                target_id = "PMC9487720"
                summary = "European Respiratory Review errata notice linked to 'The role of small airways in obstructive airway diseases' (PMID:21357889)."
                ord_exp = "Routine journal erratum notice; body text not present in PMC XML."
                access_lim = "PMC XML has front/related-article metadata only."
            elif rid == "PMC9630928":
                disp = "genuine_previously_missed_action"
                sub = "minor_erratum"
                rel = "adjacent_respiratory_or_allergy"
                target_id = "PMC9442281"
                target_doi = "10.1016/j.jaci.2022.07.009"
                summary = "JACI erratum correcting an erroneous DOI printed in the Sept 2022 Editors' Choice summary on atopic dermatitis."
                ord_exp = "Minor production/hyperlink typo corrected in full text."
            else:
                disp = "unknown_or_access_limited"
                sub = "unknown_erratum_or_notice"
                rel = "unknown_or_unverified"
                summary = trunc160(f"PMC record {rid} ({art_type}) requires further manual review.")

        else:
            # PPR
            info = ppr_map.get(doi, {})
            title = info.get("title", "")
            journal = info.get("journal", "Preprint")
            pub_types = info.get("type", "posted-content")
            ev_url = f"https://doi.org/{doi}" if doi else ""
            ev_loc = f"Crossref DOI {doi}"
            methods = "crossref_api"
            q_end = f"https://api.crossref.org/works/{doi}"
            disp = "genuine_previously_missed_action"
            sub = "preprint_withdrawal_or_notice"
            if rid == "PPR664977":
                rel = "adjacent_respiratory_or_allergy"
                summary = "Research Square COPD/glucocorticoid preprint withdrawn by authors who no longer stand by its findings/conclusions."
                ord_exp = "Voluntary author withdrawal of un-peer-reviewed preprint."
            elif rid == "PPR707035":
                rel = "non_asthma_broad_hit"
                summary = "medRxiv Long COVID/organ transplant preprint withdrawn for lack of consent from all listed authors."
                ord_exp = "Administrative authorship-consent withdrawal on preprint server."
            else:
                rel = "unknown_or_unverified"
                summary = trunc160(f"Withdrawn preprint {rid} ({doi}).")

        assert disp in ALLOWED_DISP, disp
        assert sub in ALLOWED_SUB, sub
        assert rel in ALLOWED_REL, rel
        assert len(summary) <= 160, f"Summary too long ({len(summary)}): {summary}"

        out_rows.append(
            {
                "ext_id": ext_id,
                "feed_presence": "broad_only",
                "snapshot_file": snap,
                "source": src,
                "record_id": rid,
                "doi": doi,
                "pmcid": pmcid,
                "year": year,
                "match_field": row.get("match", ""),
                "open_access": row.get("open_access", ""),
                "in_epmc": row.get("in_epmc", ""),
                "title": title,
                "journal": journal,
                "pub_types": pub_types,
                "disposition_group": disp,
                "notice_subtype": sub,
                "asthma_relevance": rel,
                "target_or_related_id": target_id,
                "target_or_related_doi": target_doi,
                "evidence_url": ev_url,
                "evidence_locator": ev_loc,
                "concise_summary": summary,
                "ordinary_explanation": ord_exp,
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
    print("asthma_relevance:", dict(Counter(r["asthma_relevance"] for r in out_rows)))
    print("Max summary len:", max(len(r["concise_summary"]) for r in out_rows))


if __name__ == "__main__":
    main()
