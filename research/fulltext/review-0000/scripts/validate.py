#!/usr/bin/env python3
"""OFFLINE-REPRODUCIBLE: Validate research/fulltext/review-0000/adjudications.csv.

Validates strictly against committed repository CSVs (standalone, no cache dir):
- First 2,500 data rows of research/fulltext/direct/files.csv
- Matching rows of research/fulltext/direct/candidates.csv (33 exact items, 15 articles)
- Present-version cross-check against research/discovery/pmc/{versions,current}.csv
- Exact 25-column schema, sha256 parity, method/rule/numbers pipe-format parity,
  valid verdict vocabulary, and 160-character paraphrase caps.
"""

import collections
import csv
import itertools
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
RDIR = REPO_ROOT / "research" / "fulltext" / "review-0000"
FILES_CSV = REPO_ROOT / "research" / "fulltext" / "direct" / "files.csv"
CANDIDATES_CSV = REPO_ROOT / "research" / "fulltext" / "direct" / "candidates.csv"
VERSIONS_CSV = REPO_ROOT / "research" / "discovery" / "pmc" / "versions.csv"
CURRENT_CSV = REPO_ROOT / "research" / "discovery" / "pmc" / "current.csv"
OUT_CSV = RDIR / "adjudications.csv"

COLS = [
    "review_id",
    "pmcid",
    "version",
    "sha256",
    "sha256_verified",
    "source_xml_url",
    "doi",
    "year",
    "journal",
    "source_array",
    "method",
    "table_num",
    "row_num",
    "col_num",
    "rule",
    "flagged_numbers",
    "table_heading_and_cell_context",
    "verdict",
    "alternative_explanation",
    "affects_conclusion",
    "asthma_relevance",
    "correction_or_present_version_status",
    "short_paraphrase",
    "evidence_limit",
    "checked_date",
]

VALID_VERDICTS = {
    "confirmed_numerical_or_table_error",
    "benign_explanation_weighted_or_denominator_or_rounding",
    "parser_false_positive_column_or_unit_mismatch",
    "indeterminate_requires_raw_data_or_source",
}

CAP_COLS = (
    "table_heading_and_cell_context",
    "alternative_explanation",
    "short_paraphrase",
)


def load_expected_from_committed():
    """Load expected sha256 map and 33 candidate items from first 2,500 files.csv rows."""
    sha_map = {}
    with FILES_CSV.open(newline="", encoding="utf-8") as f:
        for row in itertools.islice(csv.DictReader(f), 2500):
            sha_map[(row["pmcid"].strip(), row["version"].strip())] = row["sha256"].strip()

    cands = {}
    with CANDIDATES_CSV.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            av = (row["pmcid"].strip(), row["version"].strip())
            if av in sha_map:
                key = (
                    av[0],
                    av[1],
                    row["table"].strip(),
                    row["row"].strip(),
                    row["col"].strip(),
                    row["method"].strip(),
                    row["rule"].strip(),
                )
                cands[key] = {
                    "sha256": sha_map[av],
                    "numbers": row["numbers"].strip(),
                    "qualifier": row["qualifier"].strip(),
                }
    return cands


def load_discovery_versions(pmcids):
    versions = {}
    with VERSIONS_CSV.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            p = row["pmcid"].strip()
            if p in pmcids:
                versions[p] = row["versions"].strip()
    current = {}
    with CURRENT_CSV.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            p = row["pmcid"].strip()
            if p in pmcids:
                current[p] = row["current"].strip()
    return versions, current


def _norm_method_rule(src_arr, method, rule):
    m = method.strip()
    r = rule.strip()
    if src_arr.strip() == "pairs":
        if m == "pairs_t_p":
            m = "t_pairs"
        if r in ("pair_across", "across"):
            r = "two_sided_bound"
    return m, r


def validate_adjudications(csv_path: Path = OUT_CSV):
    errors = []
    if not csv_path.exists():
        return [f"Missing {csv_path}"], collections.Counter(), 0, {}

    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        rdr = csv.DictReader(f)
        cols = rdr.fieldnames or []
        rows = list(rdr)

    if cols != COLS:
        miss = [c for c in COLS if c not in cols]
        extra = [c for c in cols if c not in COLS]
        errors.append(f"Schema mismatch: missing={miss} extra={extra}")

    exp = load_expected_from_committed()
    seen = collections.Counter()
    verdicts = collections.Counter()
    articles = set()

    for i, r in enumerate(rows, 1):
        rid = (r.get("review_id") or "").strip()
        if not rid:
            errors.append(f"row {i}: empty review_id")
        pmc = r.get("pmcid", "").strip()
        ver = r.get("version", "").strip()
        articles.add((pmc, ver))
        m, rule = _norm_method_rule(r.get("source_array", ""), r.get("method", ""), r.get("rule", ""))
        key = (pmc, ver, r.get("table_num", "").strip(), r.get("row_num", "").strip(), r.get("col_num", "").strip(), m, rule)
        seen[key] += 1

        v = (r.get("verdict") or "").strip()
        if v not in VALID_VERDICTS:
            errors.append(f"row {i} ({rid}): invalid verdict {v!r}")
        verdicts[v] += 1

        if (r.get("sha256_verified") or "").strip().lower() != "true":
            errors.append(f"row {i} ({rid}): sha256_verified != true")
        for c in CAP_COLS:
            val = (r.get(c) or "").strip()
            if not val:
                errors.append(f"row {i} ({rid}): empty {c}")
            elif len(val) > 160:
                errors.append(f"row {i} ({rid}): {c} len={len(val)} > 160")
        if not (r.get("checked_date") or "").strip():
            errors.append(f"row {i} ({rid}): empty checked_date")
        if not (r.get("correction_or_present_version_status") or "").strip():
            errors.append(f"row {i} ({rid}): empty correction_or_present_version_status")

        if key in exp:
            if r.get("sha256", "").strip() != exp[key]["sha256"]:
                errors.append(f"row {i} ({rid}): sha256 mismatch vs direct/files.csv")
            if r.get("flagged_numbers", "").strip() != exp[key]["numbers"]:
                errors.append(f"row {i} ({rid}): flagged_numbers {r.get('flagged_numbers')!r} != candidates.csv {exp[key]['numbers']!r}")

    dups = [k for k, c in seen.items() if c > 1]
    if dups:
        errors.append(f"Duplicate item keys: {dups[:5]}")

    miss = sorted(set(exp.keys()) - set(seen.keys()))
    extra = sorted(set(seen.keys()) - set(exp.keys()))
    if miss:
        errors.append(f"Missing {len(miss)} expected candidate(s): {miss[:5]}")
    if extra:
        errors.append(f"Extra {len(extra)} unexpected item(s): {extra[:5]}")

    pmcids = {p for p, _ in articles}
    versions_map, current_map = load_discovery_versions(pmcids)
    for p in sorted(pmcids):
        if p not in versions_map:
            errors.append(f"{p}: absent from research/discovery/pmc/versions.csv")
        elif versions_map[p] != "1":
            errors.append(f"{p}: unexpected versions={versions_map[p]!r} in discovery/pmc/versions.csv")
        if p in current_map:
            errors.append(f"{p}: listed in discovery/pmc/current.csv as current={current_map[p]!r}")

    # Enforce zero raw binary/XML files outside working cache directory
    raw_outside = [
        str(p.relative_to(RDIR))
        for p in RDIR.rglob("*")
        if p.is_file() and "scratch" not in p.parts and p.suffix.lower() in {".xml", ".pdf", ".png", ".jpg", ".gz", ".jsonl"}
    ]
    if raw_outside:
        errors.append(f"Raw files outside cache dir: {raw_outside}")

    return errors, verdicts, len(articles), {"versions": versions_map, "current": current_map}


def main() -> int:
    errors, verdicts, n_art, _ = validate_adjudications(OUT_CSV)
    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        return 1
    print(f"[PASS] {OUT_CSV.name}: {sum(verdicts.values())} rows, {n_art} articles | verdicts={dict(verdicts.most_common())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
