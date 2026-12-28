"""Aggregate downstream citation audit counts from citations_audit.csv (stdlib only)."""
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
IN_CSV = HERE / "citations_audit.csv"
OUT_CSV = HERE / "summary_counts.csv"


def main():
    with IN_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        raise ValueError("citations_audit.csv contains no data rows")

    metrics = []
    def add(group, key, count):
        metrics.append((group, key, count, len(rows)))

    add("totals", "total_unique_citing_works", len(rows))
    add("totals", "full_text_checked", sum(1 for r in rows if r["access_status"].startswith("verified_")))
    add("totals", "access_limited_unverified", sum(1 for r in rows if not r["access_status"].startswith("verified_")))
    add("totals", "paper_copy_or_duplicate", sum(1 for r in rows if r["paper_copy_or_duplicate"] == "YES"))

    for col in [
        "carries_contested_mean_015_022_or_193_205",
        "carries_international_ranking",
        "alternative_numerical_use",
        "access_status",
        "study_type",
    ]:
        counts = Counter(r[col] for r in rows)
        for k, v in sorted(counts.items()):
            add(col, k, v)

    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["metric_group", "metric_key", "count", "total_citing_works"])
        w.writerows(metrics)

    print(f"Wrote {OUT_CSV.name}: {len(metrics)} summary rows from {len(rows)} citing works")


if __name__ == "__main__":
    main()
