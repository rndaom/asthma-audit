#!/usr/bin/env python3
"""Audit and deduplicate external asthma retraction/withdrawal/correction sources.

Reads cached public API responses from scratch/external-expand/ and deduplicates
every candidate against data/asthma-index.csv by normalized DOI, PMID, and
PMCID. Writes external_additions.csv and scratch/external-expand/summary_stats.json.
"""

import csv
import json
import os
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
INDEX_PATH = str(REPO_ROOT / "data" / "asthma-index.csv")
BASE_DIR = str(REPO_ROOT / "research" / "notices")
RAW_DIR = os.path.join(BASE_DIR, "scratch", "external-expand")
OUT_CSV = os.path.join(BASE_DIR, "external_additions.csv")
OUT_STATS = os.path.join(RAW_DIR, "summary_stats.json")
CHECKED_DATE = "2026-12-28"

CSV_FIELDS = [
    "source_row_id",
    "source_file",
    "index_status",
    "match_field",
    "year",
    "title",
    "journal",
    "doi",
    "pmid",
    "pmcid",
    "record_url",
    "linked_notice_or_target_id",
    "linked_notice_or_target_doi",
    "linked_notice_or_target_url",
    "notice_date",
    "disposition",
    "reason_category",
    "severity_tier",
    "asthma_relevance",
    "anomaly_vs_misconduct",
    "evidence_locator",
    "evidence_summary",
    "ordinary_explanation_benchmark",
    "caveats_or_access_limit",
    "checked_date",
    "query_or_source_endpoint",
]


def norm_doi(val):
    if not val:
        return ""
    s = val.strip().lower()
    for pfx in (
        "https://doi.org/",
        "http://doi.org/",
        "https://dx.doi.org/",
        "http://dx.doi.org/",
        "doi:",
    ):
        if s.startswith(pfx):
            s = s[len(pfx):]
    return s.strip().rstrip(".")


def norm_pmid(val):
    if not val:
        return ""
    m = re.search(r"(\d+)$", str(val).strip())
    return m.group(1) if m else ""


def clean_text(s):
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def load_index():
    dois = set()
    pmids = set()
    pmcids = set()
    rows = []
    with open(INDEX_PATH, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append(r)
            d = norm_doi(r.get("DOI", ""))
            if d:
                dois.add(d)
            for col in ("Record", "Related records as indexed"):
                txt = r.get(col, "")
                for m in re.findall(r"MED/(\d+)", txt):
                    pmids.add(m)
                for m in re.findall(r"PMC(\d+)", txt):
                    pmcids.add(f"PMC{m}")
    return rows, dois, pmids, pmcids


def parse_pubmed_xml(path):
    records = {}
    if not os.path.exists(path):
        return records
    root = ET.parse(path).getroot()
    for art in root.findall(".//PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID", "")
        if not pmid:
            continue
        title_el = art.find(".//ArticleTitle")
        title = clean_text("".join(title_el.itertext())) if title_el is not None else ""
        journal = (
            art.findtext(".//Journal/ISOAbbreviation")
            or art.findtext(".//Journal/Title")
            or ""
        )
        year = (
            art.findtext(".//Journal/JournalIssue/PubDate/Year")
            or art.findtext(".//Journal/JournalIssue/PubDate/MedlineDate", "")[:4]
        )
        doi = ""
        pmc = ""
        for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
            id_type = aid.get("IdType")
            if id_type == "doi" and aid.text:
                doi = norm_doi(aid.text)
            elif id_type == "pmc" and aid.text:
                pmc = aid.text.strip()
        ptypes = [
            p.text for p in art.findall(".//PublicationTypeList/PublicationType") if p.text
        ]
        ccs = []
        for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections"):
            ccs.append(
                {
                    "type": cc.get("RefType", ""),
                    "pmid": cc.findtext("PMID", ""),
                    "ref": cc.findtext("RefSource", ""),
                }
            )
        records[pmid] = {
            "pmid": pmid,
            "title": title,
            "journal": journal,
            "year": year,
            "doi": doi,
            "pmcid": pmc,
            "ptypes": ptypes,
            "ccs": ccs,
        }
    return records


def crossref_year(item):
    for key in ("published-print", "published-online", "issued", "created"):
        dp = (item.get(key) or {}).get("date-parts")
        if dp and dp[0]:
            return str(dp[0][0])
    return ""


def crossref_date(item):
    for key in ("published-online", "published-print", "issued", "created"):
        dp = (item.get(key) or {}).get("date-parts")
        if dp and dp[0]:
            parts = [str(p).zfill(2) for p in dp[0]]
            return "-".join(parts)
    return ""


def extract_doi_from_ref(text):
    if not text:
        return ""
    m = re.search(r"10\.\d{4,9}/[^\s,;)\]]+", text)
    return norm_doi(m.group(0)) if m else ""


def main():
    idx_rows, idx_dois, idx_pmids, idx_pmcids = load_index()

    # Load PubMed XML caches
    pm_xml = {}
    pm_xml.update(parse_pubmed_xml(os.path.join(RAW_DIR, "pm_non_index_efetch.xml")))
    pm_xml.update(parse_pubmed_xml(os.path.join(RAW_DIR, "pm_potts_kant_efetch.xml")))

    # Load PubMed esearch query results
    pm_queries = {
        "pm_retracted_pub": 'asthma[Title/Abstract] AND "Retracted Publication"[Publication Type]',
        "pm_eoc": 'asthma[Title/Abstract] AND "Expression of Concern"[Publication Type]',
        "pm_corrected_repub": 'asthma[Title/Abstract] AND "Corrected and Republished Article"[Publication Type]',
        "pm_title_retraction": '(retraction[Title] OR retracted[Title] OR "expression of concern"[Title]) AND asthma[Title]',
    }
    pm_union = set()
    pm_hits_by_pmid = {}
    pm_counts = {}
    for qname, qterm in pm_queries.items():
        data = json.load(open(os.path.join(RAW_DIR, f"{qname}.json")))["esearchresult"]
        ids = set(data["idlist"])
        non_idx = ids - idx_pmids
        pm_counts[qname] = {
            "query": qterm,
            "total": int(data["count"]),
            "returned": len(ids),
            "in_index_by_pmid": len(ids) - len(non_idx),
            "not_in_index_by_pmid": len(non_idx),
        }
        pm_union |= ids
        for p in non_idx:
            pm_hits_by_pmid.setdefault(p, []).append(qname)

    # Load OpenAlex
    oa_data = json.load(open(os.path.join(RAW_DIR, "openalex_retracted_asthma_p1.json")))
    oa_results = oa_data["results"]
    oa_non_idx = []
    oa_dup_doi = oa_dup_pmid = 0
    for w in oa_results:
        doi = norm_doi(w.get("doi", ""))
        pmid = norm_pmid((w.get("ids") or {}).get("pmid", ""))
        if doi and doi in idx_dois:
            oa_dup_doi += 1
        elif pmid and pmid in idx_pmids:
            oa_dup_pmid += 1
        else:
            oa_non_idx.append(w)

    # Load Crossref retraction
    cr_data = json.load(open(os.path.join(RAW_DIR, "crossref_retraction.json")))
    cr_items = cr_data["message"]["items"]
    cr_non_idx = []
    cr_dup_doi = cr_dup_target = 0
    for it in cr_items:
        doi = norm_doi(it.get("DOI", ""))
        upd = [norm_doi(u.get("DOI", "")) for u in it.get("update-to", [])]
        if doi and doi in idx_dois:
            cr_dup_doi += 1
        elif any(u in idx_dois for u in upd if u):
            cr_dup_target += 1
        else:
            cr_non_idx.append(it)

    # Load Crossref expression_of_concern (underscore)
    ce_data = json.load(open(os.path.join(RAW_DIR, "crossref_eoc_underscore.json")))
    ce_items = ce_data["message"]["items"]
    ce_in_idx = 0
    for it in ce_items:
        doi = norm_doi(it.get("DOI", ""))
        upd = [norm_doi(u.get("DOI", "")) for u in it.get("update-to", [])]
        if (doi and doi in idx_dois) or any(u in idx_dois for u in upd if u):
            ce_in_idx += 1

    # Deduplicated candidate records keyed by canonical DOI (if present) or PMID
    records = {}
    row_counter = 0

    def upsert_key(doi, pmid, fallback):
        if doi:
            return f"doi:{doi}"
        if pmid:
            return f"pmid:{pmid}"
        return f"id:{fallback}"

    def add_record(rec):
        nonlocal row_counter
        k = upsert_key(rec["doi"], rec["pmid"], rec["source_row_id"])
        if k in records:
            # Merge source labels and endpoints if seen across multiple APIs
            ex = records[k]
            for fld in ("source_file", "query_or_source_endpoint"):
                if rec[fld] and rec[fld] not in ex[fld]:
                    ex[fld] = ex[fld] + " | " + rec[fld]
            if not ex["pmid"] and rec["pmid"]:
                ex["pmid"] = rec["pmid"]
            if not ex["pmcid"] and rec["pmcid"]:
                ex["pmcid"] = rec["pmcid"]
            if not ex["linked_notice_or_target_id"] and rec["linked_notice_or_target_id"]:
                ex["linked_notice_or_target_id"] = rec["linked_notice_or_target_id"]
            if not ex["linked_notice_or_target_doi"] and rec["linked_notice_or_target_doi"]:
                ex["linked_notice_or_target_doi"] = rec["linked_notice_or_target_doi"]
            if not ex["linked_notice_or_target_url"] and rec["linked_notice_or_target_url"]:
                ex["linked_notice_or_target_url"] = rec["linked_notice_or_target_url"]
            if not ex["notice_date"] and rec["notice_date"]:
                ex["notice_date"] = rec["notice_date"]
            return
        row_counter += 1
        rec["source_row_id"] = f"EXT-{row_counter:03d}"
        records[k] = rec

    # Non-asthma or incidental mention DOI/PMID overrides discovered during audit
    non_asthma_incidental_dois = {
        "10.1093/geront/gnaa143": "General COVID-19 risk inequalities study; asthma is one covariate among multiple comorbidities.",
        "10.1016/j.jclinepi.2003.08.007": "Excluded; unrelated.",
        "10.1038/nature05258": "Structural biology paper on complement C3b; asthma mentioned only in background context.",
        "10.1136/jmg.40.7.530": "CFTR mutations in children with idiopathic bronchiectasis; incidental asthma mention.",
        "10.1007/s00127-010-0309-9": "Multimorbidity survey across chronic diseases; asthma is one of many conditions listed.",
        "10.1038/s41430-021-00991-6": "Narrative review of gut microbiome in chronic diseases; asthma mentioned incidentally.",
        "10.3389/fcimb.2012.00123": "Broad gut microbiota review; asthma mentioned incidentally.",
        "10.1002/14651858.cd004724.pub2": "Cochrane review on self-management education for children with epilepsy (not asthma).",
        "10.1108/wje-09-2020-0450": "AutoML prediction of COVID-19 pandemic in India; incidental mention.",
        "10.4103/bjhs.bjhs_45_16": "Punarnavashtak Kwath anti-inflammatory/analgesic animal study; incidental asthma mention.",
        "10.1111/resp.14226": "Respirology conference abstract supplement issue header, not a single retracted asthma study.",
        "10.1378/chest.1822040": "CHEST conference abstract; OpenAlex metadata flag without formal retraction notice text.",
        "10.1016/j.jaci.2013.04.018": "Chronic mucocutaneous candidiasis / G-CSF therapy; not primarily an asthma study.",
        "10.1111/j.1440-1754.1995.tb00898.x": "Health status of Victorian special school children; corrected and republished article, incidental asthma mention.",
        "10.1007/978-3-031-28780-0_28": "Springer book chapter ('The Utility of Natural Mucilage from the Medicinal Plant...'); no abstract in OpenAlex and no verified link to asthma.",
    }

    clot_or_lung_retraction_pmids = {
        "27145190": "Term 'retraction' refers to platelet clot retraction rate, not article retraction.",
        "27659252": "Term 'retraction' refers to decreased clot retraction rate in asthma, not article retraction.",
        "42079629": "Term 'retraction' refers to impaired clot retraction and fibrinolysis, not article retraction.",
        "4831852": "Term 'retraction' refers to anatomical retraction of bronchi simulating asthma, not article retraction.",
        "5722663": "Term 'retraction' refers to pulmonary coefficient of retraction, not article retraction.",
        "6057605": "Term 'retraction' refers to pulmonary coefficient of retraction, not article retraction.",
    }

    # 1. Process PubMed non-index records
    for pmid, qlist in sorted(pm_hits_by_pmid.items()):
        x = pm_xml.get(pmid, {})
        doi = x.get("doi", "")
        title = x.get("title", "")
        journal = x.get("journal", "")
        year = x.get("year", "")
        pmcid = x.get("pmcid", "")
        ptypes = x.get("ptypes", [])
        ccs = x.get("ccs", [])
        linked_id = ""
        linked_doi = ""
        linked_url = ""
        for cc in ccs:
            if cc["type"] in ("RetractionIn", "RetractionOf", "RetractedandRepublishedFrom", "RepublishedFrom", "ErratumFor"):
                linked_id = cc["pmid"]
                linked_doi = extract_doi_from_ref(cc["ref"])
                if linked_id:
                    linked_url = f"https://pubmed.ncbi.nlm.nih.gov/{linked_id}/"
                elif linked_doi:
                    linked_url = f"https://doi.org/{linked_doi}"
                break

        if pmid in clot_or_lung_retraction_pmids:
            disp = "false_positive_pubmed_clot_or_lung_retraction"
            reason = "terminology_homonym_false_positive"
            sev = "not_applicable_false_positive"
            rel = "high_asthma_topic_not_notice"
            anom = "not_a_notice"
            summary = clot_or_lung_retraction_pmids[pmid]
            bench = "Ordinary biomedical term collision ('clot retraction', 'coefficient of retraction', 'bronchial retraction')."
        elif "Corrected and Republished Article" in ptypes:
            if pmid == "29634828":
                disp = "external_verified_republication_not_error"
                reason = "cross_journal_republication"
                sev = "minor_not_error"
                rel = "direct_asthma"
                anom = "ordinary_editorial"
                summary = "JAMA Medical Letter synopsis republished from Med Lett Drugs Ther 2018;60(1541):33-35 (PMID 29485975)."
                bench = "Routine JAMA/Medical Letter synopsis republication indexed under PubMed's Corrected and Republished Article PT."
            elif doi in non_asthma_incidental_dois:
                disp = "false_positive_non_asthma_or_incidental"
                reason = "incidental_asthma_mention"
                sev = "not_applicable_false_positive"
                rel = "incidental_or_non_asthma"
                anom = "ordinary_correction_non_asthma"
                summary = non_asthma_incidental_dois[doi]
                bench = "Routine corrected republication outside core asthma focus."
            else:
                disp = "external_verified_corrected_republished"
                reason = "corrected_and_republished"
                sev = "substantive_correction_historical"
                rel = "direct_asthma"
                anom = "ordinary_correction_or_anomaly"
                summary = f"PubMed 'Corrected and Republished Article' missed by Europe PMC retraction/erratum index; linked ref={linked_id or linked_doi or 'see PubMed record'}."
                bench = "Historical journal republication after typesetting, data, or editorial error; verify full text for specific changes."
        elif pmid == "33464281":
            disp = "external_verified_retraction_and_replacement"
            reason = "analytic_or_data_error_retracted_and_replaced"
            sev = "substantive_data_or_stats"
            rel = "direct_asthma"
            anom = "ordinary_error_retracted_and_replaced"
            summary = "JAMA Internal Medicine Notice of Retraction and Replacement for Stefan et al. (PMID 30688986, doi:10.1001/jamainternmed.2018.5394), antibiotic treatment and outcomes in patients hospitalized for asthma exacerbation."
            bench = "Honest analytic/data error resolved via JAMA's retraction-and-replacement mechanism rather than misconduct."
        elif pmid == "20562121":
            disp = "external_verified_retraction"
            reason = "retraction_notice"
            sev = "substantive_retraction"
            rel = "direct_asthma"
            anom = "anomaly_unspecified_without_notice_text"
            summary = "European Respiratory Journal retraction notice for Firoozi et al., 'Impact of maternal asthma on perinatal outcomes'."
            bench = "Check full ERJ retraction notice text for specific reason (e.g., duplicate publication or data error) before alleging misconduct."
        elif pmid == "30212709":
            disp = "external_verified_retraction"
            reason = "retracted_publication"
            sev = "substantive_retraction"
            rel = "direct_asthma"
            anom = "anomaly_unresolved_without_notice_text"
            summary = "Biomedicine & Pharmacotherapy retracted article (miR-217 / TGF-beta1 / airway smooth muscle cell proliferation); retracted in 2023 (PMID 37183050, doi:10.1016/j.biopha.2023.114805)."
            bench = "Full retraction notice text required to distinguish data/image manipulation from honest error."
        elif pmid == "42844169":
            disp = "external_verified_retraction"
            reason = "retraction_notice"
            sev = "substantive_retraction"
            rel = "direct_asthma"
            anom = "anomaly_unresolved_without_notice_text"
            summary = "Tohoku J Exp Med 2026 retraction notice for 'Isovitexin Alleviates Airway Inflammation and Airway Remodeling in Ovalbumin-Induced Asthma in Mice'."
            bench = "Check publisher notice text for specific retraction grounds."
        elif doi in non_asthma_incidental_dois:
            disp = "false_positive_non_asthma_or_incidental"
            reason = "incidental_asthma_mention"
            sev = "not_applicable_false_positive"
            rel = "incidental_or_non_asthma"
            anom = "not_applicable"
            summary = non_asthma_incidental_dois[doi]
            bench = "Broad query matched incidental mention of asthma in a non-asthma study."
        else:
            disp = "external_verified_retraction"
            reason = "retracted_or_notice"
            sev = "substantive_retraction"
            rel = "direct_asthma"
            anom = "anomaly_unresolved"
            summary = f"PubMed non-index record with publication types={ptypes}."
            bench = "Inspect notice text before characterizing cause."

        add_record(
            {
                "source_row_id": f"PM-{pmid}",
                "source_file": "PubMed E-utilities",
                "index_status": "; ".join(ptypes) if ptypes else "PubMed record",
                "match_field": "; ".join(qlist),
                "year": year,
                "title": title,
                "journal": journal,
                "doi": doi,
                "pmid": pmid,
                "pmcid": pmcid,
                "record_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                "linked_notice_or_target_id": linked_id,
                "linked_notice_or_target_doi": linked_doi,
                "linked_notice_or_target_url": linked_url,
                "notice_date": "",
                "disposition": disp,
                "reason_category": reason,
                "severity_tier": sev,
                "asthma_relevance": rel,
                "anomaly_vs_misconduct": anom,
                "evidence_locator": f"PubMed XML PMID {pmid}",
                "evidence_summary": summary,
                "ordinary_explanation_benchmark": bench,
                "caveats_or_access_limit": "Metadata/XML checked via efetch; full publisher notice text not scraped.",
                "checked_date": CHECKED_DATE,
                "query_or_source_endpoint": "; ".join(pm_queries[q] for q in qlist),
            }
        )

    # 2. Process OpenAlex non-index records
    for w in oa_non_idx:
        doi = norm_doi(w.get("doi", ""))
        pmid = norm_pmid((w.get("ids") or {}).get("pmid", ""))
        oa_id = w.get("id", "")
        title = clean_text(w.get("title") or "")
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
        year = str(w.get("publication_year") or "")
        wtype = w.get("type") or ""
        is_cochrane = "cochrane" in src.lower() or "10.1002/14651858" in doi

        if is_cochrane:
            if doi in non_asthma_incidental_dois:
                disp = "false_positive_openalex_cochrane_superseded"
                reason = "superseded_cochrane_non_asthma"
                rel = "non_asthma"
                summary = f"OpenAlex flags superseded Cochrane review as is_retracted=true. {non_asthma_incidental_dois[doi]}"
            else:
                disp = "false_positive_openalex_cochrane_superseded"
                reason = "superseded_or_withdrawn_cochrane_review"
                rel = "direct_asthma" if "asthma" in title.lower() else "indirect_allergy_or_prevention"
                summary = f"Older version of Cochrane Database of Systematic Reviews ({doi}) flagged is_retracted=true in OpenAlex due to editorial superseding/updating or protocol withdrawal."
            sev = "not_applicable_false_positive"
            anom = "ordinary_editorial_versioning"
            bench = "Cochrane routinely withdraws outdated protocols or replaces prior versions with .pubN updates; OpenAlex propagates Crossref update metadata as is_retracted=true."
        elif doi in non_asthma_incidental_dois:
            disp = "false_positive_non_asthma_or_incidental"
            reason = "incidental_asthma_mention"
            sev = "not_applicable_false_positive"
            rel = "incidental_or_non_asthma"
            anom = "not_applicable"
            summary = non_asthma_incidental_dois[doi]
            bench = "OpenAlex full title/abstract search captured incidental mention of asthma in an unrelated retraction."
        elif doi == "10.1001/jamainternmed.2018.5394":
            disp = "external_verified_retraction_and_replacement"
            reason = "analytic_or_data_error_retracted_and_replaced"
            sev = "substantive_data_or_stats"
            rel = "direct_asthma"
            anom = "ordinary_error_retracted_and_replaced"
            summary = "Original 2019 Stefan et al. JAMA Internal Medicine article replaced by Notice of Retraction and Replacement (PMID 33464281, doi:10.1001/jamainternmed.2020.7599)."
            bench = "Honest analytic/data error resolved via retraction and replacement."
        elif "thorax" in src.lower() or "10.1136/thorax" in doi:
            disp = "external_verified_withdrawal"
            reason = "withdrawn_conference_abstract"
            sev = "minor_conference_abstract_withdrawn"
            rel = "direct_asthma"
            anom = "ordinary_withdrawal_or_unresolved"
            summary = f"Thorax BTS conference abstract withdrawn ({doi}); not indexed as retraction in Europe PMC."
            bench = "Conference abstracts are commonly withdrawn prior to presentation for scheduling, duplication, or author request."
        elif title.upper().startswith("WITHDRAWN") or title.upper().startswith("RETRAIT"):
            disp = "external_verified_withdrawal" if title.upper().startswith("WITHDRAWN") else "external_verified_retraction"
            reason = "withdrawn_article_in_press" if title.upper().startswith("WITHDRAWN") else "non_english_retraction"
            sev = "substantive_retraction"
            rel = "direct_asthma"
            anom = "anomaly_unresolved_without_notice_text"
            summary = f"OpenAlex is_retracted=true record absent from Europe PMC index: {src} ({year})."
            bench = "Check publisher withdrawal/retraction notice text to distinguish administrative withdrawal from scientific error or misconduct."
        elif doi == "10.1155/2022/5800155":
            disp = "external_verified_retraction"
            reason = "compromised_peer_review_or_papermill"
            sev = "substantive_retraction"
            rel = "direct_asthma"
            anom = "editorial_integrity_retraction"
            summary = "Retracted target article for orphan/unlinked baseline index row 172 (MED:37946964, doi:10.1155/2023/9806582), Computational and Mathematical Methods in Medicine (Hindawi)."
            bench = "Bulk Hindawi/Wiley integrity retraction; baseline index included only the retraction notice (row 172) without linking this target article."
        elif doi == "10.1111/ijcp.14077":
            disp = "external_verified_retraction"
            reason = "retracted_publication_non_epmc"
            sev = "substantive_retraction"
            rel = "direct_asthma"
            anom = "anomaly_unresolved_without_notice_text"
            summary = "Meta-analysis on metered-dose inhaler verbal counselling in asthma (PMID:33550651). Confirmed retracted via Crossref publisher update-by (retraction DOI 10.1155/ijcp/9893825, updated 2026-12-15); PubMed still lags with PublicationType ['Journal Article', 'Meta-Analysis']."
            bench = "Genuine publisher retraction with PubMed indexing lag; inspect notice text at doi:10.1155/ijcp/9893825 for specific grounds."
        elif wtype in ("conference-paper", "book-chapter"):
            disp = "external_verified_retraction"
            reason = "retracted_conference_or_chapter"
            sev = "substantive_retraction"
            rel = "engineering_or_ml_asthma_adjacent"
            anom = "anomaly_unresolved_without_notice_text"
            summary = f"Retracted {wtype} ({src}, {year}) identified via OpenAlex; outside PubMed/Europe PMC journal scope."
            bench = "Non-biomedical IEEE/Springer conference proceedings and chapters often undergo bulk integrity retractions."
        else:
            disp = "external_verified_retraction"
            reason = "retracted_publication_non_epmc"
            sev = "substantive_retraction"
            rel = "direct_or_adjacent_asthma"
            anom = "anomaly_unresolved_without_notice_text"
            summary = f"OpenAlex is_retracted=true work in {src} ({year}) absent from data/asthma-index.csv (often non-PubMed, Hindawi/Wiley, Springer, Taylor & Francis, Elsevier, or preprint)."
            bench = "Inspect publisher notice text before attributing to misconduct vs paper-mill sweep vs error."

        if doi == "10.1155/2022/5800155":
            linked_id = "MED:37946964"
            linked_doi = "10.1155/2023/9806582"
            linked_url = "https://europepmc.org/article/MED/37946964"
            caveat_oa = "Target article linked to orphan baseline index row 172 (MED:37946964)."
        elif doi == "10.1111/ijcp.14077":
            linked_id = ""
            linked_doi = "10.1155/ijcp/9893825"
            linked_url = "https://doi.org/10.1155/ijcp/9893825"
            caveat_oa = "PubMed metadata lags (still listed as Journal Article/Meta-Analysis); retraction confirmed via Crossref updated-by metadata on 2026-12-15."
        else:
            linked_id = ""
            linked_doi = ""
            linked_url = ""
            caveat_oa = "OpenAlex metadata only; publisher full notice text not downloaded."

        add_record(
            {
                "source_row_id": f"OA-{oa_id.split('/')[-1]}",
                "source_file": "OpenAlex API",
                "index_status": f"is_retracted=true ({wtype})",
                "match_field": "title_and_abstract.search:asthma",
                "year": year,
                "title": title,
                "journal": src,
                "doi": doi,
                "pmid": pmid,
                "pmcid": "",
                "record_url": oa_id or (f"https://doi.org/{doi}" if doi else ""),
                "linked_notice_or_target_id": linked_id,
                "linked_notice_or_target_doi": linked_doi,
                "linked_notice_or_target_url": linked_url,
                "notice_date": "2026-12-15" if doi == "10.1111/ijcp.14077" else "",
                "disposition": disp,
                "reason_category": reason,
                "severity_tier": sev,
                "asthma_relevance": rel,
                "anomaly_vs_misconduct": anom,
                "evidence_locator": oa_id,
                "evidence_summary": summary,
                "ordinary_explanation_benchmark": bench,
                "caveats_or_access_limit": caveat_oa,
                "checked_date": CHECKED_DATE,
                "query_or_source_endpoint": "https://api.openalex.org/works?filter=is_retracted:true,title_and_abstract.search:asthma&per-page=200",
            }
        )

    # 3. Process Crossref update-type:retraction non-index records
    for it in cr_non_idx:
        doi = norm_doi(it.get("DOI", ""))
        title = clean_text((it.get("title") or [""])[0])
        src = (it.get("container-title") or [""])[0]
        year = crossref_year(it)
        ndate = crossref_date(it)
        upd = [norm_doi(u.get("DOI", "")) for u in it.get("update-to", []) if u.get("DOI")]
        target_doi = upd[0] if upd else ""
        target_url = f"https://doi.org/{target_doi}" if target_doi else ""
        is_cochrane = "cochrane" in src.lower() or "10.1002/14651858" in doi

        if is_cochrane:
            disp = "false_positive_openalex_cochrane_superseded"
            reason = "superseded_or_withdrawn_cochrane_review"
            sev = "not_applicable_false_positive"
            rel = "direct_asthma"
            anom = "ordinary_editorial_versioning"
            summary = f"Crossref update-type:retraction points to superseded/withdrawn Cochrane review ({doi} updating {target_doi})."
            bench = "Cochrane editorial update/withdrawal; not a misconduct retraction."
        elif "erratum to" in title.lower():
            disp = "false_positive_erratum_not_retraction"
            reason = "crossref_erratum_labeled_retraction"
            sev = "substantive_withdrawal_notice"
            rel = "direct_asthma"
            anom = "ordinary_metadata_quirk"
            summary = f"Crossref classifies {doi} under update-type:retraction although title reads 'Erratum to' the withdrawn article {target_doi}."
            bench = "Publisher Crossref update-type taxonomy sometimes labels withdrawal notices as 'Erratum to'."
        elif "thorax" in src.lower() or "wthn" in doi or doi.endswith("wit"):
            disp = "external_verified_withdrawal"
            reason = "withdrawn_conference_abstract"
            sev = "minor_conference_abstract_withdrawn"
            rel = "direct_asthma"
            anom = "ordinary_withdrawal_or_unresolved"
            summary = f"Thorax withdrawn conference abstract notice ({doi}) targeting {target_doi}."
            bench = "Conference abstract withdrawal prior to or after meeting."
        elif title.upper().startswith("WITHDRAWN"):
            disp = "external_verified_withdrawal"
            reason = "withdrawn_article_in_press"
            sev = "substantive_retraction"
            rel = "direct_asthma"
            anom = "anomaly_unresolved_without_notice_text"
            summary = f"Crossref withdrawal notice ({doi}) in {src} ({year})."
            bench = "Inspect publisher withdrawal text."
        elif doi == "10.1001/jamainternmed.2020.7599":
            disp = "external_verified_retraction_and_replacement"
            reason = "analytic_or_data_error_retracted_and_replaced"
            sev = "substantive_data_or_stats"
            rel = "direct_asthma"
            anom = "ordinary_error_retracted_and_replaced"
            summary = "JAMA Internal Medicine Notice of Retraction and Replacement for Stefan et al. (doi:10.1001/jamainternmed.2018.5394)."
            bench = "Honest analytic/data error resolved via retraction and replacement."
        else:
            disp = "external_verified_retraction"
            reason = "retraction_notice_crossref"
            sev = "substantive_retraction"
            rel = "direct_or_adjacent_asthma"
            anom = "anomaly_unresolved_without_notice_text"
            summary = f"Crossref update-type:retraction notice ({doi}) in {src} ({year}) targeting {target_doi or 'self'}."
            bench = "Check publisher notice text before classifying cause."

        add_record(
            {
                "source_row_id": f"CR-{doi}",
                "source_file": "Crossref API",
                "index_status": "update-type:retraction",
                "match_field": "query.title=asthma",
                "year": year,
                "title": title,
                "journal": src,
                "doi": doi,
                "pmid": "",
                "pmcid": "",
                "record_url": f"https://doi.org/{doi}",
                "linked_notice_or_target_id": "",
                "linked_notice_or_target_doi": target_doi,
                "linked_notice_or_target_url": target_url,
                "notice_date": ndate,
                "disposition": disp,
                "reason_category": reason,
                "severity_tier": sev,
                "asthma_relevance": rel,
                "anomaly_vs_misconduct": anom,
                "evidence_locator": f"Crossref DOI {doi}",
                "evidence_summary": summary,
                "ordinary_explanation_benchmark": bench,
                "caveats_or_access_limit": "Crossref metadata only; full publisher notice text not downloaded.",
                "checked_date": CHECKED_DATE,
                "query_or_source_endpoint": "https://api.crossref.org/works?filter=update-type:retraction&query.title=asthma&rows=200",
            }
        )

    # 4. Regulatory / institutional primary notices (U.S. ORI Federal Register)
    add_record(
        {
            "source_row_id": "ORI-84FR60097",
            "source_file": "U.S. Federal Register / HHS ORI",
            "index_status": "Findings of Research Misconduct",
            "match_field": "ORI regulatory notice",
            "year": "2019",
            "title": "Findings of Research Misconduct: Erin N. Potts Kant (84 FR 60097)",
            "journal": "Federal Register",
            "doi": "",
            "pmid": "",
            "pmcid": "",
            "record_url": "https://www.federalregister.gov/documents/2019/11/07/2019-24291/findings-of-research-misconduct",
            "linked_notice_or_target_id": "FR Doc 2019-24291",
            "linked_notice_or_target_doi": "",
            "linked_notice_or_target_url": "https://www.federalregister.gov/documents/full_text/html/2019/11/07/2019-24291.html",
            "notice_date": "2019-11-07",
            "disposition": "external_regulatory_ori_notice",
            "reason_category": "fabrication_and_falsification_proven_misconduct",
            "severity_tier": "substantive_proven_misconduct",
            "asthma_relevance": "direct_asthma_and_airway",
            "anomaly_vs_misconduct": "proven_misconduct_ori",
            "evidence_locator": "84 FR 60097-60099 (2019-11-07)",
            "evidence_summary": "ORI final finding of intentional fabrication/falsification of mouse flexiVent lung-function and bronchoalveolar lavage multiplex cytokine data across 39 published papers (117 figures, 2 tables), 3 manuscripts, and 2 research records at Duke University. Voluntary permanent exclusion from federal contracting effective 2019-10-01.",
            "ordinary_explanation_benchmark": "Not an ordinary error: formal federal misconduct finding with Voluntary Exclusion Agreement.",
            "caveats_or_access_limit": "Only 4 asthma-titled retractions/errata appear in data/asthma-index.csv; remaining linked airway/lung papers are tracked below or remain corrections/EoCs.",
            "checked_date": CHECKED_DATE,
            "query_or_source_endpoint": "https://www.federalregister.gov/api/v1/documents/2019-24291.json",
        }
    )

    add_record(
        {
            "source_row_id": "ORI-66FR54999",
            "source_file": "U.S. Federal Register / HHS ORI",
            "index_status": "Findings of Scientific Misconduct",
            "match_field": "ORI regulatory notice",
            "year": "2001",
            "title": "Findings of Scientific Misconduct: Sherman Smith (66 FR 54999, UCSF Asthma Disability Study)",
            "journal": "Federal Register",
            "doi": "",
            "pmid": "",
            "pmcid": "",
            "record_url": "https://www.govinfo.gov/content/pkg/FR-2001-10-31/html/01-27365.htm",
            "linked_notice_or_target_id": "FR Doc 01-27365; PMID:10988082; PMID:10988083 (in index)",
            "linked_notice_or_target_doi": "10.1164/ajrccm.162.3.retraction_a",
            "linked_notice_or_target_url": "https://www.federalregister.gov/documents/2001/10/31/01-27365/findings-of-scientific-misconduct",
            "notice_date": "2001-10-31",
            "disposition": "external_regulatory_ori_notice",
            "reason_category": "fabrication_and_falsification_proven_misconduct",
            "severity_tier": "substantive_proven_misconduct",
            "asthma_relevance": "direct_asthma",
            "anomaly_vs_misconduct": "proven_misconduct_ori",
            "evidence_locator": "66 FR 54999 (2001-10-31, FR Doc 01-27365)",
            "evidence_summary": "ORI final finding that sole interviewer Sherman Smith fabricated/falsified interview data for 107 patients in the PHS-funded UCSF Asthma Disability Study, affecting 10 publications requiring retractions or corrections. Five-year debarment beginning 2001-10-09.",
            "ordinary_explanation_benchmark": "Not an ordinary error: formal federal misconduct finding; two AJRCCM retraction notices (PMIDs 10988082, 10988083) are already in data/asthma-index.csv.",
            "caveats_or_access_limit": "Full enumeration of all 10 affected publications not contained in data/asthma-index.csv.",
            "checked_date": CHECKED_DATE,
            "query_or_source_endpoint": "https://www.govinfo.gov/content/pkg/FR-2001-10-31/html/01-27365.htm",
        }
    )

    # Add Potts-Kant retracted airway/pulmonary papers & notices missing from asthma-index.csv
    pk_xml = parse_pubmed_xml(os.path.join(RAW_DIR, "pm_potts_kant_efetch.xml"))
    pk_added = 0
    for pmid, x in sorted(pk_xml.items()):
        doi = x["doi"]
        if pmid in idx_pmids or (doi and doi in idx_dois):
            continue
        ptypes = x["ptypes"]
        if not any(p in ptypes for p in ("Retracted Publication", "Retraction Notice", "Expression of Concern")):
            continue
        pk_added += 1
        linked_id = ""
        linked_doi = ""
        linked_url = ""
        for cc in x["ccs"]:
            if cc["type"] in ("RetractionIn", "RetractionOf", "ErratumFor"):
                linked_id = cc["pmid"]
                linked_doi = extract_doi_from_ref(cc["ref"])
                if linked_id:
                    linked_url = f"https://pubmed.ncbi.nlm.nih.gov/{linked_id}/"
                elif linked_doi:
                    linked_url = f"https://doi.org/{linked_doi}"
                break
        # Distinguish papers explicitly cited in 84 FR 60097 from author-linked retractions outside that list
        if pmid in ("22815821", "27158821"):
            pk_disp = "external_verified_retraction"
            pk_reason = "retracted_publication_author_linked"
            pk_sev = "substantive_retraction"
            pk_rel = "pulmonary_fibrosis_non_asthma"
            pk_anom = "anomaly_unresolved_without_notice_text"
            pk_loc = f"PubMed PMID {pmid} (not explicitly listed in 84 FR 60097)"
            pk_sum = "Pulmonary fibrosis paper/retraction notice (PLoS One 2012;7(7):e40789; Retraction PLoS One 2016;11(5):e0155388) co-authored by Erin N. Potts-Kant; NOT explicitly enumerated in 84 FR 60097 (which lists PLoS One 2011;6(11):e27137 and 2012;7(9):e45667)."
            pk_bench = "Author-linked retraction outside the explicit 84 FR 60097 table; inspect full PLoS One notice text before attributing specifically to ORI findings."
            pk_ndate = "2016-05-09"
            pk_caveat = "Not explicitly named in 84 FR 60097; topic is pulmonary fibrosis rather than asthma."
        elif pmid == "20543006":
            pk_disp = "external_regulatory_ori_linked_retraction"
            pk_reason = "fabrication_and_falsification_proven_misconduct"
            pk_sev = "substantive_proven_misconduct"
            pk_rel = "airway_hyperreactivity_or_pulmonary_model"
            pk_anom = "proven_misconduct_ori"
            pk_loc = "PubMed PMID 20543006; Retraction PMID 26429905; ORI 84 FR 60097"
            pk_sum = "Retracted AJP Lung 2010;299(3):L345-52 paper (MARCKS-related peptide / Muc5ac). PubMed confirms RetractionIn PMID:26429905 (doi:10.1152/ajplung.zh5-6863-retr.2015, Retraction Notice, 2015-10-01) and CommentIn 84 FR 60097 (PMID:37547121); note 84 FR 60097 text mistakenly refers to 309(7):L750 as a 'Correction' rather than a 'Retraction'."
            pk_bench = "Not an ordinary error: directly linked to ORI misconduct finding 84 FR 60097 and formally retracted by journal notice PMID:26429905."
            pk_ndate = "2015-10-01"
            pk_caveat = "Federal Register 84 FR 60097 text labels 309(7):L750 as 'Correction', whereas PubMed indexes PMID:26429905 as 'Retraction Notice'."
        else:
            pk_disp = "external_regulatory_ori_linked_retraction"
            pk_reason = "fabrication_and_falsification_proven_misconduct"
            pk_sev = "substantive_proven_misconduct"
            pk_rel = "airway_hyperreactivity_or_pulmonary_model"
            pk_anom = "proven_misconduct_ori"
            pk_loc = f"PubMed PMID {pmid}; ORI 84 FR 60097"
            pk_sum = "Retracted pulmonary/airway publication or notice co-authored by Erin N. Potts-Kant, implicated in ORI misconduct finding 84 FR 60097 (flexiVent/cytokine fabrication) and missed by Europe PMC 'asthma' query."
            pk_bench = "Not an ordinary error: directly linked to ORI misconduct finding 84 FR 60097."
            pk_ndate = "2019-11-07"
            pk_caveat = "Missed by Europe PMC asthma index because titles/abstracts use airway hyperreactivity/mucin/ozone terms rather than 'asthma'."

        add_record(
            {
                "source_row_id": f"PK-{pmid}",
                "source_file": "PubMed E-utilities (ORI 84 FR 60097 linked)" if pk_disp == "external_regulatory_ori_linked_retraction" else "PubMed E-utilities (Potts-Kant author search)",
                "index_status": "; ".join(ptypes),
                "match_field": "Potts-Kant author linkage to 84 FR 60097" if pk_disp == "external_regulatory_ori_linked_retraction" else "Potts-Kant author search (not in 84 FR 60097)",
                "year": x["year"],
                "title": x["title"],
                "journal": x["journal"],
                "doi": doi,
                "pmid": pmid,
                "pmcid": x["pmcid"],
                "record_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                "linked_notice_or_target_id": linked_id,
                "linked_notice_or_target_doi": linked_doi,
                "linked_notice_or_target_url": linked_url,
                "notice_date": pk_ndate,
                "disposition": pk_disp,
                "reason_category": pk_reason,
                "severity_tier": pk_sev,
                "asthma_relevance": pk_rel,
                "anomaly_vs_misconduct": pk_anom,
                "evidence_locator": pk_loc,
                "evidence_summary": pk_sum,
                "ordinary_explanation_benchmark": pk_bench,
                "caveats_or_access_limit": pk_caveat,
                "checked_date": CHECKED_DATE,
                "query_or_source_endpoint": 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=(Potts-Kant[Author]+OR+"Potts+EN"[Author])',
            }
        )

    # Sort deterministically by disposition then year desc then source_row_id
    out_rows = sorted(
        records.values(),
        key=lambda r: (r["disposition"], -(int(r["year"]) if r["year"].isdigit() else 0), r["source_row_id"]),
    )
    # Re-assign sequential EXT-### ids after final sort
    for i, r in enumerate(out_rows, 1):
        r["source_row_id"] = f"EXT-{i:03d}"

    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(out_rows)

    stats = {
        "checked_date": CHECKED_DATE,
        "index_rows": len(idx_rows),
        "index_unique_dois": len(idx_dois),
        "index_unique_pmids": len(idx_pmids),
        "pubmed_queries": pm_counts,
        "pubmed_union_unique": len(pm_union),
        "pubmed_union_non_index_pmids": len(pm_union - idx_pmids),
        "openalex_total": oa_data["meta"]["count"],
        "openalex_returned": len(oa_results),
        "openalex_dup_doi": oa_dup_doi,
        "openalex_dup_pmid": oa_dup_pmid,
        "openalex_non_index": len(oa_non_idx),
        "crossref_retraction_total": cr_data["message"]["total-results"],
        "crossref_retraction_returned": len(cr_items),
        "crossref_retraction_dup_doi": cr_dup_doi,
        "crossref_retraction_dup_target_doi": cr_dup_target,
        "crossref_retraction_non_index": len(cr_non_idx),
        "crossref_eoc_underscore_total": ce_data["message"]["total-results"],
        "crossref_eoc_underscore_in_index": ce_in_idx,
        "potts_kant_pubmed_total": len(pk_xml),
        "potts_kant_non_index_retracted_added": pk_added,
        "external_additions_total_rows": len(out_rows),
        "disposition_counts": dict(Counter(r["disposition"] for r in out_rows)),
        "asthma_relevance_counts": dict(Counter(r["asthma_relevance"] for r in out_rows)),
    }
    with open(OUT_STATS, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
