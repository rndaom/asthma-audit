"""Static verification of the 45 allowlisted safe aggregate batch4000 workbooks."""
import csv
import hashlib
import math
import re
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / "scratch"
FILES = SCRATCH / "files"
MAIN_XML = SCRATCH / "main_xml"
sys.path.insert(0, str(HERE.parent / "content"))
import static_cells

Z95 = 1.959963984540054
NUM = r"[+-]?\d+(?:\.\d+)?"
TRIPLET_DASH = re.compile(rf"(?<!\d)({NUM})\s*\(\s*({NUM})\s*(?:to|[-–—~])\s*({NUM})\s*\)")
TRIPLET_COMMA = re.compile(rf"(?<!\d)({NUM})\s*\(\s*({NUM})\s*,\s*({NUM})\s*\)")
FRAC = re.compile(r"(\d+)\s*/\s*(\d+)\s*\(\s*([\d.]+)\s*%?\s*\)")
MEDIAN_IQR_ITEMS = {248, 282}


def norm(x):
  return str(x).replace("−", "-").replace("–", "-").replace("—", "-").replace("\xa0", " ").replace("\n", " ").strip()


def nval(x):
  s = norm(x).replace(",", "")
  m = re.match(r"(\d+(?:\.\d+)?)", s)
  return float(m.group(1)) if m else None


def parse_ci(s):
  t = norm(s)
  if re.match(r"^Q[1-5]\b", t):
    return None
  if re.search(r"\d,\d{3}", t):
    return None
  m = re.fullmatch(rf"({NUM})\s*\(\s*({NUM})\s*(?:to|-|,)\s*({NUM})\s*\)", t)
  if not m:
    return None
  return tuple(map(float, m.groups()))


def or_ci(a, b, c, d):
  o = (a * d) / (b * c)
  se = math.sqrt(1.0 / a + 1.0 / b + 1.0 / c + 1.0 / d)
  return o, math.exp(math.log(o) - Z95 * se), math.exp(math.log(o) + Z95 * se)


def load_workbook(item, pmcid, key):
  fn = Path(key).name
  path = FILES / f"{item:03d}_{pmcid}_{fn}"
  blob = path.read_bytes()
  ext = Path(fn).suffix.lower()
  if ext == ".csv":
    rows = list(csv.reader(blob.decode("utf-8-sig").splitlines()))
    return {1: {(ri + 1, ci + 1): v for ri, row in enumerate(rows) for ci, v in enumerate(row)}}, blob
  if ext == ".xls":
    return static_cells.legacy(blob), blob
  return static_cells.modern(blob), blob


def dl_pool(rows):
  yi = [math.log(x[1]) for x in rows]
  vi = [(math.log(x[3] / x[2]) / (2.0 * Z95)) ** 2 for x in rows]
  w = [1.0 / v for v in vi]
  mu_fe = sum(a * b for a, b in zip(w, yi)) / sum(w)
  q = sum(a * (b - mu_fe) ** 2 for a, b in zip(w, yi))
  c = sum(w) - sum(a * a for a in w) / sum(w)
  tau2 = max(0.0, (q - (len(yi) - 1)) / c) if c > 0 else 0.0
  wr = [1.0 / (v + tau2) for v in vi]
  mu = sum(a * b for a, b in zip(wr, yi)) / sum(wr)
  se = math.sqrt(1.0 / sum(wr))
  i2 = max(0.0, (q - (len(yi) - 1)) / q) * 100.0 if q > 0 else 0.0
  return math.exp(mu), math.exp(mu - Z95 * se), math.exp(mu + Z95 * se), q, i2, tau2


def main():
  digests = list(csv.DictReader((HERE / "digests.csv").open(newline="", encoding="utf-8")))
  assert len(digests) == 45, f"Expected 45 digests, got {len(digests)}"

  counts = Counter()
  flags = []
  sheets = {}
  key_by_item = {}

  def record(item, pmcid, rule, row, col, valid, severity, detail):
    counts[(item, pmcid, rule)] += 1
    if not valid:
      flags.append([item, pmcid, rule, f"R{row}C{col}", severity, detail])

  for r in digests:
    item = int(r["item"])
    pmcid = r["pmcid"]
    key = r["key"]
    key_by_item[item] = key
    fn = Path(key).name
    path = FILES / f"{item:03d}_{pmcid}_{fn}"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == r["sha256"], f"SHA mismatch for item {item}"
    try:
      wb, _ = load_workbook(item, pmcid, key)
      sheets[item] = wb
    except Exception as e:
      record(item, pmcid, "static_parse", 0, 0, False, "parse_limit", f"{type(e).__name__}: {e}")
      continue

    # Generic checks across every sheet
    for sh, grid in sorted(wb.items()):
      p_cols = set()
      for (rr, cc), val in grid.items():
        s = norm(val).lower()
        if rr <= 6 and (
            s in ("p", "p value", "p-value", "p values", "p-values", "pval", "p_value", "p for trend")
            or re.fullmatch(r"p\s*(?:value|\(.+\))?", s)
        ):
          p_cols.add(cc)

      for (rr, cc), val in sorted(grid.items()):
        s = norm(val)
        if not s:
          continue
        ci = parse_ci(s)
        if ci:
          x, lo, hi = ci
          record(item, pmcid, "interval_bounds", rr, cc, lo <= x <= hi, "major", f"{s}")
          if lo > 0 and x > 0 and hi > 0 and item not in MEDIAN_IQR_ITEMS:
            if lo <= x <= hi:
              d1 = math.log(x / lo)
              d2 = math.log(hi / x)
              ratio = (max(d1, d2) / min(d1, d2)) if min(d1, d2) > 0 else float("inf")
              if max(d1, d2) > 0.05:
                record(item, pmcid, "ci_log_symmetry", rr, cc, ratio <= 2.0, "moderate", f"{s} (log_asym={ratio:.2f}x)")
        for m in FRAC.finditer(s):
          a, b, pct = float(m.group(1)), float(m.group(2)), float(m.group(3))
          ok = b > 0 and 0 <= a <= b and abs(100.0 * a / b - pct) <= 0.11
          record(item, pmcid, "fraction_pct", rr, cc, ok, "major", f"{s} ({a}/{b}={100*a/b if b else 0:.2f}%)")
        if cc in p_cols and rr > 2:
          m = re.fullmatch(r"(?:[<>]=?\s*)?([+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)", s)
          if m:
            pv = float(m.group(1))
            record(item, pmcid, "p_range", rr, cc, 0.0 <= pv <= 1.0, "major", f"p={pv}")

  # Check 249 (KoSAR adverse reactions sums)
  g249 = sheets[249][1]
  for cc, label in [(3, "mepolizumab"), (4, "reslizumab"), (5, "dupilumab"), (6, "omalizumab"), (7, "total")]:
    s = sum(float(g249.get((rr, cc), 0) or 0) for rr in list(range(4, 15)) + [16, 17])
    rep = float(g249[18, cc])
    record(249, "PMC11199155", "sum_check", 18, cc, s == rep, "major", f"{label}: sum={s:.0f} vs reported={rep:.0f}")

  # Check 281 (dupilumab TRAVERSE Korean SAE/TEAE overall sums & % vs denominators)
  g281 = sheets[281][1]
  denoms_281 = {4: 4, 5: 17, 6: 19, 7: 34, 8: 74}
  for rr in range(5, 46):
    vals = [nval(g281.get((rr, cc), "")) for cc in (4, 5, 6, 7)]
    ov = nval(g281.get((rr, 8), ""))
    if ov is not None and all(v is not None for v in vals):
      record(281, "PMC11331194", "sum_check", rr, 8, sum(vals) == ov, "major", f"arms={vals} sum={sum(vals):.0f} vs overall={ov:.0f}")
    for cc, den in denoms_281.items():
      cell = norm(g281.get((rr, cc), ""))
      m = re.fullmatch(r"(\d+)\s*\(([\d.]+)\)", cell)
      if m:
        cnt, pct = float(m.group(1)), float(m.group(2))
        record(281, "PMC11331194", "count_pct", rr, cc, abs(100.0 * cnt / den - pct) <= 0.11, "major", f"{cell} vs {cnt:.0f}/{den}={100*cnt/den:.2f}%")

  # Check 277 (PMC11331189 s001.xls) age counts vs main Table 1 + repeated 4-digit P values
  g277 = sheets[277][1]
  c_sum = sum(nval(g277[3, cc]) for cc in (4, 6, 8))
  k_sum = sum(nval(g277[4, cc]) for cc in (4, 6, 8))
  record(277, "PMC11331189", "sum_check", 3, 4, c_sum == 103126, "major", f"case_sum={c_sum:.0f} vs 103126")
  record(277, "PMC11331189", "sum_check", 4, 4, k_sum == 1278719, "major", f"control_sum={k_sum:.0f} vs 1278719")
  p_seen = {}
  for rr in range(5, 30):
    pv = norm(g277.get((rr, 5), ""))
    if re.fullmatch(r"0\.\d{4}", pv):
      if pv in p_seen:
        record(277, "PMC11331189", "repeated_p_value", rr, 5, False, "note", f"p={pv} repeats R{p_seen[pv]}C5 (weak indicator)")
      else:
        p_seen[pv] = rr

  # Check 278 (PMC11331189 s002.xls) sums + exact 2x2 crude ORs
  g278 = sheets[278][1]
  tot2_ca, tot2_co = nval(g278[3, 4]), nval(g278[3, 5])
  for grp, rows, row_ref in [
      ("Age", [5, 6, 7], 4),
      ("Year", [9, 10, 11, 12], 8),
      ("Season", [14, 15, 16, 17], 13),
      ("Parity", [19, 20], 18),
      ("Fetus", [22, 23], 21),
  ]:
    sca = sum(nval(g278[rr, 4]) for rr in rows)
    sco = sum(nval(g278[rr, 5]) for rr in rows)
    record(278, "PMC11331189", "sum_check", row_ref, 4, abs(sca - tot2_ca) <= 2, "major", f"{grp} case sum={sca:.0f} vs {tot2_ca:.0f} (diff={sca-tot2_ca:+.0f})")
    record(278, "PMC11331189", "sum_check", row_ref, 5, abs(sco - tot2_co) <= 2, "major", f"{grp} control sum={sco:.0f} vs {tot2_co:.0f} (diff={sco-tot2_co:+.0f})")

  s002_tests = [
      (20, "Parity Primi/Multi", nval(g278[20, 4]), nval(g278[19, 4]), nval(g278[20, 5]), nval(g278[19, 5])),
      (23, "Fetus Mult/Single", nval(g278[23, 4]), nval(g278[22, 4]), nval(g278[23, 5]), nval(g278[22, 5])),
      (25, "Rhinitis yes/no", nval(g278[25, 4]), tot2_ca - nval(g278[25, 4]), nval(g278[25, 5]), tot2_co - nval(g278[25, 5])),
      (27, "Rhinitis 1-2/<1", nval(g278[27, 4]), nval(g278[26, 4]), nval(g278[27, 5]), nval(g278[26, 5])),
      (28, "Rhinitis 2-3/<1", nval(g278[28, 4]), nval(g278[26, 4]), nval(g278[28, 5]), nval(g278[26, 5])),
      (29, "Rhinitis >=3/<1", nval(g278[29, 4]), nval(g278[26, 4]), nval(g278[29, 5]), nval(g278[26, 5])),
      (30, "Urticaria yes/no", nval(g278[30, 4]), tot2_ca - nval(g278[30, 4]), nval(g278[30, 5]), tot2_co - nval(g278[30, 5])),
      (31, "GERD yes/no", nval(g278[31, 4]), tot2_ca - nval(g278[31, 4]), nval(g278[31, 5]), tot2_co - nval(g278[31, 5])),
      (32, "NP yes/no", nval(g278[32, 4]), tot2_ca - nval(g278[32, 4]), nval(g278[32, 5]), tot2_co - nval(g278[32, 5])),
  ]
  for rr, lbl, a, b, c, d in s002_tests:
    rep_s = norm(g278[rr, 7])
    rep = parse_ci(rep_s)
    eo, elo, ehi = or_ci(a, b, c, d)
    ok = rep is not None and abs(rep[0] - eo) <= 0.02 and abs(rep[1] - elo) <= 0.02 and abs(rep[2] - ehi) <= 0.02
    record(278, "PMC11331189", "crude_2x2_or", rr, 7, ok, "major", f"{lbl}: rep={rep_s} vs crude_2x2_woolf={eo:.3f} ({elo:.3f}-{ehi:.3f})")

  # Check 279 (PMC11331189 s003.xls) rhinitis control denominator note
  g279 = sheets[279][1]
  co_rh = sum(nval(g279[rr, 4]) for rr in (19, 20, 21))
  record(279, "PMC11331189", "sum_check", 18, 4, co_rh == 231711, "note", f"Control rhinitis visits sum={co_rh:.0f} vs total=231711 (pcts use 92911)")

  # Check 280 (PMC11331189 s004.xls) exact 2x2 crude ORs
  g280 = sheets[280][1]
  tot4_ca, tot4_co = nval(g280[3, 5]), nval(g280[3, 6])
  s004_tests = [
      (6, "Age 30s/20s", nval(g280[6, 5]), nval(g280[5, 5]), nval(g280[6, 6]), nval(g280[5, 6])),
      (7, "Age 40s/20s", nval(g280[7, 5]), nval(g280[5, 5]), nval(g280[7, 6]), nval(g280[5, 6])),
      (10, "Year 2013/2012", nval(g280[10, 5]), nval(g280[9, 5]), nval(g280[10, 6]), nval(g280[9, 6])),
      (11, "Year 2014/2012", nval(g280[11, 5]), nval(g280[9, 5]), nval(g280[11, 6]), nval(g280[9, 6])),
      (12, "Year 2015/2012", nval(g280[12, 5]), nval(g280[9, 5]), nval(g280[12, 6]), nval(g280[9, 6])),
      (15, "Summer/Spring", nval(g280[15, 5]), nval(g280[14, 5]), nval(g280[15, 6]), nval(g280[14, 6])),
      (16, "Autumn/Spring", nval(g280[16, 5]), nval(g280[14, 5]), nval(g280[16, 6]), nval(g280[14, 6])),
      (17, "Winter/Spring", nval(g280[17, 5]), nval(g280[14, 5]), nval(g280[17, 6]), nval(g280[14, 6])),
      (19, "Multi/Primi", nval(g280[19, 5]), nval(g280[20, 5]), nval(g280[19, 6]), nval(g280[20, 6])),
      (23, "Multiple/Single", nval(g280[23, 5]), nval(g280[22, 5]), nval(g280[23, 6]), nval(g280[22, 6])),
      (25, "Rhinitis yes/no", nval(g280[25, 5]), tot4_ca - nval(g280[25, 5]), nval(g280[25, 6]), tot4_co - nval(g280[25, 6])),
      (27, "Rhinitis 1-2/<1", nval(g280[27, 5]), nval(g280[26, 5]), nval(g280[27, 6]), nval(g280[26, 6])),
      (28, "Rhinitis 2-3/<1", nval(g280[28, 5]), nval(g280[26, 5]), nval(g280[28, 6]), nval(g280[26, 6])),
      (29, "Rhinitis >=3/<1", nval(g280[29, 5]), nval(g280[26, 5]), nval(g280[29, 6]), nval(g280[26, 6])),
      (30, "Urticaria yes/no", nval(g280[30, 5]), tot4_ca - nval(g280[30, 5]), nval(g280[30, 6]), tot4_co - nval(g280[30, 6])),
      (31, "GERD yes/no", nval(g280[31, 5]), tot4_ca - nval(g280[31, 5]), nval(g280[31, 6]), tot4_co - nval(g280[31, 6])),
      (32, "NP yes/no", nval(g280[32, 5]), tot4_ca - nval(g280[32, 5]), nval(g280[32, 6]), tot4_co - nval(g280[32, 6])),
  ]
  for rr, lbl, a, b, c, d in s004_tests:
    rep_s = norm(g280[rr, 8])
    rep = parse_ci(rep_s)
    eo, elo, ehi = or_ci(a, b, c, d)
    ok = rep is not None and abs(rep[0] - eo) <= 0.005 and abs(rep[1] - elo) <= 0.005 and abs(rep[2] - ehi) <= 0.005
    record(280, "PMC11331189", "crude_2x2_or", rr, 8, ok, "major", f"{lbl}: rep={rep_s} vs crude_2x2_woolf={eo:.3f} ({elo:.3f}-{ehi:.3f})")

  # Check 295 (PMC11441695 MA) NOS sums + DL pooled RR
  g295_2 = sheets[295][2]
  for rr in range(2, 12):
    vals = [float(g295_2[rr, cc]) for cc in range(2, 11)]
    rep = float(g295_2[rr, 11])
    record(295, "PMC11441695", "sum_check", rr, 11, sum(vals) == rep, "major", f"{g295_2[rr,1]}: sum={sum(vals):.0f} vs {rep:.0f}")
  g295_3 = sheets[295][3]
  rows295 = [(g295_3[rr, 1], float(g295_3[rr, 2]), float(g295_3[rr, 3]), float(g295_3[rr, 4])) for rr in range(2, 16)]
  rr_dl, lo_dl, hi_dl, q_dl, i2_dl, t2_dl = dl_pool(rows295)
  record(295, "PMC11441695", "dl_meta_check", 0, 0, abs(rr_dl - 1.24) <= 0.01 and abs(i2_dl) <= 1.0, "info",
         f"k=14 DL RR={rr_dl:.3f} ({lo_dl:.3f}-{hi_dl:.3f}), I2={i2_dl:.1f}% vs pub 1.24 (1.19-1.30), I2=0%")

  # Check 333 (PMC11611785 ASMR death counts sum)
  g333 = sheets[333][1]
  for cc, lbl in [(2, "Male"), (4, "Female"), (6, "Total")]:
    s = sum(float(g333.get((rr, cc), 0) or 0) for rr in range(3, 58))
    rep = float(g333[2, cc])
    record(333, "PMC11611785", "sum_check", 2, cc, s == rep, "major", f"{lbl}: sum={s:.0f} vs total={rep:.0f}")

  # Check 341 & 344 (PMC11621484 TyG index sums + crude ORs + Q4/Q5 gap)
  g341 = sheets[341][1]
  t_s, c_s = sum(nval(g341[rr, 2]) for rr in range(4, 9)), sum(nval(g341[rr, 3]) for rr in range(4, 9))
  record(341, "PMC11621484", "sum_check", 9, 2, t_s == nval(g341[9, 2]) and c_s == nval(g341[9, 3]), "major", f"totals={t_s:.0f}/{c_s:.0f}")
  g344 = sheets[344][1]
  t_s, c_s = sum(nval(g344[rr, 2]) for rr in range(4, 9)), sum(nval(g344[rr, 3]) for rr in range(4, 9))
  record(344, "PMC11621484", "sum_check", 9, 2, t_s == nval(g344[9, 2]) and c_s == nval(g344[9, 3]), "major", f"totals={t_s:.0f}/{c_s:.0f}")
  record(344, "PMC11621484", "label_gap", 8, 1, False, "minor", f"Q4={norm(g344[7,1])} vs Q5={norm(g344[8,1])} (gap 8.56-8.65; matches main Table 1)")

  # Check 337 (PMC11621477) minor digit check
  g337 = sheets[337][1]
  cell_337 = norm(g337[11, 3])
  record(337, "PMC11621477", "count_pct", 11, 3, abs(15 * 100 / 44 - 34.19) <= 0.05, "minor", f"{cell_337} vs 15/44=34.09%")

  # Check 11 (PMC10079523) Wald P check
  se11 = (math.log(1.19) - math.log(0.99)) / (2.0 * Z95)
  p11 = math.erfc(abs(math.log(1.05) / se11) / math.sqrt(2.0))
  record(11, "PMC10079523", "ci_p_wald", 3, 3, abs(p11 - 0.097) <= 0.05, "minor", f"1.05 (0.99-1.19) Wald p={p11:.3f} vs reported p=0.097")

  # Check 442 (PMC11982639) cluster sums
  g442 = sheets[442][1]
  tr = sum(float(g442[4, cc]) for cc in (3, 6, 9))
  va = sum(float(g442[4, cc]) for cc in (4, 7, 10))
  record(442, "PMC11982639", "sum_check", 4, 3, tr == 292 and va == 76, "major", f"training_sum={tr:.0f} (vs 292), val_sum={va:.0f} (vs 76)")

  # Check 398-400 (PMC11926680 CSVs)
  for it in (398, 399, 400):
    g = sheets[it][1]
    mr = max(r for r, c in g)
    locs = [norm(g[rr, 1]) for rr in range(3, mr + 1)]
    vals = [float(g[rr, 2]) for rr in range(3, mr + 1)]
    ok = len(locs) == 31 and len(set(locs)) == 31 and all(math.isfinite(v) and v >= 0 for v in vals)
    record(it, "PMC11926680", "csv_integrity", 0, 0, ok, "major", f"n={len(locs)}, unique={len(set(locs))}, sum={sum(vals):.2f}")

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
  # Check DL sensitivity for PMC11441695
  print("PMC11441695 DL k=14:", tuple(round(v, 4) for v in dl_pool(rows295)))
  print("PMC11441695 DL k=11 (pre-preferred):", tuple(round(v, 4) for v in dl_pool([x for x in rows295 if " post" not in x[0].lower()])))
  print("PMC11441695 DL k=11 (post-preferred):", tuple(round(v, 4) for v in dl_pool([x for x in rows295 if " pre" not in x[0].lower()])))


if __name__ == "__main__":
  main()
