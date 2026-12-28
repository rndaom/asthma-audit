#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Extract the consolidated historical-broad queue of
direct_asthma unchecked-PDF / access-limited notices across broad-0250..broad-0700.

Deduplicates against research/notices/historical/historical_recovery.csv and
research/clinical/correction-trials/{corrections_audit,candidates}.csv, and
writes scratch/historical_broad_queue.csv and scratch/queue_summary.json.
"""

import csv
import json
import re
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = REPO_ROOT / "research" / "notices" / "historical-broad"
SCRATCH = OUT_DIR / "scratch"
OUT_CSV = SCRATCH / "historical_broad_queue.csv"
OUT_JSON = SCRATCH / "queue_summary.json"
CHECKED_DATE = "2026-12-28"

BATCHES = [
    ("broad-0250", "research/notices/broad-0250/broad_0250_dispositions.csv", "b250_id"),
    ("broad-0300", "research/notices/broad-0300/broad_0300_dispositions.csv", "b300_id"),
    ("broad-0400", "research/notices/broad-0400/broad_0400_dispositions.csv", "b400_id"),
    ("broad-0500", "research/notices/broad-0500/broad_0500_dispositions.csv", "b500_id"),
    ("broad-0600", "research/notices/broad-0600/broad_0600_dispositions.csv", "b600_id"),
    ("broad-0700", "research/notices/broad-0700/broad_0700_dispositions.csv", "b700_id"),
]


def norm_doi(s):
    if not s:
        return ""
    s = s.strip().lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", s).strip().rstrip(".,;)")


def norm_pmcid(s):
    if not s:
        return ""
    m = re.search(r"PMC(\d+)", str(s).strip().upper())
    return f"PMC{m.group(1)}" if m else ""


def load_exclusions():
    keys, dois, pmcs = set(), set(), set()

    def reg(src, rid, doi, pmc):
        s = (src or "").strip()
        r = (rid or "").strip()
        if s and r:
            keys.add((s, r))
        nd = norm_doi(doi)
        if nd:
            dois.add(nd)
        np = norm_pmcid(pmc)
        if np:
            pmcs.add(np)

    # research/notices/historical/*.csv
    hist_dir = REPO_ROOT / "research" / "notices" / "historical"
    for p in sorted(hist_dir.glob("*.csv")):
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                reg(r.get("source", ""), r.get("record_id", ""), r.get("doi", ""), r.get("pmcid", ""))

    # research/clinical/correction-trials/{corrections_audit,candidates}.csv
    ct_dir = REPO_ROOT / "research" / "clinical" / "correction-trials"
    for fn in ("corrections_audit.csv", "candidates.csv"):
        p = ct_dir / fn
        if not p.exists():
            continue
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                pm = (r.get("pmid") or "").strip()
                if pm:
                    keys.add(("MED", pm))
                reg("", "", r.get("doi", ""), r.get("pmcid", ""))
                for blob in (r.get("erratum_pmid_or_doi", ""), r.get("erratum_url", "")):
                    for d in re.findall(r"10\.\d{4,9}/[^\s,;\"'<>)\]]+", blob, re.I):
                        dois.add(norm_doi(d))
                    for m in re.finditer(r"PMC(\d+)", blob, re.I):
                        pmcs.add(f"PMC{m.group(1)}")
    return keys, dois, pmcs


def main():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    ex_keys, ex_dois, ex_pmcs = load_exclusions()

    selected = []
    excluded = []
    by_batch = Counter()
    seen_local = set()

    for batch, rel, id_col in BATCHES:
        p = REPO_ROOT / rel
        if not p.exists():
            continue
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r.get("asthma_relevance", "").strip() != "direct_asthma":
                    continue
                acc = r.get("access_status_detail", "").strip()
                disp = r.get("disposition_group", "").strip()
                if acc != "xml_body_absent_pdf_unchecked_or_unavailable" and disp != "unknown_or_access_limited":
                    continue
                src = r.get("source", "").strip()
                rid = r.get("record_id", "").strip()
                doi = norm_doi(r.get("doi", ""))
                pmc = norm_pmcid(r.get("pmcid", "") or (rid if src == "PMC" else ""))
                k = (src, rid)

                if k in ex_keys or (doi and doi in ex_dois) or (pmc and pmc in ex_pmcs):
                    excluded.append({"origin_batch": batch, "origin_row_id": r.get(id_col, ""), "source": src, "record_id": rid, "pmcid": pmc, "reason": "excluded_prior_historical_or_ct"})
                    continue
                if k in seen_local:
                    excluded.append({"origin_batch": batch, "origin_row_id": r.get(id_col, ""), "source": src, "record_id": rid, "pmcid": pmc, "reason": "duplicate_across_batches"})
                    continue
                seen_local.add(k)
                by_batch[batch] += 1
                selected.append({
                    "origin_batch": batch,
                    "origin_row_id": r.get(id_col, ""),
                    "snapshot_file": r.get("snapshot_file", ""),
                    "source": src,
                    "record_id": rid,
                    "pmcid": pmc,
                    "doi": doi,
                    "year": r.get("year", ""),
                    "journal": r.get("journal", ""),
                    "title": r.get("title", ""),
                    "previous_disposition_group": disp,
                    "previous_notice_subtype": r.get("notice_subtype", ""),
                    "previous_access_status_detail": acc,
                    "checked_date": CHECKED_DATE,
                })

    cols = [
        "origin_batch", "origin_row_id", "snapshot_file", "source", "record_id",
        "pmcid", "doi", "year", "journal", "title", "previous_disposition_group",
        "previous_notice_subtype", "previous_access_status_detail", "checked_date",
    ]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(selected)

    summary = {
        "checked_date": CHECKED_DATE,
        "total_queue_rows": len(selected),
        "by_batch": dict(sorted(by_batch.items())),
        "excluded_count": len(excluded),
        "excluded_items": excluded,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"[hb-queue] total_queue_rows={len(selected)}")
    print(f"[hb-queue] by_batch={dict(sorted(by_batch.items()))}")
    print(f"[hb-queue] excluded_count={len(excluded)}")
    for b, n in sorted(by_batch.items()):
        ids = [x["pmcid"] or x["record_id"] for x in selected if x["origin_batch"] == b]
        print(f"  {b} ({n}): {ids}")


if __name__ == "__main__":
    main()
