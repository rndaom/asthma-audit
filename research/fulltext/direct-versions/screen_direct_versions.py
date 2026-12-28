#!/usr/bin/env python3
"""Screen multi-version direct PMC OA XMLs (v2/v3/v4) and diff against v1 flags."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from itertools import islice
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
FULLTEXT_DIR = ROOT / "research" / "fulltext"
if str(FULLTEXT_DIR) not in sys.path:
    sys.path.insert(0, str(FULLTEXT_DIR))

import collect  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent
VERSIONS_CSV = ROOT / "research" / "discovery" / "pmc" / "versions.csv"
DIRECT_FILES_CSV = FULLTEXT_DIR / "direct" / "files.csv"
DIRECT_CANDS_CSV = FULLTEXT_DIR / "direct" / "candidates.csv"
CACHE_JSONL = ROOT / ".local" / "fulltext" / "direct_versions.jsonl"

FILE_COLS = [
    "pmcid", "version", "shard", "utc", "sha256", "status", "attempts",
    "tables", "mentions", "aggregate_counts", "intervals", "regression",
    "scales", "t_pairs", "flags", "t_flags", "errors", "article_type",
]
CAND_COLS = [
    "pmcid", "version", "table", "row", "col", "method", "rule", "numbers", "qualifier",
]
DIFF_COLS = [
    "pmcid", "v1_status", "later_version", "later_status", "diff_category",
    "table", "row", "col", "method", "rule", "v1_numbers", "later_numbers",
    "v1_qualifier", "later_qualifier",
]


def load_jobs():
    direct_shard = {}
    if DIRECT_FILES_CSV.exists():
        with DIRECT_FILES_CSV.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                direct_shard[r["pmcid"]] = int(r["shard"]) if r["shard"].isdigit() else 0

    jobs = []
    odd_tokens = []
    with VERSIONS_CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("direct") != "Y" or "|" not in r.get("versions", ""):
                continue
            pmcid = r["pmcid"].strip()
            vs = [v.strip() for v in r["versions"].split("|") if v.strip()]
            for v in vs:
                if v == "1":
                    continue
                if v in ("2", "3", "4"):
                    jobs.append((pmcid, direct_shard.get(pmcid, 0), int(v)))
                else:
                    odd_tokens.append({"pmcid": pmcid, "versions": r["versions"], "skipped_token": v})
    return jobs, odd_tokens


def extract_cands(rec):
    pmcid = rec["pmcid"]
    ver = str(rec["version"])
    out = []
    for fl in rec.get("flags", []):
        nums = "|".join(format(x, ".10g") if isinstance(x, float) else str(x) for x in fl.get("numbers", []))
        out.append({
            "pmcid": pmcid,
            "version": ver,
            "table": str(fl.get("table", "")),
            "row": str(fl.get("row", "")),
            "col": str(fl.get("col", "")),
            "method": fl.get("method", ""),
            "rule": fl.get("rule", ""),
            "numbers": nums,
            "qualifier": fl.get("detail", ""),
        })
    for pr in rec.get("pairs", []):
        if len(pr) >= 8 and pr[7]:
            table, row, col, direction, t_val, p_val, p_bound, _ = pr[:8]
            out.append({
                "pmcid": pmcid,
                "version": ver,
                "table": str(table),
                "row": str(row),
                "col": str(col),
                "method": "t_pairs",
                "rule": direction,
                "numbers": f"{t_val}|{p_val}|{p_bound}",
                "qualifier": "",
            })
    return out


def fetch_all(jobs, rate, workers, limit=None):
    CACHE_JSONL.parent.mkdir(parents=True, exist_ok=True)
    done = {}
    if CACHE_JSONL.exists() and CACHE_JSONL.stat().st_size:
        with CACHE_JSONL.open(encoding="utf-8") as f:
            for line in f:
                if line.endswith("\n"):
                    rec = json.loads(line)
                    done[(rec["pmcid"], int(rec["version"]))] = rec

    pending = [j for j in jobs if (j[0], j[2]) not in done]
    if limit is not None:
        pending = pending[:limit]
    print(f"Jobs total={len(jobs)}, already_cached={len(done)}, pending={len(pending)}", flush=True)

    if pending:
        pace = collect.Pace(rate)
        counts = Counter()
        with CACHE_JSONL.open("a", encoding="utf-8") as out, ThreadPoolExecutor(workers) as pool:
            for idx in range(0, len(pending), 4 * workers):
                if (ROOT / ".local" / "stop").exists():
                    print("Stop file detected; halting cleanly.", flush=True)
                    break
                batch = pending[idx : idx + 4 * workers]
                for rec in pool.map(lambda item: collect.fetch(item, pace), batch):
                    if not rec:
                        continue
                    done[(rec["pmcid"], int(rec["version"]))] = rec
                    counts[rec.get("status", "unknown")] += 1
                    out.write(json.dumps(rec, allow_nan=False, separators=(",", ":")) + "\n")
                    out.flush()
                processed = sum(counts.values())
                if processed % 100 < 4 * workers or processed == len(pending):
                    print(f"Progress {processed}/{len(pending)}: {dict(counts)}", flush=True)
    return done


def export_outputs(jobs, odd_tokens, done):
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Load v1 status and v1 candidates for multi-version PMCIDs
    mv_pmcs = {j[0] for j in jobs}
    v1_status = {}
    with DIRECT_FILES_CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["pmcid"] in mv_pmcs:
                v1_status[r["pmcid"]] = r["status"]

    v1_cands = defaultdict(list)
    with DIRECT_CANDS_CSV.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["pmcid"] in mv_pmcs:
                v1_cands[r["pmcid"]].append(r)

    file_rows = []
    cand_rows = []
    diff_rows = []
    status_c = Counter()
    diff_c = Counter()

    for pmcid, shard, ver in sorted(jobs):
        rec = done.get((pmcid, ver))
        if not rec:
            continue
        st = rec.get("status", "")
        status_c[st] += 1
        checks = rec.get("checks", {})
        pairs = rec.get("pairs", [])
        t_flags = sum(x[7] for x in pairs) if pairs else 0
        errs = rec.get("errors", {})
        err_str = ";".join(f"{k}:{v}" for k, v in sorted(errs.items())) if errs else ""
        file_rows.append({
            "pmcid": pmcid,
            "version": str(ver),
            "shard": f"{shard:04d}",
            "utc": rec.get("date", ""),
            "sha256": rec.get("sha256", ""),
            "status": st,
            "attempts": ";".join(rec.get("attempts", [])),
            "tables": str(rec.get("tables", "")),
            "mentions": "|".join(rec.get("mentions", [])),
            "aggregate_counts": str(checks.get("aggregate_counts", "")),
            "intervals": str(checks.get("intervals", "")),
            "regression": str(checks.get("regression", "")),
            "scales": str(checks.get("scales", "")),
            "t_pairs": str(len(pairs)),
            "flags": str(len(rec.get("flags", []))),
            "t_flags": str(t_flags),
            "errors": err_str,
            "article_type": rec.get("article_type", ""),
        })

        later_cands = extract_cands(rec)
        cand_rows.extend(later_cands)

        # Diff v1 flags vs this later version flags (normalize numeric tokens e.g. 40.0 == 40)
        def norm_nums(s):
            parts = []
            for tok in (s or "").split("|"):
                try:
                    parts.append(format(float(tok), ".10g"))
                except ValueError:
                    parts.append(tok)
            return "|".join(parts)

        def key_full(c):
            return (c["table"], c["row"], c["col"], c["method"], c["rule"], norm_nums(c["numbers"]), c["qualifier"])

        v1_list = v1_cands.get(pmcid, [])
        if st != "parsed" and not later_cands and not v1_list:
            continue

        if st != "parsed":
            for c in v1_list:
                diff_c["later_version_unavailable"] += 1
                diff_rows.append({
                    "pmcid": pmcid,
                    "v1_status": v1_status.get(pmcid, "absent"),
                    "later_version": str(ver),
                    "later_status": st,
                    "diff_category": "later_version_unavailable",
                    "table": c["table"], "row": c["row"], "col": c["col"],
                    "method": c["method"], "rule": c["rule"],
                    "v1_numbers": c["numbers"], "later_numbers": "",
                    "v1_qualifier": c["qualifier"], "later_qualifier": "",
                })
            continue

        v1_set = {key_full(c): c for c in v1_list}
        later_set = {key_full(c): c for c in later_cands}

        for k, c in v1_set.items():
            if k in later_set:
                diff_c["persisted_unchanged"] += 1
                diff_rows.append({
                    "pmcid": pmcid,
                    "v1_status": v1_status.get(pmcid, "absent"),
                    "later_version": str(ver),
                    "later_status": st,
                    "diff_category": "persisted_unchanged",
                    "table": c["table"], "row": c["row"], "col": c["col"],
                    "method": c["method"], "rule": c["rule"],
                    "v1_numbers": c["numbers"], "later_numbers": c["numbers"],
                    "v1_qualifier": c["qualifier"], "later_qualifier": c["qualifier"],
                })
            else:
                diff_c["resolved_in_later_version"] += 1
                diff_rows.append({
                    "pmcid": pmcid,
                    "v1_status": v1_status.get(pmcid, "absent"),
                    "later_version": str(ver),
                    "later_status": st,
                    "diff_category": "resolved_in_later_version",
                    "table": c["table"], "row": c["row"], "col": c["col"],
                    "method": c["method"], "rule": c["rule"],
                    "v1_numbers": c["numbers"], "later_numbers": "",
                    "v1_qualifier": c["qualifier"], "later_qualifier": "",
                })

        for k, c in later_set.items():
            if k not in v1_set:
                diff_c["new_in_later_version"] += 1
                diff_rows.append({
                    "pmcid": pmcid,
                    "v1_status": v1_status.get(pmcid, "absent"),
                    "later_version": str(ver),
                    "later_status": st,
                    "diff_category": "new_in_later_version",
                    "table": c["table"], "row": c["row"], "col": c["col"],
                    "method": c["method"], "rule": c["rule"],
                    "v1_numbers": "", "later_numbers": c["numbers"],
                    "v1_qualifier": "", "later_qualifier": c["qualifier"],
                })

    with (OUT_DIR / "files.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FILE_COLS)
        w.writeheader()
        w.writerows(file_rows)

    with (OUT_DIR / "candidates.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAND_COLS)
        w.writeheader()
        w.writerows(cand_rows)

    with (OUT_DIR / "v1_vs_v2_diffs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=DIFF_COLS)
        w.writeheader()
        w.writerows(diff_rows)

    summary = {
        "multi_version_direct_pmcids": len(mv_pmcs),
        "later_version_jobs": len(jobs),
        "skipped_non_standard_version_tokens": odd_tokens,
        "status_counts": dict(status_c),
        "total_later_version_flags": len(cand_rows),
        "diff_counts": dict(diff_c),
        "unique_pmcids_with_resolved_flags": len({r["pmcid"] for r in diff_rows if r["diff_category"] == "resolved_in_later_version"}),
        "unique_pmcids_with_new_flags": len({r["pmcid"] for r in diff_rows if r["diff_category"] == "new_in_later_version"}),
        "unique_pmcids_with_persisted_flags": len({r["pmcid"] for r in diff_rows if r["diff_category"] == "persisted_unchanged"}),
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("\nSUMMARY:", json.dumps(summary, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rate", type=float, default=2.0)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--export-only", action="store_true")
    args = parser.parse_args()
    if not 0 < args.rate <= 4:
        parser.error("Use a positive rate <= 4 req/sec")

    jobs, odd_tokens = load_jobs()
    if args.export_only:
        done = {}
        if CACHE_JSONL.exists():
            with CACHE_JSONL.open(encoding="utf-8") as f:
                for line in f:
                    if line.endswith("\n"):
                        rec = json.loads(line)
                        done[(rec["pmcid"], int(rec["version"]))] = rec
    else:
        done = fetch_all(jobs, args.rate, args.workers, args.limit)
    export_outputs(jobs, odd_tokens, done)


if __name__ == "__main__":
    main()
