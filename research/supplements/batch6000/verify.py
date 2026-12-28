"""Static verification of the 58 allowlisted safe aggregate batch6000 workbooks."""
import csv
import hashlib
import math
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / "scratch"
FILES = SCRATCH / "files"
sys.path.insert(0, str(HERE.parent / "content"))
import static_cells

Z95 = 1.959963984540054
NUM = r"[+-]?\d+(?:\.\d+)?"
FRAC = re.compile(r"(\d+)\s*/\s*(\d+)\s*\(\s*([\d.]+)\s*%?\s*\)")
MEDIAN_IQR_ITEMS = {228, 230, 231, 232}


def norm(x):
  return str(x).replace("−", "-").replace("–", "-").replace("—", "-").replace("\xa0", " ").replace("\n", " ").strip()


def parse_ci(s):
  t = norm(s)
  if re.match(r"^Q[1-5]\b", t) or re.search(r"\d,\d{3}", t):
    return None
  # Detect double-hyphen typo separately
  m = re.fullmatch(rf"({NUM})\s*\(\s*({NUM})\s*(?:to|--|-|,)\s*({NUM})\s*\)", t)
  if not m:
    return None
  return tuple(map(float, m.groups()))


def or_woolf_ci(a, b, c, d):
  o = (a * d) / (b * c)
  se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
  return o, math.exp(math.log(o) - Z95 * se), math.exp(math.log(o) + Z95 * se)


def load_workbook(item, pmcid, key):
  fn = Path(key).name
  path = FILES / f"{item:03d}_{pmcid}_{fn}"
  blob = path.read_bytes()
  if fn.endswith(".xls"):
    return static_cells.legacy(blob)
  return static_cells.modern(blob)


def main():
  digests = list(csv.DictReader((HERE / "digests.csv").open(newline="", encoding="utf-8")))
  assert len(digests) == 58, f"Expected 58 digests, got {len(digests)}"

  counts = Counter()
  flags = []
  sheets = {}

  def record(item, pmcid, rule, row, col, valid, severity, detail):
    counts[(item, pmcid, rule)] += 1
    if not valid:
      flags.append([item, pmcid, rule, f"R{row}C{col}", severity, detail])

  for r in digests:
    item = int(r["item"])
    pmcid = r["pmcid"]
    key = r["key"]
    fn = Path(key).name
    path = FILES / f"{item:03d}_{pmcid}_{fn}"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == r["sha256"], f"SHA mismatch for item {item}"
    try:
      wb = load_workbook(item, pmcid, key)
      sheets[item] = wb
    except Exception as e:
      record(item, pmcid, "static_parse", 0, 0, False, "parse_limit", f"{type(e).__name__}: {e}")
      continue

    for sh, grid in sorted(wb.items()):
      p_cols = set()
      for (rr, cc), val in grid.items():
        s = norm(val).lower()
        if rr <= 6 and (
            s in ("p", "p value", "p-value", "p values", "p-values", "pval", "p_value", "p for trend", "p*", "p†")
            or re.fullmatch(r"p\s*(?:value|\(.+\))?", s)
        ):
          p_cols.add(cc)

      p_seen = {}
      for (rr, cc), val in sorted(grid.items()):
        s = norm(val)
        if not s:
          continue
        if "--" in s and re.search(r"\d+--\d+", s):
          record(item, pmcid, "formatting_typo", rr, cc, False, "minor", f"double_hyphen: {s}")
        ci = parse_ci(s)
        if ci:
          x, lo, hi = ci
          record(item, pmcid, "interval_bounds", rr, cc, lo <= x <= hi, "major", s)
          if lo > 0 and x > 0 and hi > 0 and item not in MEDIAN_IQR_ITEMS:
            if lo <= x <= hi:
              d1 = math.log(x / lo)
              d2 = math.log(hi / x)
              ratio = (max(d1, d2) / min(d1, d2)) if min(d1, d2) > 0 else float("inf")
              if max(d1, d2) > 0.05:
                record(item, pmcid, "ci_log_symmetry", rr, cc, ratio <= 2.0, "moderate", f"{s} (log_asym={ratio:.2f}x)")
            # Asymptotic Wald P-value consistency with adjacent P column
            pv_s = norm(grid.get((rr, cc + 1), ""))
            pm = re.fullmatch(r"(<?\s*0?\.\d+)", pv_s)
            if pm and lo > 0 and hi > lo:
              is_lt = pv_s.startswith("<")
              pv = float(pv_s.lstrip("<").strip())
              se = (math.log(hi) - math.log(lo)) / (2.0 * Z95)
              if x > 0 and lo <= x <= hi:
                pw = math.erfc(abs(math.log(x) / se) / math.sqrt(2.0))
                mismatch = (is_lt and pw > max(0.01, pv * 5.0)) or (not is_lt and abs(pw - pv) > 0.15 and ((pw < 0.05) != (pv < 0.05) or pw > 0.2))
                record(item, pmcid, "ci_p_wald", rr, cc, not mismatch, "major", f"{s} reported_p={pv_s} vs wald_p={pw:.4f}")
        for m in FRAC.finditer(s):
          a, b, pct = float(m.group(1)), float(m.group(2)), float(m.group(3))
          ok = b > 0 and 0 <= a <= b and abs(100.0 * a / b - pct) <= 0.11
          record(item, pmcid, "fraction_pct", rr, cc, ok, "major", f"{s} ({a:.0f}/{b:.0f}={100*a/b if b else 0:.2f}%)")
        if cc in p_cols and rr > 2:
          m = re.fullmatch(r"(?:[<>]=?\s*)?([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)", s)
          if m:
            pv = float(m.group(1))
            record(item, pmcid, "p_range", rr, cc, 0.0 <= pv <= 1.0, "major", f"p={pv}")
            if re.fullmatch(r"0\.\d{4}", s) and s != "0.0001":
              if (cc, s) in p_seen:
                record(item, pmcid, "repeated_p_value", rr, cc, False, "note", f"p={s} repeats R{p_seen[(cc, s)]}C{cc} (weak indicator)")
              else:
                p_seen[(cc, s)] = rr

  # Targeted check: PMC8569023 (355) Period 1 header vs subgroup sums
  g355 = sheets[355][1]
  for lbl, rows, cc, hdr_r in [
      ("P1_total_sev", (4, 5, 6), 4, 3),
      ("P1_total_mpr", (7, 8, 9), 4, 3),
      ("P1_BRC_sev", (4, 5, 6), 5, 3),
      ("P1_BRC_mpr", (7, 8, 9), 5, 3),
      ("P1_noBRC_sev", (4, 5, 6), 6, 3),
      ("P1_noBRC_mpr", (7, 8, 9), 6, 3),
      ("P2_total_sev", (11, 12, 13), 4, 10),
      ("P2_BRC_sev", (11, 12, 13), 5, 10),
      ("P2_noBRC_sev", (11, 12, 13), 6, 10),
  ]:
    s = sum(int(re.match(r"(\d+)", norm(g355[rr, cc]).replace(",", "")).group(1)) for rr in rows)
    hdr = int(float(g355[hdr_r, cc]))
    record(355, "PMC8569023", "sum_check", hdr_r, cc, s == hdr, "major", f"{lbl}: sum={s} vs header={hdr}")

  # Targeted check: PMC8569023 (356) R11C5 Wald comparison (0.35 vs geometric mean 1.346 / 1.35)
  se_cvd = (math.log(1.76) - math.log(1.03)) / (2.0 * Z95)
  pw_035 = math.erfc(abs(math.log(0.35) / se_cvd) / math.sqrt(2.0))
  pw_135 = math.erfc(abs(math.log(1.35) / se_cvd) / math.sqrt(2.0))
  record(
      356, "PMC8569023", "ci_p_wald", 11, 5, False, "major",
      f"0.35 (1.03-1.76) outside CI; wald_p(0.35)={pw_035:.3g} vs reported p=0.027; geom_mean={math.sqrt(1.03*1.76):.3f}, wald_p(1.35)={pw_135:.4f}",
  )

  # Targeted check: PMC9523419 (516) Current AR crude 2x2 Woolf ORs vs 338/906 vs main-text 328/906
  g516 = sheets[516][1]
  for rr, lbl, a, b in [(15, "Early_persistent", 53, 37), (16, "Early_remitting", 70, 72), (17, "Late_onset", 47, 44)]:
    rep_s = norm(g516[rr, 4]).rstrip("‡†")
    rep = parse_ci(rep_s)
    o338, l338, h338 = or_woolf_ci(a, b, 338, 568)
    o328, l328, h328 = or_woolf_ci(a, b, 328, 578)
    ok_338 = rep is not None and abs(rep[0] - o338) <= 0.01
    record(
        516, "PMC9523419", "crude_2x2_or", rr, 4, ok_338, "major",
        f"{lbl}: rep={rep_s} vs crude_2x2_woolf(338/906)={o338:.3f} ({l338:.3f}-{h338:.3f}) vs crude_2x2_woolf(328/906)={o328:.3f} ({l328:.3f}-{h328:.3f})",
    )

  # Targeted check: PMC9523419 (516) header sum consistency
  for lbl, tot_r, part_rs in [("Bronchiolitis", 3, (4, 5, 6, 7)), ("Current_asthma", 8, (9, 10, 11, 12)), ("Current_AR", 13, (14, 15, 16, 17))]:
    tn, td = map(int, re.match(r"(\d+)/(\d+)", norm(g516[tot_r, 3]).replace(",", "")).groups())
    parts = [tuple(map(int, re.match(r"(\d+)/(\d+)", norm(g516[rr, 3]).replace(",", "")).groups())) for rr in part_rs]
    sn, sd = sum(x[0] for x in parts), sum(x[1] for x in parts)
    record(516, "PMC9523419", "sum_check", tot_r, 3, sn == tn and sd == td, "major", f"{lbl}: sum={sn}/{sd} vs total={tn}/{td}")

  # Targeted check: PMC9523419 (520) Mold allergens crude 2x2 Woolf ORs confirm 9/419 count
  g520 = sheets[520][1]
  for rr, lbl, a, b in [(15, "Early_persistent", 1, 50), (16, "Early_remitting", 1, 76), (17, "Late_onset", 2, 45)]:
    rep_s = norm(g520[rr, 4]).rstrip("‡†")
    rep = parse_ci(rep_s)
    eo, elo, ehi = or_woolf_ci(a, b, 9, 410)
    ok = rep is not None and abs(rep[0] - eo) <= 0.01
    record(520, "PMC9523419", "crude_2x2_or", rr, 4, ok, "major", f"{lbl}: rep={rep_s} vs crude_2x2_woolf(9/419)={eo:.3f} ({elo:.3f}-{ehi:.3f})")

  # Write checks.csv
  with (HERE / "checks.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "rule", "comparisons", "flags"])
    for (it, pmcid, rule), n in sorted(counts.items()):
      nf = sum(1 for x in flags if x[0] == it and x[2] == rule)
      w.writerow([it, pmcid, rule, n, nf])

  # Write flags.csv
  with (HERE / "flags.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["item", "pmcid", "rule", "cell", "severity", "detail"])
    w.writerows(flags)

  print(f"CHECKS_ROWS={len(counts)} TOTAL_COMPARISONS={sum(counts.values())} TOTAL_FLAGS={len(flags)}")
  print("FLAGS_BY_ITEM_SEVERITY:", dict(Counter((x[0], x[1], x[4]) for x in flags)))
  print("FLAGS_BY_RULE:", dict(Counter(x[2] for x in flags)))


if __name__ == "__main__":
  main()
