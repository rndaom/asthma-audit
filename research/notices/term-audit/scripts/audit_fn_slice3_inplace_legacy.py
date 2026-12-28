#!/usr/bin/env python3
"""INITIAL-RETRIEVAL: Audit term-audit FN Slice 3 (Probe E 30 + Probe F 34 = 64 rows).

Reads research/notices/term-audit/scratch/slice3/ cached PubMed/PMC XMLs and
research/notices/term-audit/scratch/primary_recheck/hooker_comparison.json and writes:
  research/notices/term-audit/term_audit_fn_slice3.csv (64 rows, 22 cols)
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "term-audit"
RAW_DIR = OUT_DIR / "scratch" / "slice3"
OUT_CSV = OUT_DIR / "term_audit_fn_slice3.csv"
CHECKED_DATE = "2026-12-28"

FIELDS = [
    "source",
    "record_id",
    "doi",
    "pmcid",
    "year",
    "language",
    "pub_types",
    "title",
    "matched_probes",
    "audit_disposition",
    "primary_publication_status",
    "algorithm_status",
    "notice_subtype",
    "asthma_relevance",
    "target_or_related_id",
    "target_or_related_doi",
    "evidence_url",
    "evidence_locator",
    "concise_summary",
    "access_status_detail",
    "access_limit_detail",
    "checked_date",
]

ALLOWED_DISP = {
    "confirmed_fn_genuine_notice",
    "confirmed_fn_article_side_relation",
    "confirmed_fn_republication_or_update",
    "not_a_notice_false_alarm",
    "unknown_or_access_limited",
}

COCHRANE_UPDATES = {
    "12076378",
    "12917881",
    "14583955",
    "15266435",
    "16625527",
    "17054154",
}
GUIDELINE_ADDENDA = {"14531176", "33728628", "8115920"}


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


def load_med_xml():
    out = {}
    p = RAW_DIR / "med_efetch.xml"
    if not p.exists():
        return out
    for art in ET.parse(p).getroot().findall(".//PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID", "")
        t_el = art.find(".//ArticleTitle")
        title = cws("".join(t_el.itertext())) if t_el is not None else ""
        ptypes = [pt.text for pt in art.findall(".//PublicationTypeList/PublicationType") if pt.text]
        ccs = [
            {"type": c.get("RefType", ""), "pmid": c.findtext("PMID", ""), "ref": c.findtext("RefSource", "")}
            for c in art.findall(".//CommentsCorrectionsList/CommentsCorrections")
        ]
        out[pmid] = {"title": title, "ptypes": ptypes, "ccs": ccs}
    return out


def main():
    sl = json.loads((RAW_DIR / "slice3_input.json").read_text(encoding="utf-8"))
    assert len(sl) == 64, len(sl)
    med_map = load_med_xml()

    out_rows = []
    for r in sl:
        src = r["source"]
        rid = r["record_id"]
        doi = norm_doi(r.get("doi", ""))
        pmcid = (r.get("pmcid") or "").strip().upper()
        year = (r.get("year") or "").strip()
        lang = (r.get("language") or "").strip()
        probes = r.get("probes", "")
        title = cws(r.get("title", ""))
        pub_types = r.get("pub_types", "")

        target_id = ""
        target_doi = ""
        ev_url = ""
        ev_loc = ""
        summary = ""
        acc_status = "not_applicable_metadata_sufficient"
        acc_lim = ""
        sub = "not_a_notice"
        rel = "direct_asthma"

        if src == "PMC" and rid == "PMC13535025":
            disp = "confirmed_fn_genuine_notice"
            prim_status = "publisher_note_replacing_prior_eoc"
            alg_status = "missed_by_screen_v1_title_publishers_note_and_article_type_other"
            sub = "publisher_note"
            rel = "direct_asthma"
            target_doi = "10.1177/2050312120925344"
            ev_url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC13535025/"
            ev_loc = "PMC13535025 | body (replaces May 18, 2026 EoC)"
            summary = "Aug 28, 2026 Publisher's note + Corrigendum (PHOI ack only) replacing May 18, 2026 EoC; data-reuse concern inconclusive."
            acc_status = "recovered_pmc_xml"
        elif src == "MED" and rid in COCHRANE_UPDATES:
            inf = med_map.get(rid, {})
            title = inf.get("title") or title
            pub_types = "; ".join(inf.get("ptypes", [])) or pub_types
            for cc in inf.get("ccs", []):
                if cc["type"] in ("UpdateIn", "UpdateOf"):
                    target_id = cc["pmid"]
                    target_doi = extract_doi(cc["ref"])
                    break
            disp = "confirmed_fn_republication_or_update"
            prim_status = "updated_or_superseded_cochrane_review"
            alg_status = "not_flagged_by_screen_v1_expected_update_version"
            sub = "update_or_version"
            rel = "direct_asthma"
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
            ev_loc = f"PubMed XML PMID {rid} | CommentsCorrectionsList"
            summary = "Cochrane Database of Systematic Reviews version update (UpdateOf/UpdateIn); not a retraction or error notice."
        elif src == "MED" and rid in GUIDELINE_ADDENDA:
            inf = med_map.get(rid, {})
            title = inf.get("title") or title
            pub_types = "; ".join(inf.get("ptypes", [])) or pub_types
            disp = "confirmed_fn_republication_or_update"
            prim_status = "clinical_guideline_or_consensus_addendum"
            alg_status = "not_flagged_by_screen_v1_expected_addendum"
            sub = "guideline_addendum"
            rel = "direct_asthma"
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
            ev_loc = f"PubMed XML PMID {rid}"
            summary = "Clinical guideline or consensus statement addendum on asthma management; not an erratum or retraction."
        elif src == "PAT":
            disp = "not_a_notice_false_alarm"
            prim_status = "patent_non_notice"
            alg_status = "correctly_not_flagged_by_screen_v1"
            sub = "patent_or_non_notice"
            rel = "adjacent_respiratory_or_allergy"
            ev_url = f"https://europepmc.org/article/PAT/{rid}"
            ev_loc = f"PAT:{rid} title"
            summary = "Patent record for MDI spacer device and cleaning brush; not an editorial notice."
        else:
            inf = med_map.get(rid, {})
            title = inf.get("title") or title
            pub_types = "; ".join(inf.get("ptypes", [])) or pub_types
            disp = "not_a_notice_false_alarm"
            prim_status = "ordinary_article_or_commentary"
            alg_status = "correctly_not_flagged_by_screen_v1"
            sub = "not_a_notice"
            ev_url = f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
            ev_loc = f"PubMed XML PMID {rid}"
            tlow = title.lower()
            if rid in ("8919208", "22785089", "32745556", "32791025"):
                rel = "adjacent_respiratory_or_allergy"
            elif rid == "8932561":
                rel = "incidental_mention"
            if "editorial:" in tlow:
                summary = "Ordinary historical editorial title ('Editorial: ...'); not an erratum, retraction, or publisher note."
            elif "note on" in tlow:
                summary = "Ordinary historical clinical note or commentary ('A note on ...'); not an editorial notice."
            elif "correct use" in tlow or "correct treatment" in tlow:
                summary = "Clinical guidance phrasing ('correct use' / 'correct treatment'); not a publication correction."
            elif "withdrawal" in tlow:
                summary = "Clinical corticosteroid/steroid withdrawal topic; not an article withdrawal notice."
            elif "clarif" in tlow:
                summary = "Clinical/commentary use of 'clarification'/'clarified'; not a formal editorial correction notice."
            else:
                summary = "Ordinary article, letter, or guideline update mentioning addendum/removed/amendment; not a notice."

        assert disp in ALLOWED_DISP, disp
        assert len(summary) <= 160, (rid, len(summary), summary)

        out_rows.append(
            {
                "source": src,
                "record_id": rid,
                "doi": doi,
                "pmcid": pmcid,
                "year": year,
                "language": lang,
                "pub_types": pub_types,
                "title": title,
                "matched_probes": probes,
                "audit_disposition": disp,
                "primary_publication_status": prim_status,
                "algorithm_status": alg_status,
                "notice_subtype": sub,
                "asthma_relevance": rel,
                "target_or_related_id": target_id,
                "target_or_related_doi": target_doi,
                "evidence_url": ev_url,
                "evidence_locator": ev_loc,
                "concise_summary": summary,
                "access_status_detail": acc_status,
                "access_limit_detail": acc_lim,
                "checked_date": CHECKED_DATE,
            }
        )

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows -> {OUT_CSV.relative_to(REPO_ROOT)}")
    print("audit_disposition:", dict(Counter(r["audit_disposition"] for r in out_rows)))
    print("notice_subtype:", dict(Counter(r["notice_subtype"] for r in out_rows)))
    print("Max summary len:", max(len(r["concise_summary"]) for r in out_rows))


if __name__ == "__main__":
    main()
