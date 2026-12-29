"""Offline static arithmetic verification runner for batch20000.

Of the 42 listed keys, 41 belong to experimental/omics/bioinformatics articles
and 1 (PMC10729223) has an empty XML caption and is skipped conservatively
(0 selected_safe_aggregate files). Emits header-only checks.csv and flags.csv
matching the batch18000 schemas.

Usage:
    python3 -B verify.py [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent


def main() -> None:
  ap = argparse.ArgumentParser()
  ap.add_argument("--out", type=Path, default=HERE)
  args = ap.parse_args()

  with (HERE / "digests.csv").open(encoding="utf-8", newline="") as f:
    digests = list(csv.DictReader(f))
  if digests:
    raise ValueError(f"Expected 0 retrieved rows in digests.csv, found {len(digests)}")

  args.out.mkdir(parents=True, exist_ok=True)
  with (args.out / "checks.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "rule", "comparisons", "flags"])
  with (args.out / "flags.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "rule", "cell", "severity", "detail"])

  print("CHECKS_ROWS: 0  COMPARISONS: 0  FLAGS: 0")


if __name__ == "__main__":
  main()
