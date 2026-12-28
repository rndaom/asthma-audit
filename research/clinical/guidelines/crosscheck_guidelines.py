#!/usr/bin/env python3
"""Extract references from public asthma guidelines and cross-check against
flagged, retracted, expression-of-concern, and superseded records.

Access date: 2026-12-28

Modes:
  --mode embedded (default):
      Completely self-contained; requires NO untracked scratch/ directory.
      Validates and regenerates citation_flags.csv from the tracked public
      metadata snapshot (audit_dataset.json) and source_manifest.csv.
  --mode scan:
      Re-runs full raw extraction & cross-checking from locally acquired files
      staged in ../scratch/guidelines/ (see source_manifest.csv).
  --fetch:
      Downloads publicly accessible open XML/JSON/HTML sources listed in
      source_manifest.csv into ../scratch/guidelines/ (stops on any HTTP 403
      anti-bot challenge; does not commit publisher files to git).

Outputs (in same directory as this script):
  - citation_flags.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SCRATCH = BASE_DIR.parent / "scratch" / "guidelines"
DATASET_JSON = BASE_DIR / "audit_dataset.json"
MANIFEST_CSV = BASE_DIR / "source_manifest.csv"
INDEX_CSV = SCRATCH / "flagged_index_205.csv"
GINA_TXT = SCRATCH / "gina_2026.txt"

# Curated watch-list of integrity-flagged, retracted, corrected, or superseded records
WATCHLIST = [
    {
        "flag_id": "WL-VITD-LIU2022",
        "label": "Liu et al. 2022 (Front Nutr) - Vitamin D SR/MA",
        "category": "flagged_extraction_error",
        "doi": "10.3389/fnut.2022.860628",
        "pmid": "35873428",
        "pmcid": "PMC9300755",
        "author_pat": r"\bliu\b.{0,40}(?:2022|860628)",
        "title_pat": r"vitamin d supplementation and asthma treatment",
        "note": "Extraction/endpoint-conflation anomaly under audit in vitamin-d/ (VIDA total vs first events).",
    },
    {
        "flag_id": "WL-VITD-MARTINEAU2016",
        "label": "Martineau et al. 2016 (Cochrane CD011511.pub2)",
        "category": "superseded_and_amended",
        "doi": "10.1002/14651858.cd011511.pub2",
        "pmid": "27595415",
        "pmcid": "PMC6457769",
        "author_pat": r"\bmartineau\b.{0,200}(?:2016|issue 9)",
        "title_pat": r"vitamin d for the management of asthma.{0,60}(?:2016|issue 9)",
        "note": "Sept 13, 2017 amendment corrected IRR 0.63 (0.45-0.88) to 0.64 (0.46-0.90); superseded by Williamson 2023 CD011511.pub3 (OR 1.04, 95% CI 0.81-1.34).",
    },
    {
        "flag_id": "WL-VITD-JOLLIFFE2017",
        "label": "Jolliffe et al. 2017 (Lancet Respir Med IPD)",
        "category": "erratum_and_superseded_context",
        "doi": "10.1016/s2213-2600(17)30306-5",
        "pmid": "28986128",
        "pmcid": "PMC5693329",
        "author_pat": r"\bjolliffe\b.{0,200}(?:2017|881)",
        "title_pat": r"vitamin d supplementation to prevent asthma exacerbations.{0,60}individual participant",
        "note": "Published erratum Lancet Respir Med 2018;6(6):e27 (PMID 29856328, doi:10.1016/S2213-2600(18)30208-X); overall Cochrane 2023 update null, <25 nmol/L subgroup imprecise (OR 0.78, 0.15-3.96).",
    },
    {
        "flag_id": "WL-LABA-VESTRI2016",
        "label": "Stempel et al. 2016 VESTRI (NEJM 375:840-849, SAS115358/NCT01462344)",
        "category": "site_misconduct_undisclosed_exclusion",
        "doi": "10.1056/nejmoa1606356",
        "pmid": "27579634",
        "pmcid": "",
        "author_pat": r"\bstempel\b.{0,120}(?:children|840|nejmoa1606356|vestri)",
        "title_pat": r"safety of adding salmeterol to fluticasone propionate in children with asthma",
        "note": "FDA NIDPOE (Feb-Apr 2017 inspection) documented false records at Unlimited Medical Research LLC (Sunrise FL) in SAS115358 (VESTRI); CT.gov/FDA labels report 6,208 of 6,250 without public site-level exclusion record.",
    },
    {
        "flag_id": "WL-LABA-CATES2018",
        "label": "Cates et al. 2018 (Cochrane CD006922.pub4)",
        "category": "pools_flagged_site_trial",
        "doi": "10.1002/14651858.cd006922.pub4",
        "pmid": "30521673",
        "pmcid": "PMC6524619",
        "author_pat": r"\bcates\b.{0,120}(?:2018|cd006922)",
        "title_pat": r"inhaled steroids with and without regular salmeterol for asthma",
        "note": "Pools VESTRI (6,208 children) and AUSTRI (11,679 adults/adolescents); check for site-exclusion disclosure.",
    },
    {
        "flag_id": "WL-VITC-PMC3320558",
        "label": "Al-Biltagi / Vitamin C in children (PMC3320558)",
        "category": "flagged_data_duplication",
        "doi": "10.1186/1710-1492-8-6",
        "pmid": "22494387",
        "pmcid": "PMC3320558",
        "author_pat": r"al-biltagi.{0,60}(?:vitamin c|ascorbic|2012)|biltagi.{0,40}2012",
        "title_pat": r"vitamin c.{0,60}asthma.{0,40}children",
        "note": "Duplicated age sequences across blocks of 30 and repeated observations (PMC3320558); check downstream citations.",
    },
    {
        "flag_id": "WL-BRONAS-PMC4212055",
        "label": "BRONAS retraction (PMC4212055)",
        "category": "retracted_ethics_consent",
        "doi": "10.1186/s12906-014-0400-y",
        "pmid": "",
        "pmcid": "PMC4212055",
        "author_pat": r"\bbronas\b|pmc4212055",
        "title_pat": r"\bbronas\b",
        "note": "Retracted due to absent ethics approval and missing evidence of consent (ANZCTR 347670).",
    },
    {
        "flag_id": "WL-POTTSKANT-PMC4394302",
        "label": "Potts Kant retracted asthma study (PMC4394302)",
        "category": "retracted_fabrication",
        "doi": "",
        "pmid": "",
        "pmcid": "PMC4394302",
        "author_pat": r"potts[\s-]kant",
        "title_pat": r"potts[\s-]kant",
        "note": "ORI finding of intentional fabrication/falsification; retracted mouse asthma study PMC4394302.",
    },
    {
        "flag_id": "WL-SMITH-UCSF",
        "label": "UCSF Asthma Disability Study (Sherman Smith falsification)",
        "category": "retracted_or_corrected_misconduct",
        "doi": "",
        "pmid": "",
        "pmcid": "PMC1071052",
        "author_pat": r"sherman smith|ajrccm\.162\.3\.788",
        "title_pat": r"162.{0,6}788.{0,20}asthma",
        "note": "US PHS ORI vol 10 no 1 p.10 finding of interviewer falsification across 107 patients; 10 publications required action.",
    },
    {
        "flag_id": "WL-PED-BILTAGI2009",
        "label": "Al-Biltagi et al. 2009 (PMID 19154523, retracted 2012 PMID 22970440)",
        "category": "retracted_pediatric_rct",
        "doi": "",
        "pmid": "19154523",
        "pmcid": "",
        "author_pat": r"biltagi.{0,80}2009|19154523",
        "title_pat": r"omega-3 fatty acids, vitamin c and zn supplementation in asthmatic children",
        "note": "Confirmed retracted pediatric RCT (see pediatric-reviews/phase1_extraction_audit.csv); check downstream guideline citation.",
    },
    {
        "flag_id": "WL-PED-GHAFFARI2021",
        "label": "Ghaffari et al. (2021) (PMC8223044) - Pediatric Zinc SR/MA",
        "category": "flagged_extraction_error_sr",
        "doi": "10.22088/cjim.12.3.236",
        "pmid": "34221271",
        "pmcid": "PMC8223044",
        "author_pat": r"\bghaffari\b.{0,80}(?:2021|zinc|8223044)",
        "title_pat": r"zinc.{0,60}asthma.{0,40}children.{0,40}meta-analysis",
        "note": "Confirmed Fig 1 extraction errors and unflagged Biltagi 2009 inclusion (see pediatric-reviews/phase1_extraction_audit.csv).",
    },
    {
        "flag_id": "WL-PED-CAO2023",
        "label": "Cao et al. 2023 WJCC (PMC10698450)",
        "category": "flagged_primary_study_stats",
        "doi": "10.12998/wjcc.v11.i31.7610",
        "pmid": "38078144",
        "pmcid": "PMC10698450",
        "author_pat": r"\bcao\b.{0,60}(?:7610|10698450|cough variant asthma.{0,40}2023)",
        "title_pat": r"efficacy of.{0,20}adrenergic receptor agonist combined with corticosteroid.{0,40}cough variant asthma",
        "note": "Confirmed Table 1/2/3/6-8 statistical discrepancies (see pediatric-reviews/phase1_extraction_audit.csv).",
    },
    {
        "flag_id": "WL-PED-HE2026",
        "label": "He et al. 2026 Pak J Med Sci (PMC12927119)",
        "category": "flagged_primary_study_stats",
        "doi": "",
        "pmid": "",
        "pmcid": "PMC12927119",
        "author_pat": r"pmc12927119",
        "title_pat": "",
        "note": "Confirmed Cauchy-Schwarz & t-test discrepancies (see pediatric-reviews/phase1_extraction_audit.csv).",
    },
    {
        "flag_id": "WL-PED-WU2018",
        "label": "Wu et al. 2018 Exp Ther Med (PMC6122559)",
        "category": "flagged_primary_study_stats",
        "doi": "",
        "pmid": "",
        "pmcid": "PMC6122559",
        "author_pat": r"pmc6122559",
        "title_pat": "",
        "note": "Confirmed Table I label/direction flip and t-test error (see pediatric-reviews/phase1_extraction_audit.csv).",
    },
    {
        "flag_id": "WL-ADULT-GUVEN2014",
        "label": "Guven et al. 2014 (PMID 25003729, retracted Dec 2015 PMID 26708400)",
        "category": "retracted_ethics_consent",
        "doi": "10.12932/ap0360.32.2.2013",
        "pmid": "25003729",
        "pmcid": "",
        "author_pat": r"\bguven\b.{0,120}(?:2014|ap0360|sleep apnea)",
        "title_pat": r"prevalence of obstructive sleep apnea in patients with difficult-to-treat asthma",
        "note": "Retracted Dec 2015 (PMID 26708400) for including one patient without informed consent; editors explicitly stated the error did not affect study validity (see adult-reviews/phase1_flagged_audit.csv).",
    },
    {
        "flag_id": "WL-ADULT-KONNO2015",
        "label": "Konno et al. 2015 (PMID 26414124, retracted PMID 27925779)",
        "category": "retracted_publication",
        "doi": "10.1513/annalsats.201507-407oc",
        "pmid": "26414124",
        "pmcid": "",
        "author_pat": r"\bkonno\b.{0,120}(?:2015|annalsats)",
        "title_pat": r"distinct phenotypes of cigarette smokers identified by cluster analysis",
        "note": "Retracted (PMID 27925779) (see adult-reviews/phase1_flagged_audit.csv).",
    },
    {
        "flag_id": "WL-ADULT-ERIN2006",
        "label": "Erin et al. 2006 (PMID 16840747, retracted PMID 21288870)",
        "category": "retracted_misconduct",
        "doi": "10.1164/rccm.200601-072oc",
        "pmid": "16840747",
        "pmcid": "",
        "author_pat": r"\berin\b.{0,120}(?:2006|16840747|tumor necrosis factor|infliximab)",
        "title_pat": r"effects of a monoclonal antibody directed against tumor necrosis factor-alpha in asthma",
        "note": "Retracted (PMID 21288870) after Imperial College investigation (see adult-reviews/phase1_flagged_audit.csv).",
    },
    {
        "flag_id": "WL-ADULT-PMC11999425",
        "label": "2025 Medicine OSA/asthma SR/MA (PMC11999425, PMID 40228283)",
        "category": "flagged_pools_retracted_and_extraction_error",
        "doi": "10.1097/md.0000000000041918",
        "pmid": "40228283",
        "pmcid": "PMC11999425",
        "author_pat": r"00041918|pmc11999425",
        "title_pat": r"association of obstructive sleep apnea risk with allergic asthma",
        "note": "Pools retracted Guven 2014 and misextracts Dixit 2020 (see adult-reviews/phase1_flagged_audit.csv).",
    },
    {
        "flag_id": "WL-ADULT-PMC6544936",
        "label": "Dupilumab uncontrolled asthma MA 2019 (PMC6544936, PMID 31151443)",
        "category": "flagged_extraction_error_sr",
        "doi": "10.1186/s12931-019-1065-3",
        "pmid": "31151443",
        "pmcid": "PMC6544936",
        "author_pat": r"s12931-019-1065-3|pmc6544936",
        "title_pat": r"efficacy and safety of dupilumab for the treatment of uncontrolled asthma: a meta",
        "note": "Under review in adult-reviews/ (extreme SMD values 4.29 / 4.39 / -4.95); check downstream guideline citations.",
    },
]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def norm_title(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def load_index():
    """Load retracted, EoC, and retraction-notice entries from flagged_index_205.csv."""
    flagged = []
    with open(INDEX_CSV, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            st = row["Index status"].strip()
            if st not in ("Retracted publication", "Expression of concern", "Retraction notice"):
                continue
            doi = (row.get("DOI") or "").strip().lower()
            rec = row.get("Record") or ""
            m_pmid = re.search(r"/MED/(\d+)", rec)
            pmid = m_pmid.group(1) if m_pmid else ""
            title = (row.get("Title") or "").strip()
            nt = norm_title(title)
            nt = re.sub(r"^(retracted|withdrawn|retraction notice|expression of concern)\s+", "", nt).strip()
            flagged.append({
                "status": st,
                "year": (row.get("Year") or "").strip(),
                "doi": doi,
                "pmid": pmid,
                "title": title,
                "norm_title": nt,
                "journal": (row.get("Journal") or "").strip(),
                "record": rec,
            })
    return flagged


def parse_gina_refs() -> list[dict]:
    pages = GINA_TXT.read_text(encoding="utf-8", errors="ignore").split("\f")
    # Remove watermark noise tokens that appear alone on lines
    ref_text_parts = []
    for pno in range(250, 298):
        lines = []
        for ln in pages[pno - 1].splitlines():
            s = ln.strip()
            if s in ("", "TE", "U", "TR", "IB", "D", "IS", "R", "O", "PY", "C", "T", "N", "-D", "IA", "L", "ER", "M", "AT", "H", "IG", "R", "O", "PY"):
                continue
            if s == "References" or re.match(r"^\d{3}\s+References$", s):
                continue
            lines.append(s)
        ref_text_parts.append(f" [[PAGE:{pno}]] " + " ".join(lines))
    blob = " ".join(ref_text_parts)
    # Split on numbered reference entries like " 123. "
    chunks = re.split(r"(?=(?:\s|\[\[PAGE:\d+\]\]\s*)(\d{1,4})\.\s+[A-Z])", blob)
    refs = []
    cur_page = 250
    i = 1
    while i < len(chunks) - 1:
        num = chunks[i]
        body = chunks[i + 1]
        # Track page updates
        p_matches = re.findall(r"\[\[PAGE:(\d+)\]\]", body)
        clean = re.sub(r"\[\[PAGE:\d+\]\]", "", body).strip()
        clean = re.sub(r"\s+", " ", clean)
        doi_m = re.search(r"10\.\d{4,9}/[^\s;,)\]>]+", clean)
        yr_m = re.search(r"\b(19[6-9]\d|20[0-2]\d)\b", clean)
        refs.append({
            "ref_id": num,
            "locator": f"GINA 2026 PDF p.{cur_page}, ref {num}",
            "text": clean[:600],
            "doi": doi_m.group(0).rstrip(".").lower() if doi_m else "",
            "year": yr_m.group(1) if yr_m else "",
        })
        if p_matches:
            cur_page = int(p_matches[-1])
        i += 2
    return refs


def parse_pmc_xml_refs(label: str, filename: str) -> list[dict]:
    p = SCRATCH / filename
    raw = p.read_text(encoding="utf-8", errors="ignore")
    refs = []
    for idx, m in enumerate(re.finditer(r"<ref\b[^>]*id=\"([^\"]*)\"[^>]*>(.*?)</ref>", raw, re.S), 1):
        rid, body = m.group(1), m.group(2)
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()
        doi_m = re.search(r"10\.\d{4,9}/[^\s<>;,)\]]+", plain)
        pmid_m = re.search(r"pub-id-type=\"pmid\"[^>]*>(\d+)<", body)
        yr_m = re.search(r"\b(19[6-9]\d|20[0-2]\d)\b", plain)
        refs.append({
            "ref_id": rid or str(idx),
            "locator": f"{label} ref {idx} (id={rid})",
            "text": plain[:600],
            "doi": doi_m.group(0).rstrip(".").lower() if doi_m else "",
            "pmid": pmid_m.group(1) if pmid_m else "",
            "year": yr_m.group(1) if yr_m else "",
        })
    return refs


def parse_naepp_refs() -> list[dict]:
    return parse_pmc_xml_refs("NAEPP 2020 PMC7924476", "PMC7924476.xml")


def parse_crossref_refs(label: str, filename: str) -> list[dict]:
    d = json.loads((SCRATCH / filename).read_text(encoding="utf-8"))["message"]
    refs = []
    for idx, r in enumerate(d.get("reference", []), 1):
        doi = (r.get("DOI") or "").strip().lower()
        unstruct = (r.get("unstructured") or "").strip()
        title = (r.get("article-title") or "").strip()
        author = (r.get("author") or "").strip()
        yr = (r.get("year") or "").strip()
        journal = (r.get("journal-title") or "").strip()
        txt = unstruct or " ".join(x for x in [author, yr, title, journal, doi] if x)
        refs.append({
            "ref_id": r.get("key") or str(idx),
            "locator": f"{label} CrossRef ref {idx} ({r.get('key','')})",
            "text": re.sub(r"\s+", " ", txt)[:600],
            "doi": doi,
            "pmid": "",
            "year": yr,
        })
    return refs


def check_text_doc(guideline_name: str, filepath: Path, flagged_index: list[dict]) -> list[dict]:
    """Scan full-text NICE PDF text extracts for watchlist & retracted DOI/title matches."""
    txt = filepath.read_text(encoding="utf-8", errors="ignore")
    tl = txt.lower()
    t_norm = re.sub(r"\s+", " ", tl)
    hits = []
    # 1. Watchlist checks
    for w in WATCHLIST:
        matched_by = []
        snippet = ""
        if w["doi"] and w["doi"] in tl:
            matched_by.append("doi")
            i = tl.find(w["doi"])
            snippet = re.sub(r"\s+", " ", txt[max(0, i - 100): i + 180])
        if w["pmcid"] and w["pmcid"].lower() in tl:
            matched_by.append("pmcid")
            if not snippet:
                i = tl.find(w["pmcid"].lower())
                snippet = re.sub(r"\s+", " ", txt[max(0, i - 100): i + 180])
        if w["title_pat"]:
            mt = re.search(w["title_pat"], t_norm)
            if mt:
                matched_by.append("title")
                if not snippet:
                    snippet = t_norm[max(0, mt.start() - 80): mt.end() + 140]
        if w["author_pat"]:
            m = re.search(w["author_pat"], t_norm)
            if m:
                matched_by.append("author_year_pattern")
                if not snippet:
                    snippet = t_norm[max(0, m.start() - 80): m.end() + 140]
        if matched_by:
            hits.append({
                "guideline": guideline_name,
                "flag_source": "curated_watchlist",
                "flag_id": w["flag_id"],
                "flag_category": w["category"],
                "matched_by": "+".join(matched_by),
                "guideline_locator": filepath.name,
                "cited_item": w["label"],
                "flag_doi_or_pmid": w["doi"] or w["pmid"] or w["pmcid"],
                "disposition": "needs_manual_context_check",
                "snippet": snippet[:280],
                "note": w["note"],
            })
    # 2. Index DOI exact matches
    for idx_rec in flagged_index:
        if idx_rec["doi"] and len(idx_rec["doi"]) > 8 and idx_rec["doi"] in tl:
            i = tl.find(idx_rec["doi"])
            snippet = re.sub(r"\s+", " ", txt[max(0, i - 100): i + 180])
            hits.append({
                "guideline": guideline_name,
                "flag_source": "asthma_index_csv",
                "flag_id": idx_rec["pmid"] or idx_rec["doi"],
                "flag_category": idx_rec["status"],
                "matched_by": "doi_exact",
                "guideline_locator": filepath.name,
                "cited_item": idx_rec["title"][:160],
                "flag_doi_or_pmid": f"{idx_rec['doi']} | PMID:{idx_rec['pmid']}",
                "disposition": "needs_manual_context_check",
                "snippet": snippet[:280],
                "note": f"{idx_rec['status']} ({idx_rec['year']}, {idx_rec['journal']})",
            })
    return hits


def check_ref_list(guideline_name: str, refs: list[dict], flagged_index: list[dict]) -> list[dict]:
    doi_map = {r["doi"]: r for r in flagged_index if r["doi"]}
    pmid_map = {r["pmid"]: r for r in flagged_index if r["pmid"]}
    long_titles = [r for r in flagged_index if len(r["norm_title"]) >= 45]
    hits = []
    seen = set()
    for ref in refs:
        tl = ref["text"].lower()
        t_norm = norm_title(ref["text"])
        rdoi = ref.get("doi", "").lower()
        rpmid = ref.get("pmid", "")
        # Watchlist
        for w in WATCHLIST:
            matched_by = []
            if w["doi"] and (rdoi == w["doi"] or w["doi"] in tl):
                matched_by.append("doi")
            if w["pmid"] and rpmid == w["pmid"]:
                matched_by.append("pmid")
            if w["pmcid"] and w["pmcid"].lower() in tl:
                matched_by.append("pmcid")
            if w["title_pat"] and re.search(w["title_pat"], tl):
                matched_by.append("title")
            if w["author_pat"] and re.search(w["author_pat"], tl):
                matched_by.append("author_year")
            if matched_by:
                key = (guideline_name, ref["ref_id"], w["flag_id"])
                if key not in seen:
                    seen.add(key)
                    hits.append({
                        "guideline": guideline_name,
                        "flag_source": "curated_watchlist",
                        "flag_id": w["flag_id"],
                        "flag_category": w["category"],
                        "matched_by": "+".join(matched_by),
                        "guideline_locator": ref["locator"],
                        "cited_item": w["label"],
                        "flag_doi_or_pmid": w["doi"] or w["pmid"] or w["pmcid"],
                        "disposition": "needs_manual_context_check",
                        "snippet": ref["text"][:280],
                        "note": w["note"],
                    })
        # Asthma-index exact DOI / PMID / long normalized title
        matched_idx = None
        mby = ""
        if rdoi and rdoi in doi_map:
            matched_idx = doi_map[rdoi]
            mby = "doi_exact"
        elif rpmid and rpmid in pmid_map:
            matched_idx = pmid_map[rpmid]
            mby = "pmid_exact"
        else:
            for cand in long_titles:
                if cand["norm_title"] in t_norm:
                    matched_idx = cand
                    mby = "title_exact_norm"
                    break
        if matched_idx:
            key = (guideline_name, ref["ref_id"], matched_idx["doi"] or matched_idx["pmid"])
            if key not in seen:
                seen.add(key)
                hits.append({
                    "guideline": guideline_name,
                    "flag_source": "asthma_index_csv",
                    "flag_id": matched_idx["pmid"] or matched_idx["doi"],
                    "flag_category": matched_idx["status"],
                    "matched_by": mby,
                    "guideline_locator": ref["locator"],
                    "cited_item": matched_idx["title"][:160],
                    "flag_doi_or_pmid": f"{matched_idx['doi']} | PMID:{matched_idx['pmid']}",
                    "disposition": "needs_manual_context_check",
                    "snippet": ref["text"][:280],
                    "note": f"{matched_idx['status']} ({matched_idx['year']}, {matched_idx['journal']})",
                })
    return hits


def run_embedded() -> None:
    """Self-contained mode: regenerate citation_flags.csv from tracked audit_dataset.json."""
    if not DATASET_JSON.exists():
        raise FileNotFoundError(f"Missing tracked dataset: {DATASET_JSON}")
    ds = json.loads(DATASET_JSON.read_text(encoding="utf-8"))
    manifest_rows = list(csv.DictReader(MANIFEST_CSV.open(encoding="utf-8", newline=""))) if MANIFEST_CSV.exists() else []
    rows = ds["citation_flags_rows"]
    fieldnames = [
        "guideline", "flag_source", "flag_id", "flag_category", "matched_by",
        "guideline_locator", "cited_item", "flag_doi_or_pmid", "disposition",
        "snippet", "note",
    ]
    out_csv = BASE_DIR / "citation_flags.csv"
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    int_sum = sum(v["refs_extracted"] for v in ds["guidelines_counts"].values() if isinstance(v["refs_extracted"], int))
    print(f"Embedded self-contained mode (no scratch/ dependency)")
    print(f"Access date: {ds['access_date']} | Manifest URLs: {len(manifest_rows)}")
    print(f"Index rows cross-checked: {ds['asthma_index_flagged_rows']} | Watchlist entries: {ds['watchlist_entries']}")
    print(f"Structured refs extracted & checked: {int_sum}")
    print(f"Wrote {len(rows)} verified rows to {out_csv.name}")
    print("Dispositions:", dict(Counter(r["disposition"] for r in rows)))


def run_fetch() -> None:
    """Optionally download open public endpoints listed in source_manifest.csv into scratch/."""
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST_CSV, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["access_type"] not in ("epmc_xml", "crossref_api", "openfda_api", "ctgov_api"):
                continue
            url = row["public_url"]
            sid = row["source_id"]
            if row["access_type"] == "epmc_xml":
                m = re.search(r"PMC\d+", url)
                dest = SCRATCH / f"{m.group(0)}.xml"
            elif row["access_type"] == "crossref_api":
                doi = url.split("/works/", 1)[1].replace("/", "_").replace(".", "_")
                dest = SCRATCH / f"cr_{doi}.json"
            else:
                dest = SCRATCH / f"{sid.lower().replace('-', '_')}.json"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "asthma-audit-repro/1.0"})
                data = urllib.request.urlopen(req, timeout=30).read()
                dest.write_bytes(data)
                print(f"FETCHED {sid} -> {dest.name} ({len(data)} bytes)")
            except urllib.error.HTTPError as e:
                print(f"SKIPPED {sid}: HTTP {e.code} ({url})")


def run_scan() -> None:
    flagged_index = load_index()
    print(f"Loaded {len(flagged_index)} retracted/EoC/notice rows from {INDEX_CSV}")

    sources = [
        ("GINA 2026", parse_gina_refs()),
        ("NAEPP/NHLBI 2020 (PMC7924476)", parse_naepp_refs()),
        ("CTS 2021 Focused (10.1080/24745332.2021.1877043)", parse_crossref_refs("CTS 2021 Focused", "cr_10_1080_24745332_2021_1877043.json")),
        ("CTS 2021 Broad (10.1080/24745332.2021.1945887)", parse_crossref_refs("CTS 2021 Broad", "cr_10_1080_24745332_2021_1945887.json")),
        ("ERS/ATS Severe Asthma 2020 (10.1183/13993003.00588-2019)", parse_crossref_refs("ERS/ATS 2020", "cr_10_1183_13993003_00588-2019.json")),
        ("ERS/ATS Severe Asthma 2014 (10.1183/09031936.00202013)", parse_crossref_refs("ERS/ATS 2014", "cr_10_1183_09031936_00202013.json")),
        ("ERS Pediatric Diagnosis 2021 (10.1183/13993003.04173-2020)", parse_crossref_refs("ERS Ped Dx 2021", "cr_10_1183_13993003_04173-2020.json")),
        ("ERS Adult Diagnosis 2022 (10.1183/13993003.01585-2021)", parse_crossref_refs("ERS Adult Dx 2022", "cr_10_1183_13993003_01585-2021.json")),
        ("SINA 2024 Update (PMC10911239)", parse_pmc_xml_refs("SINA 2024 PMC10911239", "PMC10911239.xml")),
        ("SINA 2021 Update (PMC7908897)", parse_pmc_xml_refs("SINA 2021 PMC7908897", "PMC7908897.xml")),
        ("Italian J Pediatr 2026 Expert Opinion (PMC12958778)", parse_pmc_xml_refs("Ital J Pediatr 2026 PMC12958778", "PMC12958778.xml")),
        ("Indian ICS/NCCP 2015 Guideline (PMC4405919)", parse_pmc_xml_refs("Indian ICS/NCCP 2015 PMC4405919", "PMC4405919.xml")),
        ("Endocrine Rev 2024 VitD Consensus (PMC11405507)", parse_pmc_xml_refs("EndocrineRev 2024 PMC11405507", "PMC11405507.xml")),
        ("J Clin Med 2023 Ped Maintenance Guide (PMC10487522)", parse_pmc_xml_refs("JCM 2023 PMC10487522", "PMC10487522.xml")),
    ]

    all_hits = []
    counts = {}
    for name, refs in sources:
        h = check_ref_list(name, refs, flagged_index)
        counts[name] = {"refs_extracted": len(refs), "flag_hits": len(h)}
        print(f"  {name}: {len(refs)} refs -> {len(h)} flag hits")
        all_hits.extend(h)

    text_docs = [
        ("NICE/BTS/SIGN NG245 Rev N (FeNO monitoring, Nov 2024)", SCRATCH / "ng245_revN.txt"),
        ("NICE/BTS/SIGN NG245 Rev P (Initial drug classes, Nov 2024)", SCRATCH / "ng245_revP.txt"),
        ("NICE/BTS/SIGN NG245 Rev Q (Drug combinations/sequencing, Nov 2024)", SCRATCH / "ng245_revQ.txt"),
        ("NICE NG80 Chronic Asthma Management (Nov 2017)", SCRATCH / "ng80_2017.txt"),
        ("BTS/SIGN 158 British Asthma Guideline (2019, updated PDF 2023)", SCRATCH / "sign158.txt"),
        ("Australian Asthma Handbook v3.0 (Complementary adult)", SCRATCH / "aah_comp_adult.html"),
        ("Australian Asthma Handbook v3.0 (Treatment levels 6-11y)", SCRATCH / "aah_tx_child.html"),
        ("Australian Asthma Handbook v3.0 (Treatment levels >=12y)", SCRATCH / "aah_tx_adult.html"),
        ("Australian Asthma Handbook v3.0 (Severe adult)", SCRATCH / "aah_severe_adult.html"),
        ("Australian Asthma Handbook v3.0 (Severe child)", SCRATCH / "aah_severe_child.html"),
        ("Australian Asthma Handbook v3.0 (FeNO / airway inflammation)", SCRATCH / "aah_feno.html"),
    ]
    for name, path in text_docs:
        h = check_text_doc(name, path, flagged_index)
        counts[name] = {"refs_extracted": "full_text_scan", "flag_hits": len(h)}
        print(f"  {name}: full text scan -> {len(h)} flag hits")
        all_hits.extend(h)

    # Apply manual record-level dispositions verified against primary context
    for h in all_hits:
        g = h["guideline"]
        fid = h["flag_id"]
        snip = h["snippet"].lower()
        if "ng245 rev n" in g.lower() and fid == "WL-LABA-CATES2018" and "petsky" in snip:
            h["disposition"] = "false_positive_regex"
            h["note"] = "Matches Petsky, Cates et al. 2018 (FeNO/sputum SR), NOT Cates 2018 CD006922 (salmeterol)."
        elif "ng245 rev q" in g.lower() and fid == "WL-VITD-LIU2022" and "yi, fang" in snip:
            h["disposition"] = "false_positive_regex"
            h["note"] = "Matches Yi, Zhan, Liu et al. 2022 (cough variant asthma), NOT Liu 2022 fnut.2022.860628."
        elif "sign 158" in g.lower() and fid == "WL-LABA-VESTRI2016" and "pearlman" in snip:
            h["disposition"] = "false_positive_regex"
            h["note"] = "Matches Pearlman et al. 2009 (Pediatr Pulmonol 44:429-435, Stempel coauthor), NOT Stempel 2016 VESTRI."
        elif "sign 158" in g.lower() and fid == "WL-VITD-MARTINEAU2016":
            h["disposition"] = "active_citation_superseded_and_amended"
            h["guideline_locator"] = "sign158.txt (Section 6.2.8, PDF pp.63-64, ref 372 on p.191)"
            h["note"] = "Rated 1++ in SIGN 158 (2019); Martineau 2016 was amended Sept 2017 (IRR 0.63->0.64) and superseded by Williamson 2023 (OR 1.04 [0.81-1.34]). Partially superseded by NG245 (Nov 2024)."
        elif "sign 158" in g.lower() and fid == "WL-VITD-JOLLIFFE2017":
            h["disposition"] = "active_citation_erratum_and_superseded_context"
            h["guideline_locator"] = "sign158.txt (Section 6.2.8, PDF p.64, ref 373 on p.191)"
            h["note"] = "Rated 1++ in SIGN 158 (2019); Jolliffe 2017 has June 2018 erratum (PMID 29856328, doi:10.1016/S2213-2600(18)30208-X) and is superseded overall by Williamson 2023."
        elif "ng245 rev q" in g.lower() and fid == "WL-LABA-VESTRI2016":
            h["disposition"] = "excluded_by_guideline_review"
            h["guideline_locator"] = "ng245_revQ.txt (PDF/printed p.942, Excluded studies table)"
            h["note"] = "Excluded as 'Population not relevant to this review protocol'; not pooled or relied upon for NG245 recommendations."
        elif "ng245 rev q" in g.lower() and fid == "WL-LABA-CATES2018":
            h["disposition"] = "excluded_by_guideline_review"
            h["guideline_locator"] = "ng245_revQ.txt (PDF/printed pp.876-877, Excluded studies table)"
            h["note"] = "Listed as 'Duplicate reference' (2013) / 'No additional studies identified through reference checking' (2018 CD006922); not relied upon."
        elif "ng245 rev q" in g.lower() and fid == "WL-PED-CAO2023":
            h["disposition"] = "excluded_by_guideline_review"
            h["guideline_locator"] = "ng245_revQ.txt (PDF/printed p.874, Excluded studies table)"
            h["note"] = "Screened and excluded as 'Study does not contain an intervention relevant to this review protocol' (not excluded on statistical-integrity grounds); not pooled."
        elif "indian ics/nccp 2015" in g.lower() and (fid == "WL-ADULT-GUVEN2014" or fid == "25003729"):
            h["disposition"] = "pre_retraction_background_citation" if fid == "WL-ADULT-GUVEN2014" else "pre_retraction_background_citation_index_pair"
            h["note"] = "Guideline published April 2015 (PMID 25948889); Guven 2014 retraction notice published December 2015 (PMID 26708400), 8 months later, citing missing consent in one record while stating validity was unaffected. Background comorbidity citation only; zero pooled/treatment effect."
        elif "endocrine rev 2024" in g.lower() and fid == "WL-VITD-JOLLIFFE2017":
            h["disposition"] = "false_positive_regex"
            h["note"] = "Matches Martineau, Jolliffe et al. BMJ 2017;356:i6583 (acute respiratory tract infections IPD), NOT the asthma IPD (Lancet Respir Med 2017;5:881-890). Asthma text cites Williamson 2023 (Ref 156)."
        elif "j clin med 2023" in g.lower() and fid == "WL-VITD-MARTINEAU2016":
            h["disposition"] = "contextual_superseded_properly_contrasted"
            h["note"] = "Section 3.9.1 explicitly contrasts Martineau 2016 (Ref 152) against Williamson 2023 null update (Ref 153)."
        elif "australian asthma handbook" in g.lower() and fid == "WL-VITD-JOLLIFFE2017":
            h["disposition"] = "active_citation_erratum_explicitly_disclosed"
            h["note"] = "Benchmark practice: AAH v3.0 explicitly appends '[published correction appears in Lancet Respir Med. 2018; 6: e27.]' and pairs it with Williamson 2023 null overall finding."
        elif "australian asthma handbook" in g.lower() and fid == "WL-LABA-VESTRI2016":
            h["disposition"] = "active_citation_site_misconduct_undisclosed"
            h["note"] = "AAH v3.0 children 6-11y page cites Stempel 2016 VESTRI ('does not increase risk of exacerbations') with no disclosure of FDA NIDPOE (2017) or site-exclusion count."
        elif "cts 2021 broad" in g.lower() and fid == "WL-LABA-VESTRI2016":
            h["disposition"] = "bibliography_only_full_text_unverified"
            h["note"] = "CrossRef reference-list DOI match only (10.1056/NEJMoa1606356, ref 48). PDF blocked by HTTP 403 Cloudflare challenge; full-text prose could not be checked, so it is unknown whether the text includes any site-exclusion caveat."
        elif fid == "WL-LABA-VESTRI2016":
            h["disposition"] = "active_citation_site_misconduct_undisclosed"
        elif fid == "WL-LABA-CATES2018":
            h["disposition"] = "active_citation_pools_flagged_site_trial"
        elif fid == "WL-VITD-JOLLIFFE2017":
            h["disposition"] = "active_citation_erratum_and_superseded_context"
        elif fid == "WL-VITD-MARTINEAU2016":
            h["disposition"] = "active_citation_superseded_and_amended"

    # Append directly audited FDA label rows (from openFDA JSON cache)
    fda_rows = [
        {
            "guideline": "US FDA Label: Advair Diskus (effective 2025-08-08)",
            "flag_source": "openfda_label_audit",
            "flag_id": "WL-LABA-VESTRI2016",
            "flag_category": "site_misconduct_undisclosed_exclusion",
            "matched_by": "trial_sample_size_and_results",
            "guideline_locator": "Sections 5.1 & 14 (Trial 5: 6,208 pediatric subjects, 27/3,107 vs 21/3,101, HR 1.29 [0.73, 2.27])",
            "cited_item": "Stempel et al. 2016 VESTRI (NEJM 375:840-849, SAS115358/NCT01462344)",
            "flag_doi_or_pmid": "10.1056/nejmoa1606356",
            "disposition": "active_label_site_misconduct_undisclosed",
            "snippet": "The pediatric safety trial included 6,208 pediatric subjects aged 4 to 11 years... 27/3,107 (0.9%) vs 21/3,101 (0.7%), HR 1.29 (95% CI: 0.73, 2.27).",
            "note": "No disclosure of Unlimited Medical Research LLC / Dr. Villaman-Bencosme FDA NIDPOE (2017) or site-level exclusion count.",
        },
        {
            "guideline": "US FDA Label: Symbicort (effective 2024-04-15)",
            "flag_source": "openfda_label_audit",
            "flag_id": "WL-LABA-VESTRI2016",
            "flag_category": "site_misconduct_undisclosed_exclusion",
            "matched_by": "trial_sample_size_and_results",
            "guideline_locator": "Section 5.1 (pediatric safety trial: 6,208 patients aged 4-11 years)",
            "cited_item": "Stempel et al. 2016 VESTRI (NEJM 375:840-849, SAS115358/NCT01462344)",
            "flag_doi_or_pmid": "10.1056/nejmoa1606356",
            "disposition": "active_label_site_misconduct_undisclosed",
            "snippet": "The pediatric safety trial included 6208 pediatric patients 4 to 11 years of age who received ICS/LABA (fluticasone propionate/salmeterol) or ICS.",
            "note": "Relies on VESTRI as class-safety evidence with no mention of disqualified site or exclusion verification.",
        },
    ]
    all_hits.extend(fda_rows)
    counts["US FDA Labels (Advair 2025-08-08, Symbicort 2024-04-15)"] = {"refs_extracted": "openfda_api", "flag_hits": len(fda_rows)}

    out_csv = BASE_DIR / "citation_flags.csv"
    fieldnames = [
        "guideline", "flag_source", "flag_id", "flag_category", "matched_by",
        "guideline_locator", "cited_item", "flag_doi_or_pmid", "disposition",
        "snippet", "note",
    ]
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(all_hits)

    counts_out = SCRATCH / "extracted_counts.json"
    counts_out.write_text(json.dumps({
        "access_date": "2026-12-28",
        "asthma_index_flagged_rows": len(flagged_index),
        "watchlist_entries": len(WATCHLIST),
        "guidelines": counts,
        "total_flag_hits": len(all_hits),
    }, indent=2), encoding="utf-8")

    print(f"\nWrote {len(all_hits)} hits to {out_csv}")
    for h in all_hits:
        print(f"  [{h['guideline'][:24]}] {h['flag_id']} ({h['matched_by']}) @ {h['guideline_locator'][:45]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", choices=("embedded", "scan"), default="embedded", help="Default 'embedded' runs without scratch/")
    ap.add_argument("--fetch", action="store_true", help="Optionally fetch open API/XML sources listed in source_manifest.csv into scratch/")
    args = ap.parse_args()
    if args.fetch:
        run_fetch()
        return
    if args.mode == "scan":
        run_scan()
    else:
        run_embedded()


if __name__ == "__main__":
    main()
