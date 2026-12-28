#!/usr/bin/env python3
"""Reproduce candidates.csv from unresolved.csv and local or public metadata.

Modes:
  --check (default)  Rebuild candidates in memory from research/relations/unresolved.csv,
                     .local/direct/*.json.gz, and prior research/ files, and verify exact
                     equality with candidates.csv.
  --write            Overwrite candidates.csv from the same local inputs.
  --public-fetch     Retrieve current PubMed XML metadata for all unique `Erratum in`
                     PMIDs in research/relations/unresolved.csv via NCBI E-utilities
                     efetch (batched, avoiding bulk Europe PMC downloads) and write a
                     public-source candidate table to --out.

Note:
  Live PubMed E-utilities queries reflect current MEDLINE records rather than the
  archived .local/direct/ snapshot and do not include Europe PMC's `isOpenAccess` flag
  directly (oa_flag is left blank in --public-fetch output unless supplied separately).
"""

import argparse
import collections
import csv
import gzip
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPO_ROOT = BASE.parents[2]
UNRESOLVED_CSV = REPO_ROOT / "research" / "relations" / "unresolved.csv"
DIRECT_DIR = REPO_ROOT / ".local" / "direct"
CANDIDATES_CSV = BASE / "candidates.csv"

PRIMARY_TRIAL_TYPES = {"Randomized Controlled Trial", "Controlled Clinical Trial"}
SRMA_TYPES = {"Meta-Analysis", "Systematic Review"}
ALL_TARGET_TYPES = PRIMARY_TRIAL_TYPES | SRMA_TYPES

RE_WORD = re.compile(r"\basthma\b", re.I)
RE_SUBSTR = re.compile(r"asthma", re.I)

PRIOR_NOTICE_AUDIT_PREFIXES = ("research/notices/",)

# Excluded from the baseline prior-file scan so this directory, scratch data,
# and post-freeze directories created after the initial 2026-12-28 cohort
# snapshot do not alter baseline deduplication or shard assignment.
EXCLUDED_SCAN_PREFIXES = (
    "research/clinical/correction-trials/",
    "research/clinical/scratch/",
    "research/clinical/independent-checks/",
    "research/clinical/verification/",
    "research/notices/historical/",
)

SCAN_ROOTS = (
    REPO_ROOT / "research" / "notices",
    REPO_ROOT / "research" / "registries",
    REPO_ROOT / "research" / "clinical",
)

SCAN_SUFFIXES = {".csv", ".tsv", ".md", ".json", ".yaml", ".yml"}

CANDIDATE_FIELDS = [
    "candidate_id",
    "record",
    "pmid",
    "pmcid",
    "doi",
    "pub_year",
    "journal",
    "title",
    "pub_types",
    "oa_flag",
    "erratum_reference",
    "prior_audit_match",
    "dedup_status",
    "study_category",
    "shard_assignment",
]

# Exact cross-references recorded for the 5 prior-audited notice records.
NOTICE_REFS = {
    "MED:10464887": (
        "research/notices/master_notices_audit.csv (EXT-014); "
        "research/notices/external_additions.csv; "
        "research/notices/extension/extension_already_covered.csv"
    ),
    "MED:22329608": (
        "research/notices/extension/extension_dispositions.csv (EXTD-071, PMC3677271); "
        "research/registries/publication-notices.csv; "
        "research/registries/links.csv; "
        "research/registries/duplicates/pairs.csv"
    ),
    "MED:23144822": (
        "research/notices/reconciliation/true_omissions_audited.csv (DIR-U098, PMC3966895); "
        "research/notices/reconciliation/reconciliation_master.csv; "
        "research/supplements/article-status.csv"
    ),
    "MED:23544105": (
        "research/notices/reconciliation/true_omissions_audited.csv (DIR-U091, PMC3692717); "
        "research/notices/reconciliation/reconciliation_master.csv; "
        "research/clinical/adult-reviews/report.md (AUDITED_MINOR_DISCREPANCY); "
        "research/supplements/article-status.csv"
    ),
    "MED:24963658": (
        "research/notices/reconciliation/true_omissions_audited.csv (DIR-U103, PMC4201577); "
        "research/notices/reconciliation/reconciliation_master.csv; "
        "research/supplements/article-status.csv"
    ),
}


def clean_text(value: object) -> str:
    if not value:
        return ""
    s = html.unescape(str(value))
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def get_journal(rec: dict) -> str:
    jt = clean_text(rec.get("journalTitle"))
    if jt:
        return jt
    ji = rec.get("journalInfo") or {}
    j = ji.get("journal") or {}
    return clean_text(
        j.get("medlineAbbreviation") or j.get("isoabbreviation") or j.get("title") or ""
    )


def pubtype_group(pub_types: set[str]) -> str:
    has_rct = "Randomized Controlled Trial" in pub_types
    has_cct = "Controlled Clinical Trial" in pub_types
    has_sr = "Systematic Review" in pub_types
    has_ma = "Meta-Analysis" in pub_types
    if (has_rct or has_cct) and (has_sr or has_ma):
        return "Both"
    if has_rct and has_cct:
        return "RCT+CCT"
    if has_rct:
        return "RCT_only"
    if has_cct:
        return "CCT_only"
    if has_sr and has_ma:
        return "SR+MA"
    if has_sr:
        return "SR_only"
    if has_ma:
        return "MA_only"
    return "Other"


def load_erratum_rows() -> tuple[dict[str, list[dict]], int]:
    erratum_rows_by_rec: dict[str, list[dict]] = collections.defaultdict(list)
    total_rows = 0
    with UNRESOLVED_CSV.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            total_rows += 1
            if row.get("relation") == "Erratum in":
                erratum_rows_by_rec[row["record"]].append(row)
    return erratum_rows_by_rec, total_rows


def load_direct_matches(target_keys: set[str]) -> tuple[dict[str, dict], int, int]:
    if not DIRECT_DIR.is_dir():
        raise FileNotFoundError(
            f"Local snapshot directory not found: {DIRECT_DIR}. "
            "Use --public-fetch --out <file> to retrieve records from NCBI PubMed E-utilities."
        )
    pages = sorted(DIRECT_DIR.glob("*.json.gz"))
    if not pages:
        raise FileNotFoundError(f"No *.json.gz files found under {DIRECT_DIR}")
    matched: dict[str, dict] = {}
    scanned = 0
    for page in pages:
        with gzip.open(page, "rt", encoding="utf-8") as f:
            items = json.load(f)
        for rec in items:
            scanned += 1
            src = str(rec.get("source") or "").strip()
            rid = str(rec.get("id") or "").strip()
            key = f"{src}:{rid}"
            if key in target_keys:
                matched[key] = rec
    return matched, len(pages), scanned


def scan_prior_hits(prelim_records: dict[str, dict]) -> dict[str, set[str]]:
    """Scan research/{notices,registries,clinical}/ for mentions of PMID, PMCID, or DOI."""
    hits: dict[str, set[str]] = collections.defaultdict(set)
    pmid_map: dict[str, str] = {}
    pmcid_map: dict[str, str] = {}
    doi_map: dict[str, str] = {}
    for key, rec in prelim_records.items():
        pmid = str(rec.get("pmid") or "").strip()
        pmcid = str(rec.get("pmcid") or "").strip()
        doi = str(rec.get("doi") or "").strip().lower()
        if pmid:
            pmid_map[pmid] = key
        if pmcid:
            pmcid_map[pmcid] = key
        if doi:
            doi_map[doi] = key
    if not (pmid_map or pmcid_map or doi_map):
        return hits
    pmid_pat = (
        re.compile(r"(?<!\d)(" + "|".join(sorted(pmid_map.keys(), key=len, reverse=True)) + r")(?!\d)")
        if pmid_map
        else None
    )
    pmcid_pat = (
        re.compile(r"\b(" + "|".join(sorted(pmcid_map.keys(), key=len, reverse=True)) + r")\b")
        if pmcid_map
        else None
    )
    for root in SCAN_ROOTS:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
                continue
            rel = path.relative_to(REPO_ROOT).as_posix()
            if "/scratch/" in f"/{rel}/":
                continue
            if any(rel.startswith(prefix) for prefix in EXCLUDED_SCAN_PREFIXES):
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if pmid_pat:
                for pmid in set(pmid_pat.findall(text)):
                    hits[pmid_map[pmid]].add(rel)
            if pmcid_pat:
                for pmcid in set(pmcid_pat.findall(text)):
                    hits[pmcid_map[pmcid]].add(rel)
            text_low = text.lower()
            for doi, key in doi_map.items():
                if doi in text_low:
                    hits[key].add(rel)
    return hits


def build_candidate_rows(
    matched: dict[str, dict],
    erratum_rows_by_rec: dict[str, list[dict]],
    prior_hits: dict[str, set[str]],
) -> tuple[list[dict], int]:
    records = []
    word_match_count = 0

    for key, rec in matched.items():
        title = clean_text(rec.get("title"))
        pts = (rec.get("pubTypeList") or {}).get("pubType") or []
        pts_set = set(pts)
        if not (RE_SUBSTR.search(title) and (pts_set & ALL_TARGET_TYPES)):
            continue
        if RE_WORD.search(title):
            word_match_count += 1
        is_rct = bool(pts_set & PRIMARY_TRIAL_TYPES)
        is_srma = bool(pts_set & SRMA_TYPES)
        if is_rct and is_srma:
            cat = "Both"
        elif is_rct:
            cat = "RCT"
        else:
            cat = "SR/MA"

        erows = erratum_rows_by_rec[key]
        refs = []
        for er in erows:
            ref = clean_text(er.get("reference"))
            if ref and ref not in refs:
                refs.append(ref)

        hit_files = sorted(prior_hits.get(key, set()))
        has_notice_audit = any(fp.startswith(PRIOR_NOTICE_AUDIT_PREFIXES) for fp in hit_files)
        has_reg = any(fp.startswith("research/registries/") for fp in hit_files)
        has_clin = any(fp.startswith("research/clinical/") for fp in hit_files)

        if has_notice_audit:
            dedup_status = "dedup_prior_notice_audit"
            prior_match = NOTICE_REFS.get(key, "; ".join(hit_files))
        elif has_reg or has_clin:
            parts = []
            if "research/registries/publication-notices.csv" in hit_files:
                parts.append("research/registries/publication-notices.csv (metadata_only)")
            if "research/registries/links.csv" in hit_files:
                parts.append("research/registries/links.csv")
            other_reg = [
                fp
                for fp in hit_files
                if fp.startswith("research/registries/")
                and fp not in ("research/registries/publication-notices.csv", "research/registries/links.csv")
            ]
            if other_reg:
                parts.append(
                    f"registries:{len(other_reg)}_other_files ({'; '.join(other_reg[:2])}"
                    f"{'; ...' if len(other_reg) > 2 else ''})"
                )
            clin = [fp for fp in hit_files if fp.startswith("research/clinical/")]
            if clin:
                parts.append("; ".join(clin))
            prior_match = "; ".join(parts)
            if has_reg and has_clin:
                dedup_status = "novel_registry_and_clinical_context_only"
            elif has_reg:
                dedup_status = "novel_registry_metadata_only"
            else:
                dedup_status = "novel_clinical_context_only"
        else:
            dedup_status = "novel"
            prior_match = ""

        pmid = str(rec.get("pmid") or "").strip()
        pmcid = str(rec.get("pmcid") or "").strip()
        doi = str(rec.get("doi") or "").strip()
        pub_year = str(rec.get("pubYear") or "").strip()
        oa_flag = str(rec.get("isOpenAccess") or "").strip()
        pts_sorted = sorted(pts_set, key=lambda x: (0 if x in ALL_TARGET_TYPES else 1, x))

        records.append(
            {
                "record": key,
                "pmid": pmid,
                "pmcid": pmcid,
                "doi": doi,
                "pub_year": pub_year,
                "journal": get_journal(rec),
                "title": title,
                "pub_types": "; ".join(pts_sorted),
                "oa_flag": oa_flag,
                "erratum_reference": " | ".join(refs),
                "prior_audit_match": prior_match,
                "dedup_status": dedup_status,
                "study_category": cat,
                "_pt_group": pubtype_group(pts_set),
            }
        )

    records.sort(key=lambda r: int(r["pmid"]) if r["pmid"].isdigit() else 0)
    for idx, r in enumerate(records, 1):
        r["candidate_id"] = f"CT-{idx:03d}"

    novel_records = [r for r in records if r["dedup_status"] != "dedup_prior_notice_audit"]
    novel_sorted = sorted(
        novel_records,
        key=lambda r: (
            0 if r["study_category"] == "SR/MA" else 1,
            0 if r["oa_flag"] == "Y" else 1,
            int(r["pub_year"]) if r["pub_year"].isdigit() else 0,
            int(r["pmid"]) if r["pmid"].isdigit() else 0,
        ),
    )
    for idx, r in enumerate(novel_sorted):
        r["shard_assignment"] = str((idx % 4) + 1)
    for r in records:
        if r["dedup_status"] == "dedup_prior_notice_audit":
            r["shard_assignment"] = ""

    return records, word_match_count


def fetch_pubmed_records(pmids: list[str], batch_size: int = 200, pause_s: float = 0.4) -> dict[str, dict]:
    """Fetch MEDLINE metadata from NCBI PubMed E-utilities efetch for target PMIDs."""
    endpoint = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    out: dict[str, dict] = {}
    for start in range(0, len(pmids), batch_size):
        chunk = pmids[start : start + batch_size]
        payload = urllib.parse.urlencode(
            {"db": "pubmed", "retmode": "xml", "id": ",".join(chunk)}
        ).encode("utf-8")
        req = urllib.request.Request(endpoint, data=payload, method="POST")
        req.add_header("User-Agent", "asthma-audit-public-reproduction/1.0")
        with urllib.request.urlopen(req, timeout=60) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        for art in root.findall(".//PubmedArticle"):
            pmid = (art.findtext(".//MedlineCitation/PMID") or "").strip()
            if not pmid:
                continue
            title_el = art.find(".//Article/ArticleTitle")
            title = "".join(title_el.itertext()) if title_el is not None else ""
            journal = (
                art.findtext(".//MedlineJournalInfo/MedlineTA")
                or art.findtext(".//Journal/ISOAbbreviation")
                or art.findtext(".//Journal/Title")
                or ""
            )
            year = (
                art.findtext(".//Journal/JournalIssue/PubDate/Year")
                or (art.findtext(".//Journal/JournalIssue/PubDate/MedlineDate") or "")[:4]
                or ""
            )
            doi = ""
            pmcid = ""
            for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
                id_type = aid.attrib.get("IdType")
                val = (aid.text or "").strip()
                if id_type == "doi" and not doi:
                    doi = val
                elif id_type == "pmc" and not pmcid:
                    pmcid = val
            pub_types = [
                (pt.text or "").strip()
                for pt in art.findall(".//PublicationTypeList/PublicationType")
                if (pt.text or "").strip()
            ]
            out[f"MED:{pmid}"] = {
                "source": "MED",
                "id": pmid,
                "pmid": pmid,
                "pmcid": pmcid,
                "doi": doi,
                "pubYear": year,
                "journalTitle": journal,
                "title": title,
                "pubTypeList": {"pubType": pub_types},
                "isOpenAccess": "",
            }
        if start + batch_size < len(pmids):
            time.sleep(pause_s)
    return out


def print_summary(records: list[dict], word_match_count: int) -> None:
    novel = [r for r in records if r["dedup_status"] != "dedup_prior_notice_audit"]
    dedup = [r for r in records if r["dedup_status"] == "dedup_prior_notice_audit"]
    print(f"Total candidates: {len(records)} ({len(novel)} novel + {len(dedup)} dedup_prior_notice_audit)")
    print(f"  word \\basthma\\b inside title: {word_match_count} (substring-only diff: {len(records) - word_match_count})")
    print("  novel trial_pubtype_group:", dict(sorted(collections.Counter(r["_pt_group"] for r in novel).items())))
    print("  dedup trial_pubtype_group:", dict(sorted(collections.Counter(r["_pt_group"] for r in dedup).items())))
    print("  total trial_pubtype_group:", dict(sorted(collections.Counter(r["_pt_group"] for r in records).items())))
    novel_rct_rand = sum(1 for r in novel if r["_pt_group"] in ("RCT_only", "RCT+CCT"))
    novel_cct_only = sum(1 for r in novel if r["_pt_group"] == "CCT_only")
    novel_srma = sum(1 for r in novel if r["study_category"] == "SR/MA")
    print(
        f"  novel breakdown: {novel_rct_rand} indexed randomized (RCT/RCT+CCT) + "
        f"{novel_cct_only} CCT-only + {novel_srma} SR/MA = {novel_rct_rand + novel_cct_only + novel_srma}"
    )


def write_csv(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CANDIDATE_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(records)


def compare_with_existing(records: list[dict]) -> int:
    with CANDIDATES_CSV.open(newline="", encoding="utf-8") as f:
        existing = list(csv.DictReader(f))
    rebuilt = [{k: r.get(k, "") for k in CANDIDATE_FIELDS} for r in records]
    if len(existing) != len(rebuilt):
        print(f"MISMATCH: existing {len(existing)} rows vs rebuilt {len(rebuilt)} rows", file=sys.stderr)
        return 1
    diffs = 0
    for i, (exp, got) in enumerate(zip(existing, rebuilt), 1):
        for col in CANDIDATE_FIELDS:
            if exp[col] != got[col]:
                print(
                    f"DIFF row {i} ({exp.get('candidate_id')}) col={col}: existing={exp[col]!r} vs rebuilt={got[col]!r}",
                    file=sys.stderr,
                )
                diffs += 1
                if diffs >= 25:
                    print("... stopping after 25 diffs", file=sys.stderr)
                    return 1
    if diffs:
        return 1
    print(f"EXACT MATCH: all {len(rebuilt)} rows x {len(CANDIDATE_FIELDS)} columns match {CANDIDATES_CSV.name}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reproduce correction-trials candidate selection from unresolved.csv."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="Verify local reproduction against candidates.csv (default).",
    )
    mode.add_argument(
        "--write",
        action="store_true",
        help="Regenerate candidates.csv from unresolved.csv and .local/direct/*.json.gz.",
    )
    mode.add_argument(
        "--public-fetch",
        action="store_true",
        help="Fetch target metadata from NCBI PubMed E-utilities efetch (no .local/direct required).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="Output CSV path for --public-fetch (required with --public-fetch).",
    )
    args = parser.parse_args()

    if args.public_fetch and not args.out:
        parser.error("--public-fetch requires --out <path>")

    erratum_rows_by_rec, total_unresolved = load_erratum_rows()
    erratum_row_count = sum(len(v) for v in erratum_rows_by_rec.values())
    target_keys = set(erratum_rows_by_rec.keys())
    print(
        f"Loaded {total_unresolved} rows from {UNRESOLVED_CSV.relative_to(REPO_ROOT)}: "
        f"{erratum_row_count} 'Erratum in' rows, {len(target_keys)} unique target IDs"
    )

    if args.public_fetch:
        pmids = sorted(
            {k.split(":", 1)[1] for k in target_keys if k.startswith("MED:")},
            key=lambda x: int(x) if x.isdigit() else 0,
        )
        print(f"Fetching {len(pmids)} PMIDs from NCBI PubMed E-utilities efetch...")
        matched = fetch_pubmed_records(pmids)
        print(f"Fetched {len(matched)}/{len(pmids)} PubMed XML records")
    else:
        matched, n_pages, n_scanned = load_direct_matches(target_keys)
        print(f"Scanned {n_pages} direct snapshot pages ({n_scanned} records); matched {len(matched)}/{len(target_keys)}")

    # Pre-filter to candidate keys before scanning prior research files for dedup.
    prelim_records = {}
    for key, rec in matched.items():
        title = clean_text(rec.get("title"))
        pts = set((rec.get("pubTypeList") or {}).get("pubType") or [])
        if RE_SUBSTR.search(title) and (pts & ALL_TARGET_TYPES):
            prelim_records[key] = rec

    prior_hits = scan_prior_hits(prelim_records)
    records, word_match_count = build_candidate_rows(matched, erratum_rows_by_rec, prior_hits)
    print_summary(records, word_match_count)

    if args.public_fetch:
        write_csv(args.out, records)
        print(f"Wrote public-source candidate table to {args.out}")
        return 0
    if args.write:
        write_csv(CANDIDATES_CSV, records)
        print(f"Wrote {CANDIDATES_CSV}")
        return 0
    return compare_with_existing(records)


if __name__ == "__main__":
    raise SystemExit(main())
