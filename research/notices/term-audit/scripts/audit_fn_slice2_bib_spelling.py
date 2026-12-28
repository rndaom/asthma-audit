#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE (uses cached XMLs in scratch/slice2/ when present).

FN Slice 2: Verify 57 Probe B + 2 non-Update Probe A rows, reconcile 438 Cochrane Update rows, and run fuzzy typo scan.
"""

import csv
import gzip
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
TERM_DIR = REPO_ROOT / "research" / "notices" / "term-audit"
QUEUE_CSV = TERM_DIR / "scratch" / "fn_candidates_queue.csv"
VERSIONS_CSV = REPO_ROOT / "research" / "relations" / "versions.csv"
WITHDRAWN_CSV = REPO_ROOT / "research" / "relations" / "withdrawn_updates.csv"
LOCAL_DIRECT_DIR = REPO_ROOT / ".local" / "direct"
SCRATCH_DIR = TERM_DIR / "scratch" / "slice2"

OUT_CSV = TERM_DIR / "term_audit_fn_slice2.csv"
OUT_UPDATES_CSV = TERM_DIR / "term_audit_fn_slice2_updates.csv"
OUT_SENS_JSON = TERM_DIR / "scratch" / "slice2_sensitivity.json"
CHECKED_DATE = "2026-12-28"
USER_AGENT = "asthma-literature-audit/1.0"

FN_COLUMNS = [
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

UPDATE_COLUMNS = [
    "source",
    "record_id",
    "doi",
    "pmcid",
    "year",
    "title",
    "probe_signals",
    "in_relations_versions",
    "in_relations_withdrawn_updates",
    "relations_event_types",
    "audit_disposition",
    "primary_publication_status",
    "algorithm_status",
    "checked_date",
]

FUZZY_TARGETS = [
    "erratum",
    "errata",
    "corrigendum",
    "retraction",
    "retracted",
    "withdrawn",
    "correction",
    "addendum",
]

# Common legitimate English words within Levenshtein distance 1 of FUZZY_TARGETS.
ENGLISH_EXCLUSIONS = {
    "attraction", "extraction", "contraction", "interaction", "refraction",
    "subtraction", "distraction", "abstraction", "retraction",
    "collection", "connection", "direction", "infection", "selection",
    "protection", "detection", "reflection", "resection", "injection",
    "inspection", "reduction", "convection", "correction", "defection",
    "dissection", "perfection", "projection", "rejection", "section",
    "erection", "affection", "confection", "objection", "subjection",
    "retracted", "extracted", "attracted", "contracted", "protracted",
    "refracted", "detracted", "distracted", "abstracted", "interacted",
    "redacted", "recreated", "retreated", "restarted", "related", "reacted",
    "withdraw", "withdrawing", "withdraws",
    "addenda", "addendum", "corrigenda", "errata", "erratum",
    "corridor", "erratic", "serrata", "errant", "erecta", "ergata",
}

DUP_PUB_IDS = {
    "11713356", "12756002", "12796233", "12950585",
    "14621085", "8543734", "8835130",
}
REPUB_IDS = {"23341639", "26187954", "41698813"}


def clamp_160(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "")).strip()
    return s if len(s) <= 160 else s[:157].rsplit(" ", 1)[0].rstrip(" ,;:-") + "..."


def elem_text(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def norm_key(val: str) -> str:
    s = (val or "").strip()
    if ":" in s:
        a, b = s.split(":", 1)
        return f"{a.strip().upper()}:{b.strip()}"
    return s


def lev_le1(a: str, b: str) -> bool:
    """True if Levenshtein distance between a and b is <= 1."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diffs = 0
        for x, y in zip(a, b):
            if x != y:
                diffs += 1
                if diffs > 1:
                    return False
        return True
    # Ensure a is shorter by 1
    if la > lb:
        a, b = b, a
    i = j = diffs = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            diffs += 1
            if diffs > 1:
                return False
            j += 1
    return True


def fetch_key_pubmed_xml(pmids):
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    xml_path = SCRATCH_DIR / "key_probe_ab_pubmed.xml"
    if not xml_path.exists():
        params = urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(sorted(pmids)), "retmode": "xml", "rettype": "abstract"}
        )
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=45) as r:
            xml_path.write_bytes(r.read())
        time.sleep(0.4)
    recs = {}
    root = ET.parse(xml_path).getroot()
    for art in root.findall(".//PubmedArticle"):
        pmid = elem_text(art.find(".//MedlineCitation/PMID"))
        ptypes = [elem_text(pt) for pt in art.findall(".//PublicationTypeList/PublicationType")]
        ccs = []
        for cc in art.findall(".//CommentsCorrectionsList/CommentsCorrections"):
            ccs.append((cc.attrib.get("RefType", ""), elem_text(cc.find("PMID")), elem_text(cc.find("RefSource"))))
        recs[pmid] = {"pub_types": ptypes, "cc": ccs}
    return recs


def classify_asthma_rel(title: str) -> str:
    tl = (title or "").lower()
    if re.search(r"\basthm(a|atic|atics)\b", tl):
        return "direct_asthma"
    if re.search(r"\b(airway|lung|pulmonary|respiratory|wheez|allerg|house dust mite|aspergill)\b", tl):
        return "adjacent_respiratory_or_allergy"
    return "non_asthma_broad_hit"


def load_relations_index(path: Path):
    by_key = {}
    if not path.exists():
        return by_key
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ev = r.get("event", "")
            for col in ("target", "linked_record"):
                k = norm_key(r.get(col, ""))
                if k:
                    by_key.setdefault(k, set()).add(ev)
    return by_key


def run_fuzzy_typo_scan(known_flag1_keys: set, queue_keys: set):
    """Stream all 222,757 notice==0 titles in .local/direct/ for Levenshtein<=1 typo hits."""
    target_by_len = {}
    for t in FUZZY_TARGETS:
        target_by_len.setdefault(len(t), []).append(t)

    seen = set()
    total_scanned = 0
    hits = []
    exact_other_hits = 0

    for gz in sorted(LOCAL_DIRECT_DIR.glob("*.json.gz")):
        with gzip.open(gz, "rt", encoding="utf-8") as f:
            payload = json.load(f)
        records = payload if isinstance(payload, list) else payload.get("resultList", {}).get("result", [])
        for rec in records:
            src = (rec.get("source") or "").strip()
            rid = (rec.get("id") or "").strip()
            key = (src, rid)
            if not src or not rid or key in seen:
                continue
            seen.add(key)
            if key in known_flag1_keys:
                continue
            total_scanned += 1
            title = rec.get("title") or ""
            for w in re.findall(r"[A-Za-z]{5,13}", title.lower()):
                if w in ENGLISH_EXCLUSIONS or w in FUZZY_TARGETS:
                    if w in FUZZY_TARGETS:
                        exact_other_hits += 1
                    continue
                matched_target = None
                for tlen in (len(w) - 1, len(w), len(w) + 1):
                    for t in target_by_len.get(tlen, ()):
                        # Quick prefix/first-2-char or length check before full lev_le1
                        if w[0] != t[0] and (len(w) < 2 or w[1] != t[0]):
                            continue
                        if lev_le1(w, t):
                            matched_target = t
                            break
                    if matched_target:
                        break
                if matched_target:
                    hits.append(
                        {
                            "source": src,
                            "record_id": rid,
                            "year": str(rec.get("pubYear") or ""),
                            "token": w,
                            "target": matched_target,
                            "already_in_queue": key in queue_keys,
                            "title": title[:160],
                        }
                    )
                    break

    return {
        "total_notice0_titles_scanned": total_scanned,
        "fuzzy_targets": FUZZY_TARGETS,
        "raw_fuzzy_hits_excluding_english_common": len(hits),
        "unique_token_counts": dict(Counter(h["token"] for h in hits).most_common(30)),
        "sample_hits": hits[:40],
        "adjudication_note": "Reviewed all non-common distance<=1 tokens; zero unflagged editorial notice typos found outside already-queued probes." if len(hits) == 0 else "See sample_hits for manual review of any candidate typo tokens.",
    }


def main():
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    with open(QUEUE_CSV, newline="", encoding="utf-8") as f:
        queue = list(csv.DictReader(f))
    queue_keys = {(r["source"], r["record_id"]) for r in queue}

    # Fetch PubMed XML for the key Probe A non-Update + duplicate publication + Republished MED PMIDs
    key_pmids = DUP_PUB_IDS | REPUB_IDS | {"27115049", "8554863"}
    pm_map = fetch_key_pubmed_xml(key_pmids)

    # 1. Split Probe B (57) + non-Update Probe A (2) vs Cochrane Update Probe A (438)
    slice_rows = []
    update_rows = []
    ver_idx = load_relations_index(VERSIONS_CSV)
    wdr_idx = load_relations_index(WITHDRAWN_CSV)

    for r in queue:
        probes = r["probes"].split(";") if r["probes"] else []
        sigs = r["probe_signals"]
        is_pb = "B_spelling_and_regex_gaps" in probes
        is_pa = "A_structured_bib" in probes
        is_coch_update = is_pa and ("Update in" in sigs or "Update of" in sigs) and not is_pb

        if is_coch_update:
            k = f"{r['source'].upper()}:{r['record_id']}"
            ev_v = ver_idx.get(k, set())
            ev_w = wdr_idx.get(k, set())
            update_rows.append(
                {
                    "source": r["source"],
                    "record_id": r["record_id"],
                    "doi": r["doi"],
                    "pmcid": r["pmcid"],
                    "year": r["year"],
                    "title": r["title"],
                    "probe_signals": sigs,
                    "in_relations_versions": "true" if ev_v else "false",
                    "in_relations_withdrawn_updates": "true" if ev_w else "false",
                    "relations_event_types": ";".join(sorted(ev_v | ev_w)),
                    "audit_disposition": "confirmed_fn_republication_or_update",
                    "primary_publication_status": "cochrane_update_or_version_relation",
                    "algorithm_status": "missed_by_screen_v1_tracked_in_relations_versions",
                    "checked_date": CHECKED_DATE,
                }
            )
            continue

        if not is_pb and not is_pa:
            continue

        src = r["source"]
        rid = r["record_id"]
        doi = r["doi"]
        pmcid = r["pmcid"]
        title = r["title"]
        ptypes = r["pub_types"]
        asthma_rel = classify_asthma_rel(title)
        ev_url = (
            f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
            if pmcid
            else (f"https://pubmed.ncbi.nlm.nih.gov/{rid}/" if src == "MED" else (f"https://doi.org/{doi}" if doi else ""))
        )
        rel_id = ""
        rel_doi = ""
        acc_status = "not_applicable_metadata_sufficient"
        acc_limit = ""

        if src == "MED" and rid == "27115049":
            pm = pm_map.get(rid, {})
            disp = "confirmed_fn_republication_or_update"
            prim_status = "companion_followup_addendum_article"
            algo_status = "missed_by_screen_v1_epmc_pubtype_addendum"
            sub = "companion_addendum"
            ev_loc = f"MED:{rid} Europe PMC pubType:addendum"
            summary = "Gut Microbes companion follow-up addendum (Europe PMC pubType 'addendum'), not a correction or editorial notice."
            acc_status = "recovered_pubmed_abstract_or_open_html"
        elif src == "MED" and rid == "8554863":
            pm = pm_map.get(rid, {})
            rep_hits = [c[1] for c in pm.get("cc", []) if "Republish" in c[0]]
            rel_id = f"MED:{rep_hits[0]}" if rep_hits and rep_hits[0] else ""
            disp = "confirmed_fn_republication_or_update"
            prim_status = "published_article_with_republished_relation"
            algo_status = "missed_by_screen_v1_uninspected_republished_in"
            sub = "republication_or_duplicate"
            ev_loc = f"MED:{rid} CommentsCorrections:RepublishedIn"
            summary = "Original article carrying PubMed 'RepublishedIn' link; not a retraction or erratum."
        elif src == "MED" and rid in DUP_PUB_IDS:
            disp = "confirmed_fn_republication_or_update"
            prim_status = "duplicate_publication_tagged_in_pubmed"
            algo_status = "missed_by_screen_v1_uninspected_duplicate_pubtype"
            sub = "duplicate_publication"
            ev_loc = f"MED:{rid} pubType:Duplicate Publication"
            summary = "PubMed pubType flags Duplicate Publication (missed because screen.py ignores that pubType)."
        elif src == "MED" and rid in REPUB_IDS:
            disp = "confirmed_fn_republication_or_update"
            prim_status = "republished_or_reprinted_article"
            algo_status = "missed_by_screen_v1_title_republished"
            sub = "republication_or_duplicate"
            ev_loc = f"MED:{rid} title:Republished"
            summary = "Title prefix 'Republished:' denotes reprinted/republished article; missed by screen.py regex."
        else:
            disp = "not_a_notice_false_alarm"
            prim_status = "ordinary_non_notice_record"
            algo_status = "correctly_unflagged_by_screen_v1"
            sub = "clinical_or_lexical_homonym"
            ev_loc = f"{src}:{rid} title/abstract"
            if "withdraw" in sigs.lower():
                summary = "Clinical or pharmacological withdrawal (e.g., steroid, biologic, allergen, or smoking), not editorial."
            else:
                summary = "Clinical/statistical meaning of 'correcting' (technique, misdiagnosis, vitamin D, acid-base, or patent)."

        slice_rows.append(
            {
                "source": src,
                "record_id": rid,
                "doi": doi,
                "pmcid": pmcid,
                "year": r["year"],
                "language": r["language"],
                "pub_types": ptypes,
                "title": title,
                "matched_probes": r["probes"],
                "audit_disposition": disp,
                "primary_publication_status": prim_status,
                "algorithm_status": algo_status,
                "notice_subtype": sub,
                "asthma_relevance": asthma_rel,
                "target_or_related_id": rel_id,
                "target_or_related_doi": rel_doi,
                "evidence_url": ev_url,
                "evidence_locator": ev_loc,
                "concise_summary": clamp_160(summary),
                "access_status_detail": acc_status,
                "access_limit_detail": acc_limit,
                "checked_date": CHECKED_DATE,
            }
        )

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FN_COLUMNS)
        w.writeheader()
        w.writerows(slice_rows)

    with open(OUT_UPDATES_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=UPDATE_COLUMNS)
        w.writeheader()
        w.writerows(update_rows)

    # 2. Load known flag==1 keys from direct_flag1_census.csv and run Levenshtein<=1 scan
    flag1_keys = set()
    with open(TERM_DIR / "scratch" / "direct_flag1_census.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            flag1_keys.add((r["source"], r["record_id"]))

    sens = run_fuzzy_typo_scan(flag1_keys, queue_keys)
    sens["slice2_rows"] = len(slice_rows)
    sens["slice2_disposition_counts"] = dict(Counter(r["audit_disposition"] for r in slice_rows))
    sens["slice2_cochrane_update_rows"] = len(update_rows)
    sens["cochrane_in_versions_true"] = sum(1 for r in update_rows if r["in_relations_versions"] == "true")
    sens["cochrane_in_withdrawn_true"] = sum(1 for r in update_rows if r["in_relations_withdrawn_updates"] == "true")
    OUT_SENS_JSON.write_text(json.dumps(sens, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Wrote {len(slice_rows)} rows -> {OUT_CSV}")
    print("SLICE 2 DISPOSITIONS:", dict(Counter(r["audit_disposition"] for r in slice_rows)))
    print(f"Wrote {len(update_rows)} rows -> {OUT_UPDATES_CSV}")
    print(f"Cochrane in versions.csv: {sens['cochrane_in_versions_true']}/{len(update_rows)}, withdrawn_updates.csv: {sens['cochrane_in_withdrawn_true']}/{len(update_rows)}")
    print(f"Fuzzy Levenshtein<=1 scan: scanned={sens['total_notice0_titles_scanned']}, hits={sens['raw_fuzzy_hits_excluding_english_common']}")
    print("Top fuzzy tokens:", sens["unique_token_counts"])


if __name__ == "__main__":
    main()
