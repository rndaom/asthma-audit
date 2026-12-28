#!/usr/bin/env python3
"""Audit Phase 4 extension broad-only Slice 1 (indices 0..66, 67 MED rows)."""

import argparse
import csv
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
MASTER_CSV = REPO_ROOT / "research" / "notices" / "master_notices_audit.csv"
OUT_DIR = REPO_ROOT / "research" / "notices" / "extension"
SCRATCH = OUT_DIR / "scratch" / "broad-1"
OUT_CSV = OUT_DIR / "ext_broad_part1_audit.csv"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

BASE_DIRECT = [REPO_ROOT / f"data/direct/index-{n:04d}.csv" for n in (0, 25, 50, 75)]
BASE_BROAD = [REPO_ROOT / f"data/broad/index-{n:04d}.csv" for n in (0, 25, 50, 75, 100)]
EXT_DIRECT = [REPO_ROOT / f"data/direct/index-{n:04d}.csv" for n in (100, 125, 150)]
EXT_BROAD = [REPO_ROOT / f"data/broad/index-{n:04d}.csv" for n in (125, 150, 175)]

EXACT_COLUMNS = [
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


def norm_doi(d: str) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (d or "").strip().lower())


def norm_pmid(p: str) -> str:
    m = re.search(r"(\d+)", (p or "").strip())
    return m.group(1) if m else ""


def norm_pmc(p: str) -> str:
    m = re.search(r"(PMC\d+)", (p or "").strip(), re.I)
    return m.group(1).upper() if m else ""


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s.strip())[:150]


def elem_text(el: ET.Element | None) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def clip160(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "")).strip()
    return s if len(s) <= 160 else s[:157].rstrip() + "..."


def http_get(url: str, delay: float = 0.42, timeout: int = 30, retries: int = 4) -> tuple[int, bytes, str]:
    for attempt in range(retries):
        wait = delay if attempt == 0 else (2.0 * (2 ** (attempt - 1)))
        if wait > 0:
            time.sleep(wait)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read(), ""
        except urllib.error.HTTPError as e:
            body = b""
            try:
                body = e.read()
            except Exception:
                pass
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                continue
            return e.code, body, f"HTTP {e.code}"
        except Exception as e:
            if attempt < retries - 1:
                continue
            return 0, b"", str(e)
    return 0, b"", "retries exhausted"


def load_notices(files: list[Path]) -> dict[tuple[str, str], dict]:
    d: dict[tuple[str, str], dict] = {}
    for fp in files:
        with fp.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if str(r.get("notice", "")).strip() == "1":
                    k = (r["source"].strip(), r["id"].strip())
                    if k not in d:
                        r["_snap"] = f"data/{fp.parent.name}/{fp.name}"
                        d[k] = r
    return d


def load_slice1() -> tuple[list[dict], set[str], set[str], set[str]]:
    m_dois, m_pmids, m_pmcids = set(), set(), set()
    with MASTER_CSV.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            for col in ("doi", "linked_notice_or_target_doi"):
                nd = norm_doi(r.get(col, ""))
                if nd:
                    m_dois.add(nd)
            pm = (r.get("pmid", "") or "").strip()
            if pm.isdigit():
                m_pmids.add(pm)
            lid = (r.get("linked_notice_or_target_id", "") or "").strip()
            if "PMC" in lid.upper():
                mp = norm_pmc(lid)
                if mp:
                    m_pmcids.add(mp)
            elif lid.upper().startswith("PMID"):
                np = norm_pmid(lid)
                if np:
                    m_pmids.add(np)
            pmc = norm_pmc(r.get("pmcid", ""))
            if pmc:
                m_pmcids.add(pmc)
            for ucol in ("record_url", "linked_notice_or_target_url"):
                u = r.get(ucol, "") or ""
                mm = re.search(r"/MED/(\d+)", u)
                if mm:
                    m_pmids.add(mm.group(1))
                mp = re.search(r"(PMC\d+)", u, re.I)
                if mp:
                    m_pmcids.add(mp.group(1).upper())

    base_dir = load_notices(BASE_DIRECT)
    base_brd = load_notices(BASE_BROAD)
    base_keys = set(base_dir) | set(base_brd)

    def is_covered(k: tuple[str, str], r: dict) -> bool:
        if k in base_keys:
            return True
        nd = norm_doi(r.get("doi", ""))
        if nd and nd in m_dois:
            return True
        if k[0] == "MED" and k[1] in m_pmids:
            return True
        if k[0] == "PMC" and norm_pmc(k[1]) in m_pmcids:
            return True
        np = norm_pmc(r.get("pmcid", ""))
        if np and np in m_pmcids:
            return True
        return False

    new_dir = load_notices(EXT_DIRECT)
    new_brd = load_notices(EXT_BROAD)
    keys = sorted([k for k, r in new_brd.items() if k not in new_dir and not is_covered(k, r)])
    return [new_brd[k] for k in keys[:67]], m_dois, m_pmids, m_pmcids


def parse_pubmed_article(art_el: ET.Element) -> dict:
    med = art_el.find("MedlineCitation")
    pd = art_el.find("PubmedData")
    pmid = elem_text(med.find("PMID")) if med is not None else ""
    art = med.find("Article") if med is not None else None
    title = elem_text(art.find("ArticleTitle")) if art is not None else ""
    journal = elem_text(art.find("Journal/Title")) if art is not None else ""
    abs_parts = []
    if art is not None:
        for ab in art.findall("Abstract/AbstractText"):
            t = elem_text(ab)
            if t:
                abs_parts.append(t)
    pub_types = [elem_text(pt) for pt in art.findall("PublicationTypeList/PublicationType")] if art is not None else []
    doi = ""
    pmcid = ""
    if pd is not None:
        for aid in pd.findall("ArticleIdList/ArticleId"):
            it = aid.attrib.get("IdType", "")
            v = elem_text(aid)
            if it == "doi" and not doi:
                doi = norm_doi(v)
            elif it == "pmc" and not pmcid:
                pmcid = norm_pmc(v)
    cc_list = []
    if med is not None:
        for cc in med.findall("CommentsCorrectionsList/CommentsCorrections"):
            cc_list.append({
                "ref_type": cc.attrib.get("RefType", ""),
                "pmid": elem_text(cc.find("PMID")),
                "ref_source": elem_text(cc.find("RefSource")),
            })
    return {
        "pmid": pmid,
        "doi": doi,
        "pmcid": pmcid,
        "title": title,
        "journal": journal,
        "pub_types": pub_types,
        "abstract": " ".join(abs_parts),
        "comments_corrections": cc_list,
    }


def fetch_pubmed_batches(pmids: list[str], prefix: str) -> dict[str, dict]:
    records = {}
    pmids_sorted = sorted({p for p in pmids if p})
    for idx in range(0, len(pmids_sorted), 50):
        chunk = pmids_sorted[idx:idx + 50]
        out_p = SCRATCH / "pubmed" / f"{prefix}_{idx // 50 + 1}.xml"
        out_p.parent.mkdir(parents=True, exist_ok=True)
        if out_p.exists():
            data = out_p.read_bytes()
        else:
            url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={','.join(chunk)}&retmode=xml"
            st, data, err = http_get(url, delay=0.45, timeout=40)
            if st != 200 or not data:
                print(f"WARN pubmed {prefix} {idx // 50 + 1}: status={st} {err}")
                continue
            out_p.write_bytes(data)
        try:
            root = ET.fromstring(data)
            for art in root.findall("PubmedArticle"):
                rec = parse_pubmed_article(art)
                if rec["pmid"]:
                    records[rec["pmid"]] = rec
        except ET.ParseError as e:
            print(f"WARN parse {out_p}: {e}")
    return records


def fetch_pmc_text(pmcid: str) -> dict:
    pmcid = norm_pmc(pmcid)
    if not pmcid:
        return {}
    out_p = SCRATCH / "pmc" / f"{pmcid}.xml"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if out_p.exists():
        data = out_p.read_bytes()
    else:
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmcid}&retmode=xml"
        st, data, err = http_get(url, delay=0.45, timeout=30)
        if st != 200 or not data:
            return {"pmcid": pmcid, "error": f"status={st} {err}", "body": "", "abstract": ""}
        out_p.write_bytes(data)
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        return {"pmcid": pmcid, "error": str(e), "body": "", "abstract": ""}
    art = root.find("article") if root.tag == "pmc-articleset" else root
    if art is None:
        return {"pmcid": pmcid, "error": "empty_pmc_articleset", "body": "", "abstract": ""}
    return {
        "pmcid": pmcid,
        "title": elem_text(art.find(".//article-meta/title-group/article-title")),
        "abstract": elem_text(art.find(".//article-meta/abstract")),
        "body": elem_text(art.find("body")),
    }


def fetch_crossref(doi: str) -> dict:
    nd = norm_doi(doi)
    if not nd:
        return {}
    out_p = SCRATCH / "crossref" / f"{safe_name(nd)}.json"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if out_p.exists():
        return json.loads(out_p.read_text(encoding="utf-8"))
    url = f"https://api.crossref.org/works/{urllib.parse.quote(nd, safe='')}"
    st, body, err = http_get(url, delay=0.22, timeout=25)
    if st == 200 and body:
        try:
            d = json.loads(body.decode("utf-8"))
            out_p.write_text(json.dumps(d, indent=2), encoding="utf-8")
            return d
        except Exception as e:
            err = str(e)
    fail = {"_error": f"status={st} {err}"}
    out_p.write_text(json.dumps(fail, indent=2), encoding="utf-8")
    return fail


def do_fetch() -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    slice1, _, _, _ = load_slice1()
    med_pmids = [r["id"].strip() for r in slice1 if r["source"].strip() == "MED"]
    pm_recs = fetch_pubmed_batches(med_pmids, "primary")
    print(f"Fetched {len(pm_recs)}/{len(med_pmids)} primary PubMed XML records")

    extra = set()
    for rec in pm_recs.values():
        for cc in rec.get("comments_corrections", []):
            if cc["pmid"] and cc["pmid"] not in pm_recs:
                if cc["ref_type"] in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernFor", "ExpressionOfConcernOf", "ErratumIn", "ErratumFor"):
                    extra.add(cc["pmid"])
    if extra:
        print(f"Fetching {len(extra)} linked target/notice PMIDs")
        pm_recs.update(fetch_pubmed_batches(list(extra), "linked"))

    pmc_ids = set()
    for r in slice1:
        p = norm_pmc(r.get("pmcid", ""))
        if p:
            pmc_ids.add(p)
        rec = pm_recs.get(r["id"].strip(), {})
        if rec.get("pmcid"):
            pmc_ids.add(rec["pmcid"])
    print(f"Fetching PMC XML for {len(pmc_ids)} PMCIDs")
    pmc_recs = {pid: fetch_pmc_text(pid) for pid in sorted(pmc_ids)}
    has_body = sum(1 for v in pmc_recs.values() if len(v.get("body", "")) > 40)
    print(f"PMC XML with body >40c: {has_body}/{len(pmc_recs)}")

    cr_dois = set()
    for r in slice1:
        rec = pm_recs.get(r["id"].strip(), {})
        nd = norm_doi(r.get("doi", "")) or rec.get("doi", "")
        pid = norm_pmc(r.get("pmcid", "")) or rec.get("pmcid", "")
        b_len = len(pmc_recs.get(pid, {}).get("body", "")) if pid else 0
        a_len = len(rec.get("abstract", ""))
        if nd and b_len < 40 and a_len < 40:
            cr_dois.add(nd)
    print(f"Fetching Crossref JSON for {len(cr_dois)} DOIs without body/abstract")
    for d in sorted(cr_dois):
        fetch_crossref(d)

    (SCRATCH / "fetched_bundle.json").write_text(json.dumps({"pubmed": pm_recs, "pmc": pmc_recs}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {SCRATCH / 'fetched_bundle.json'}")


def classify_relevance(text: str, title: str) -> str:
    tl = (title or "").lower()
    fl = (text or "").lower()
    if re.search(r"\basthma\w*\b", tl):
        return "direct_asthma"
    if re.search(r"\b(copd|chronic obstructive|allergic rhinitis|atopic dermatitis|eczema|anaphylax|airway|bronchial|wheez|eosinophil\w*|allergy|allergic)\b", tl):
        return "adjacent_respiratory_or_allergy"
    if re.search(r"\basthma\w*\b", fl):
        return "incidental_mention"
    return "non_asthma_broad_hit"


def classify_row(r: dict, pm_recs: dict, pmc_recs: dict, m_dois: set, m_pmids: set) -> dict:
    rid = r["id"].strip()
    rec = pm_recs.get(rid, {})
    doi = norm_doi(r.get("doi", "")) or rec.get("doi", "")
    pmcid = norm_pmc(r.get("pmcid", "")) or rec.get("pmcid", "")
    pmc_obj = pmc_recs.get(pmcid, {}) if pmcid else {}
    title = rec.get("title") or pmc_obj.get("title") or ""
    journal = rec.get("journal") or ""
    pub_types = rec.get("pub_types") or []
    pt_str = "; ".join(pub_types)
    pt_l = pt_str.lower()
    tl = title.lower()
    abstract = rec.get("abstract") or pmc_obj.get("abstract") or ""
    body = pmc_obj.get("body") or ""
    full_txt = f"{title} {abstract} {body}"

    linked_id = ""
    linked_doi = ""
    linked_in_master = False
    for cc in rec.get("comments_corrections", []):
        if cc["ref_type"] in ("RetractionIn", "RetractionOf", "ExpressionOfConcernIn", "ExpressionOfConcernFor", "ExpressionOfConcernOf", "ErratumIn", "ErratumFor"):
            if cc["pmid"]:
                linked_id = f"PMID:{cc['pmid']}"
                if cc["pmid"] in m_pmids:
                    linked_in_master = True
                lrec = pm_recs.get(cc["pmid"], {})
                if lrec.get("doi"):
                    linked_doi = lrec["doi"]
                    if linked_doi in m_dois:
                        linked_in_master = True
            if not linked_doi:
                md = re.search(r"doi:\s*(10\.\S+?)(?:\s|$|\.(?:\s|$))", cc["ref_source"], re.I)
                if md:
                    linked_doi = norm_doi(md.group(1).rstrip("."))
                    if linked_doi in m_dois:
                        linked_in_master = True
            break

    asthma_rel = classify_relevance(full_txt, title)

    if linked_in_master:
        disp = "linked_or_duplicate_of_covered"
        sub = "not_a_notice"
        summ = f"Linked target/notice ({linked_id or linked_doi}) already covered in baseline master dataset."
        ord_exp = "Cross-linked secondary record of an already-audited item."
    elif "retraction notice" in pt_l or "retraction of publication" in pt_l or tl.startswith(("retraction:", "statement of retraction", "retraction notice")):
        disp = "genuine_previously_missed_action"
        sub = "retraction_notice"
        summ = f"Formal retraction notice ({asthma_rel.replace('_', ' ')}) for {linked_id or linked_doi or 'linked article'} absent from baseline."
        ord_exp = "Broad-feed query captured a retraction notice outside prior snapshot cutoff."
    elif "retracted publication" in pt_l or tl.startswith(("retracted:", "withdrawn:")):
        disp = "genuine_previously_missed_action"
        sub = "retraction"
        summ = f"Retracted publication ({asthma_rel.replace('_', ' ')}) absent from baseline master dataset."
        ord_exp = "Broad-feed query captured retracted article outside direct asthma-index scope." if asthma_rel != "direct_asthma" else "Direct-asthma retraction from extension shard."
    elif "expression of concern" in pt_l or "expression of concern" in tl:
        disp = "genuine_previously_missed_action"
        sub = "eoc"
        summ = f"Expression of concern ({asthma_rel.replace('_', ' ')}) linked to {linked_id or linked_doi or 'target article'}."
        ord_exp = "Broad-feed query captured EoC outside prior snapshot cutoff."
    elif "published erratum" in pt_l or tl.startswith(("erratum", "corrigendum", "correction:", "author correction", "publisher correction")):
        if len(body) >= 40 or len(abstract) >= 40:
            check = (body + " " + abstract).lower()
            subst_kw = ("table", "figure", "fig.", "image", "panel", "blot", "dosage", "dose", "cohort", "p-value", "odds ratio", "confidence interval", "conflict of interest", "competing interest", "funding", "grant", "ethics", "irb", "reanalysis", "incorrectly", "swapped", "duplicat", "replaced", "statistical", "error in")
            if any(k in check for k in subst_kw):
                disp = "genuine_previously_missed_action"
                sub = "substantive_erratum"
                summ = f"Substantive published correction ({asthma_rel.replace('_', ' ')}) affecting data, figure, methods, COI, or funding details."
            else:
                disp = "genuine_previously_missed_action"
                sub = "minor_erratum"
                summ = f"Minor published erratum ({asthma_rel.replace('_', ' ')}) addressing typo, formatting, or affiliation details."
            ord_exp = "Routine published correction captured in extension broad-feed shard."
        else:
            disp = "unknown_or_access_limited"
            sub = "unknown_erratum_or_notice"
            summ = f"Published erratum ({asthma_rel.replace('_', ' ')}); full correction text not publicly available in PMC or PubMed abstract."
            ord_exp = "Paywalled correction notice; substantive impact cannot be verified from public APIs."
    else:
        disp = "false_positive_notice_flag"
        sub = "not_a_notice"
        summ = f"PubMed publication types ({pt_str or 'none'}) and title do not indicate retraction, EoC, or erratum."
        ord_exp = "Broad-feed screening flag triggered without a formal notice publication type."

    ev_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/" if pmcid else f"https://pubmed.ncbi.nlm.nih.gov/{rid}/"
    methods = ["PubMed_efetch"]
    if pmcid:
        methods.append(f"PMC_efetch:{pmcid}")
    if (SCRATCH / "crossref" / f"{safe_name(doi)}.json").exists() if doi else False:
        methods.append("Crossref_API")
    acc_limit = "No public PMC full text or PubMed abstract" if disp == "unknown_or_access_limited" else (
        "" if (len(body) >= 40 or len(abstract) >= 40) else "Metadata/title only; body absent from PMC XML"
    )

    return {
        "feed_presence": "broad_only",
        "snapshot_file": r["_snap"],
        "source": "MED",
        "record_id": rid,
        "doi": doi,
        "pmcid": pmcid,
        "year": r.get("year", ""),
        "match_field": r.get("match", ""),
        "open_access": r.get("open_access", ""),
        "in_epmc": r.get("in_epmc", ""),
        "title": title,
        "journal": journal,
        "pub_types": pt_str,
        "disposition_group": disp,
        "notice_subtype": sub,
        "asthma_relevance": asthma_rel,
        "target_or_related_id": linked_id,
        "target_or_related_doi": linked_doi,
        "evidence_url": ev_url,
        "evidence_locator": f"{pmcid} body" if len(body) >= 40 else f"PubMed PMID:{rid}",
        "concise_summary": clip160(summ),
        "ordinary_explanation": ord_exp,
        "access_methods_tried": "; ".join(methods),
        "access_limit_detail": acc_limit,
        "checked_date": CHECKED_DATE,
        "query_endpoint": f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={rid}&retmode=xml",
    }


def do_build() -> None:
    bundle = json.loads((SCRATCH / "fetched_bundle.json").read_text(encoding="utf-8"))
    pm_recs = bundle["pubmed"]
    pmc_recs = bundle["pmc"]
    slice1, m_dois, m_pmids, _ = load_slice1()
    rows = []
    for i, r in enumerate(slice1, 1):
        out = {"ext_id": f"EXTB1-{i:03d}"}
        out.update(classify_row(r, pm_recs, pmc_recs, m_dois, m_pmids))
        rows.append(out)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EXACT_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows -> {OUT_CSV}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", nargs="?", default="all", choices=["fetch", "build", "all"])
    args = parser.parse_args()
    if args.mode in ("fetch", "all"):
        do_fetch()
    if args.mode in ("build", "all"):
        do_build()


if __name__ == "__main__":
    main()
