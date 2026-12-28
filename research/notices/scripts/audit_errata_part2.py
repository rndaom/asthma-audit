#!/usr/bin/env python3
"""Audit Published Erratum rows 221-440 from data/asthma-index.csv.

Fetches PubMed XML metadata, PMC full-text XML (when a PMCID is linked),
target-article PubMed metadata, and Crossref metadata for errata lacking
full text, then writes errata_part2.csv with record-level dispositions.
"""

import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
INPUT_CSV = str(REPO_ROOT / "data" / "asthma-index.csv")
SOURCE_FILE_LABEL = "data/asthma-index.csv"
OUT_CSV = str(REPO_ROOT / "research" / "notices" / "errata_part2.csv")
SCRATCH = str(REPO_ROOT / "research" / "notices" / "scratch" / "errata-2")
OVERRIDES_JSON = os.path.join(SCRATCH, "manual_overrides.json")
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

CSV_COLUMNS = [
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

MAJOR_JOURNALS_RE = re.compile(
    r"new england journal|nejm|lancet|jama|bmj(?! open)|"
    r"american journal of respiratory and critical care|"
    r"journal of allergy and clinical immunology|"
    r"european respiratory journal|european respiratory review|"
    r"thorax|chest|allergy(?!, asthma)|nature|science\b",
    re.I,
)


def fetch_url(url, delay=1.1, retries=6):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    last_err = None
    for attempt in range(retries):
        try:
            time.sleep(delay)
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code == 429 or exc.code >= 500:
                ra = exc.headers.get("Retry-After") if exc.headers else None
                wait = float(ra) if ra and ra.replace(".", "").isdigit() else 2.5 * (attempt + 1)
                time.sleep(min(wait, 20.0))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            time.sleep(2.0 * (attempt + 1))
    raise last_err


def load_slice():
    with open(INPUT_CSV, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    err_rows = [
        (i, r) for i, r in enumerate(rows, start=1) if r["Index status"] == "Published erratum"
    ]
    part2 = err_rows[220:440]
    assert len(part2) == 220, f"Expected 220 rows, got {len(part2)}"
    return part2


def extract_med_id(text):
    m = re.search(r"/MED/(\d+)", text or "")
    return m.group(1) if m else ""


def strip_tags(elem):
    if elem is None:
        return ""
    return " ".join("".join(elem.itertext()).split())


def parse_pubdate(article):
    # Prefer ArticleDate (electronic publication date), then JournalIssue/PubDate
    ad = article.find(".//ArticleDate")
    if ad is not None:
        y = (ad.findtext("Year") or "").strip()
        m = (ad.findtext("Month") or "").strip()
        d = (ad.findtext("Day") or "").strip()
        if y:
            return "-".join(p.zfill(2) if idx > 0 else p for idx, p in enumerate([y, m, d]) if p)
    pd = article.find(".//Journal/JournalIssue/PubDate")
    if pd is not None:
        y = (pd.findtext("Year") or "").strip()
        m = (pd.findtext("Month") or "").strip()
        d = (pd.findtext("Day") or "").strip()
        medline = (pd.findtext("MedlineDate") or "").strip()
        if y:
            return " ".join(p for p in [y, m, d] if p)
        if medline:
            return medline
    return ""


def fetch_pubmed_batches(pmids, prefix):
    os.makedirs(SCRATCH, exist_ok=True)
    parsed = {}
    pmids = [p for p in dict.fromkeys(pmids) if p]
    for i in range(0, len(pmids), 100):
        chunk = pmids[i : i + 100]
        cache_path = os.path.join(SCRATCH, f"{prefix}_chunk_{i // 100:02d}.xml")
        if os.path.exists(cache_path) and os.path.getsize(cache_path) > 100:
            with open(cache_path, "rb") as f:
                data = f.read()
        else:
            ids = ",".join(chunk)
            url = (
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
                f"?db=pubmed&retmode=xml&id={ids}"
            )
            data = fetch_url(url, delay=0.4)
            with open(cache_path, "wb") as f:
                f.write(data)
        root = ET.fromstring(data)
        for art in root.findall("./PubmedArticle"):
            pmid = (art.findtext(".//MedlineCitation/PMID") or "").strip()
            if not pmid:
                continue
            title = strip_tags(art.find(".//ArticleTitle"))
            abs_parts = []
            for ab in art.findall(".//Abstract/AbstractText"):
                lbl = ab.attrib.get("Label", "")
                txt = strip_tags(ab)
                if txt:
                    abs_parts.append(f"{lbl}: {txt}" if lbl else txt)
            abstract = " ".join(abs_parts)
            journal = (
                art.findtext(".//Journal/Title")
                or art.findtext(".//MedlineJournalInfo/MedlineTA")
                or ""
            ).strip()
            pubdate = parse_pubdate(art)
            doi = ""
            pmcid = ""
            for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
                id_type = aid.attrib.get("IdType", "")
                val = (aid.text or "").strip()
                if id_type == "doi" and not doi:
                    doi = val
                elif id_type == "pmc" and not pmcid:
                    pmcid = val
            err_for = []
            err_in = []
            for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections"):
                ref_type = cc.attrib.get("RefType", "")
                ref_pmid = (cc.findtext("PMID") or "").strip()
                ref_src = (cc.findtext("RefSource") or "").strip()
                if ref_type == "ErratumFor" and ref_pmid:
                    err_for.append((ref_pmid, ref_src))
                elif ref_type == "ErratumIn" and ref_pmid:
                    err_in.append((ref_pmid, ref_src))
            parsed[pmid] = {
                "pmid": pmid,
                "title": title,
                "abstract": abstract,
                "journal": journal,
                "pubdate": pubdate,
                "doi": doi,
                "pmcid": pmcid,
                "err_for": err_for,
                "err_in": err_in,
                "endpoint": f"eutils:efetch db=pubmed ({os.path.basename(cache_path)})",
            }
    return parsed


def fetch_elink_pmc(pmids):
    mapping = {}
    pmids = [p for p in dict.fromkeys(pmids) if p]
    for i in range(0, len(pmids), 100):
        chunk = pmids[i : i + 100]
        cache_path = os.path.join(SCRATCH, f"elink_pmc_chunk_{i // 100:02d}.xml")
        if os.path.exists(cache_path) and os.path.getsize(cache_path) > 100:
            with open(cache_path, "rb") as f:
                data = f.read()
        else:
            ids = ",".join(chunk)
            url = (
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi"
                f"?dbfrom=pubmed&db=pmc&linkname=pubmed_pmc&retmode=xml&id={ids}"
            )
            data = fetch_url(url, delay=0.4)
            with open(cache_path, "wb") as f:
                f.write(data)
        root = ET.fromstring(data)
        for ls in root.findall("./LinkSet"):
            src_id = (ls.findtext("./IdList/Id") or "").strip()
            for ldb in ls.findall("./LinkSetDb"):
                if (ldb.findtext("./LinkName") or "").strip() == "pubmed_pmc":
                    pmc_num = (ldb.findtext("./Link/Id") or "").strip()
                    if src_id and pmc_num:
                        mapping[src_id] = f"PMC{pmc_num}"
    return mapping


def fetch_pmc_fulltext(pmcids):
    texts = {}
    pmc_nums = []
    for p in dict.fromkeys(pmcids):
        if p:
            num = p.upper().replace("PMC", "")
            if num.isdigit():
                pmc_nums.append((f"PMC{num}", num))
    for i in range(0, len(pmc_nums), 25):
        chunk = pmc_nums[i : i + 25]
        cache_path = os.path.join(SCRATCH, f"pmc_fulltext_chunk_{i // 25:02d}.xml")
        if os.path.exists(cache_path) and os.path.getsize(cache_path) > 100:
            with open(cache_path, "rb") as f:
                data = f.read()
        else:
            ids = ",".join(num for _, num in chunk)
            url = (
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
                f"?db=pmc&retmode=xml&id={ids}"
            )
            data = fetch_url(url, delay=1.2)
            with open(cache_path, "wb") as f:
                f.write(data)
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            continue
        for art in root.findall(".//article"):
            pmcid = ""
            for aid in art.findall(".//article-meta/article-id"):
                if aid.attrib.get("pub-id-type") in ("pmc", "pmcid"):
                    val = (aid.text or "").strip()
                    if val:
                        pmcid = val if val.upper().startswith("PMC") else f"PMC{val}"
                        break
            if not pmcid:
                continue
            title = strip_tags(art.find(".//article-meta/title-group/article-title"))
            abs_text = strip_tags(art.find(".//article-meta/abstract"))
            body_elem = art.find("./body")
            body_text = strip_tags(body_elem)
            # Also check sub-article or notes if body is empty
            if not body_text:
                notes = strip_tags(art.find(".//article-meta/notes"))
                sub = strip_tags(art.find(".//sub-article"))
                body_text = " ".join(p for p in [notes, sub] if p)
            # Check for correction/related-article metadata
            rel_dois = [
                ra.attrib.get("{http://www.w3.org/1999/xlink}href", "")
                for ra in art.findall(".//article-meta/related-article")
            ]
            texts[pmcid] = {
                "pmcid": pmcid,
                "title": title,
                "abstract": abs_text,
                "body": body_text,
                "rel_dois": [d for d in rel_dois if d],
                "has_body": len(body_text) > 25,
                "endpoint": f"eutils:efetch db=pmc ({os.path.basename(cache_path)})",
            }
    return texts


def fetch_crossref_for_dois(dois):
    cr_dir = os.path.join(SCRATCH, "crossref")
    os.makedirs(cr_dir, exist_ok=True)
    results = {}
    for doi in dict.fromkeys(d.strip() for d in dois if d and d.strip()):
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", doi)
        cache_path = os.path.join(cr_dir, f"{safe}.json")
        if os.path.exists(cache_path) and os.path.getsize(cache_path) > 50:
            try:
                with open(cache_path, encoding="utf-8") as f:
                    results[doi] = json.load(f)
                continue
            except json.JSONDecodeError:
                pass
        url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}"
        try:
            raw = fetch_url(url, delay=0.2, retries=2)
            obj = json.loads(raw.decode("utf-8"))
            msg = obj.get("message", {})
            slim = {
                "DOI": msg.get("DOI", ""),
                "title": msg.get("title", []),
                "abstract": msg.get("abstract", ""),
                "update-to": msg.get("update-to", []),
                "relation": msg.get("relation", {}),
                "published": msg.get("published", {}),
                "issued": msg.get("issued", {}),
                "URL": msg.get("URL", ""),
                "container-title": msg.get("container-title", []),
            }
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(slim, f, indent=2)
            results[doi] = slim
        except Exception as exc:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump({"error": str(exc), "DOI": doi}, f)
            results[doi] = {"error": str(exc), "DOI": doi}
    return results


def fetch_all():
    part2 = load_slice()
    err_pmids = [extract_med_id(r["Record"]) for _, r in part2]
    print(f"[fetch] Loaded {len(part2)} errata rows, {len(err_pmids)} PMIDs")

    pm_errata = fetch_pubmed_batches(err_pmids, "pubmed_errata")
    print(f"[fetch] PubMed errata fetched: {len(pm_errata)}/{len(err_pmids)}")

    missing_pmc_pmids = [p for p in err_pmids if not pm_errata.get(p, {}).get("pmcid")]
    print(f"[fetch] PubMed XML has PMCIDs for {len(err_pmids) - len(missing_pmc_pmids)}/{len(err_pmids)}; elink check skipped (using PubMed ArticleIdList)")
    elink_pmc = {}

    pmcids = []
    for pmid in err_pmids:
        pmcid = (pm_errata.get(pmid, {}).get("pmcid") or elink_pmc.get(pmid) or "").strip()
        if pmcid:
            pmcids.append(pmcid)
    pmc_texts = fetch_pmc_fulltext(pmcids)
    has_body = sum(1 for v in pmc_texts.values() if v.get("has_body"))
    print(f"[fetch] PMC fulltext fetched: {len(pmc_texts)} ({has_body} with body text)")

    # Target PMIDs from CSV + PubMed ErratumFor
    target_pmids = []
    for _, r in part2:
        t = extract_med_id(r["Related records as indexed"])
        if t:
            target_pmids.append(t)
    for rec in pm_errata.values():
        for t, _ in rec.get("err_for", []):
            target_pmids.append(t)
    pm_targets = fetch_pubmed_batches(target_pmids, "pubmed_targets")
    print(f"[fetch] PubMed target articles fetched: {len(pm_targets)}")

    # Dump merged intermediate JSON for review & classification
    merged = []
    cr_needed = []
    for row_id, r in part2:
        pmid = extract_med_id(r["Record"])
        pm = pm_errata.get(pmid, {})
        pmcid = (pm.get("pmcid") or elink_pmc.get(pmid) or "").strip()
        pmc = pmc_texts.get(pmcid, {}) if pmcid else {}
        t_pmid = extract_med_id(r["Related records as indexed"])
        if not t_pmid and pm.get("err_for"):
            t_pmid = pm["err_for"][0][0]
        tgt = pm_targets.get(t_pmid, {}) if t_pmid else {}
        doi = (r["DOI"] or pm.get("doi") or "").strip()
        has_ft = bool(pmc.get("has_body") or len(pm.get("abstract", "")) > 80)
        if not has_ft and doi:
            cr_needed.append(doi)
        merged.append({
            "source_row_id": row_id,
            "csv": r,
            "pmid": pmid,
            "pmcid": pmcid,
            "doi": doi,
            "target_pmid": t_pmid,
            "pubmed": pm,
            "pmc": pmc,
            "target": tgt,
        })

    print(f"[fetch] Crossref needed (no PMC body & no PubMed abstract >80 chars): {len(cr_needed)}")
    cr_data = fetch_crossref_for_dois(cr_needed)
    cr_ok = sum(1 for v in cr_data.values() if "error" not in v)
    cr_abs = sum(1 for v in cr_data.values() if v.get("abstract"))
    print(f"[fetch] Crossref fetched: {cr_ok}/{len(cr_needed)} OK, {cr_abs} with abstract")

    for item in merged:
        item["crossref"] = cr_data.get(item["doi"], {})

    merged_path = os.path.join(SCRATCH, "merged_records.json")
    with open(merged_path, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2)
    print(f"[fetch] Wrote {merged_path}")

    # Summary stats
    n_pmc_body = sum(1 for m in merged if m["pmc"].get("has_body"))
    n_pm_abs = sum(1 for m in merged if not m["pmc"].get("has_body") and len(m["pubmed"].get("abstract", "")) > 40)
    n_cr_abs = sum(
        1 for m in merged
        if not m["pmc"].get("has_body")
        and len(m["pubmed"].get("abstract", "")) <= 40
        and len(m["crossref"].get("abstract", "")) > 40
    )
    n_meta_only = len(merged) - n_pmc_body - n_pm_abs - n_cr_abs
    print(f"[summary] PMC body={n_pmc_body}, PubMed abs only={n_pm_abs}, Crossref abs only={n_cr_abs}, Metadata only={n_meta_only}")
    maj_meta = [
        m for m in merged
        if not m["pmc"].get("has_body")
        and len(m["pubmed"].get("abstract", "")) <= 40
        and len(m["crossref"].get("abstract", "")) <= 40
        and MAJOR_JOURNALS_RE.search(m["csv"]["Journal"])
    ]
    print(f"[summary] Major-journal rows lacking text: {len(maj_meta)}")


def clean_text(s):
    if not s:
        return ""
    s = re.sub(r"<[^>]+>", " ", s)
    return " ".join(s.split())


def classify_asthma_relevance(title, target_title, target_abs):
    t_low = (target_title or title or "").lower()
    a_low = (target_abs or "").lower()
    if "asthma" in t_low or "wheez" in t_low:
        if any(k in a_low for k in ["mouse", "mice", "murine", "rat ", "in vitro", "airway epithelial cell", "ova-induced", "ovalbumin", "house dust mite"]):
            return "primary_asthma_preclinical"
        if any(k in a_low for k in ["meta-analysis", "systematic review", "cohort", "prevalence", "epidemiol", "cross-sectional", "guideline", "review"]):
            return "primary_asthma_epi_or_review"
        if any(k in a_low for k in ["trial", "randomized", "randomised", "patients", "placebo", "fev1", "exacerbation", "inhaler", "clinical", "children", "adults"]):
            return "primary_asthma_clinical"
        return "primary_asthma_epi_or_review"
    if "asthma" in a_low:
        return "incidental_mention"
    return "non_asthma_false_positive"


def classify_from_text(text, title):
    low = text.lower()
    t_low = (title or "").lower()
    combined = low + " " + t_low

    # Partial retraction / misconduct / fabrication
    if any(k in low for k in ["partial retraction", "retracting the", "retraction of"]):
        return (
            "data_or_statistical_error",
            "substantive_data_or_stats",
            "honest_error_or_reanalysis",
        )
    if any(k in low for k in ["fabricat", "falsif", "scientific misconduct", "research misconduct"]):
        return (
            "data_fabrication_or_falsification",
            "substantive_data_or_stats",
            "proven_misconduct_or_fraud",
        )

    # Check authorship/affiliation FIRST when text is purely about names/affiliations/ORCID/acknowledgments
    auth_hits = any(
        k in low
        for k in [
            "author name", "authors' name", "author list", "affiliat", "orcid",
            "surname", "first name", "last name", "corresponding author", "co-author",
            "omitted from the author", "added to the author", "spelling of",
            "incorrectly spelled", "misspelled", "contribution", "acknowledg",
            "author's name", "authors’ name", "name was incorrectly", "should read",
            "was listed as", "listed incorrectly", "order of authors", "middle initial",
            "degree", "email address", "present address",
        ]
    )
    data_hits = any(
        k in low
        for k in [
            "p-value", "p value", "p =", "p<", "p >", "confidence interval", "95% ci",
            "odds ratio", "hazard ratio", "relative risk", "sample size", "n =", "n=",
            "mean ", "median ", "standard deviation", "correlation", "reversed",
            "incorrectly calculated", "miscalculat", "statistical", "percentage",
            "values in table", "data in table", "should be", "instead of", "replaced with",
            "cohort", "numbers of patients", "results were", "erroneously given",
            "table 1", "table 2", "table 3", "table 4", "table 5", "table s",
            "additional file", "supplementary table", "supplemental table",
        ]
    )
    # Narrow data_hits when it's just minor numbers like zip code/grant/page/author index
    only_minor_nums = (
        ("grant" in low or "funding" in low or "affiliat" in low or "address" in low or "orcid" in low or "zip" in low or "doi" in low)
        and not any(k in low for k in ["p-value", "p value", "95% ci", "confidence interval", "odds ratio", "sample size", "reversed", "correlation", "statistical", "numbers of patients", "table 1", "table 2", "table 3", "table 4", "table 5"])
    )
    fig_hits = any(
        k in combined
        for k in [
            "figure ", "fig.", "fig ", "figs", "image", "panel", "duplicated", "duplication",
            "swapped", "mislabel", "graph", "chart", "plot", "western blot", "micrograph",
            "diagram", "flow chart", "flowchart", "legend", "caption",
        ]
    )
    methods_coi_hits = any(
        k in low
        for k in [
            "dosage", "dose ", "μg", "mg ", "dosing", "drug ", "medication",
            "conflict of interest", "competing interest", "financial disclosure",
            "disclosure", "funding", "supported by", "grant number", "ethics",
            "institutional review board", "irb", "informed consent", "protocol",
            "clinical trial", "registration number", "inclusion criteria", "exclusion criteria",
            "methods section", "methodology",
        ]
    )

    if data_hits and not only_minor_nums and any(
        k in low
        for k in [
            "p-value", "p value", "p<", "confidence interval", "95% ci", "odds ratio",
            "hazard ratio", "relative risk", "sample size", "reversed", "correlation",
            "miscalculat", "statistical", "erroneously given", "numbers of patients",
            "table 1", "table 2", "table 3", "table 4", "table 5", "values for",
            "percentage", "incorrectly calculated", "wrong value",
        ]
    ):
        return ("data_or_statistical_error", "substantive_data_or_stats", "honest_error_or_reanalysis")

    if fig_hits and any(
        k in low
        for k in [
            "duplicat", "swapped", "replaced", "wrong figure", "incorrect figure",
            "corrected figure", "missing", "reversed", "error in figure", "error in fig",
            "panel", "updated fig", "revised fig", "incorrect image", "figure 1",
            "figure 2", "figure 3", "figure 4", "figure 5", "fig 1", "fig 2", "fig 3", "fig 4",
            "fig. 1", "fig. 2", "fig. 3", "fig. 4", "fig. 5", "correction to figure",
            "legend", "mislabel",
        ]
    ):
        return ("figure_or_image_error", "substantive_figure_or_image", "honest_error_or_reanalysis")

    if methods_coi_hits and any(
        k in low
        for k in [
            "competing interest", "conflict of interest", "disclosure", "funding",
            "grant ", "dosage", "dose ", "irb", "ethics", "informed consent",
            "ethics approval", "supported by", "financial",
        ]
    ):
        # Pure funding/grant acknowledgment number typos vs COI/dosing/IRB
        is_minor_grant = ("grant" in low or "funding" in low or "supported by" in low) and not any(
            k in low for k in ["conflict", "competing", "disclosure", "dosage", "dose ", "irb", "ethics", "consent"]
        )
        if is_minor_grant:
            return ("methods_or_drug_or_coi", "substantive_methods_or_drug_or_coi", "administrative_or_unclear")
        return ("methods_or_drug_or_coi", "substantive_methods_or_drug_or_coi", "honest_error_or_reanalysis")

    if auth_hits:
        return ("authorship_or_affiliation", "minor_authorship_or_affiliation", "administrative_or_unclear")

    if fig_hits:
        return ("figure_or_image_error", "substantive_figure_or_image", "honest_error_or_reanalysis")

    if any(k in low for k in ["typo", "typograph", "spelling", "grammar", "reference", "formatting", "punctuation", "capitaliz", "title", "production error", "typesetting", "publisher", "duplicate publication"]):
        return ("typo_or_formatting", "minor_typo_or_formatting", "administrative_or_unclear")

    return ("typo_or_formatting", "minor_typo_or_formatting", "administrative_or_unclear")


def make_evidence_summary(text, severity, title):
    snippet = clean_text(text)
    if len(snippet) > 420:
        snippet = snippet[:417].rstrip() + "..."
    conclusion_note = ""
    low = text.lower()
    if any(k in low for k in ["conclusion", "conclusions", "not affect", "do not alter", "unchanged", "remain valid", "remains valid", "not affected", "did not change"]):
        if any(k in low for k in ["not affect", "do not alter", "unchanged", "remain valid", "remains valid", "not affected", "did not change", "no impact"]):
            conclusion_note = " Conclusions stated as unaffected."
        elif "retract" in low:
            conclusion_note = " Affected subgroup conclusions/statements withdrawn."
    elif "retract" in low:
        conclusion_note = " Partial retraction issued."
    return f"{snippet}{conclusion_note}"


def ordinary_benchmark(severity, reason):
    if severity == "minor_authorship_or_affiliation":
        return "Ordinary authorship, name-spelling, affiliation, or contributor-list correction; no scientific claim affected."
    if severity == "minor_typo_or_formatting":
        return "Ordinary copyediting, typesetting, reference, or formatting correction; no scientific claim affected."
    if severity == "substantive_figure_or_image":
        return "Figure/table/image correction; requires panel-level check to distinguish production/assembly mistake from data-integrity issue."
    if severity == "substantive_methods_or_drug_or_coi":
        return "Methods, dosing, COI disclosure, funding, or ethics/IRB correction; transparency or clinical-detail fix rather than data fabrication unless specified."
    if severity == "substantive_data_or_stats":
        return "Substantive numeric, statistical, or data correction; compare against honest analytical error vs. institutional misconduct findings."
    return "Erratum text unavailable via public APIs; cannot distinguish routine typo from substantive correction without full text."


def build_csv():
    merged_path = os.path.join(SCRATCH, "merged_records.json")
    with open(merged_path, encoding="utf-8") as f:
        merged = json.load(f)

    overrides = {}
    if os.path.exists(OVERRIDES_JSON):
        with open(OVERRIDES_JSON, encoding="utf-8") as f:
            overrides = json.load(f)

    out_rows = []
    for m in merged:
        rid = str(m["source_row_id"])
        r = m["csv"]
        pm = m["pubmed"]
        pmc = m["pmc"]
        tgt = m["target"]
        cr = m["crossref"]
        pmid = m["pmid"]
        pmcid = m["pmcid"]
        doi = m["doi"]
        t_pmid = m["target_pmid"]
        t_doi = tgt.get("doi", "")
        t_url = f"https://pubmed.ncbi.nlm.nih.gov/{t_pmid}/" if t_pmid else ""
        notice_date = pm.get("pubdate", "") or r["Year"]
        title = clean_text(pm.get("title") or r["Title"])
        journal = pm.get("journal") or r["Journal"]
        asthma_rel = classify_asthma_relevance(title, tgt.get("title", ""), tgt.get("abstract", ""))

        # Base text source
        pmc_body = clean_text(pmc.get("body", ""))
        pm_abs = clean_text(pm.get("abstract", ""))
        cr_abs = clean_text(cr.get("abstract", ""))

        if rid in overrides:
            ov = overrides[rid]
            disposition = ov["disposition"]
            reason = ov["reason_category"]
            severity = ov["severity_tier"]
            anom = ov["anomaly_vs_misconduct"]
            ev_loc = ov["evidence_locator"]
            ev_sum = ov["evidence_summary"]
            bench = ov["ordinary_explanation_benchmark"]
            caveats = ov["caveats_or_access_limit"]
            endpoint = ov["query_or_source_endpoint"]
        elif not t_pmid:
            # Unlinked erratum (row 535)
            disposition = "unlinked_erratum"
            text = pmc_body or pm_abs or cr_abs
            if text:
                reason, severity, anom = classify_from_text(text, title)
                ev_loc = f"PMID:{pmid}" + (f"; {pmcid}" if pmcid else "") + (f"; DOI:{doi}" if doi else "")
                ev_sum = f"No target PMID indexed in Europe PMC or PubMed CommentsCorrectionsList. Notice text: {make_evidence_summary(text, severity, title)}"
                caveats = "Missing linked ErratumFor target ID in source index and PubMed XML."
            else:
                reason = "unspecified_or_paywalled"
                severity = "text_unavailable_unresolved"
                anom = "administrative_or_unclear"
                ev_loc = f"PMID:{pmid}" + (f"; DOI:{doi}" if doi else "")
                ev_sum = f"Unlinked erratum (no target PMID/DOI in Europe PMC 'Related records as indexed' or PubMed CommentsCorrectionsList). Title: {title}"
                caveats = "Unlinked in index and full corrigendum text unavailable via PubMed/PMC/Crossref."
            bench = ordinary_benchmark(severity, reason)
            endpoint = "eutils:efetch db=pubmed; api.crossref.org"
        elif pmc_body:
            disposition = "verified_erratum_fulltext"
            reason, severity, anom = classify_from_text(pmc_body, title)
            ev_loc = f"{pmcid} full-text XML body; PMID:{pmid}" + (f"; DOI:{doi}" if doi else "")
            ev_sum = make_evidence_summary(pmc_body, severity, title)
            bench = ordinary_benchmark(severity, reason)
            caveats = "None; full erratum body text retrieved from PMC E-utilities XML."
            endpoint = pmc.get("endpoint", "eutils:efetch db=pmc")
        elif len(pm_abs) > 40:
            disposition = "verified_erratum_fulltext"
            reason, severity, anom = classify_from_text(pm_abs, title)
            ev_loc = f"PMID:{pmid} PubMed abstract" + (f"; DOI:{doi}" if doi else "")
            ev_sum = make_evidence_summary(pm_abs, severity, title)
            bench = ordinary_benchmark(severity, reason)
            caveats = "Full notice text taken from PubMed abstract field; PMC full body unavailable."
            endpoint = pm.get("endpoint", "eutils:efetch db=pubmed")
        elif len(cr_abs) > 40:
            disposition = "verified_erratum_fulltext"
            reason, severity, anom = classify_from_text(cr_abs, title)
            ev_loc = f"Crossref abstract for DOI:{doi}; PMID:{pmid}"
            ev_sum = make_evidence_summary(cr_abs, severity, title)
            bench = ordinary_benchmark(severity, reason)
            caveats = "Full notice text taken from Crossref abstract field; no PMC body or PubMed abstract."
            endpoint = f"https://api.crossref.org/works/{doi}"
        else:
            # Metadata only — check if title itself indicates substantive category or paywalled
            is_maj = bool(MAJOR_JOURNALS_RE.search(journal))
            disposition = "paywalled_erratum_text_unavailable" if is_maj or doi else "verified_erratum_metadata_only"
            t_low = title.lower()
            if any(k in t_low for k in ["correction to figure", "correction to table", "corrigendum to figure"]):
                reason = "figure_or_image_error"
                severity = "substantive_figure_or_image"
                anom = "administrative_or_unclear"
                ev_sum = f"Title indicates figure/table correction ({title}); full text not available via PubMed/PMC/Crossref."
            else:
                reason = "unspecified_or_paywalled"
                severity = "text_unavailable_unresolved"
                anom = "administrative_or_unclear"
                ev_sum = f"Metadata-only erratum record ({title}); target PMID:{t_pmid}" + (f" (DOI:{t_doi})" if t_doi else "") + ". Full erratum text not exposed in PubMed abstract, PMC OA XML, or Crossref abstract."
            ev_loc = f"PMID:{pmid}" + (f"; {pmcid} (front-only XML)" if pmcid else "") + (f"; DOI:{doi}" if doi else "")
            bench = ordinary_benchmark(severity, reason)
            caveats = "Publisher erratum text unavailable via PubMed/PMC OA XML/Crossref APIs; requires direct publisher access."
            endpoint = f"eutils:efetch db=pubmed" + (f"; api.crossref.org/works/{doi}" if doi else "")

        out_rows.append({
            "source_row_id": rid,
            "source_file": SOURCE_FILE_LABEL,
            "index_status": r["Index status"],
            "match_field": r["Match"],
            "year": r["Year"],
            "title": title,
            "journal": journal,
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "record_url": r["Record"],
            "linked_notice_or_target_id": f"MED:{t_pmid}" if t_pmid else "",
            "linked_notice_or_target_doi": t_doi,
            "linked_notice_or_target_url": t_url,
            "notice_date": notice_date,
            "disposition": disposition,
            "reason_category": reason,
            "severity_tier": severity,
            "asthma_relevance": asthma_rel,
            "anomaly_vs_misconduct": anom,
            "evidence_locator": ev_loc,
            "evidence_summary": ev_sum,
            "ordinary_explanation_benchmark": bench,
            "caveats_or_access_limit": caveats,
            "checked_date": CHECKED_DATE,
            "query_or_source_endpoint": endpoint,
        })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"[build] Wrote {len(out_rows)} rows to {OUT_CSV}")
    print("[build] Dispositions:", dict(Counter(x["disposition"] for x in out_rows)))
    print("[build] Severity:", dict(Counter(x["severity_tier"] for x in out_rows)))
    print("[build] Reason:", dict(Counter(x["reason_category"] for x in out_rows)))
    print("[build] Asthma relevance:", dict(Counter(x["asthma_relevance"] for x in out_rows)))
    print("[build] Anomaly vs misconduct:", dict(Counter(x["anomaly_vs_misconduct"] for x in out_rows)))


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch_all()
    elif "--build" in sys.argv:
        build_csv()
    else:
        fetch_all()
        build_csv()
