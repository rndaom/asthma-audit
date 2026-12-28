#!/usr/bin/env python3
"""Offline triage utility for flagged records exported from broad full-text scans.

Assigns every row in candidates.csv to exactly one mutually exclusive tier:
- tier1_title_abstract_keyword_table: broad index match == "title" OR mentions
  tokens intersect {"title", "abstract", "keyword", "table"}
- tier2_body_high_signal: remaining rows with "body" in mentions tokens AND
  method in {"intervals", "regression", "t_pairs"}
- tier3_incidental_or_reference_only: all remaining rows
"""

import argparse
import csv
import json
import tempfile
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
HIGH_SIGNAL_METHODS = {"intervals", "regression", "t_pairs"}
TIER1_MENTION_TOKENS = {"title", "abstract", "keyword", "table"}

TIER1 = "tier1_title_abstract_keyword_table"
TIER2 = "tier2_body_high_signal"
TIER3 = "tier3_incidental_or_reference_only"

OUT_COLUMNS = [
    "pmcid",
    "version",
    "shard",
    "broad_match",
    "mentions",
    "versions_available",
    "table",
    "row",
    "col",
    "method",
    "rule",
    "numbers",
    "qualifier",
    "tier",
    "tier_reason",
]


def load_files_meta(files_csv):
    meta = {}
    with open(files_csv, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            key = (r.get("pmcid", "").strip(), r.get("version", "").strip())
            meta[key] = r
    return meta


def load_broad_match(broad_index_dir):
    match_by_pmc = {}
    if not broad_index_dir.exists():
        return match_by_pmc
    for p in sorted(broad_index_dir.glob("index-*.csv")):
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                pmc = (r.get("pmcid") or "").strip().upper()
                if not pmc and r.get("source", "").strip().upper() == "PMC":
                    pmc = r.get("id", "").strip().upper()
                if pmc:
                    m = (r.get("match") or "").strip().lower()
                    prev = match_by_pmc.get(pmc, "")
                    if prev != "title":
                        match_by_pmc[pmc] = m
    return match_by_pmc


def load_versions(versions_csv):
    versions = {}
    if not versions_csv.exists():
        return versions
    with open(versions_csv, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            pmc = (r.get("pmcid") or "").strip().upper()
            if pmc:
                versions[pmc] = (r.get("versions") or "").strip()
    return versions


def assign_tier(broad_match, mentions, method):
    m_low = (broad_match or "").strip().lower()
    tokens = {tok.strip().lower() for tok in (mentions or "").split("|") if tok.strip()}
    meth = (method or "").strip().lower()

    if m_low == "title":
        return TIER1, "broad_match_title"
    t1_hits = sorted(tokens & TIER1_MENTION_TOKENS)
    if t1_hits:
        return TIER1, "mentions_" + "_".join(t1_hits)
    if "body" in tokens and meth in HIGH_SIGNAL_METHODS:
        return TIER2, f"body_high_signal_{meth}"
    return TIER3, "incidental_or_reference_only"


def triage_broad(in_dir, broad_index_dir, versions_csv, out_csv, summary_json=None):
    files_csv = in_dir / "files.csv"
    candidates_csv = in_dir / "candidates.csv"
    if not candidates_csv.exists():
        raise FileNotFoundError(f"Missing candidates file: {candidates_csv}")

    files_meta = load_files_meta(files_csv) if files_csv.exists() else {}
    broad_match_map = load_broad_match(broad_index_dir)
    versions_map = load_versions(versions_csv)

    with open(candidates_csv, newline="", encoding="utf-8-sig") as f:
        candidates = list(csv.DictReader(f))

    out_rows = []
    tier_counts = Counter()
    shard_counts = Counter()
    rule_counts = Counter()

    for c in candidates:
        pmc = (c.get("pmcid") or "").strip().upper()
        ver = (c.get("version") or "").strip()
        fm = files_meta.get((pmc, ver), {})
        shard = (fm.get("shard") or "").strip()
        mentions = (fm.get("mentions") or "").strip()
        bmatch = broad_match_map.get(pmc, "")
        vers_avail = versions_map.get(pmc, "")
        method = (c.get("method") or "").strip()
        rule = (c.get("rule") or "").strip()

        tier, reason = assign_tier(bmatch, mentions, method)
        tier_counts[tier] += 1
        shard_counts[shard or "unknown"] += 1
        rule_counts[rule or "unknown"] += 1

        out_rows.append({
            "pmcid": pmc,
            "version": ver,
            "shard": shard,
            "broad_match": bmatch,
            "mentions": mentions,
            "versions_available": vers_avail,
            "table": (c.get("table") or "").strip(),
            "row": (c.get("row") or "").strip(),
            "col": (c.get("col") or "").strip(),
            "method": method,
            "rule": rule,
            "numbers": (c.get("numbers") or "").strip(),
            "qualifier": (c.get("qualifier") or "").strip(),
            "tier": tier,
            "tier_reason": reason,
        })

    assert len(out_rows) == len(candidates), "Set closure mismatch"
    assert sum(tier_counts.values()) == len(candidates), "Tier count mismatch"

    out_rows.sort(key=lambda r: (r["tier"], r["shard"], r["pmcid"], r["version"], r["table"], r["row"], r["col"]))
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=OUT_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(out_rows)

    summary = {
        "input_candidates": len(candidates),
        "output_rows": len(out_rows),
        "closure_verified": len(out_rows) == len(candidates),
        "by_tier": dict(sorted(tier_counts.items())),
        "by_shard": dict(sorted(shard_counts.items())),
        "by_rule": dict(sorted(rule_counts.items())),
    }
    if summary_json is not None:
        summary_json.parent.mkdir(parents=True, exist_ok=True)
        summary_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Triage complete: {len(out_rows)}/{len(candidates)} rows written to {out_csv}")
    print("By tier:", summary["by_tier"])
    print("By shard:", summary["by_shard"])
    print("By rule:", summary["by_rule"])
    return summary


def run_self_test():
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        in_dir = td / "broad"
        b_dir = td / "broad_index"
        in_dir.mkdir()
        b_dir.mkdir()

        (in_dir / "files.csv").write_text(
            "pmcid,version,shard,mentions\n"
            "PMC1,1,0000,\n"
            "PMC2,1,0000,abstract|table\n"
            "PMC3,1,0025,body\n"
            "PMC4,1,0025,body\n"
            "PMC5,1,0025,reference\n",
            encoding="utf-8",
        )
        (in_dir / "candidates.csv").write_text(
            "pmcid,version,table,row,col,method,rule,numbers,qualifier\n"
            "PMC1,1,1,2,3,aggregate_counts,fraction_percent,10|20|60.0,\n"
            "PMC2,1,2,1,2,aggregate_counts,fraction_percent,5|10|40.0,\n"
            "PMC3,1,3,4,5,intervals,ci_outside,1.2|1.5|2.0,\n"
            "PMC4,1,4,1,1,aggregate_counts,fraction_percent,1|10|15.0,\n"
            "PMC5,1,5,1,1,regression,coef_outside,0.1|0.2|0.5,\n",
            encoding="utf-8",
        )
        (b_dir / "index-0000.csv").write_text(
            "source,id,pmcid,match\n"
            "PMC,PMC1,PMC1,title\n"
            "PMC,PMC2,PMC2,other\n"
            "PMC,PMC3,PMC3,other\n"
            "PMC,PMC4,PMC4,other\n"
            "PMC,PMC5,PMC5,other\n",
            encoding="utf-8",
        )
        versions_csv = td / "versions.csv"
        versions_csv.write_text(
            "pmcid,direct,broad,versions\n"
            "PMC1,,Y,1|2\n"
            "PMC2,,Y,1\n"
            "PMC3,,Y,1\n"
            "PMC4,,Y,1\n"
            "PMC5,,Y,1\n",
            encoding="utf-8",
        )
        out_csv = td / "triage.csv"
        summary = triage_broad(in_dir, b_dir, versions_csv, out_csv)
        assert summary["closure_verified"] is True
        assert summary["output_rows"] == 5
        assert summary["by_tier"] == {TIER1: 2, TIER2: 1, TIER3: 2}, summary["by_tier"]
        with open(out_csv, newline="", encoding="utf-8") as f:
            rows = {r["pmcid"]: r for r in csv.DictReader(f)}
        assert rows["PMC1"]["tier"] == TIER1 and rows["PMC1"]["versions_available"] == "1|2"
        assert rows["PMC2"]["tier"] == TIER1 and rows["PMC2"]["tier_reason"] == "mentions_abstract_table"
        assert rows["PMC3"]["tier"] == TIER2 and rows["PMC3"]["tier_reason"] == "body_high_signal_intervals"
        assert rows["PMC4"]["tier"] == TIER3
        assert rows["PMC5"]["tier"] == TIER3
    print("Self-test passed.")


def main():
    parser = argparse.ArgumentParser(description="Assign flagged broad full-text records to three mutually exclusive tiers.")
    parser.add_argument("--in-dir", type=Path, default=REPO_ROOT / "research" / "fulltext" / "broad")
    parser.add_argument("--broad-index-dir", type=Path, default=REPO_ROOT / "data" / "broad")
    parser.add_argument("--versions", type=Path, default=REPO_ROOT / "research" / "discovery" / "pmc" / "versions.csv")
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "research" / "fulltext" / "broad" / "triage.csv")
    parser.add_argument("--summary-json", type=Path, default=None)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    triage_broad(args.in_dir, args.broad_index_dir, args.versions, args.out, args.summary_json)


if __name__ == "__main__":
    main()
