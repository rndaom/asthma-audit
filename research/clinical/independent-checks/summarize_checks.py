#!/usr/bin/env python3
"""Merge the five family independent-check CSVs into combined and summary tables."""

import collections
import csv
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
FAMILIES = ["counts", "partitions", "significance", "signed", "probabilities"]
OUT_ALL = BASE / "all_independent_checks.csv"
OUT_COUNTS = BASE / "summary_counts.csv"

SHARED_COLS = [
    "check_id",
    "abstracts_family",
    "pmid",
    "pmcid",
    "doi",
    "pub_year",
    "journal",
    "priority_flag",
    "emerging_claim",
    "primary_source_url",
    "access_date",
    "access_status",
    "challenge_verdict",
    "alternate_or_correction_check",
    "conclusion_impact",
    "primary_locator_and_notes",
]

MERGED_COLS = SHARED_COLS + ["is_priority_7", "cross_family_overlap"]

VALID_VERDICTS = {
    "confirmed_material_in_primary",
    "confirmed_abstract_typo_primary_intact",
    "confirmed_in_abstract_full_text_unverified",
    "refuted_parser_or_extraction_artifact",
    "refuted_alternate_method_or_convention",
    "resolved_by_published_correction_or_disclosure",
    "unresolved_access_limited",
}

PRIORITY_7 = {
    "15858257",
    "27001656",
    "20153575",
    "41689221",
    "40726673",
    "39606605",
    "23179603",
}

VERDICT_ORDER = [
    "confirmed_material_in_primary",
    "confirmed_abstract_typo_primary_intact",
    "confirmed_in_abstract_full_text_unverified",
    "refuted_parser_or_extraction_artifact",
    "refuted_alternate_method_or_convention",
    "resolved_by_published_correction_or_disclosure",
    "unresolved_access_limited",
]


def record_key(row: dict) -> str:
    pmid = row["pmid"].strip()
    if pmid:
        return f"ID:{pmid}"
    pmcid = row["pmcid"].strip()
    if pmcid:
        return f"PMCID:{pmcid}"
    m = re.search(r"\b(PPR\d+)\b", row["primary_source_url"] + " " + row["primary_locator_and_notes"])
    if m:
        return f"PPR:{m.group(1)}"
    return f"CHECK:{row['check_id']}"


def decade_label(year_str: str) -> str:
    m = re.search(r"(\d{4})", year_str)
    if not m:
        return "unknown"
    return f"{(int(m.group(1)) // 10) * 10}s"


def main() -> None:
    rows = []
    seen_cids = set()
    key_families = collections.defaultdict(set)

    for fam in FAMILIES:
        path = BASE / f"{fam}_check.csv"
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)
            if header != SHARED_COLS:
                raise ValueError(f"{path.name}: unexpected header {header}")
            for raw in reader:
                if len(raw) != len(SHARED_COLS):
                    raise ValueError(f"{path.name}: row width {len(raw)} != {len(SHARED_COLS)}")
                row = dict(zip(SHARED_COLS, raw))
                if row["abstracts_family"] != fam:
                    raise ValueError(f"{path.name}: row family {row['abstracts_family']!r} != {fam!r}")
                cid = row["check_id"]
                if cid in seen_cids:
                    raise ValueError(f"Duplicate check_id: {cid}")
                seen_cids.add(cid)
                if row["challenge_verdict"] not in VALID_VERDICTS:
                    raise ValueError(f"{path.name}: {cid} invalid verdict {row['challenge_verdict']!r}")
                rk = record_key(row)
                key_families[rk].add(fam)
                row["_record_key"] = rk
                rows.append(row)

    # Mark Priority-7 and cross-family overlapping record keys.
    for row in rows:
        row["is_priority_7"] = "YES" if row["pmid"].strip() in PRIORITY_7 else "NO"
        fams = sorted(key_families[row["_record_key"]])
        if len(fams) > 1:
            row["cross_family_overlap"] = ";".join(fams)
        else:
            row["cross_family_overlap"] = ""

    with OUT_ALL.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MERGED_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    summary_fields = ["dimension", "category"] + FAMILIES + ["total_rows", "unique_record_ids"]
    summary_rows = []

    def add_dimension(dim_name: str, cat_fn, order=None) -> None:
        buckets = collections.defaultdict(lambda: collections.Counter())
        bucket_keys = collections.defaultdict(set)
        for r in rows:
            cat = cat_fn(r)
            buckets[cat][r["abstracts_family"]] += 1
            bucket_keys[cat].add(r["_record_key"])
        cats = list(order) if order is not None else sorted(buckets.keys())
        for cat in cats:
            if order is None or cat in buckets or cat in VALID_VERDICTS:
                c = buckets[cat]
                summary_rows.append(
                    {
                        "dimension": dim_name,
                        "category": cat,
                        **{fam: c[fam] for fam in FAMILIES},
                        "total_rows": sum(c.values()),
                        "unique_record_ids": len(bucket_keys[cat]),
                    }
                )

    add_dimension("overall", lambda r: "all_audited_rows")
    add_dimension("challenge_verdict", lambda r: r["challenge_verdict"], order=VERDICT_ORDER)
    add_dimension("is_priority_7", lambda r: r["is_priority_7"], order=["YES", "NO"])
    add_dimension("has_pmcid", lambda r: "yes" if r["pmcid"].strip() else "no", order=["yes", "no"])
    add_dimension("cross_family_overlap", lambda r: "yes" if r["cross_family_overlap"] else "no", order=["yes", "no"])
    add_dimension("decade", lambda r: decade_label(r["pub_year"]))

    with OUT_COUNTS.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=summary_fields)
        w.writeheader()
        w.writerows(summary_rows)

    unique_keys = {r["_record_key"] for r in rows}
    overlap_keys = sorted(k for k, fs in key_families.items() if len(fs) > 1)
    p7_found = sorted({r["pmid"].strip() for r in rows if r["is_priority_7"] == "YES"})

    print(f"Merged {len(rows)} rows ({len(unique_keys)} unique record IDs) -> {OUT_ALL.name}")
    print(f"Wrote {len(summary_rows)} summary rows -> {OUT_COUNTS.name}")
    print(f"Priority-7 present: {len(p7_found)}/7 -> {p7_found}")
    print(f"Cross-family overlaps: {overlap_keys}")
    print("\nCross-family verdict matrix:")
    print(f"  {'verdict':46s} {'cnt':>4s} {'prt':>4s} {'sig':>4s} {'sgn':>4s} {'prb':>4s} {'tot':>4s} {'uniq':>4s}")
    for r in summary_rows:
        if r["dimension"] in ("overall", "challenge_verdict"):
            print(
                f"  {r['category']:46s} {r['counts']:4d} {r['partitions']:4d} {r['significance']:4d} "
                f"{r['signed']:4d} {r['probabilities']:4d} {r['total_rows']:4d} {r['unique_record_ids']:4d}"
            )


if __name__ == "__main__":
    main()
