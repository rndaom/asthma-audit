"""Offline static arithmetic verification runner for batch26000.

Checks the single allowlisted workbook (item 1, PMC4942909,
12913_2016_1482_MOESM1_ESM.xlsx) using static_cells.modern() with zero formula
evaluation and zero network calls.

Usage:
    python3 -B verify.py [--out DIR]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SUP = HERE.parent
FILES = HERE / "scratch" / "files"

sys.path.insert(0, str(SUP / "content"))
import static_cells  # noqa: E402


def verify_item1(digests_by_item: dict[int, dict[str, str]]) -> tuple[list[list], list[list]]:
  d = digests_by_item[1]
  pmcid = d["pmcid"]
  fpath = FILES / f"{1:03d}_{pmcid}_{Path(d['key']).name}"
  raw = fpath.read_bytes()
  if len(raw) != int(d["expected_bytes"]):
    raise ValueError(f"Byte length mismatch for item 1: {len(raw)} vs {d['expected_bytes']}")
  sha = hashlib.sha256(raw).hexdigest()
  if sha != d["sha256"]:
    raise ValueError(f"SHA-256 mismatch for item 1: {sha} vs {d['sha256']}")

  data = static_cells.modern(raw)
  s1, s2 = data[1], data[2]
  checks: list[list] = []
  flags: list[list] = []

  def add_rule(rule: str, comparisons: int, rule_flags: list[tuple[str, str, str]]) -> None:
    checks.append([1, pmcid, rule, comparisons, len(rule_flags)])
    for cell, sev, detail in rule_flags:
      flags.append([1, pmcid, rule, cell, sev, detail])

  # 1. Proportions/prevalences in [0, 1]
  prop_rows_s1 = list(range(7, 13)) + list(range(21, 27)) + [65, 66]
  prop_rows_s2 = [6, 7, 22, 23]
  n_prop = 0
  f_prop = []
  for r in prop_rows_s1:
    for c in (2, 3, 4):
      v = float(s1[(r, c)])
      n_prop += 1
      if not (0.0 <= v <= 1.0):
        f_prop.append((f"S1!R{r}C{c}", "high", f"proportion {v} outside [0,1]"))
  for r in prop_rows_s2:
    for c in range(2, 8):
      v = float(s2[(r, c)])
      n_prop += 1
      if not (0.0 <= v <= 1.0):
        f_prop.append((f"S2!R{r}C{c}", "high", f"proportion {v} outside [0,1]"))
  add_rule("proportion_in_unit_interval", n_prop, f_prop)

  # 1b. Relative risk increases due to poor inhalation technique (non-negative; may exceed 1)
  n_rel = 0
  f_rel = []
  for r in range(68, 73):
    for c in (2, 3, 4):
      v = float(s1[(r, c)])
      n_rel += 1
      if v < 0.0:
        f_rel.append((f"S1!R{r}C{c}", "high", f"negative relative increase {v}"))
  add_rule("relative_increase_non_negative", n_rel, f_rel)

  # 2. Non-negative population, event counts, costs, and CPI values
  nn_rows = (
      [6]
      + list(range(14, 20))
      + list(range(28, 34))
      + list(range(35, 41))
      + list(range(42, 50))
      + list(range(51, 59))
      + list(range(60, 64))
  )
  n_nn = 0
  f_nn = []
  for r in nn_rows:
    for c in (2, 3, 4):
      v = float(s1[(r, c)])
      n_nn += 1
      if v < 0.0:
        f_nn.append((f"S1!R{r}C{c}", "high", f"negative value {v}"))
  for r in range(102, 107):
    v = float(s1[(r, 2)])
    n_nn += 1
    if v <= 0.0:
      f_nn.append((f"S1!R{r}C2", "high", f"non-positive CPI index {v}"))
  add_rule("non_negative_counts_and_costs", n_nn, f_nn)

  # 3. Device market share sum <= 1.0 (BF Turbuhaler + FS Accuhaler)
  f_dev = []
  for c, cname in ((2, "Spain"), (3, "Sweden"), (4, "UK")):
    tot = float(s1[(11, c)]) + float(s1[(12, c)])
    if tot > 1.0 + 1e-9:
      f_dev.append((f"S1!R11:R12C{c}", "high", f"{cname} device share sum {tot:.6f} > 1"))
  add_rule("device_share_sum_le_one", 3, f_dev)

  # 4. Dose strength distribution sums to 1.0 within rounding tolerance 0.001
  f_dose = []
  for c, cname in ((2, "Spain"), (3, "Sweden"), (4, "UK")):
    for label, rows in (("BF", (21, 22, 23)), ("FS", (24, 25, 26))):
      tot = sum(float(s1[(r, c)]) for r in rows)
      if abs(tot - 1.0) > 0.001:
        f_dose.append((f"S1!R{rows[0]}:R{rows[-1]}C{c}", "moderate", f"{cname} {label} sum {tot:.6f} != 1"))
  add_rule("dose_strength_sum_eq_one", 6, f_dose)

  # 5. Sweden healthcare inflation rates match CPI index ratios (R102:R106)
  f_cpi = []
  for r_inf, r_cpi in ((87, 102), (88, 103), (89, 104), (90, 105)):
    calc = float(s1[(r_cpi, 2)]) / float(s1[(r_cpi + 1, 2)]) - 1.0
    rep = float(s1[(r_inf, 3)])
    if abs(calc - rep) > 1e-9:
      f_cpi.append((f"S1!R{r_inf}C3", "moderate", f"CPI ratio {calc:.12f} vs printed {rep:.12f}"))
  add_rule("sweden_cpi_inflation_consistency", 4, f_cpi)

  # 6. Sensitivity analysis lower <= upper bounds (Sheet 2 R6:R23 x 3 countries)
  n_ord = 0
  f_ord = []
  for r in range(6, 24):
    for c_lo, cname in ((2, "Spain"), (4, "Sweden"), (6, "UK")):
      lo, hi = float(s2[(r, c_lo)]), float(s2[(r, c_lo + 1)])
      n_ord += 1
      if not (0.0 <= lo <= hi):
        f_ord.append((f"S2!R{r}C{c_lo}:C{c_lo + 1}", "high", f"{cname} invalid bounds [{lo}, {hi}]"))
  add_rule("sensitivity_bounds_order", n_ord, f_ord)

  # 7. Sensitivity bounds match Sheet 1 base values (+/-10% FDC, +/-20% costs & poor technique)
  mappings = (
      (6, 8, 0.10, "ICS+LABA FDC asthma"),
      (7, 10, 0.10, "ICS+LABA FDC COPD"),
      (14, 51, 0.20, "Hospitalisation asthma"),
      (15, 55, 0.20, "Hospitalisation COPD"),
      (16, 52, 0.20, "ED visit asthma"),
      (17, 56, 0.20, "ED visit COPD"),
      (18, 53, 0.20, "Antimicrobials asthma"),
      (19, 57, 0.20, "Antimicrobials COPD"),
      (20, 54, 0.20, "OCS asthma"),
      (21, 58, 0.20, "OCS COPD"),
      (22, 65, 0.20, "Poor technique Turbuhaler"),
      (23, 66, 0.20, "Poor technique Accuhaler"),
  )
  n_match = 0
  f_match = []
  for r2, r1, pct, label in mappings:
    for ci, cname in enumerate(("Spain", "Sweden", "UK")):
      c1 = 2 + ci
      c2 = 2 + 2 * ci
      base = float(s1[(r1, c1)])
      lo, hi = float(s2[(r2, c2)]), float(s2[(r2, c2 + 1)])
      n_match += 2
      if abs(lo - base * (1.0 - pct)) > 1e-9:
        f_match.append((f"S2!R{r2}C{c2}", "moderate", f"{label} {cname} lo={lo} vs expected {base * (1 - pct)}"))
      if abs(hi - base * (1.0 + pct)) > 1e-9:
        f_match.append((f"S2!R{r2}C{c2 + 1}", "moderate", f"{label} {cname} hi={hi} vs expected {base * (1 + pct)}"))
  add_rule("sensitivity_bounds_match_base", n_match, f_match)

  return checks, flags


def main() -> None:
  ap = argparse.ArgumentParser()
  ap.add_argument("--out", type=Path, default=HERE)
  args = ap.parse_args()

  with (HERE / "digests.csv").open(encoding="utf-8", newline="") as f:
    digests = {int(r["item"]): r for r in csv.DictReader(f)}
  if list(digests) != [1]:
    raise ValueError(f"Expected item [1] in digests.csv, found {list(digests)}")

  checks, flags = verify_item1(digests)

  args.out.mkdir(parents=True, exist_ok=True)
  with (args.out / "checks.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "rule", "comparisons", "flags"])
    w.writerows(checks)
  with (args.out / "flags.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "rule", "cell", "severity", "detail"])
    w.writerows(flags)

  total_cmp = sum(r[3] for r in checks)
  print(f"CHECKS_ROWS: {len(checks)}  COMPARISONS: {total_cmp}  FLAGS: {len(flags)}")


if __name__ == "__main__":
  main()
