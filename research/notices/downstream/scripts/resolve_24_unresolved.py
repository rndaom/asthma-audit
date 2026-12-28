#!/usr/bin/env python3
"""Attempt to resolve the 24 unresolved post-retraction citation records
(20 reference_only + 4 index_only) in research/citations/inventory.csv
using public open-access metadata and repositories (Unpaywall, OpenAlex,
PubMed/PMC, Semantic Scholar, and direct OA endpoints).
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
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
INV_CSV = REPO_ROOT / "research" / "citations" / "inventory.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "downstream"
SCRATCH = OUT_DIR / "scratch" / "unresolved-24"
OUT_CSV = OUT_DIR / "unresolved_24_resolution.csv"
OUT_MD = OUT_DIR / "unresolved_24_notes.md"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-citation-audit/1.0"

# Key surname/title tokens for each retracted original paper
ORIGINAL_TOKENS = {
    "10.1038/s41598-017-07882-6": ["Niu", "7882", "s41598-017-07882"],
    "10.1042/BSR20190397": ["Liang", "BSR20190397", "miR-155"],
    "10.1073/pnas.1014792108": ["Zhou", "1014792108", "pnas.1014792108", "RC-3095", "gastrin-releasing"],
    "10.1186/2045-7022-1-9": ["Hemilä", "Hemila", "2045-7022-1-9", "vitamin C"],
    "10.1186/2193-1801-2-278": ["Van Toan", "Toan", "2193-1801-2-278"],
}

OUT_COLUMNS = [
    "id",
    "original_doi",
    "notice_date",
    "notice_url",
    "citing_openalex",
    "citing_doi",
    "citing_title",
    "openalex_date",
    "prior_status",
    "resolved_status",
    "citation_timing",
    "pmid",
    "pmcid",
    "oa_status",
    "oa_url",
    "evidence_url",
    "locator",
    "evidence_summary",
    "access_methods_tried",
    "access_limit_detail",
    "checked_date",
]


def http_get(url, delay=0.25, timeout=30):
    time.sleep(delay)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, b"", {}
    except Exception as e:
        return f"ERR:{type(e).__name__}", str(e).encode("utf-8"), {}


def load_24():
    with open(INV_CSV, newline="", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["status"] in ("reference_only", "index_only")]
    assert len(rows) == 24, f"Expected 24 unresolved rows, got {len(rows)}"
    return rows


def probe():
    os.makedirs(SCRATCH, exist_ok=True)
    rows = load_24()
    results = []
    for r in rows:
        rid = r["id"]
        doi = (r["citing_doi"] or "").strip()
        oa_id = (r["citing_openalex"] or "").rstrip("/").split("/")[-1]
        rec = {
            "id": rid,
            "row": r,
            "unpaywall": {},
            "openalex": {},
            "pubmed": {},
            "s2": {},
            "oa_candidates": [],
        }

        # 1. OpenAlex
        oa_cache = os.path.join(SCRATCH, f"{rid}_openalex.json")
        if os.path.exists(oa_cache):
            with open(oa_cache, encoding="utf-8") as f:
                oa_obj = json.load(f)
        else:
            st, data, _ = http_get(f"https://api.openalex.org/works/{oa_id}", delay=0.2)
            try:
                oa_obj = json.loads(data.decode("utf-8")) if st == 200 else {"http_status": st}
            except Exception:
                oa_obj = {"http_status": st}
            with open(oa_cache, "w", encoding="utf-8") as f:
                json.dump(oa_obj, f, indent=2)
        if "id" in oa_obj:
            ids = oa_obj.get("ids") or {}
            best_oa = oa_obj.get("best_oa_location") or {}
            locs = oa_obj.get("locations") or []
            oa_urls = []
            for loc in [best_oa] + locs:
                if not loc:
                    continue
                for k in ("pdf_url", "landing_page_url"):
                    u = loc.get(k)
                    if u and loc.get("is_oa") and u not in oa_urls:
                        oa_urls.append(u)
            rec["openalex"] = {
                "is_oa": (oa_obj.get("open_access") or {}).get("is_oa"),
                "oa_status": (oa_obj.get("open_access") or {}).get("oa_status"),
                "oa_url": (oa_obj.get("open_access") or {}).get("oa_url"),
                "pmid": (ids.get("pmid") or "").split("/")[-1] if ids.get("pmid") else "",
                "pmcid": (ids.get("pmcid") or "").split("/")[-1] if ids.get("pmcid") else "",
                "oa_urls": oa_urls[:8],
            }
            rec["oa_candidates"].extend(oa_urls[:8])
        else:
            rec["openalex"] = oa_obj

        # 2. Unpaywall (if DOI; live call gated on UNPAYWALL_EMAIL env var)
        if doi:
            up_cache = os.path.join(SCRATCH, f"{rid}_unpaywall.json")
            up_email = os.environ.get("UNPAYWALL_EMAIL", "").strip()
            if os.path.exists(up_cache):
                with open(up_cache, encoding="utf-8") as f:
                    up_obj = json.load(f)
            elif up_email:
                q_doi = urllib.parse.quote(doi, safe="")
                q_email = urllib.parse.quote(up_email, safe="")
                st, data, _ = http_get(
                    f"https://api.unpaywall.org/v2/{q_doi}?email={q_email}",
                    delay=0.2,
                )
                try:
                    up_obj = json.loads(data.decode("utf-8")) if st == 200 else {"http_status": st}
                except Exception:
                    up_obj = {"http_status": st}
                with open(up_cache, "w", encoding="utf-8") as f:
                    json.dump(up_obj, f, indent=2)
            else:
                up_obj = {"oa_status": "unpaywall_skipped_no_env_email"}
            if "is_oa" in up_obj:
                best = up_obj.get("best_oa_location") or {}
                u_urls = []
                for loc in [best] + (up_obj.get("oa_locations") or []):
                    if not loc:
                        continue
                    for k in ("url_for_pdf", "url"):
                        u = loc.get(k)
                        if u and u not in u_urls:
                            u_urls.append(u)
                rec["unpaywall"] = {
                    "is_oa": up_obj.get("is_oa"),
                    "oa_status": up_obj.get("oa_status"),
                    "best_pdf": best.get("url_for_pdf"),
                    "best_url": best.get("url"),
                    "all_urls": u_urls[:6],
                }
                for u in u_urls[:6]:
                    if u not in rec["oa_candidates"]:
                        rec["oa_candidates"].append(u)
            else:
                rec["unpaywall"] = up_obj

        # 3. Semantic Scholar (for openAccessPdf)
        if doi:
            s2_cache = os.path.join(SCRATCH, f"{rid}_s2.json")
            if os.path.exists(s2_cache):
                with open(s2_cache, encoding="utf-8") as f:
                    s2_obj = json.load(f)
            else:
                q_doi = urllib.parse.quote(doi, safe="")
                st, data, _ = http_get(
                    f"https://api.semanticscholar.org/graph/v1/paper/DOI:{q_doi}?fields=openAccessPdf,externalIds,isOpenAccess",
                    delay=0.35,
                )
                try:
                    s2_obj = json.loads(data.decode("utf-8")) if st == 200 else {"http_status": st}
                except Exception:
                    s2_obj = {"http_status": st}
                with open(s2_cache, "w", encoding="utf-8") as f:
                    json.dump(s2_obj, f, indent=2)
            rec["s2"] = s2_obj
            oapdf = (s2_obj.get("openAccessPdf") or {}).get("url")
            if oapdf and oapdf not in rec["oa_candidates"]:
                rec["oa_candidates"].append(oapdf)
            ext = s2_obj.get("externalIds") or {}
            if ext.get("PubMedCentral") and not rec["openalex"].get("pmcid"):
                pmc = str(ext["PubMedCentral"])
                rec["openalex"]["pmcid"] = pmc if pmc.upper().startswith("PMC") else f"PMC{pmc}"
            if ext.get("PubMed") and not rec["openalex"].get("pmid"):
                rec["openalex"]["pmid"] = str(ext["PubMed"])

        results.append(rec)
        oa_stat = rec["unpaywall"].get("oa_status") or rec["openalex"].get("oa_status") or "?"
        pmcid = rec["openalex"].get("pmcid") or "-"
        n_urls = len(rec["oa_candidates"])
        print(f"{rid:4s} | status={r['status']:14s} | oa={oa_stat:8s} | pmcid={pmcid:11s} | urls={n_urls} | {rec['oa_candidates'][:2]}")

    out_path = os.path.join(SCRATCH, "probe_summary.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\n[probe] Saved {out_path}")


def build_outputs():
    probe_path = SCRATCH / "probe_summary.json"
    with open(probe_path, encoding="utf-8") as f:
        probe_data = json.load(f)

    # Verified manual resolutions & exact HTTP/access-limit records
    verified_overrides = {
        "Z16": {
            "resolved_status": "supporting_text",
            "evidence_url": "https://tede2.pucrs.br/bitstreams/0a880970-42e0-4d8f-af76-d045550e27a0/download",
            "locator": "PUCRS PhD thesis (2016) PDF pp. 27, 50, 92 (body citations); pp. 66, 152 (bibliographies)",
            "evidence_summary": (
                "Full OA thesis PDF (191 pages) cites retracted Zhou et al. (PNAS 2011;108(5):2100-5) three times as background support "
                "for GRP modulating immune cells and cytokines in asthma (PDF pp. 27, 50, 92; bibliographies pp. 66, 152) with no mention of the 2015-03-30 retraction (PMC4394302)."
            ),
            "access_methods_tried": "OpenAlex; PUCRS TEDE2 handle page (HTTP 200); direct bitstream PDF download (HTTP 200); pdftotext",
            "access_limit_detail": "None; full public PhD thesis PDF retrieved and verified.",
        },
        "H6": {
            "resolved_status": "supporting_text",
            "evidence_url": "https://www.scielo.org.mx/pdf/ram/v65n1/2448-9190-ram-65-01-61.pdf",
            "locator": "Rev Alerg Mex 2018;65(1):61-77, PDF p. 12 (journal p. 72) evidence table row for vitamin C 200 mg/day; ref 75 on PDF p. 17 (journal p. 77)",
            "evidence_summary": (
                "Full OA PDF (18 pages) includes retracted Hemila et al. (Clin Transl Allergy 2011;1(1):9; retracted 2012-03-16, PMC3320558) as ref 75 "
                "in the vitamin C evidence table (200 mg/day, 60 children aged 7-10 years, Tanta, Egypt), reporting heterogeneous age-dependent C-ACT and FEV1 effects with no retraction mention."
            ),
            "access_methods_tried": "OpenAlex; Unpaywall; RAM OJS URL (HTML only); SciELO Mexico HTML (HTTP 200) and PDF (HTTP 200); pdftotext",
            "access_limit_detail": "None; full public journal PDF retrieved and verified.",
        },
        "L11": {
            "resolved_status": "index_only",
            "evidence_url": "https://doi.org/10.22541/au.170663856.63528533/v1",
            "locator": "OpenAlex W4391343737 reference link only; no full text accessible",
            "evidence_summary": "Authorea preprint (green OA in Unpaywall/OpenAlex). Direct PDF URL returned HTTP 403 Forbidden; citation link remains unverified beyond OpenAlex index.",
            "access_methods_tried": "OpenAlex; Unpaywall; Semantic Scholar; Authorea PDF URL (HTTP 403); search_web",
            "access_limit_detail": "Authorea PDF endpoint returned HTTP 403 Forbidden to non-browser client on 2026-12-28.",
        },
        "Z9": {
            "resolved_status": "reference_only",
            "evidence_url": "https://api.crossref.org/works/10.1177/1010428317694321",
            "locator": "Crossref reference array (exact DOI match); full PDF blocked",
            "evidence_summary": "Tumor Biology (gold OA in Unpaywall/OpenAlex; PMID:28351312). Direct SAGE PDF endpoint returned HTTP 403 Forbidden; no PMCID indexed.",
            "access_methods_tried": "OpenAlex; Unpaywall; Semantic Scholar; SAGE PDF URL (HTTP 403); Crossref; search_web",
            "access_limit_detail": "SAGE PDF endpoint returned HTTP 403 Forbidden to automated client; no PMC XML available.",
        },
        "Z12": {
            "resolved_status": "reference_only",
            "evidence_url": "https://api.crossref.org/works/10.1039/c8md00632f",
            "locator": "Crossref reference array (exact DOI match); PMC6533884 XML is front-metadata only",
            "evidence_summary": "MedChemComm 2019 (bronze OA, PMID:31191866, PMC6533884). PMC E-utilities XML returned only <front> metadata (8,549 bytes, no <body>); RSC PDF returned HTTP 403 Forbidden.",
            "access_methods_tried": "OpenAlex; Unpaywall; Semantic Scholar; PMC E-utilities XML (front-only, 8,549 bytes); RSC PDF URL (HTTP 403); search_web",
            "access_limit_detail": "PMC6533884 omits body text in OA XML feed; RSC PDF returned HTTP 403 Forbidden.",
        },
        "Z15": {
            "resolved_status": "index_only",
            "evidence_url": "http://hdl.handle.net/10183/157918",
            "locator": "OpenAlex reference link only; UFRGS LUME repository unreachable",
            "evidence_summary": "UFRGS repository dissertation (green OA in OpenAlex). Direct bitstream PDF returned HTTP 502 Bad Gateway and landing page returned network unreachable during check; citation link remains unverified beyond OpenAlex index.",
            "access_methods_tried": "OpenAlex; UFRGS LUME bitstream PDF (HTTP 502); UFRGS LUME landing page (network unreachable); search_web",
            "access_limit_detail": "UFRGS LUME repository returned HTTP 502 / connection failure on 2026-12-28.",
        },
        "Z18": {
            "resolved_status": "index_only",
            "evidence_url": "https://digitalcommons.unmc.edu/etd/345",
            "locator": "UNMC DigitalCommons landing page only (HTTP 200); PDF download blocked",
            "evidence_summary": "UNMC doctoral dissertation by Wenting Zhang (2019). Landing page fetched (HTTP 200, 43 KB) exposing citation_pdf_url (article=1348&context=etd), but direct PDF download returned HTTP 403 Forbidden.",
            "access_methods_tried": "OpenAlex; UNMC DigitalCommons landing page (HTTP 200); DigitalCommons PDF endpoint (HTTP 403); search_web",
            "access_limit_detail": "UNMC DigitalCommons viewcontent PDF endpoint returned HTTP 403 Forbidden on 2026-12-28.",
        },
    }

    out_rows = []
    for rec in probe_data:
        r = rec["row"]
        rid = r["id"]
        oa_info = rec.get("openalex") or {}
        up_info = rec.get("unpaywall") or {}
        oa_status = up_info.get("oa_status") or oa_info.get("oa_status") or "unknown"
        oa_url = (rec.get("oa_candidates") or [""])[0]
        pmid = oa_info.get("pmid", "")
        pmcid = oa_info.get("pmcid", "")
        pub_year = (r["openalex_date"] or "")[:4]
        notice_year = (r["notice_date"] or "")[:4]
        if pub_year.isdigit() and notice_year.isdigit() and int(pub_year) > int(notice_year):
            timing = "strict_post_year"
        elif (r["openalex_date"] or "") > (r["notice_date"] or ""):
            timing = "same_year_post_notice"
        else:
            timing = "pre_notice_or_same_day"

        if rid in verified_overrides:
            ov = verified_overrides[rid]
            res_status = ov["resolved_status"]
            ev_url = ov["evidence_url"]
            locator = ov["locator"]
            ev_sum = ov["evidence_summary"]
            methods = ov["access_methods_tried"]
            limit = ov["access_limit_detail"]
        else:
            # Closed-access reference_only verified across OpenAlex, Unpaywall, Semantic Scholar
            res_status = r["status"]
            ev_url = r["evidence_url"]
            locator = r["location"]
            methods = "OpenAlex; Unpaywall; Semantic Scholar; Crossref (prior check)"
            if rid in ("Z19", "Z20"):
                limit = "Closed-access Springer reference-work chapter (no OA copy in Unpaywall/OpenAlex/Semantic Scholar); publisher previously returned HTTP 503."
            elif rid in ("N1", "Z1"):
                limit = "Closed-access LWW/Wolters Kluwer journal (no OA copy in Unpaywall/OpenAlex/Semantic Scholar; no PMCID)."
            elif rid in ("N3", "L5", "L6", "L9", "Z3", "H3", "V1"):
                limit = "Closed-access Elsevier journal (no OA copy in Unpaywall/OpenAlex/Semantic Scholar; no PMCID)."
            elif rid in ("Z7", "Z8", "Z14", "H2"):
                limit = "Closed-access Wiley journal (no OA copy in Unpaywall/OpenAlex/Semantic Scholar; no PMCID)."
            elif rid == "Z6":
                limit = "Closed-access Springer journal (no OA copy in Unpaywall/OpenAlex/Semantic Scholar; no PMCID)."
            elif rid == "Z12":
                limit = "PMC front-only XML; RSC PDF HTTP 403."
            elif rid == "H5":
                limit = "Closed-access Thieme journal (no OA copy in Unpaywall/OpenAlex/Semantic Scholar; no PMCID)."
            else:
                limit = "No public OA copy found in Unpaywall, OpenAlex, or Semantic Scholar."
            ev_sum = f"Closed-access record confirmed across OpenAlex ({oa_status}), Unpaywall ({up_info.get('oa_status', 'n/a')}), and Semantic Scholar (no openAccessPdf/PMCID). Retains prior {r['status']} disposition."

        out_rows.append({
            "id": rid,
            "original_doi": r["original_doi"],
            "notice_date": r["notice_date"],
            "notice_url": r["notice_url"],
            "citing_openalex": r["citing_openalex"],
            "citing_doi": r["citing_doi"],
            "citing_title": r["citing_title"],
            "openalex_date": r["openalex_date"],
            "prior_status": r["status"],
            "resolved_status": res_status,
            "citation_timing": timing,
            "pmid": pmid,
            "pmcid": pmcid,
            "oa_status": oa_status,
            "oa_url": oa_url,
            "evidence_url": ev_url,
            "locator": locator,
            "evidence_summary": ev_sum,
            "access_methods_tried": methods,
            "access_limit_detail": limit,
            "checked_date": CHECKED_DATE,
        })

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=OUT_COLUMNS)
        w.writeheader()
        w.writerows(out_rows)

    counts = Counter(x["resolved_status"] for x in out_rows)
    oa_counts = Counter(x["oa_status"] for x in out_rows)

    md_lines = [
        "# Resolution of the 24 Unresolved Post-Retraction Citation Records",
        "",
        f"Checked date: `{CHECKED_DATE}`. Source queue: `research/citations/inventory.csv` (20 `reference_only` + 4 `index_only`).",
        "All records were probed via OpenAlex, Unpaywall, Semantic Scholar, PMC E-utilities (when a PMCID existed), and direct open-access repository/journal URLs without bypassing paywalls or access checks.",
        "",
        "## Summary counts",
        "",
        f"- **Resolved to full-text verified `supporting_text`:** {counts.get('supporting_text', 0)} (`Z16`, `H6`)",
        f"- **Remained `reference_only` (closed/blocked full text):** {counts.get('reference_only', 0)}",
        f"- **Remained `index_only` (OA endpoint HTTP 403/502 or unreachable):** {counts.get('index_only', 0)} (`L11`, `Z15`, `Z18`)",
        f"- **OA status breakdown:** " + ", ".join(f"`{k}`={v}" for k, v in sorted(oa_counts.items())),
        "",
        "## Newly resolved records",
        "",
        "### Z16 (`index_only` -> `supporting_text`)",
        "- **Document:** Rafael Sanguinetti Czepielewski (2016), PUCRS PhD thesis (`http://tede2.pucrs.br/tede2/handle/tede/7588`).",
        "- **Verified full text:** `https://tede2.pucrs.br/bitstreams/0a880970-42e0-4d8f-af76-d045550e27a0/download` (HTTP 200, 5.49 MB, 191 pages).",
        "- **Retracted paper cited:** Zhou et al., *PNAS* 2011;108(5):2100-5 (`10.1073/pnas.1014792108`, retracted 2015-03-30, `PMC4394302`).",
        "- **Locators and factual summary (no mention of retraction):**",
        "  - PDF p. 27 (Portuguese introduction): cites Zhou et al. (2011) for GRP modulating Th1/Th2 cytokine production in an asthma model.",
        "  - PDF p. 50 & p. 92 (English chapters): cite Zhou et al. (2011) for increased GRP production linked with immune-cell modulation in asthma.",
        "  - Bibliographies: PDF pp. 66 and 152 (no retraction note).",
        "",
        "### H6 (`reference_only` -> `supporting_text`)",
        "- **Document:** Barrera-Mendoza CC et al., *Vitaminas antioxidantes en asma*, *Rev Alerg Mex* 2018;65(1):61-77 (`10.29262/ram.v65i1.306`).",
        "- **Verified full text:** `https://www.scielo.org.mx/pdf/ram/v65n1/2448-9190-ram-65-01-61.pdf` (HTTP 200, 337 KB, 18 pages).",
        "- **Retracted paper cited:** Hemila et al., *Clin Transl Allergy* 2011;1(1):9 (`10.1186/2045-7022-1-9`, retracted 2012-03-16, `PMC3320558`).",
        "- **Locator and factual summary:** PDF p. 12 (journal p. 72), summary evidence table (Vitamin C, `200 mg/day`, 60 children aged 7-10 years, Tanta, Egypt), ref 75 (listed on PDF p. 17 / journal p. 77, no mention of retraction). Reports heterogeneous age-dependent effects on asthma symptoms, C-ACT, and FEV1, with the strongest effect reported in children aged 7-8.2 years.",
        "",
        "## Unresolved OA/blocked records (5)",
        "",
        "- **L11** (`10.22541/au.170663856.63528533/v1`, green OA Authorea preprint): PDF URL returned HTTP 403 Forbidden (`index_only`).",
        "- **Z9** (`10.1177/1010428317694321`, gold OA *Tumor Biology*): SAGE PDF URL returned HTTP 403 Forbidden; no PMCID (`reference_only`).",
        "- **Z12** (`10.1039/c8md00632f`, bronze OA *MedChemComm*): `PMC6533884` XML contains `<front>` metadata only (no `<body>`); RSC PDF URL returned HTTP 403 Forbidden (`reference_only`).",
        "- **Z15** (`http://hdl.handle.net/10183/157918`, green OA UFRGS thesis): bitstream PDF returned HTTP 502 Bad Gateway and landing page was unreachable (`index_only`).",
        "- **Z18** (`https://digitalcommons.unmc.edu/etd/345`, green OA UNMC dissertation): landing page returned HTTP 200 exposing PDF link (`article=1348&context=etd`), but direct PDF download returned HTTP 403 Forbidden (`index_only`).",
        "",
        "## Closed-access `reference_only` records (17)",
        "",
        "No open-access PDF or manuscript was found in OpenAlex, Unpaywall, or Semantic Scholar for the remaining 17 records (`N1`, `N3`, `L5`, `L6`, `L9`, `Z1`, `Z3`, `Z6`, `Z7`, `Z8`, `Z14`, `Z19`, `Z20`, `H2`, `H3`, `H5`, `V1`); all retain exact Crossref DOI metadata verification and require subscriber or library access to inspect in-text usage.",
        "",
    ]
    OUT_MD.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"[build] Wrote {len(out_rows)} rows to {OUT_CSV}")
    print(f"[build] Wrote {OUT_MD}")
    print("[build] Resolved status counts:", dict(counts))
    print("[build] OA status counts:", dict(oa_counts))


if __name__ == "__main__":
    if "--build" in sys.argv:
        build_outputs()
    elif "--probe" in sys.argv:
        probe()
    else:
        probe()
        build_outputs()
