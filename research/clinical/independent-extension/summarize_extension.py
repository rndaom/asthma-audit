#!/usr/bin/env python3
"""Merge the three family extension CSVs into combined and summary tables."""

import collections
import csv
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
FAMILIES = ["counts", "partitions", "probabilities"]
OUT_ALL = BASE / "all_extension_checks.csv"
OUT_COUNTS = BASE / "summary_counts.csv"

SHARED_COLS = [
    "ext_id",
    "abstracts_family",
    "normalized_id",
    "pmid",
    "pmcid",
    "doi",
    "pub_year",
    "journal",
    "emerging_claim",
    "evidence_tier",
    "primary_source_url",
    "access_date",
    "access_status",
    "challenge_verdict",
    "disagreement_with_source_audit",
    "alternate_or_correction_check",
    "conclusion_impact",
    "primary_locator_and_notes",
]

MERGED_COLS = SHARED_COLS + ["paired_with_prior_check", "material_impact_class"]

VALID_TIERS = {
    "verified_full_text",
    "linked_publication_crosscheck",
    "pubmed_abstract_marker_only",
    "metadata_or_access_limited",
}

VALID_VERDICTS = {
    "confirmed_material_in_primary",
    "confirmed_abstract_typo_primary_intact",
    "confirmed_in_abstract_full_text_unverified",
    "refuted_parser_or_extraction_artifact",
    "refuted_alternate_method_or_convention",
    "resolved_by_published_correction_or_disclosure",
    "unresolved_access_limited",
}

VALID_DISAGREEMENTS = {
    "agrees",
    "disagrees_refutes_claim",
    "disagrees_upgrades_or_adds_finding",
    "partial_or_nuance",
    "no_prior_source_narrative",
}

PAIRED_WITH_PRIOR = {
    "PPR465831": "CNT-14 (PMID:36041773)",
}

TIER_ORDER = [
    "verified_full_text",
    "linked_publication_crosscheck",
    "pubmed_abstract_marker_only",
    "metadata_or_access_limited",
]

VERDICT_ORDER = [
    "confirmed_material_in_primary",
    "confirmed_abstract_typo_primary_intact",
    "confirmed_in_abstract_full_text_unverified",
    "refuted_parser_or_extraction_artifact",
    "refuted_alternate_method_or_convention",
    "resolved_by_published_correction_or_disclosure",
    "unresolved_access_limited",
]

DISAGREE_ORDER = [
    "agrees",
    "disagrees_refutes_claim",
    "disagrees_upgrades_or_adds_finding",
    "partial_or_nuance",
    "no_prior_source_narrative",
]

IMPACT_ORDER = [
    "statistical_or_clinical_interpretation_affected",
    "minor_reporting_conclusions_intact",
    "not_applicable",
]


def classify_material_impact(row: dict) -> str:
    if row["challenge_verdict"] != "confirmed_material_in_primary":
        return "not_applicable"
    txt = row["conclusion_impact"].upper()
    if "STATISTICAL/CLINICAL INTERPRETATION AFFECTED" in txt:
        return "statistical_or_clinical_interpretation_affected"
    if "MINOR NUMERICAL/REPORTING ERROR" in txt:
        return "minor_reporting_conclusions_intact"
    return "minor_reporting_conclusions_intact"


def decade_label(year_str: str) -> str:
    m = re.search(r"(\d{4})", year_str)
    if not m:
        return "unknown"
    return f"{(int(m.group(1)) // 10) * 10}s"


def main() -> None:
    rows = []
    seen_eids = set()
    seen_nids = set()

    for fam in FAMILIES:
        path = BASE / f"{fam}_ext.csv"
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
                    raise ValueError(f"{path.name}: family {row['abstracts_family']!r} != {fam!r}")
                eid = row["ext_id"]
                if eid in seen_eids:
                    raise ValueError(f"Duplicate ext_id: {eid}")
                seen_eids.add(eid)
                nid = row["normalized_id"].strip().upper()
                if nid in seen_nids:
                    raise ValueError(f"Duplicate normalized_id across extensions: {nid}")
                seen_nids.add(nid)
                if row["evidence_tier"] not in VALID_TIERS:
                    raise ValueError(f"{path.name}: {eid} invalid evidence_tier {row['evidence_tier']!r}")
                if row["challenge_verdict"] not in VALID_VERDICTS:
                    raise ValueError(f"{path.name}: {eid} invalid verdict {row['challenge_verdict']!r}")
                if row["disagreement_with_source_audit"] not in VALID_DISAGREEMENTS:
                    raise ValueError(
                        f"{path.name}: {eid} invalid disagreement {row['disagreement_with_source_audit']!r}"
                    )
                row["paired_with_prior_check"] = PAIRED_WITH_PRIOR.get(nid, "")
                row["material_impact_class"] = classify_material_impact(row)
                rows.append(row)

    with OUT_ALL.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MERGED_COLS)
        w.writeheader()
        w.writerows(rows)

    summary_fields = ["dimension", "category"] + FAMILIES + ["total_rows"]
    summary_rows = []

    def add_dim(dim_name: str, fn, order=None) -> None:
        buckets = collections.defaultdict(collections.Counter)
        for r in rows:
            buckets[fn(r)][r["abstracts_family"]] += 1
        cats = list(order) if order is not None else sorted(buckets.keys())
        for cat in cats:
            c = buckets[cat]
            summary_rows.append(
                {
                    "dimension": dim_name,
                    "category": cat,
                    **{fam: c[fam] for fam in FAMILIES},
                    "total_rows": sum(c.values()),
                }
            )

    add_dim("overall", lambda r: "all_extension_rows")
    add_dim("evidence_tier", lambda r: r["evidence_tier"], order=TIER_ORDER)
    add_dim("challenge_verdict", lambda r: r["challenge_verdict"], order=VERDICT_ORDER)
    add_dim("disagreement_with_source_audit", lambda r: r["disagreement_with_source_audit"], order=DISAGREE_ORDER)
    add_dim("material_impact_class", lambda r: r["material_impact_class"], order=IMPACT_ORDER)
    add_dim("paired_with_prior_check", lambda r: "yes" if r["paired_with_prior_check"] else "no", order=["yes", "no"])
    add_dim("decade", lambda r: decade_label(r["pub_year"]))

    with OUT_COUNTS.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=summary_fields)
        w.writeheader()
        w.writerows(summary_rows)

    print(f"Merged {len(rows)} extension rows ({len(seen_nids)} unique normalized IDs) -> {OUT_ALL.name}")
    print(f"Wrote {len(summary_rows)} summary rows -> {OUT_COUNTS.name}")
    for dim in ("evidence_tier", "challenge_verdict", "disagreement_with_source_audit", "material_impact_class"):
        print(f"\n[{dim}]")
        for r in summary_rows:
            if r["dimension"] == dim:
                print(
                    f"  {r['category']:48s} cnt={r['counts']:3d} prt={r['partitions']:3d} "
                    f"prb={r['probabilities']:3d} tot={r['total_rows']:3d}"
                )


if __name__ == "__main__":
    main()
